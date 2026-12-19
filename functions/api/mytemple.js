import { canWriteToken as canWrite } from './_auth.js';
// 미얀마어 화면 '한국의 미얀마 사원' 알려 주기 (운영자 요청 2026-12-17)
// 새 절·틀린 정보를 받아 공개 주소 없는 R2 'PAPER' 창고 mytemple/<번호>.json 에 두고, 운영자 Gmail 로 알림(PAPER_NOTIFY_URL).
// 화면(/my/temples/)에는 저절로 올라가지 않음 — 운영자가 /admin/mytemple/ 에서 읽고 확인한 뒤 content/my-temples.json 을 고침.
// 연락처는 확인할 때만 쓰고 다른 곳에 보내거나 보여 주지 않음(관리 화면·운영자 메일에만).
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const clean = (s, n) => String(s ?? '').replace(/[\u0000-\u0008\u000b-\u001f]/g, '').trim().slice(0, n);
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const sha = async s => hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)));
const kst = () => new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 19);
const newId = () => kst().slice(0, 10).replace(/-/g, '') + '-' + hex(crypto.getRandomValues(new Uint8Array(6)));
const okId = id => /^\d{8}-[0-9a-f]{12}$/.test(String(id || ''));
async function getJ(env, key, def) { const o = await env.PAPER.get(key); if (!o) return def; try { return await o.json(); } catch (e) { return def; } }
const putJ = (env, key, v) => env.PAPER.put(key, JSON.stringify(v), { httpMetadata: { contentType: 'application/json; charset=utf-8' } });
const KIND = { new: '새 절', fix: '정보 고치기' };
const STATUS = { new: '새로 옴', done: '반영함', skip: '반영 안 함' };

async function limited(env, request, max, mins) {
  const ip = request.headers.get('cf-connecting-ip') || 'x';
  const key = `rl/mytemple-${(await sha(ip + '|dhammadana')).slice(0, 24)}.json`;
  const now = Date.now(); const l = (await getJ(env, key, [])).filter(t => now - t < mins * 60e3);
  if (l.length >= max) return true;
  l.push(now); await putJ(env, key, l); return false;
}
async function notify(env, r) {
  if (!env.PAPER_NOTIFY_URL) return;
  const body = [`[한국의 미얀마 사원 · 알려 주기] ${KIND[r.kind]}`, '', `절 이름: ${r.temple || '(적지 않음)'}`, '', r.body, '',
    `연락처: ${r.contact || '(적지 않음)'}`, `보낸 때: ${r.created.replace('T', ' ').slice(0, 16)}`, '',
    '확인한 뒤 사이트에 올리려면 Claude 에게 이 내용을 주세요. 관리 화면: https://dhammadana.kr/admin/mytemple/'].join('\n');
  try {
    await fetch(env.PAPER_NOTIFY_URL, { method: 'POST', headers: { 'content-type': 'text/plain; charset=utf-8' },
      body: JSON.stringify({ key: env.PAPER_NOTIFY_KEY || '', subject: `[한국의 미얀마 사원] ${KIND[r.kind]} · ${r.temple || ''}`.slice(0, 160), body }) });
  } catch (e) {}
}
const token = request => (request.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');

export async function onRequestGet({ request, env }) {  // 관리자만: 받은 글 모두
  if (!env.PAPER) return json({ ready: false, items: [] });
  if (!(await canWrite(token(request)))) return json({ error: '허락되지 않았습니다.' }, 401);
  const ids = await getJ(env, 'mytemple/index.json', []);
  const items = (await Promise.all(ids.map(id => getJ(env, `mytemple/${id}.json`, null)))).filter(Boolean);
  return json({ ready: true, notify: !!env.PAPER_NOTIFY_URL, items });
}

export async function onRequestPost(ctx) {
  const { request, env } = ctx;
  if (!env.PAPER) return json({ error: 'not ready', code: 'err' }, 503);
  let b = {}; try { b = await request.json(); } catch (e) { return json({ error: 'bad', code: 'err' }, 400); }
  if (b.action === 'status' || b.action === 'delete') {  // 관리자
    if (!(await canWrite(token(request)))) return json({ error: '허락되지 않았습니다.' }, 401);
    if (!okId(b.id)) return json({ error: '번호 오류' }, 400);
    if (b.action === 'delete') {
      await env.PAPER.delete(`mytemple/${b.id}.json`);
      await putJ(env, 'mytemple/index.json', (await getJ(env, 'mytemple/index.json', [])).filter(x => x !== b.id));
      return json({ ok: true });
    }
    if (!STATUS[b.status]) return json({ error: '상태 오류' }, 400);
    const r = await getJ(env, `mytemple/${b.id}.json`, null); if (!r) return json({ error: '없는 글입니다.' }, 404);
    r.status = b.status; r.done = b.status === 'new' ? '' : kst();
    await putJ(env, `mytemple/${r.id}.json`, r);
    return json({ ok: true });
  }
  if (b.action !== 'create') return json({ error: 'bad', code: 'err' }, 400);
  if (b.website) return json({ ok: true });  // 사람에게 보이지 않는 칸 — 채워져 있으면 프로그램
  if (!b.t || Date.now() - Number(b.t) < 4000) return json({ error: 'slow', code: 'slow' }, 400);
  const r = { id: newId(), created: kst(), status: 'new', kind: KIND[b.kind] ? b.kind : 'new',
    temple: clean(b.temple, 120), body: clean(b.body, 2000), contact: clean(b.contact, 120) };
  if (!r.body) return json({ error: 'empty', code: 'empty' }, 400);
  if (await limited(env, request, 5, 60)) return json({ error: 'many', code: 'many' }, 429);
  await putJ(env, `mytemple/${r.id}.json`, r);
  const ids = await getJ(env, 'mytemple/index.json', []); ids.unshift(r.id); await putJ(env, 'mytemple/index.json', ids.slice(0, 500));
  ctx.waitUntil(notify(env, r));
  return json({ ok: true });
}
