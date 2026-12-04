// 방문 기록 (사이트 통계) — 이름·IP·이메일 같은 개인정보는 저장하지 않는다.
// 저장: R2 'PAPER' 창고(공개 주소 없음)의 stats/raw/<날짜>/<시각>-<무작위>.json — 한 번 볼 때마다 작은 파일 하나
//   { p: 주소, t: 쪽 제목, r: 들어온 곳(사이트 이름만), v: 기기마다 무작위로 만든 번호, d: 휴대폰/컴퓨터, c: 나라 }
// 관리자(이 기기는 통계에서 빼기를 켠 기기)의 방문은 브라우저에서 아예 보내지 않는다.
const BOT = /bot|crawl|spider|slurp|preview|headless|lighthouse|facebookexternalhit|kakaotalk-scrap|yeti|daum|python|curl|wget/i;
const day = () => new Date(Date.now() + 9 * 3600e3).toISOString();  // 한국 시간
const cut = (s, n) => String(s ?? '').replace(/[\u0000-\u001f]/g, '').slice(0, n);
// 그림책 사이트(storybooks.dhammadana.kr)의 방문도 따로 셈 (운영자 요청, 2026-11-24) — 그 사이트가 /assets/sbhit.js 를 불러 보냄.
// 기록에 w:'sb' 를 붙여 도서관 통계와 섞이지 않게(stats.js 가 따로 모음). 개인정보는 도서관과 같이 저장하지 않음.
// 빠알리어 공부 사이트(palistudy.dhammadana.kr)도 같은 방식으로 따로 셈 — 기록에 w:'ps' (운영자 요청, 2026-12-05).
const SITES = { 'https://storybooks.dhammadana.kr': 'sb', 'https://palistudy.dhammadana.kr': 'ps' };
const SB = 'https://storybooks.dhammadana.kr';
const cors = (h, o = SB) => ({ 'access-control-allow-origin': o, 'access-control-allow-methods': 'POST, OPTIONS', 'access-control-allow-headers': 'content-type', 'access-control-max-age': '86400', vary: 'origin', ...h });
export async function onRequestOptions({ request }) {
  const o = request.headers.get('origin');
  return new Response(null, { status: 204, headers: SITES[o] ? cors({}, o) : {} });
}

export async function onRequestPost({ request, env }) {
  const origin = request.headers.get('origin'), w = SITES[origin] || '', sb = !!w;  // sb: 도서관 밖 함께 운영하는 사이트
  const ok = new Response(null, { status: 204, headers: sb ? cors({}, origin) : {} });
  if (!env.PAPER) return ok;
  const ua = request.headers.get('user-agent') || '';
  if (!ua || BOT.test(ua)) return ok;
  let b = {};
  try { b = JSON.parse(await request.text()); } catch (e) { return ok; }
  // 읽은 쪽 수 (읽기 화면에서 15초 넘게 머문 쪽): { k:'read', b: 책 번호, t: 책 제목, n: 쪽 수 }
  if (b.k === 'read' && !sb) {
    const id = /^[A-Z]{1,4}-\d{1,6}$/.test(b.b || '') ? b.b : '', n = Math.min(Math.max(parseInt(b.n) || 0, 0), 500);
    if (!id || !n) return ok;
    const v = /^[0-9a-z]{8,24}$/.test(b.v || '') ? b.v : '';
    const now = day(), rnd = [...crypto.getRandomValues(new Uint8Array(4))].map(x => x.toString(16).padStart(2, '0')).join('');
    await env.PAPER.put(`stats/raw/${now.slice(0, 10)}/${now.slice(11, 19).replace(/:/g, '')}-${rnd}.json`, JSON.stringify({ k: 'read', b: id, t: cut(b.t, 120), n, v, s: b.s ? 1 : 0, d: /Mobi|Android|iPhone|iPad/i.test(ua) ? 'm' : 'pc' }));
    return ok;
  }
  const p = cut(b.p, 200);
  if (b.k || !p.startsWith('/') || (!sb && /^\/(admin|api)\b/.test(p))) return ok;
  let r = '';
  try { if (b.r) { const h = new URL(b.r).hostname.replace(/^www\./, ''); if (h && h !== (sb ? new URL(origin).hostname : 'dhammadana.kr') && !h.endsWith('.dhammadana.pages.dev')) r = h; } } catch (e) {}
  const v = /^[0-9a-z]{8,24}$/.test(b.v || '') ? b.v : '';
  const rec = { p, t: cut(b.t, 120), r, v, d: /Mobi|Android|iPhone|iPad/i.test(ua) ? 'm' : 'pc', c: (request.cf && request.cf.country) || '' };
  if (w) rec.w = w;
  const now = day(), rnd = [...crypto.getRandomValues(new Uint8Array(4))].map(x => x.toString(16).padStart(2, '0')).join('');
  await env.PAPER.put(`stats/raw/${now.slice(0, 10)}/${now.slice(11, 19).replace(/:/g, '')}-${rnd}.json`, JSON.stringify(rec));
  return ok;
}
