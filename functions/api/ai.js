// AI 번역 도우미 서버 (운영자 요청, 2026-12-05) — 원서 대조 읽기 화면에서 고른 글을 Gemini 로 번역·문법 분석.
// 운영자의 Gemini 열쇠는 Cloudflare Pages 비밀 변수 GEMINI_API_KEY 에만 둠(화면·GitHub 에 두지 않음).
// 이 서버는 정해진 모양의 번역 요청만 받아 지시문을 직접 만들므로(aiprompt.js) 아무 질문이나 넘기는 통로가 되지 않음.
// 하루 사용량 한도: 비밀 변수 AI_DAILY(없으면 300번) — PAPER 창고 ai/count/<날짜>.json 에 횟수만 셈(고른 글·사람 정보는 저장하지 않음).
import { buildPrompt, geminiBody, openaiBody, thinkErr, AI_MODELS, AI_THINK, AI_THINK_START, AI_LIMIT } from '../../public/assets/aiprompt.js';

const ALLOW = /^https:\/\/(dhammadana\.kr|www\.dhammadana\.kr|([a-z0-9-]+\.)?dhammadana\.pages\.dev)$|^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/;
// 오류는 502 로 돌려주지 않음 — dhammadana.kr 에서는 Cloudflare 가 502 를 자기 'Bad gateway' 화면으로 바꿔 오류 글이 사라짐(2026-12-05)
const J = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const day = () => new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);   // 한국 날짜

// ── 예비 모델: OpenRouter 의 무료 Nemotron (운영자 요청, 2026-12-05 'Gemini 를 먼저 쓰고 한도가 차면 Nemotron 으로') ──
// 열쇠는 Cloudflare Pages 비밀 변수 OPENROUTER_API_KEY, 모델은 OPENROUTER_MODEL(없으면 아래 차례로).
// OpenRouter 의 글 흐름(OpenAI 모양)을 Gemini 모양 'data: {candidates…}' 로 바꿔 넘김 — 화면(aiprompt.js readSSE)은 그대로.
// 2026-12-05: nemotron-3-super·nano 무료판이 없어짐(404 'unavailable for free') → 지금 무료 Nemotron, 마지막은 OpenRouter 무료 자동 고르기
// 2026-12-05 '아직도 너무 오래 걸려' — Ultra(550B)는 생각이 길어 첫 글까지 70초 넘게 걸림 → 빠른 Lightning 을 먼저
const OR_MODELS = ['nvidia/nemotron-3.5-super-vl:free', 'nvidia/nemotron-3-ultra-550b-a55b:free', 'openrouter/free'];
// 무료 한도(429)가 찬 Gemini 모델은 30분 동안 건너뜀 — 전에는 번역할 때마다 다 찬 모델 둘을 먼저 물어보느라 3초쯤 더 걸렸음.
// PAPER 창고 ai/skip.json 에 {모델: 다시 물어볼 시각}만 둠(글·열쇠는 두지 않음), 사이트 열쇠일 때만.
// (caches.default 는 dhammadana.pages.dev 에서는 저장되지 않아 R2 를 씀)
const SKIP_MIN = 30, SKIP_K = 'ai/skip.json';
async function skipGet(env) { try { const o = env.PAPER && await env.PAPER.get(SKIP_K); return o ? await o.json() : {}; } catch (e) { return {}; } }
async function skipSet(env, sk, m, min = SKIP_MIN) { try { if (env.PAPER) { sk[m] = Math.max(sk[m] || 0, Date.now() + min * 60e3); await env.PAPER.put(SKIP_K, JSON.stringify(sk)); } } catch (e) {} }
// 느려짐이 되풀이되던 까닭 (운영자 알림 2026-12-07 '다시 느려졌다' — 첫 글 19.7초): Google 무료 모델이 그때그때 503(바쁨)을 내거나
// 답을 시작하지 않고 붙잡고 있는데, 예전에는 그런 모델도 번역할 때마다 차례대로 다시 물어보고 한 모델에 6초씩 기다렸음.
// 실제 기록: 3.6-flash 503 → flash-latest 가 minimal 을 거절(400)한 뒤 low 로 다시 물어 멈춤 → 6초 → 3.5-flash 멈춤 → 6초 → 2.5-flash 0.6초.
// 그래서 ① 503·답을 늦게 시작한 모델은 5분 건너뛰고 ② 마지막에 빨리 답한 모델을 먼저 묻고 ③ 기다림을 2.5초로 줄이고
// ④ minimal 을 받지 않는 모델은 처음부터 low 로 물음(aiprompt.js AI_THINK_START).
const SLOW_MIN = 5, WIN_K = '_win';

