// AI 번역 도우미 서버 (운영자 요청, 2026-12-05) — 원서 대조 읽기 화면에서 고른 글을 Gemini 로 번역·문법 분석.
// 운영자의 Gemini 열쇠는 Cloudflare Pages 비밀 변수 GEMINI_API_KEY 에만 둠(화면·GitHub 에 두지 않음).
// 이 서버는 정해진 모양의 번역 요청만 받아 지시문을 직접 만들므로(aiprompt.js) 아무 질문이나 넘기는 통로가 되지 않음.
// 하루 사용량 한도: 비밀 변수 AI_DAILY(없으면 300번) — PAPER 창고 ai/count/<날짜>.json 에 횟수만 셈(고른 글·사람 정보는 저장하지 않음).
import { canWriteToken } from './_auth.js';
import { buildPrompt, geminiBody, openaiBody, thinkErr, AI_MODELS, AI_THINK, AI_THINK_START, AI_LIMIT, BOOK_STYLE, fixPali, isTranslit } from '../../public/assets/aiprompt.js';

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
// 열쇠 = SHA-256(CACHE_V + 지시문 틀 + 모드 + 고른 원문의 글자만(소문자, 빈칸·문장부호·숫자·각주 표시 뺌)).
// 글자만 견주는 까닭: 화면에서 고른 글에는 각주 번호·빈칸·줄 바꿈이 섞이고, 밤에 미리 번역(q.pre)할 때는 원서 자료 글로 보내므로 둘이 같은 열쇠가 되게.
// 지시문 틀(aiprompt.js RULES·출력 모양·안내 글)이 바뀌면 열쇠가 저절로 바뀌어 예전 번역을 내지 않음.
// 지시문 말고 서버·화면 코드가 번역 내용을 바꾸게 고쳤을 때(음역 표 만드는 법 등)는 CACHE_V 를 올림.
// 화면의 '다시'(q.fresh)는 저장본을 쓰지 않고 새로 번역해 덮어씀. 시험 요청(gModel·ai:'or')은 쓰지도 저장하지도 않음.
// 빈 답·잘린 답(MAX_TOKENS 등)·품질 검사(qualityIssues)에 걸린 답은 저장하지 않음. 저장본에서 나간 번역은 하루 사용량에 세지 않음.
const CACHE_V = 1, CACHE_P = 'ai/cache/', FB_P = 'ai/fb/', HIDE_AT = 2;
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const normT = s => String(s || '').replace(/\[\^[^\]]*\]/g, '').normalize('NFC').toLowerCase().replace(/[^\p{L}\p{M}]+/gu, '');
async function cacheKey(q, text) {
  const mode = q.mode === 'gr' ? 'gr' : 'tr';
  const tp = buildPrompt({ mode, text: '', lang: '', style: q._st || '' });   // 지시문 틀 (책마다 말투가 다르면 열쇠도 다름)
  const src = [CACHE_V, tp.system, tp.user, mode, normT(text)].join('\u0000');
  return CACHE_P + hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(src))) + '.json';
}
async function cacheGet(env, k) { try { const o = env.PAPER && await env.PAPER.get(k); return o ? await o.json() : null; } catch (e) { return null; } }
// 저장하기 전 자동 검사 (운영자 요청, 2026-12-07 '문제가 있거나 오역이 있는 것까지 저장되지 않게'): 하나라도 걸리면 저장하지 않음(화면에는 그대로 보임)
// 번역 칸 없음·한글이 너무 적음·영어 낱말 섞임·다른 나라 글자·서술 합쇼체(qualityIssues) + 한자 + 원문의 두 자리 넘는 숫자가 번역에 없음
const HAN_RE = /[\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF]/;
const myDigit = s => String(s).replace(/[\u1040-\u1049]/g, d => d.charCodeAt(0) - 0x1040).replace(/[\u0E50-\u0E59]/g, d => d.charCodeAt(0) - 0x0E50);
export function cacheIssues(t, src, style) {
  const out = qualityIssues(t, style), m = t.match(/###\s*번역\s*\n([\s\S]*?)(?=\n###|$)/), body = m ? m[1] : t;
  if (HAN_RE.test(body)) out.push('hanja');
  const nums = [...new Set((myDigit(String(src || '').replace(/\[\^[^\]]*\]/g, '')).match(/\d{2,}/g) || []))];
  const miss = nums.filter(n => !myDigit(body).includes(n)); if (miss.length) out.push('num:' + miss.slice(0, 3).join(','));
  return out;
}
// 책·원서 문단 자리(bk 책 ID, ox '말:원서 문단 번호')도 함께 두고, 책마다 색인 ai/book/<책>.<tr|gr>.json {ox: 열쇠}을 고침 —
// 쌓이면 책의 초벌 번역(번역만)·미얀마어 공부 자료(문법 분석과 함께)로 원서 차례대로 모아 볼 수 있게 (운영자 요청, 2026-12-07)
const BK_RE = /^[A-Z]{1,4}-\d{1,5}$/, OX_RE = /^[a-z]{2,3}:\d{1,6}$/;
async function bookIndex(env, bk, mode, ox, id) {
  const k = `ai/book/${bk}.${mode === 'gr' ? 'gr' : 'tr'}.json`, ix = (await cacheGet(env, k)) || {};
  if (ix[ox] === id) return; ix[ox] = id; await env.PAPER.put(k, JSON.stringify(ix)).catch(() => {});
}
async function cachePut(env, k, text, m, mode, src, lang, bk, ox, st) {
  try { text = fixPali(text, src, lang, []); } catch (e) {}   // 빠알리 음역은 규칙표대로 바로잡아 저장 (2026-12-08 — 전에는 화면에서만 고치고 저장본은 AI 답 그대로였음)
  if (!env.PAPER || !text || cacheIssues(text, src, st || '').length) return false;
  const old = await cacheGet(env, k); if (old && old.ok && !old.off) return false;   // 운영자가 확인한 번역은 '다시'로 덮어쓰지 않음
  try { await env.PAPER.put(k, JSON.stringify({ t: text, m, mode, src: String(src || '').slice(0, 3000), lang: String(lang || ''), ...(BK_RE.test(bk || '') ? { bk } : old && old.bk ? { bk: old.bk } : {}), ...(OX_RE.test(ox || '') ? { ox } : old && old.ox ? { ox: old.ox } : {}), at: new Date().toISOString(), ...(old && !old.off ? { g: old.g || 0, b: old.b || 0 } : {}) }), { httpMetadata: { contentType: 'application/json' } });
    if (BK_RE.test(bk || '') && OX_RE.test(ox || '')) await bookIndex(env, bk, mode, ox, k.slice(CACHE_P.length, -5));
    if (BK_RE.test(bk || '') && !old) await termAdd(env, bk, lang, termLines(text));   // 같은 문단을 '다시' 번역한 것은 세지 않음
    return true; } catch (e) { return false; }
}
// ── 책 안 용어 통일 (운영자 요청, 2026-12-08 '책 한 권 안에서 용어가 일관되게 번역되도록') ──
// 책마다·원서 말마다 '용어 기억' PAPER ai/terms/<책>.<말>.json {t: {열쇠: {w 원문 낱말, r 번역어, n 쓴 횟수, alt {다른 번역어: 횟수}, own 운영자가 정함}}}.
// 저장한 번역의 '용어 메모'(낱말: 번역어)를 모아 두고, 같은 책의 다른 문단을 번역할 때 그 문단 원문에 든 낱말의 번역어만 지시문에 넣음.
// 처음 정한 번역어를 지킴 — 다르게 옮긴 것은 alt 에 세어 두어 운영자 화면 '용어 엇갈림'에 보임. 운영자가 고친 번역(set)의 용어는 그 번역어로 바꿈.
const TERM_P = 'ai/terms/', TERM_MAX = 3000, TERM_IN = 40;
const termKey = w => String(w || '').normalize('NFC').replace(/\([^)]*\)/g, '').replace(/[\[\]*'"‘’“”`]/g, '').replace(/\s+/g, ' ').trim().toLowerCase();
function termLines(t) {
  const m = String(t || '').split(/^#{2,4}\s*용어 메모\s*$/m)[1]; if (!m) return [];
  const out = [];
  for (const l of m.split(/^#{2,4}\s/m)[0].split('\n')) {
    const x = l.replace(/^\s*(?:[-*•·]|\d+[.)])\s*/, '').replace(/\*\*/g, '').trim(), i = x.search(/[:：]/); if (i < 1) continue;
    const a = x.slice(0, i).trim(), b = x.slice(i + 1).replace(/\[확인 필요\]/g, '').replace(/\s+/g, ' ').trim();
    if (!a || !b || a.length > 60 || b.length > 60 || termKey(a).length < 2 || /^없음/.test(b)) continue;
    const rm = a.match(/\(([^()]+)\)\s*$/); if (rm && isTranslit(b, rm[1])) continue;   // 음역은 번역어로 쌓지 않음 (운영자 요청 2026-12-08 '대부분은 불선한 마음(akusala-citta) 꼴')
    out.push([a, b]);
  }
  return out.slice(0, 60);
}
const termFile = (bk, lang) => `${TERM_P}${bk}.${/^[a-z]{2}$/.test(lang || '') ? lang : 'xx'}.json`;
async function termAdd(env, bk, lang, pairs, own) {
  if (!env.PAPER || !BK_RE.test(bk || '') || !pairs.length) return;
  const k = termFile(bk, lang), f = (await cacheGet(env, k)) || { t: {} }; let ch = false;
  for (const [a, b] of pairs) {
    const key = termKey(a); if (!key) continue; const e = f.t[key];
    if (!e) { if (Object.keys(f.t).length >= TERM_MAX) continue; f.t[key] = { w: a, r: b, n: 1, ...(own ? { own: 1 } : {}) }; ch = true; }
    else if (e.r === b) { e.n = (e.n || 0) + 1; ch = true; }
    else if (own) { e.alt = e.alt || {}; e.alt[e.r] = (e.alt[e.r] || 0) + (e.n || 1); delete e.alt[b]; e.r = b; e.n = 1; e.own = 1; ch = true; }
    else { e.alt = e.alt || {}; e.alt[b] = (e.alt[b] || 0) + 1; ch = true; }
  }
  if (ch) { f.at = new Date().toISOString(); await env.PAPER.put(k, JSON.stringify(f)).catch(() => {}); }
}
// 책마다 말투 (운영자 요청, 2026-12-08 '말투는 책마다 어울리는 말투') — 운영자가 /admin/ai/ 에서 정한 것(PAPER ai/style.json {책: polite|plain}) → 없으면
// 그 책 한국어 번역서의 서술 말투로 정한 것(aiprompt.js BOOK_STYLE, 합쇼체 문장이 75% 넘는 책). 'plain' 은 해라체.
async function styleOf(env, bk) {
  if (!BK_RE.test(bk || '')) return '';
  const o = (await cacheGet(env, 'ai/style.json')) || {};
  const v = o[bk] || BOOK_STYLE[bk] || ''; return v === 'polite' ? 'polite' : '';
}
// 운영자 고침 배우기 (운영자 요청, 2026-12-08 '관리자가 고친 내용들을 학습해서 이후에 반영해줘') — 모델을 학습시키는 것이 아니라,
// ✎ 고치기로 바꾼 번역을 '원문 · AI 번역 · 운영자 고침' 예로 모아(PAPER ai/learn/<책>.json, 책 없는 것은 _all) 다음 번역 지시문에 보기로 줌:
// 같은 책·같은 말의 최근 고침 먼저(원문 낱말이 겹치는 것 우선), 모자라면 다른 책의 같은 말 고침 — 모두 LEARN_IN 개까지. 용어는 따로 책 용어 기억(own)으로도 들어감.
const LEARN_P = 'ai/learn/', LEARN_MAX = 80, LEARN_IN = 3;
const trPart = t => { const m = String(t || '').match(/###\s*번역\s*\n([\s\S]*?)(?=\n###|$)/); return (m ? m[1] : String(t || '')).trim(); };
const learnFile = bk => LEARN_P + (BK_RE.test(bk || '') ? bk : '_all') + '.json';
async function learnAdd(env, bk, e) {
  const k = learnFile(bk), f = (await cacheGet(env, k)) || { items: [] };
  f.items = [{ ...e, src: String(e.src).slice(0, 1500), ai: trPart(e.ai).slice(0, 1500), fix: trPart(e.fix).slice(0, 1500), at: new Date().toISOString() }, ...f.items.filter(x => x.id !== e.id)].slice(0, LEARN_MAX);
  await env.PAPER.put(k, JSON.stringify(f)).catch(() => {});
}
async function learnFor(env, bk, lang, text) {
  if (!env.PAPER) return '';
  const words = new Set((String(text).toLowerCase().match(/[\p{L}\p{M}]{2,}/gu) || []));
  const score = x => (String(x.src).toLowerCase().match(/[\p{L}\p{M}]{2,}/gu) || []).filter(w => words.has(w)).length;
  const pick = (items, n) => items.filter(x => !lang || !x.lang || x.lang === lang).map((x, i) => [x, score(x) * 10 - i]).sort((a, b) => b[1] - a[1]).slice(0, n).map(a => a[0]);
  let out = BK_RE.test(bk || '') ? pick(((await cacheGet(env, learnFile(bk))) || { items: [] }).items, LEARN_IN) : [];
  if (out.length < LEARN_IN) {
    const r = await env.PAPER.list({ prefix: LEARN_P, limit: 50 }).catch(() => ({ objects: [] })), more = [];
    for (const o of r.objects) { if (o.key === learnFile(bk)) continue; const f = await cacheGet(env, o.key); if (f) more.push(...f.items); }
    more.sort((a, b) => String(b.at).localeCompare(String(a.at))); out = out.concat(pick(more, LEARN_IN - out.length));
  }
  return out.map((x, i) => `(보기 ${i + 1})\n원문: ${x.src}\nAI 번역: ${x.ai}\n운영자가 고친 번역: ${x.fix}`).join('\n\n');
}
// 이 문단 원문에 든 낱말의 번역어만 (로마자 낱말은 낱말 첫머리부터 — 격 변화·복수 꼴(paccekabuddhas·dukkhassa)도 잡힘)
async function termsFor(env, bk, lang, text) {
  if (!env.PAPER || !BK_RE.test(bk || '')) return '';
  const f = await cacheGet(env, termFile(bk, lang)); if (!f || !f.t) return '';
  const src = ' ' + termKey(text) + ' ', out = [];
  for (const [key, e] of Object.entries(f.t)) {
    if (/^[\x00-ɏḀ-ỿ\s-]+$/.test(key) ? !new RegExp('(^|[^\\p{L}\\p{M}])' + key.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') , 'u').test(src) : !src.includes(key)) continue;
    const rm = !e.own && String(e.w).match(/\(([^()]+)\)\s*$/); if (rm && isTranslit(e.r, rm[1])) continue;   // 예전에 쌓인 음역 번역어는 주지 않음
    out.push([(e.own ? 1e6 : 0) + (e.n || 0), `${e.w}: ${e.r}`]);
  }
  return out.sort((x, y) => y[0] - x[0]).slice(0, TERM_IN).map(x => x[1]).join('\n');
}
// ── 번역 의견 (운영자 요청, 2026-12-07 '번역이 좋아요·이상해요 단추' + '사용자 판단만 너무 신뢰하지는 말고') ──
// 의견은 신호로만 씀: '좋아요'는 숫자만 세고(확인된 번역으로 치지 않음), '이상해요'는 HIDE_AT(2)번 모이면 그 저장본을 쉬게 해(off) 다음 분은 새로 번역함.
// 한 번의 '이상해요'로는 지우지 않음. 운영자가 /admin/ai/ 에서 보고 '좋은 번역으로 확인'(ok — 이상해요가 와도 쉬지 않음)·'저장본 지우기'·'목록에서 빼기'로 정함.
// 의견 기록은 ai/fb/<열쇠>.json {src 원문, t 그때 번역, m, g, b, notes[{at, n}], ok, off, at} — 이름·기기 번호·IP 는 두지 않음.
async function feedback(env, q, ctx) {
  const id = String(q.ck || ''); if (!/^[0-9a-f]{64}$/.test(id) || !env.PAPER) return J({ err: 'bad' }, 400);
  const kind = q.fb === 'good' ? 'g' : q.fb === 'bad' ? 'b' : ''; if (!kind) return J({ err: 'bad' }, 400);
  const ck = CACHE_P + id + '.json', fk = FB_P + id + '.json';
  const c = await cacheGet(env, ck), f = (await cacheGet(env, fk)) || { src: String(q.src || '').slice(0, 3000), t: String((c && c.t) || q.t || '').slice(0, 8000), m: (c && c.m) || String(q.m || '').slice(0, 80), g: 0, b: 0, notes: [] };
  f[kind]++; f.at = new Date().toISOString();
  const note = String(q.note || '').replace(/\s+/g, ' ').trim().slice(0, 300); if (note && f.notes.length < 30) f.notes.push({ at: f.at, k: kind, n: note });
  if (c) { c[kind] = (c[kind] || 0) + 1; if (kind === 'b' && !c.ok && c.b >= HIDE_AT) { c.off = true; f.off = true; f.t = c.t; } await env.PAPER.put(ck, JSON.stringify(c)); }
  await env.PAPER.put(fk, JSON.stringify(f));
  if (kind === 'b') { const job = badMail(env, id, f, c, note); if (ctx && ctx.waitUntil) ctx.waitUntil(job); else await job; }
  return J({ ok: true, off: !!f.off });
}
// '이상해요' 알림 메일 (운영자 요청, 2026-12-07 '이상해요가 눌린 문장을 나에게 보고해서 확인할 수 있게'):
// 누를 때마다 운영자 Gmail 로(PAPER_NOTIFY_URL — 종이책 신청 알림과 같은 Apps Script, to 없음 = 운영자) 원문·번역·모델·책·메모와 /admin/ai/#bad 링크.
// 누군가 단추를 거듭 눌러 메일이 쏟아지지 않게 한국 날짜로 하루 MAIL_MAX 통까지(넘으면 그날은 관리 화면 '이상해요 의견' 칸에서만 봄).
const MAIL_MAX = 20;
async function badMail(env, id, f, c, note) {
  if (!env.PAPER_NOTIFY_URL) return;
  try {
    const day = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10), mk = `ai/fbmail/${day}.json`;
    const cnt = ((await cacheGet(env, mk)) || {}).n || 0; if (cnt >= MAIL_MAX) return;
    await env.PAPER.put(mk, JSON.stringify({ n: cnt + 1 }));
    const bk = (c && c.bk) || '', cut = (s, n) => { s = String(s || ''); return s.length > n ? s.slice(0, n) + ' …' : s; };
    const state = f.ok ? '확인됨(쉬지 않음)' : f.off ? `쉬는 중 — 이상해요 ${HIDE_AT}번이 모여 다음 분께는 새로 번역합니다` : '아직 보이는 중';
    const lines = [
      '읽는 분이 AI 번역 아래 ‘👎 번역이 이상해요’를 눌렀습니다.', '',
      `■ 이상해요 ${f.b}번 · 좋아요 ${f.g}번 · 지금: ${state}`,
      bk ? `■ 책: ${bk} (https://dhammadana.kr/book/${bk}/)` : '', f.m ? `■ 번역한 AI: ${f.m}` : '',
      note ? `■ 남긴 말: ${note}` : '', '',
      '── 원문 ──', cut(f.src || (c && c.src), 1500), '',
      '── 저장된 번역 ──', cut((c && c.t) || f.t, 3000), '',
      '확인·고치기·지우기: https://dhammadana.kr/admin/ai/#bad',
      `(번역 열쇠 ${id.slice(0, 12)}… — 오늘 ${cnt + 1}번째 알림, 하루 ${MAIL_MAX}통까지)`,
    ].filter((x, i, a) => x !== '' || a[i - 1] !== '');
    await fetch(env.PAPER_NOTIFY_URL, { method: 'POST', headers: { 'content-type': 'text/plain; charset=utf-8' },
      body: JSON.stringify({ key: env.PAPER_NOTIFY_KEY || '', subject: `[AI 번역 이상해요] ${bk || '책 모름'} · ${cut(String(f.src || (c && c.src) || '').replace(/\s+/g, ' '), 40)}`.slice(0, 160), body: lines.join('\n') }) });
  } catch (e) {}
}
async function fbAdmin(request, env, q) {   // 운영자 화면 /admin/ai/
  if (!(await canWriteToken((request.headers.get('authorization') || '').replace(/^Bearer\s+/i, '')))) return J({ error: '허락되지 않았습니다.' }, 401);
  if (q.cache) {   // 저장된 번역 모아 보기 (운영자 요청, 2026-12-07) — 30개씩
    // 새로 저장한 것부터 (운영자 요청, 2026-12-17 '방금 번역한 것이 안 보임'): R2 목록은 열쇠(해시) 차례라 새 저장본이 아무 데나 끼었음 →
    // 열쇠만 모두 받아(1000개씩, 본문은 안 읽음) 저장한 때(uploaded) 늦은 순으로 늘어놓고 cursor = 몇 번째부터(숫자)로 30개씩 읽음.
    // ✎ 고치기·확인·의견으로 다시 저장된 저장본도 그때가 '저장한 때'라 위로 올라옴.
    const all = []; let cur;
    do { const r = await env.PAPER.list({ prefix: CACHE_P, cursor: cur, limit: 1000 }); for (const o of r.objects) all.push([o.key, +new Date(o.uploaded || 0)]); cur = r.truncated ? r.cursor : null; } while (cur);
    all.sort((a, b) => b[1] - a[1]);
    const from = Math.max(0, parseInt(q.cursor) || 0), page = all.slice(from, from + 30);
    const items = (await Promise.all(page.map(async ([k]) => { const c = await cacheGet(env, k); return c ? { id: k.slice(CACHE_P.length, -5), ...c } : null; }))).filter(Boolean);
    return J({ items, cursor: from + 30 < all.length ? String(from + 30) : '', total: all.length });
  }
  if (q.book) {   // 책별 모아 보기: 색인 + 저장본
    const bk = String(q.book); if (!BK_RE.test(bk)) return J({ error: '책 ID 가 올바르지 않습니다.' }, 400);
    const ix = (await cacheGet(env, `ai/book/${bk}.${q.mode === 'gr' ? 'gr' : 'tr'}.json`)) || {}, items = {};
    await Promise.all(Object.entries(ix).map(async ([ox, id]) => { const c = await cacheGet(env, CACHE_P + id + '.json'); if (c) items[ox] = { id, t: c.t, m: c.m, ok: !!c.ok, off: !!c.off, edited: !!c.edited }; }));
    return J({ items });
  }
  if (q.books) try {   // 책 고르기 목록 (운영자 요청, 2026-12-08 '책 별로 쉽게 모아볼 수 있게') — 책마다 말별 번역 수·확인 전·쉬는 중·용어 엇갈림
    const out = {}; let cursor, reads = 0;
    do { const r = await env.PAPER.list({ prefix: 'ai/book/', cursor, limit: 1000 });
      for (const o of r.objects) { const m = o.key.match(/^ai\/book\/([A-Z]{1,4}-\d{1,5})\.(tr|gr)\.json$/); if (!m) continue;
        const ix = (await cacheGet(env, o.key)) || {}, b = out[m[1]] = out[m[1]] || { tr: {}, gr: {}, un: 0, off: 0, alt: 0, at: '' };
        for (const ox of Object.keys(ix)) { const l = ox.split(':')[0]; b[m[2]][l] = (b[m[2]][l] || 0) + 1; }
        if (o.uploaded && String(o.uploaded.toISOString ? o.uploaded.toISOString() : o.uploaded) > b.at) b.at = o.uploaded.toISOString ? o.uploaded.toISOString() : String(o.uploaded);
        if (m[2] === 'tr') { const ids = Object.values(ix).slice(0, Math.max(0, 900 - reads)); reads += ids.length; if (ids.length < Object.keys(ix).length) b.part = 1;
          (await Promise.all(ids.map(id => cacheGet(env, CACHE_P + id + '.json')))).forEach(c => { if (!c) return; if (c.off) b.off++; else if (!c.ok) b.un++; }); } }
      cursor = r.truncated ? r.cursor : undefined; } while (cursor);
    cursor = undefined;
    do { const r = await env.PAPER.list({ prefix: TERM_P, cursor, limit: 1000 });
      for (const o of r.objects) { const m = o.key.slice(TERM_P.length).match(/^([A-Z]{1,4}-\d{1,5})\./); if (!m) continue; const f = await cacheGet(env, o.key);
        const b = out[m[1]] = out[m[1]] || { tr: {}, gr: {}, un: 0, off: 0, alt: 0, at: '' }; b.alt += Object.values((f && f.t) || {}).filter(e => e.alt && Object.keys(e.alt).length).length; }
      cursor = r.truncated ? r.cursor : undefined; } while (cursor);
    return J({ books: out, style: (await cacheGet(env, 'ai/style.json')) || {} });
  } catch (e) { return J({ error: '책 목록 오류: ' + (e && e.message || e) }, 500); }
  if (q.learn) {   // 배운 고침 보기 · 빼기
    if (q.del) { const k = learnFile(String(q.bk || '')), f = await cacheGet(env, k); if (f) { f.items = f.items.filter(x => !(x.id === q.del && (!q.at || x.at === q.at))); await env.PAPER.put(k, JSON.stringify(f)); } return J({ ok: true }); }
    const r = await env.PAPER.list({ prefix: LEARN_P, limit: 200 }), out = [];
    for (const o of r.objects) { const f = await cacheGet(env, o.key); if (f) out.push(...f.items.map(x => ({ ...x, bk: o.key.slice(LEARN_P.length, -5) }))); }
    return J({ items: out.sort((a, b) => String(b.at).localeCompare(String(a.at))) });
  }
  if (q.fixpali) {   // 저장본의 빠알리 음역을 규칙표대로 다시 바로잡기 (2026-12-08) — 운영자가 고친 번역(edited)은 건드리지 않고 알려만 줌
    let cursor, n = 0, fixed = 0; const ex = [], skipped = [];
    do { const r = await env.PAPER.list({ prefix: CACHE_P, cursor, limit: 200 });
      for (const o of r.objects) { const c = await cacheGet(env, o.key); if (!c || !c.t) continue; n++;
        const t2 = fixPali(c.t, c.src || '', c.lang || '', []); if (t2 === c.t) continue;
        if (c.edited) { skipped.push(o.key.slice(CACHE_P.length, -5)); continue; }
        if (!q.dry) await env.PAPER.put(o.key, JSON.stringify({ ...c, t: t2, pfix: new Date().toISOString() }));
        fixed++; if (ex.length < 8) { const a = c.t.split('\n'), b = t2.split('\n'); a.forEach((l, i) => { if (l !== b[i] && ex.length < 8) ex.push([l.slice(0, 120), String(b[i]).slice(0, 120)]); }); } }
      cursor = r.truncated ? r.cursor : undefined; } while (cursor);
    return J({ n, fixed, skipped, ex });
  }
  if (q.styleset) {   // 책 말투 정하기 — st: polite(합쇼체)·plain(해라체)·''(한국어 번역서대로)
    const bk = String(q.styleset); if (!BK_RE.test(bk)) return J({ error: '책 ID 가 올바르지 않습니다.' }, 400);
    const o = (await cacheGet(env, 'ai/style.json')) || {}; if (q.st === 'polite' || q.st === 'plain') o[bk] = q.st; else delete o[bk];
    await env.PAPER.put('ai/style.json', JSON.stringify(o)); return J({ ok: true, style: o });
  }
  if (q.termset) {   // 운영자가 번역어를 정함 (운영자 요청, 2026-12-08 '번역어가 어긋난 건 나한테 물어줘') — 정한 번역어로, 엇갈림 기록은 비움
    const bk = String(q.termset), w = String(q.w || '').slice(0, 60), r = String(q.r || '').slice(0, 60); if (!BK_RE.test(bk) || !termKey(w) || !r.trim()) return J({ error: '책 ID·낱말·번역어를 확인해 주세요.' }, 400);
    const k = termFile(bk, String(q.lang || '')), f = (await cacheGet(env, k)) || { t: {} }, key = termKey(w), e = f.t[key];
    f.t[key] = { w: e ? e.w : w, r: r.trim(), n: e ? (e.n || 0) + Object.values(e.alt || {}).reduce((a, b) => a + b, 0) : 0, own: 1, at: new Date().toISOString() };
    f.at = new Date().toISOString(); await env.PAPER.put(k, JSON.stringify(f)); return J({ ok: true, term: f.t[key] });
  }
  if (q.terms) {   // 책 용어 기억 보기 · 엇갈림 (운영자 요청, 2026-12-08) — rebuild=1 이면 저장된 번역(문단 차례)으로 다시 만듦
    const bk = String(q.terms), lang = String(q.lang || ''); if (!BK_RE.test(bk)) return J({ error: '책 ID 가 올바르지 않습니다.' }, 400);
    if (q.rebuild) {
      const ix = (await cacheGet(env, `ai/book/${bk}.tr.json`)) || {}, by = {};
      const ent = Object.entries(ix).sort((a, b) => a[0].localeCompare(b[0], 'en', { numeric: true })).slice(0, 600);
      const got = await Promise.all(ent.map(([, id]) => cacheGet(env, CACHE_P + id + '.json')));
      got.forEach(c => { if (c && !c.off) (by[c.lang || 'xx'] = by[c.lang || 'xx'] || []).push(c); });
      for (const [lg, list] of Object.entries(by)) { await env.PAPER.delete(termFile(bk, lg)).catch(() => {}); for (const c of list) await termAdd(env, bk, lg, termLines(c.t), !!(c.ok && c.edited)); }
      return J({ ok: true, rebuilt: Object.fromEntries(Object.entries(by).map(([lg, l]) => [lg, l.length])) });
    }
    const langs = lang ? [lang] : ['my', 'en', 'pi', 'th', 'si', 'xx'], out = {};
    for (const lg of langs) { const f = await cacheGet(env, termFile(bk, lg)); if (f && f.t) out[lg] = f.t; }
    return J({ terms: out });
  }
  if (q.list) {
    const out = []; let cursor;
    do { const r = await env.PAPER.list({ prefix: FB_P, cursor, limit: 1000 }); for (const o of r.objects) { const f = await cacheGet(env, o.key); if (f) out.push({ id: o.key.slice(FB_P.length, -5), ...f }); } cursor = r.truncated ? r.cursor : null; } while (cursor);
    let n = 0, cursor2; do { const r = await env.PAPER.list({ prefix: CACHE_P, cursor: cursor2, limit: 1000 }); n += r.objects.length; cursor2 = r.truncated ? r.cursor : null; } while (cursor2);
    return J({ items: out.sort((a, b) => String(b.at).localeCompare(String(a.at))), saved: n });
  }
  const id = String(q.id || ''); if (!/^[0-9a-f]{64}$/.test(id)) return J({ error: 'bad' }, 400);
  const ck = CACHE_P + id + '.json', fk = FB_P + id + '.json', c = await cacheGet(env, ck), f = await cacheGet(env, fk);
  if (q.act === 'ok') { if (c) { c.ok = true; c.off = false; await env.PAPER.put(ck, JSON.stringify(c)); } if (f) { f.ok = true; f.off = false; await env.PAPER.put(fk, JSON.stringify(f)); } }
  else if (q.act === 'del') {   // 지우면 책 색인에서도 뺌 (2026-12-08 — 책 목록의 번역 수가 맞게)
    if (c && BK_RE.test(c.bk || '') && c.ox) for (const md of ['tr', 'gr']) { const bkk = `ai/book/${c.bk}.${md}.json`, ix = await cacheGet(env, bkk); if (ix && ix[c.ox] === id) { delete ix[c.ox]; await env.PAPER.put(bkk, JSON.stringify(ix)); } }
    if (c) await env.PAPER.put('ai/trash/' + id + '.json', JSON.stringify({ ...c, delAt: new Date().toISOString() }));   // 지운 번역은 ai/trash/ 에 남김(되살릴 수 있게)
    await env.PAPER.delete(ck); if (f) { f.del = true; f.off = true; await env.PAPER.put(fk, JSON.stringify(f)); } }
  else if (q.act === 'drop') await env.PAPER.delete(fk);
  else if (q.act === 'set') {   // 운영자가 고친 글 또는 새로 받은 번역으로 바꿈 → 확인된 번역
    const t = String(q.t || '').slice(0, 12000); if (!t.trim()) return J({ error: '글이 비었습니다.' }, 400);
    const n = { ...(c || {}), t, ok: true, off: false, m: String(q.m || (c && c.m) || ''), edited: !!q.edited, at2: new Date().toISOString() };
    if (!n.src && f) n.src = f.src; await env.PAPER.put(ck, JSON.stringify(n));
    if (n.bk) await termAdd(env, n.bk, n.lang, termLines(t), true);   // 운영자가 고친 번역의 용어는 그 책의 번역어로
    if (q.edited && c && c.t && c.t !== t && n.src) await learnAdd(env, n.bk, { id, lang: n.lang || '', src: n.src, ai: c.t, fix: t });
    if (f) { f.ok = true; f.off = false; f.t = t; await env.PAPER.put(fk, JSON.stringify(f)); }
  }
  else return J({ error: 'bad' }, 400);
  return J({ ok: true });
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
export function qualityIssues(t, style) {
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
  if (narrStyle(body, style)) out.push('style');
  return out;
}
// 서술 말투가 틀렸는지 — 보통은 합쇼체(~습니다)로 썼으면, 말투가 'polite' 인 책(BOOK_STYLE)은 해라체로 썼으면. 따옴표 안 대화·독송 정형구는 셈하지 않음
export function narrStyle(body, style) {
  const out = body.replace(/“[^”]*”|"[^"\n]*"|‘[^’]*’|'[^'\n]*'|「[^」]*」|\([^)]*\)/g, ' ');
  const ends = out.match(/[가-힣]+(?=[.!?。…]|\s*$|\s*\n)/gm) || [];
  let polite = 0, plain = 0;
  for (const w of ends) {
    if (/(귀의합니다|드립니다|봅시다|올리겠습니다|하겠습니다|겠습니다)$/.test(w)) continue;
    if (/(니다|니까|세요|시오|에요|예요|해요)$/.test(w)) polite++;
    else if (/(다|라|냐|가|자|지|네)$/.test(w)) plain++;
  }
  return style === 'polite' ? plain >= 2 && plain > polite : polite >= 2 && polite > plain;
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
    const bad = qualityIssues(g.text, pr.style);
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
  // 밤 미리 번역의 책 차례: 지난 30일 많이 읽은 책 ID 만 차례대로(숫자·사람 정보는 돌려주지 않음)
  if (u.searchParams.get('top') === '1') {
    const sc = {}; if (env.PAPER) await Promise.all(Array.from({ length: 30 }, (_, i) => new Date(Date.now() + 9 * 3600e3 - (i + 1) * 864e5).toISOString().slice(0, 10)).map(async d => {
      try { const o = await env.PAPER.get(`stats/day/${d}.json`); if (!o) return; const s = await o.json(); for (const b in (s.books || {})) sc[b] = (sc[b] || 0) + s.books[b]; } catch (e) {}
    }));
    return J({ books: Object.keys(sc).sort((a, b) => sc[b] - sc[a]) });
  }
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
  if (ctx._ck && !res.headers.get('x-ai-ck') && /event-stream/.test(res.headers.get('content-type') || '')) {   // 의견 단추가 이 번역의 열쇠를 알게
    res.headers.set('x-ai-ck', ctx._ck.slice(CACHE_P.length, -5)); res.headers.set('access-control-expose-headers', (res.headers.get('access-control-expose-headers') || '') + ', x-ai-ck');
  }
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
  if (q.fb) return feedback(env, q, ctx);
  if (q.pre && Array.isArray(q.peek)) {   // 밤 미리 번역: 아직 저장되지 않은 문단 번호만 돌려줌(100개까지) — AI 는 부르지 않음
    const pst = await styleOf(env, q.bk), miss = []; await Promise.all(q.peek.slice(0, 100).map(async (t, i) => { const k = await cacheKey({ mode: 'tr', _st: pst }, String(t || '')); if (!(await cacheGet(env, k)) && !(await cacheGet(env, FB_P + k.slice(CACHE_P.length)))) miss.push(i); }));
    return J({ miss: miss.sort((a, b) => a - b) });
  }
  if (q.admin) return fbAdmin(request, env, q);
  const text = String(q.text || '').trim();
  if (!text || text.length > AI_LIMIT.text) return J({ err: 'len', msg: `한 번에 ${AI_LIMIT.text}자까지 번역할 수 있습니다.` }, 400);
  const test = !!(q.gModel || q.ai || q.orModel || q.orThink);   // 시험 요청은 저장본을 쓰지도 만들지도 않음
  q._st = await styleOf(env, q.bk);   // 책 말투 (운영자가 정한 것 → 한국어 번역서에서 정한 것)
  const ck = test ? '' : await cacheKey(q, text); ctx._ck = ck;
  if (ck && !q.fresh) {
    const hit = await cacheGet(env, ck);
    if (hit && hit.t && !hit.off) return new Response(geminiSSE(hit.t), { headers: { 'content-type': 'text/event-stream; charset=utf-8', 'cache-control': 'no-store', 'x-ai-model': String(hit.m || ''), 'x-ai-cache': String(hit.at || '1'), 'x-ai-ok': hit.ok ? '1' : '', 'x-ai-ck': ck.slice(CACHE_P.length, -5), 'x-ai-ms': String(Date.now() - T0), 'access-control-expose-headers': 'x-ai-model, x-ai-cache, x-ai-ok, x-ai-ck, x-ai-ms' } });
  }
  // 밤에 미리 번역 (운영자 요청, 2026-12-07 'AI 로 문단마다 미리 조금씩 번역해 두면'): tools/ai_pretranslate.mjs 가 원서 대조 문단을 하나씩 q.pre 로 보냄.
  // 한국 시각 1~7시에만, 사이트 하루 한도의 절반이 남아 있을 때만(방문자 몫을 남김), Gemini 무료 모델로만(예비 모델 OpenRouter 는 쓰지 않음),
  // 이미 저장된 문단은 AI 를 부르지 않고 'have'. 답은 흐름 대신 JSON {pre: have|saved|bad|stop|wait}.
  const pre = !!q.pre && !own && !test;
  if (pre) {
    const h = new Date(Date.now() + 9 * 3600e3).getUTCHours();
    if (h < 1 || h >= 7) return J({ pre: 'wait', msg: '미리 번역은 한국 시각 1~7시에만' });
    if (q.mode === 'gr') return J({ pre: 'bad', msg: '미리 번역은 번역만' }, 400);
    if (await cacheGet(env, ck)) return J({ pre: 'have' });   // 쉬게 한(off) 저장본도 운영자가 볼 때까지 밤에 다시 만들지 않음
    if (await cacheGet(env, FB_P + ck.slice(CACHE_P.length))) return J({ pre: 'have', fb: 1 });   // 의견이 붙은 문단은 운영자가 볼 때까지 다시 만들지 않음
    const lim = parseInt(env.AI_DAILY) || 300; let n = 0;
    try { const o = env.PAPER && await env.PAPER.get(`ai/count/${day()}.json`); if (o) n = (await o.json()).n || 0; } catch (e) {}
    if (n >= lim / 2) return J({ pre: 'stop', msg: '오늘 몫 다 씀 (방문자 몫은 남김)', n, lim });
  }
  const save = ck && !q.nosave ? (t, m) => cachePut(env, ck, t, m, q.mode, text, q.lang, String(q.bk || ''), String(q.ox || '').split(',')[0], q._st) : null;
  const c = own ? { ok: true } : await countUp(env);
  const terms = await termsFor(env, String(q.bk || ''), q.lang, text).catch(() => '');   // 이 책에서 앞서 정한 번역어 (2026-12-08)
  const learn = await learnFor(env, String(q.bk || ''), q.lang, text).catch(() => '');   // 운영자가 고친 번역 보기 (2026-12-08)
  const pr = buildPrompt({ mode: q.mode, style: q._st, learn, text, lang: q.lang, book: q.book, ko: q.ko, gloss: q.gloss, dpd: q.dpd, terms, pali: Array.isArray(q.pali) ? q.pali.filter(x => typeof x === 'string').slice(0, 60) : [] });
  // 시험용 (2026-12-05 시험 번역): q.ai === 'or' 이면 Gemini 를 건너뛰고 예비 모델(Nemotron)로, q.orModel 로 OR_MODELS 가운데 하나를 고를 수 있음
  if (q.ai === 'or' && !own) return (await fallback(env, pr, T0, 'test', [], OR_MODELS.includes(q.orModel) ? q.orModel : '', ['off', 'none', 'minimal', 'low', 'medium'].includes(q.orThink) ? q.orThink : undefined)) || J({ err: 'model', msg: '예비 모델이 답하지 않습니다.' }, 424);
  if (pre && !KEY) return J({ pre: 'stop', msg: 'Gemini 열쇠 없음' });
  if (!KEY) return (await fallback(env, pr, T0, 'nokey', [], '', undefined, save)) || J({ err: 'nokey', msg: '사이트에 AI 열쇠가 아직 설정되지 않았습니다.' }, 503);
  if (!c.ok && pre) return J({ pre: 'stop' });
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
    if (pre) { const g = await collectGemini(r.body); const ok = (g.fin === 'STOP' || !g.fin) && g.text && await save(g.text, m); return J({ pre: ok ? 'saved' : 'bad', m, ms: Date.now() - T0 }); }
    let body = r.body;
    if (save) {   // 화면에는 흐르는 대로 보내고, 같은 흐름 사본을 끝까지 읽어 저장 (응답을 보낸 뒤에도 waitUntil 로 마저)
      const [a, b] = r.body.tee(); body = a;
      const job = collectGemini(b).then(g => (g.fin === 'STOP' || !g.fin) && g.text ? save(g.text, m) : false).catch(() => false);
      if (ctx.waitUntil) ctx.waitUntil(job);
    }
    return new Response(body, { headers: { 'content-type': 'text/event-stream; charset=utf-8', 'cache-control': 'no-store', 'x-ai-model': m, 'x-ai-think': AI_THINK[ti] || 'none', 'x-ai-ms': String(Date.now() - T0), 'x-ai-tr': tr.join(' | ').replace(/[^\x20-\x7e]/g, '').slice(0, 300), 'access-control-expose-headers': 'x-ai-model, x-ai-think, x-ai-ms, x-ai-tr' } });
  }
  if (pre) return J({ pre: 'stop', msg: 'Gemini 무료 모델이 모두 답하지 않음', tr: tr.join(' | ').slice(0, 300) });
  const fb = await fallback(env, pr, T0, loc ? 'region' : q429 ? 'quota' : 'busy', tr, '', undefined, save); if (fb) return fb;
  if (q429) return J({ err: 'quota', msg: own ? '이 열쇠의 무료 사용량이 잠시 다 찼습니다. 1분쯤 뒤에 다시 해 보세요.' : 'AI 무료 사용량이 잠시 다 찼습니다. 1분쯤 뒤에 다시 해 보세요.', tr }, 429);
  return J({ err: 'model', msg: last || 'AI 모델을 찾지 못했습니다.', tr }, 424);
}
