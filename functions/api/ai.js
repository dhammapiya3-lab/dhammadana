// AI 번역 도우미 서버 (운영자 요청, 2026-12-05) — 원서 대조 읽기 화면에서 고른 글을 Gemini 로 번역·문법 분석.
// 운영자의 Gemini 열쇠는 Cloudflare Pages 비밀 변수 GEMINI_API_KEY 에만 둠(화면·GitHub 에 두지 않음).
// 이 서버는 정해진 모양의 번역 요청만 받아 지시문을 직접 만들므로(aiprompt.js) 아무 질문이나 넘기는 통로가 되지 않음.
// 하루 사용량 한도: 비밀 변수 AI_DAILY(없으면 300번) — PAPER 창고 ai/count/<날짜>.json 에 횟수만 셈(고른 글·사람 정보는 저장하지 않음).
import { buildPrompt, geminiBody, thinkErr, AI_MODELS, AI_THINK, AI_LIMIT } from '../../public/assets/aiprompt.js';

const ALLOW = /^https:\/\/(dhammadana\.kr|www\.dhammadana\.kr|[a-z0-9-]+\.dhammadana\.pages\.dev)$|^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/;
const J = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const day = () => new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);   // 한국 날짜

async function countUp(env) {
  const lim = parseInt(env.AI_DAILY) || 300;
  if (!env.PAPER) return { ok: true, lim };
  const k = `ai/count/${day()}.json`;
  let n = 0; try { const o = await env.PAPER.get(k); if (o) n = (await o.json()).n || 0; } catch (e) {}
  if (n >= lim) return { ok: false, lim };
  await env.PAPER.put(k, JSON.stringify({ n: n + 1 }));
  return { ok: true, lim, n: n + 1 };
}

export async function onRequestPost({ request, env }) {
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
  if (!KEY) return J({ err: 'nokey', msg: '사이트에 AI 열쇠가 아직 설정되지 않았습니다.' }, 503);
  let q; try { q = await request.json(); } catch (e) { return J({ err: 'bad' }, 400); }
  const text = String(q.text || '').trim();
  if (!text || text.length > AI_LIMIT.text) return J({ err: 'len', msg: `한 번에 ${AI_LIMIT.text}자까지 번역할 수 있습니다.` }, 400);
  const c = own ? { ok: true } : await countUp(env);
  if (!c.ok) return J({ err: 'quota', msg: '오늘 사이트의 AI 사용 한도가 다 찼습니다. 내일 다시 쓰시거나, 개인 열쇠를 넣으면 바로 쓸 수 있습니다.' }, 429);
  const pr = buildPrompt({ mode: q.mode, text, lang: q.lang, book: q.book, ko: q.ko, gloss: q.gloss, dpd: q.dpd });
  const models = env.GEMINI_MODEL ? [env.GEMINI_MODEL, ...AI_MODELS] : AI_MODELS;
  let last = '';
  for (const m of models) {
    // 글이 나오는 대로 화면에 보내 줌(SSE) — 다 만들 때까지 기다리지 않음 (운영자 요청, 2026-12-05 '너무 느림')
    const go = think => fetch(`https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(m)}:streamGenerateContent?alt=sse`, { method: 'POST', headers: { 'content-type': 'application/json', 'x-goog-api-key': KEY }, body: JSON.stringify(geminiBody(pr, think)) });
    let r, ti = 0;
    try { r = await go(AI_THINK[0]); } catch (e) { last = '연결 오류'; continue; }
    while (r.status === 400) {
      const t = await r.text();
      if (/API key/i.test(t)) return J({ err: own ? 'badkey' : 'api', msg: own ? '넣으신 열쇠가 맞지 않습니다. 열쇠를 다시 확인해 주세요.' : '사이트 AI 열쇠가 맞지 않습니다.' }, 400);
      if (!thinkErr(t) || ti >= AI_THINK.length - 1) return J({ err: 'api', msg: t.slice(0, 300) }, 502);
      ti++; try { r = await go(AI_THINK[ti]); } catch (e) { last = '연결 오류'; break; }
    }
    if (!r || r.status === 400) continue;
    if (r.status === 404) { last = `모델 ${m} 없음`; continue; }   // 모델 이름이 바뀌면 다음 후보로
    if (r.status >= 500) { last = `AI 서버가 바쁨 (${r.status})`; continue; }   // 바쁘면 다음 모델로
    if (r.status === 429) return J({ err: 'quota', msg: own ? '이 열쇠의 무료 사용량이 잠시 다 찼습니다. 1분쯤 뒤에 다시 해 보세요.' : 'AI 무료 사용량이 잠시 다 찼습니다. 1분쯤 뒤에 다시 해 보세요.' }, 429);
    if (!r.ok) { const j = await r.json().catch(() => ({})); return J({ err: 'api', msg: (j.error && j.error.message) || `AI 오류 (${r.status})` }, 502); }
    return new Response(r.body, { headers: { 'content-type': 'text/event-stream; charset=utf-8', 'cache-control': 'no-store', 'x-ai-model': m, 'x-ai-think': AI_THINK[ti] || 'none', 'x-ai-ms': String(Date.now() - T0), 'access-control-expose-headers': 'x-ai-model, x-ai-think, x-ai-ms' } });
  }
  return J({ err: 'model', msg: last || 'AI 모델을 찾지 못했습니다.' }, 502);
}