// ── 번역 저장해 두고 다시 쓰기 (운영자 요청, 2026-12-07 — 이용자 의견 '누군가 번역하면 저장해서 다음 분은 저장된 것으로, 토큰을 아끼게') ──
// 다 된 번역을 PAPER 창고 ai/cache/<열쇠>.json 에 {t 번역 글, m 모델, mode, at 시각}으로 둠(고른 원문·사람 정보·열쇠는 두지 않음).
// 열쇠 = SHA-256(지시문 틀 + 모드 + 원문 언어 + 고른 원문(빈칸 정리) + 함께 준 한국어 번역 + CACHE_V).
// 지시문 틀(aiprompt.js RULES·출력 모양·안내 글)이 바뀌면 열쇠가 저절로 바뀌어 예전 번역을 내지 않음.
// 지시문 말고 서버·화면 코드가 번역 내용을 바꾸게 고쳤을 때(음역 표 만드는 법 등)는 CACHE_V 를 올림.
// 화면의 '다시'(q.fresh)는 저장본을 쓰지 않고 새로 번역해 덮어씀. 시험 요청(gModel·ai:'or')은 쓰지도 저장하지도 않음.
// 빈 답·잘린 답(MAX_TOKENS 등)·품질 검사(qualityIssues)에 걸린 답은 저장하지 않음. 저장본에서 나간 번역은 하루 사용량에 세지 않음.
const CACHE_V = 1, CACHE_P = 'ai/cache/';
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const normT = s => String(s || '').normalize('NFC').replace(/[​-‍﻿]/g, '').replace(/\s+/g, ' ').trim();
async function cacheKey(q, text) {
  const mode = q.mode === 'gr' ? 'gr' : 'tr', lang = String(q.lang || '');
  const tp = buildPrompt({ mode, text: '', lang });   // 지시문 틀
  const src = [CACHE_V, tp.system, tp.user, mode, lang, normT(text), normT(q.ko)].join('\u0000');
  return CACHE_P + hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(src))) + '.json';
}
async function cacheGet(env, k) { try { const o = env.PAPER && await env.PAPER.get(k); return o ? await o.json() : null; } catch (e) { return null; } }
async function cachePut(env, k, text, m, mode) {
  if (!env.PAPER || !text || qualityIssues(text).length) return false;
  try { await env.PAPER.put(k, JSON.stringify({ t: text, m, mode, at: new Date().toISOString() }), { httpMetadata: { contentType: 'application/json' } }); return true; } catch (e) { return false; }
}
// Gemini 흐름을 끝까지 읽어 글만 모음(생각 부분 뺌) — 끝 까닭(finishReason)이 STOP 일 때만 저장
async function collectGemini(body) {
  const rd = body.getReader(), dec = new TextDecoder(); let buf = '', text = '', fin = '';
  for (;;) {
    const x = await rd.read(); if (x.done) break;
    buf += dec.decode(x.value, { stream: true });
    let i; while ((i = buf.indexOf('\n')) >= 0) {
      const ln = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
      if (!ln.startsWith('data:')) continue;
      let j; try { j = JSON.parse(ln.slice(5).trim()); } catch (e) { continue; }
      const c = j && j.candidates && j.candidates[0]; if (!c) continue;
      if (c.finishReason) fin = c.finishReason;
      text += ((c.content && c.content.parts) || []).filter(p => p.text && !p.thought).map(p => p.text).join('');
    }
  }
  return { text: text.trim(), fin };
}

// OpenAI 모양 흐름을 끝까지 읽어 글(content)만 모음 — 너무 오래 걸리면(maxMs) 거기까지
async function collectContent(body, maxMs) {
  const rd = body.getReader(), dec = new TextDecoder(), end = Date.now() + maxMs;
  let buf = '', text = '', fin = '';
  for (;;) {
    const left = end - Date.now(); if (left <= 0) { rd.cancel().catch(() => {}); fin = fin || 'timeout'; break; }
    const x = await Promise.race([rd.read(), new Promise(r => setTimeout(() => r({ to: 1 }), left))]);
    if (x.to) { rd.cancel().catch(() => {}); fin = fin || 'timeout'; break; }
    if (x.done) break;
    buf += dec.decode(x.value, { stream: true });
    let i; while ((i = buf.indexOf('\n')) >= 0) {
      const ln = buf.slice(0, i).trim(); buf = buf.slice(i + 1);
      if (!ln.startsWith('data:')) continue;
      const d = ln.slice(5).trim(); if (!d || d === '[DONE]') continue;
      let j; try { j = JSON.parse(d); } catch (e) { continue; }
      if (j.error) fin = 'error ' + String(j.error.message || '').slice(0, 60);
      const c = j.choices && j.choices[0];
      if (c && c.finish_reason) fin = c.finish_reason;
      if (c && c.delta && c.delta.content) text += c.delta.content;
    }
  }
  return { text: text.trim(), fin };
}
// 예비 모델 답 살펴보기 — 고칠 수 없는 잘못만 셈(음역·한자·따옴표는 화면이 바로잡음)
export function qualityIssues(t) {
  const out = [];
  const m = t.match(/###\s*번역\s*\n([\s\S]*?)(?=\n###|$)/);
  if (!m) { out.push('nohead'); return out; }
  let body = m[1];
  if ((body.match(/[가-힣]/g) || []).length < 15) out.push('short');
  if (/[가-힣][A-Za-z]{2,}|[A-Za-z]{2,}[가-힣]/.test(body.replace(/\([^)]*\)/g, ''))) out.push('glued');   // '사리putta', 'arisen것'
  const noPar = body.replace(/\([^)]*\)|\[[^\]]*\]/g, ' ');
  const eng = (noPar.match(/(^|[^A-Za-zĀ-ſḀ-ỿ])[a-z]{3,}(?![A-Za-zĀ-ſḀ-ỿ])/g) || []).length;   // 괄호 밖의 소문자 영어 낱말
  if (eng >= 1) out.push('latin' + eng);
  if (/[\u0E00-\u0E7F\u3040-\u30FF\u0400-\u04FF]/.test(body)) out.push('script');   // 태국·일본·러시아 글자
  if (narrStyle(body)) out.push('style');
  return out;
}
// 서술을 합쇼체(~습니다)로 썼는지 — 따옴표 안 대화·독송 정형구는 셈하지 않음
export function narrStyle(body) {
  const out = body.replace(/“[^”]*”|"[^"\n]*"|‘[^’]*’|'[^'\n]*'|「[^」]*」|\([^)]*\)/g, ' ');
  const ends = out.match(/[가-힣]+(?=[.!?。…]|\s*$|\s*\n)/gm) || [];
  let polite = 0, plain = 0;
  for (const w of ends) {
    if (/(귀의합니다|드립니다|봅시다|올리겠습니다|하겠습니다|겠습니다)$/.test(w)) continue;
    if (/(니다|니까|세요|시오|에요|예요|해요)$/.test(w)) polite++;
    else if (/(다|라|냐|가|자|지|네)$/.test(w)) plain++;
  }
  return polite >= 2 && polite > plain;
}
// 모은 글을 Gemini 모양 흐름 한 덩이로
function geminiSSE(text) {
  const enc = new TextEncoder();
  return new ReadableStream({ start(c) { c.enqueue(enc.encode('data: ' + JSON.stringify({ candidates: [{ content: { parts: [{ text }] } }] }) + '\n\n')); c.close(); } });
}
async function fallback(env, pr, T0, why, tr = [], only = '', eff, ck) {
  const KEY = env.OPENROUTER_API_KEY; if (!KEY) return null;
  const em = env.OPENROUTER_MODEL || '', freeM = /:free$|^openrouter\/free$/.test(em);   // 충전한 돈이 빠지지 않게 무료 모델만 (2026-12-05 충전 뒤)
  const models = only ? [only] : freeM ? [em, ...OR_MODELS] : OR_MODELS;
  let best = null;
  for (const m of models) {
    let r; try {
      r = await fetch('https://openrouter.ai/api/v1/chat/completions', { method: 'POST', headers: { 'content-type': 'application/json', authorization: 'Bearer ' + KEY, 'x-title': 'dhammadana.kr AI translate' }, body: JSON.stringify(openaiBody(pr, m, eff)) });
    } catch (e) { tr.push(m.split('/').pop() + ':net'); continue; }
    if (!r.ok) { const t = await r.text().catch(() => ''); tr.push(m.split('/').pop() + ':' + r.status + ' ' + t.replace(/\s+/g, ' ').slice(0, 80)); continue; }   // 모델이 없거나 바쁘거나 한도 — 다음 모델로
    // 답을 끝까지 받아 살펴봄 (운영자 요청, 2026-12-05 '예비 AI 번역도 제미나이 수준으로 일관성 있게'):
    // 시험 번역에서 예비 모델이 빈 답·영어 낱말 섞인 글('복락에 seeing', '사리putta')·번역 칸 없는 글을 내던 것 → 그런 답이면 다음 모델로.
    // 생각을 끈 예비 모델은 몇 초~십몇 초면 끝나므로 흐름 대신 모아서 보냄. 모든 모델이 나쁘면 가장 나은 답을 씀.
    const g = await collectContent(r.body, Math.max(8e3, Math.min(60e3, 75e3 - (Date.now() - T0))));
    if (!g.text) { tr.push(m.split('/').pop() + ':empty' + (g.fin ? ' ' + g.fin : '')); continue; }
    const bad = qualityIssues(g.text);
    if (!best || bad.length < best.bad.length) best = { m, text: g.text, bad };
    if (bad.length) { tr.push(m.split('/').pop() + ':bad ' + bad.join(',')); if (Date.now() - T0 > 50e3) break; continue; }   // 너무 오래 걸리면 지금까지 가장 나은 답으로
    break;
  }
  if (!best) return null;
  if (ck && !best.bad.length) await ck(best.text, best.m.replace(/:free$/, ''));
  return new Response(geminiSSE(best.text), { headers: { 'content-type': 'text/event-stream; charset=utf-8', 'cache-control': 'no-store', 'x-ai-model': best.m.replace(/:free$/, ''), 'x-ai-fallback': why, 'x-ai-think': String(eff || 'default'), 'x-ai-ms': String(Date.now() - T0), 'x-ai-tr': tr.join(' | ').replace(/[^\x20-\x7e]/g, '').slice(0, 300), 'access-control-expose-headers': 'x-ai-model, x-ai-think, x-ai-ms, x-ai-fallback, x-ai-tr' } });
}

async function countUp(env) {
  const lim = parseInt(env.AI_DAILY) || 300;
  if (!env.PAPER) return { ok: true, lim };
  const k = `ai/count/${day()}.json`;
  let n = 0; try { const o = await env.PAPER.get(k); if (o) n = (await o.json()).n || 0; } catch (e) {}
  if (n >= lim) return { ok: false, lim };
  await env.PAPER.put(k, JSON.stringify({ n: n + 1 }));
  return { ok: true, lim, n: n + 1 };
}

const CORS = o => (o && ALLOW.test(o)) ? { 'access-control-allow-origin': o, 'vary': 'origin' } : {};
export function onRequestOptions({ request }) {
  const o = request.headers.get('origin') || '';
  if (!ALLOW.test(o)) return new Response(null, { status: 403 });
  return new Response(null, { status: 204, headers: { ...CORS(o), 'access-control-allow-methods': 'POST', 'access-control-allow-headers': 'content-type, x-user-key', 'access-control-max-age': '86400' } });
}
// OpenRouter 열쇠 상태 보기 (운영자 요청, 2026-12-05 '결제됐는지 확인해줘'): GET /api/ai?orkey=1 → 유료 계정인지·한도·쓴 금액만 돌려줌(열쇠·이름은 돌려주지 않음)
export async function onRequestGet({ request, env }) {
  const u = new URL(request.url);
  if (u.searchParams.get('orkey') !== '1') return J({ err: 'bad' }, 400);
  if (!env.OPENROUTER_API_KEY) return J({ err: 'nokey' }, 503);
  try {
    const r = await fetch('https://openrouter.ai/api/v1/key', { headers: { authorization: 'Bearer ' + env.OPENROUTER_API_KEY } });
    const d = ((await r.json().catch(() => ({}))) || {}).data || {};
    const pick = {}; for (const k of ['is_free_tier', 'limit', 'limit_remaining', 'limit_reset', 'usage', 'usage_daily', 'usage_monthly']) if (k in d) pick[k] = d[k];
    return J({ status: r.status, ...pick });
  } catch (e) { return J({ err: 'net', msg: String(e.message || e).slice(0, 120) }, 502); }
}
export async function onRequestPost(ctx) {
  const res = await handle(ctx), o = ctx.request.headers.get('origin') || '';
  for (const [k, v] of Object.entries(CORS(o))) res.headers.set(k, v);
  return res;
}
async function handle(ctx) {
  const { request, env } = ctx;
  const T0 = Date.now();   // 서버 시간 재기 — 화면에 '응답 시작 N초'로 보임 (느리다는 말이 있을 때 어디서 늦는지 보려고)
  const o = request.headers.get('origin') || '';
  if (o && !ALLOW.test(o)) return J({ err: 'origin' }, 403);
  // 방문자 개인 열쇠(x-user-key)가 오면 그 열쇠로 — 휴대폰 브라우저에서 Google 로 바로 부르면 'Failed to fetch'가 나는 일이 있어(2026-12-05) 서버를 거침.
  // 개인 열쇠는 Google 로 넘기기만 하고 저장·기록하지 않음, 사이트 하루 한도에도 세지 않음.
  const uk = (request.headers.get('x-user-key') || '').trim();
  const own = /^[\x21-\x7e]{20,200}$/.test(uk);
  // 개인 열쇠가 왔는데 모양이 맞지 않으면 사이트 열쇠로 넘어가지 않고 알려 줌 (2026-12-05 — 전에는 '사이트 열쇠가 없습니다'로 나와 헷갈렸음)
  if (uk && !own) return J({ err: 'badkey', msg: '넣으신 열쇠 모양이 맞지 않습니다. ‘⚙ 내 열쇠’에서 열쇠를 다시 복사해 넣어 주세요.' }, 400);
  const KEY = own ? uk : env.GEMINI_API_KEY;
  if (!KEY && !env.OPENROUTER_API_KEY) return J({ err: 'nokey', msg: '사이트에 AI 열쇠가 아직 설정되지 않았습니다.' }, 503);
  let q; try { q = await request.json(); } catch (e) { return J({ err: 'bad' }, 400); }
  const text = String(q.text || '').trim();
  if (!text || text.length > AI_LIMIT.text) return J({ err: 'len', msg: `한 번에 ${AI_LIMIT.text}자까지 번역할 수 있습니다.` }, 400);
  const test = !!(q.gModel || q.ai || q.orModel || q.orThink);   // 시험 요청은 저장본을 쓰지도 만들지도 않음
  const ck = test ? '' : await cacheKey(q, text);
  if (ck && !q.fresh) {
    const hit = await cacheGet(env, ck);
    if (hit && hit.t) return new Response(geminiSSE(hit.t), { headers: { 'content-type': 'text/event-stream; charset=utf-8', 'cache-control': 'no-store', 'x-ai-model': String(hit.m || ''), 'x-ai-cache': String(hit.at || '1'), 'x-ai-ms': String(Date.now() - T0), 'access-control-expose-headers': 'x-ai-model, x-ai-cache, x-ai-ms' } });
  }
  const save = ck ? (t, m) => cachePut(env, ck, t, m, q.mode) : null;
  const c = own ? { ok: true } : await countUp(env);
  const pr = buildPrompt({ mode: q.mode, text, lang: q.lang, book: q.book, ko: q.ko, gloss: q.gloss, dpd: q.dpd, pali: Array.isArray(q.pali) ? q.pali.filter(x => typeof x === 'string').slice(0, 60) : [] });
  // 시험용 (2026-12-05 시험 번역): q.ai === 'or' 이면 Gemini 를 건너뛰고 예비 모델(Nemotron)로, q.orModel 로 OR_MODELS 가운데 하나를 고를 수 있음
  if (q.ai === 'or' && !own) return (await fallback(env, pr, T0, 'test', [], OR_MODELS.includes(q.orModel) ? q.orModel : '', ['off', 'none', 'minimal', 'low', 'medium'].includes(q.orThink) ? q.orThink : undefined)) || J({ err: 'model', msg: '예비 모델이 답하지 않습니다.' }, 424);
  if (!KEY) return (await fallback(env, pr, T0, 'nokey', [], '', undefined, save)) || J({ err: 'nokey', msg: '사이트에 AI 열쇠가 아직 설정되지 않았습니다.' }, 503);
  if (!c.ok) return (await fallback(env, pr, T0, 'daily', [], '', undefined, save)) || J({ err: 'quota', msg: '오늘 사이트의 AI 사용 한도가 다 찼습니다. 내일 다시 쓰시거나, 개인 열쇠를 넣으면 바로 쓸 수 있습니다.' }, 429);
  const models = env.GEMINI_MODEL ? [env.GEMINI_MODEL, ...AI_MODELS] : AI_MODELS;
  let last = '', q429 = false, loc = false; const tr = [];
  // 한도가 찬 모델은 건너뛰되, 모두 찼다고 표시돼 있으면 그래도 차례대로 다시 물어봄(한도가 풀렸을 수 있으므로)
  let use = models;
  const sk = own ? {} : await skipGet(env);
  if (!own) { const ok = models.filter(m => !(sk[m] > Date.now())); if (ok.length) { if (ok.length < models.length) tr.push('skip:' + models.filter(m => !ok.includes(m)).join(',')); use = ok; } }
  if (!own && sk[WIN_K] && use.includes(sk[WIN_K])) use = [sk[WIN_K], ...use.filter(m => m !== sk[WIN_K])];   // 마지막에 빨리 답한 모델을 먼저
  // 빠르게 (운영자 요청, 2026-12-05 '제미나이 번역이 좀 더 빠르게'): Google 이 어떤 모델에서 첫 답을 1분 넘게 붙잡는 일이 있어
  // (실제 사이트 76초·128초), 한 모델이 HEDGE_MS 안에 답을 시작하지 않으면 다음 모델도 함께 불러 먼저 답하는 쪽을 씀(늦은 쪽은 끊음).
  const HEDGE_MS = 2500;   // 잘 되는 모델은 1초 안에 답을 시작함(2026-12-07 잰 것: 0.6~0.8초)
  if (q.gModel && !own && AI_MODELS.includes(q.gModel)) use = [q.gModel];   // 시험용: 모델 하나만
  const ctrls = [], started = new Map(), answered = new Set();
  const attempt = async m => {
    const ac = new AbortController(); ctrls.push(ac); started.set(m, Date.now());
    const go = think => fetch(`https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(m)}:streamGenerateContent?alt=sse`, { method: 'POST', signal: ac.signal, headers: { 'content-type': 'application/json', 'x-goog-api-key': KEY }, body: JSON.stringify(geminiBody(pr, think)) });
    let r, ti = AI_THINK_START[m] || 0; const t1 = Date.now();
    try { r = await go(AI_THINK[ti]); } catch (e) { tr.push(m + ':net'); last = '연결 오류'; return null; }
    answered.add(m); tr.push(m + ':' + r.status + '@' + Math.round((Date.now() - t1) / 100) / 10 + 's');
    while (r.status === 400) {
      const t = await r.text();
      tr.push(t.replace(/\s+/g, ' ').slice(0, 120));
      if (/API key/i.test(t)) return { fatal: J({ err: own ? 'badkey' : 'api', msg: own ? '넣으신 열쇠가 맞지 않습니다. 열쇠를 다시 확인해 주세요.' : '사이트 AI 열쇠가 맞지 않습니다.' }, 400) };
      // 이 서버가 홍콩 등 Gemini 를 쓸 수 없는 곳의 Cloudflare 에서 돌면 Google 이 'User location is not supported'(400)로 막음 —
      // 2026-12-05 한국에서 dhammadana.kr 이 홍콩(HKG)으로 이어져 모든 번역이 실패하던 것. 그때는 예비 모델(Nemotron)로.
      if (/location is not supported|FAILED_PRECONDITION/i.test(t)) { loc = true; last = 'Gemini 를 이 지역 서버에서 쓸 수 없음'; return { loc: true }; }
      if (!thinkErr(t) || ti >= AI_THINK.length - 1) return { fatal: J({ err: 'api', msg: t.slice(0, 300) }, 424) };
      ti++; answered.delete(m); try { r = await go(AI_THINK[ti]); } catch (e) { last = '연결 오류'; return null; }
    }
    if (r.status === 404) { last = `모델 ${m} 없음`; if (!own) await skipSet(env, sk, m); return null; }   // 모델 이름이 바뀌면 다음 후보로
    if (r.status >= 500) { last = `AI 서버가 바쁨 (${r.status})`; if (!own) await skipSet(env, sk, m, SLOW_MIN); return null; }   // 바쁘면 다음 모델로
    if (r.status === 429) { tr.push((await r.text().catch(() => '')).replace(/\s+/g, ' ').slice(0, 160)); q429 = true; last = 'quota'; if (!own) await skipSet(env, sk, m); return null; }   // Gemini 무료 한도는 모델마다 따로 — 다음 모델로, 30분 건너뜀
    if (!r.ok) { const j = await r.json().catch(() => ({})); return { fatal: J({ err: 'api', msg: (j.error && j.error.message) || `AI 오류 (${r.status})` }, 424) }; }
    r._m = m; return { ok: r, m, ti, ac };
  };
  const win = await new Promise(done => {
    let i = 0, live = 0, over = false, timer = 0;
    const next = () => {
      clearTimeout(timer);
      if (over || i >= use.length || loc) { if (!live && !over) { over = true; done(null); } return; }
      const m = use[i++]; live++;
      attempt(m).then(res => {
        live--; if (over) { if (res && res.ac) res.ac.abort(); return; }
        if (res && (res.ok || res.fatal)) { over = true; clearTimeout(timer); done(res); return; }
        next();
      }, () => { live--; if (!over) next(); });
      if (i < use.length) timer = setTimeout(next, HEDGE_MS);
    };
    next();
  });
  for (const c2 of ctrls) if (!win || win.ac !== c2) try { c2.abort(); } catch (e) {}
  if (!own && win && win.ok) {   // 답을 시작하지 못하고 진 모델은 5분 건너뛰고, 이긴 모델을 다음에 먼저
    let ch = sk[WIN_K] !== win.m; sk[WIN_K] = win.m;
    for (const [m2, t2] of started) if (m2 !== win.m && !answered.has(m2) && Date.now() - t2 > HEDGE_MS) { sk[m2] = Date.now() + SLOW_MIN * 60e3; tr.push(m2 + ':slow'); ch = true; }
    if (ch && env.PAPER) await env.PAPER.put(SKIP_K, JSON.stringify(sk)).catch(() => {});
  }
  if (win && win.fatal) return win.fatal;
  if (win && win.ok) {
    const { ok: r, m, ti } = win;
    let body = r.body;
    if (save) {   // 화면에는 흐르는 대로 보내고, 같은 흐름 사본을 끝까지 읽어 저장 (응답을 보낸 뒤에도 waitUntil 로 마저)
      const [a, b] = r.body.tee(); body = a;
      const job = collectGemini(b).then(g => (g.fin === 'STOP' || !g.fin) && g.text ? save(g.text, m) : false).catch(() => false);
      if (ctx.waitUntil) ctx.waitUntil(job);
    }
    return new Response(body, { headers: { 'content-type': 'text/event-stream; charset=utf-8', 'cache-control': 'no-store', 'x-ai-model': m, 'x-ai-think': AI_THINK[ti] || 'none', 'x-ai-ms': String(Date.now() - T0), 'x-ai-tr': tr.join(' | ').replace(/[^\x20-\x7e]/g, '').slice(0, 300), 'access-control-expose-headers': 'x-ai-model, x-ai-think, x-ai-ms, x-ai-tr' } });
  }
  const fb = await fallback(env, pr, T0, loc ? 'region' : q429 ? 'quota' : 'busy', tr, '', undefined, save); if (fb) return fb;
  if (q429) return J({ err: 'quota', msg: own ? '이 열쇠의 무료 사용량이 잠시 다 찼습니다. 1분쯤 뒤에 다시 해 보세요.' : 'AI 무료 사용량이 잠시 다 찼습니다. 1분쯤 뒤에 다시 해 보세요.', tr }, 429);
  return J({ err: 'model', msg: last || 'AI 모델을 찾지 못했습니다.', tr }, 424);
}
