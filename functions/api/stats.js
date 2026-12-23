import { canWriteToken as canWrite } from './_auth.js';
// 사이트 통계 (관리자만): GET /api/stats?days=30
// 지난 날은 하루치를 묶어 stats/day/<날짜>.json 으로 한 번 정리해 두고, 낱개 기록은 지운다. 오늘 것은 stats/part/<날짜>.json 에 조금씩 모아 둠.
const json = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
const kst = () => new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
const addDay = (d, n) => new Date(Date.parse(d + 'T00:00:00Z') + n * 864e5).toISOString().slice(0, 10);
const inc = (o, k) => { if (k) o[k] = (o[k] || 0) + 1; };

const isMy = p => /^\/my(\/|$)/.test(p || '');
const empty = () => ({ views: 0, vids: [], pages: {}, titles: {}, refs: {}, dev: {}, ctry: {}, read: 0, books: {}, breaders: {}, btitles: {}, sread: 0, svids: [] });
const getJ = async (env, k) => { const o = await env.PAPER.get(k); if (!o) return null; try { return await o.json(); } catch (e) { return null; } };

// 하루치 낱개 기록을 조금씩(budget 개까지) 읽어 stats/part/<날짜>.json 에 더해 두고 읽은 낱개는 지운다.
// 방문이 많아도 한 번에 너무 많이 읽다가 서버 시간이 넘치지 않게 — 남으면 left>0, 화면이 다시 부름.
async function getDay(env, d, today, B) {
  if (d < today) { const done = await getJ(env, `stats/day/${d}.json`); if (done) return done; }
  const sum = (await getJ(env, `stats/part/${d}.json`)) || empty();
  const vs = new Set(sum.vids), keys = [];
  let cursor, left = false;
  do {
    const l = await env.PAPER.list({ prefix: `stats/raw/${d}/`, cursor, limit: 1000 });
    const take = l.objects.slice(0, Math.max(0, B.n));
    B.n -= take.length;
    for (let i = 0; i < take.length; i += 100) {
      const part = take.slice(i, i + 100);
      const recs = await Promise.all(part.map(async o => { keys.push(o.key); return getJ(env, o.key); }));
      for (const r of recs) {
        if (!r) continue;
        if (r.k === 'read') {  // 실제로 읽은 쪽 수
          sum.read = (sum.read || 0) + (r.n || 0); sum.books = sum.books || {}; sum.breaders = sum.breaders || {}; sum.btitles = sum.btitles || {};
          sum.books[r.b] = (sum.books[r.b] || 0) + (r.n || 0); if (r.t) sum.btitles[r.b] = r.t;
          if (r.v) { const a = sum.breaders[r.b] || (sum.breaders[r.b] = []); if (!a.includes(r.v)) a.push(r.v); }
          if (r.s) sum.sread = (sum.sread || 0) + (r.n || 0);  // 단순 모드(시각장애인용)에서 읽은 쪽 (2026-11-18)
          continue;
        }
        if (r.w === 'sb' || r.w === 'ps') {  // 그림책 사이트(sb)·빠알리어 공부(ps) 방문 — 도서관 숫자와 따로 (2026-11-24, ps 2026-12-05)
          const g = sum[r.w] || (sum[r.w] = { views: 0, vids: [], pages: {}, titles: {}, refs: {}, dev: {} });
          g.views++; if (r.v && !g.vids.includes(r.v)) g.vids.push(r.v);
          inc(g.pages, r.p); if (r.t && r.p) g.titles[r.p] = r.t; inc(g.refs, r.r); inc(g.dev, r.d);
          continue;
        }
        sum.views++; if (r.v) vs.add(r.v);
        if (r.v && /^\/simple\//.test(r.p || '')) { sum.svids = sum.svids || []; if (!sum.svids.includes(r.v)) sum.svids.push(r.v); }  // 단순 모드 화면을 연 기기
        inc(sum.pages, r.p); if (r.t && r.p) sum.titles[r.p] = r.t;
        inc(sum.refs, r.r); inc(sum.dev, r.d); inc(sum.ctry, r.c);
        if (isMy(r.p)) {  // 미얀마어 화면(/my/) — 도서관 숫자에도 들어가고 여기 따로도 모음 (2026-12-24). 연 횟수는 pages 에서 셈(지난 날도 나오게)
          const g = sum.my || (sum.my = { vids: [], refs: {}, dev: {}, ctry: {} });
          if (r.v && !g.vids.includes(r.v)) g.vids.push(r.v);
          inc(g.refs, r.r); inc(g.dev, r.d); inc(g.ctry, r.c);
        }
      }
    }
    if (take.length < l.objects.length || (l.truncated && B.n <= 0)) { left = true; break; }
    cursor = l.truncated ? l.cursor : null;
  } while (cursor);
  sum.vids = [...vs];
  if (keys.length) {
    await env.PAPER.put(`stats/part/${d}.json`, JSON.stringify(sum));
    for (let i = 0; i < keys.length; i += 1000) await env.PAPER.delete(keys.slice(i, i + 1000));
  }
  if (!left && d < today) {
    await env.PAPER.put(`stats/day/${d}.json`, JSON.stringify(sum));
    await env.PAPER.delete(`stats/part/${d}.json`);
  }
  if (left) B.left = true;
  return sum;
}

// 회원 수 (운영자 요청, 2026-11-22): acct/users/ 목록을 세고, 가입한 날(created)은 stats/acct.json 에 아이디 열쇠별로 기억해 두어
// 새로 생긴 회원 파일만 읽음(회원 정보 가운데 가입한 날짜만 씀 — 아이디·이메일은 돌려주지 않음). 탈퇴한 회원은 목록에서 빠짐.
async function members(env) {
  const keys = []; let cursor;
  do { const l = await env.PAPER.list({ prefix: 'acct/users/', cursor, limit: 1000 }); for (const o of l.objects) keys.push(o.key); cursor = l.truncated ? l.cursor : null; } while (cursor);
  const old = (await getJ(env, 'stats/acct.json')) || {}, c = {}; let changed = false;
  const need = keys.filter(k => !old[k]).slice(0, 300);
  for (let i = 0; i < need.length; i += 50) {
    const part = need.slice(i, i + 50), us = await Promise.all(part.map(k => getJ(env, k)));
    part.forEach((k, j) => { const t = us[j] && us[j].created; old[k] = t ? new Date(Date.parse(t) + 9 * 3600e3).toISOString().slice(0, 10) : '?'; changed = true; });
  }
  for (const k of keys) if (old[k]) c[k] = old[k];
  if (changed || Object.keys(old).length !== Object.keys(c).length) await env.PAPER.put('stats/acct.json', JSON.stringify(c));
  const byDay = {}; for (const k in c) byDay[c[k]] = (byDay[c[k]] || 0) + 1;
  return { total: keys.length, byDay };
}

export async function onRequestGet({ request, env }) {
  const tok = (request.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');
  if (!(await canWrite(tok))) return json({ error: '관리자 열쇠가 맞지 않습니다.' }, 401);
  if (!env.PAPER) return json({ ready: false });
  const n = Math.min(Math.max(parseInt(new URL(request.url).searchParams.get('days')) || 30, 1), 366);
  const today = kst(), B = { n: 400, left: false }, days = [], all = new Set(), sall = new Set(), pages = {}, titles = {}, refs = {}, dev = {}, ctry = {}, books = {}, breaders = {}, btitles = {};
  const add = (a, b) => { for (const k in b) a[k] = (a[k] || 0) + b[k]; };
  const sbAll = new Set(), sbPages = {}, sbTitles = {}, sbRefs = {}, sbDev = {};
  const psAll = new Set(), psPages = {}, psTitles = {}, psRefs = {}, psDev = {};
  const myAll = new Set(), myPages = {}, myRefs = {}, myDev = {}, myCtry = {};
  const ds = []; for (let i = n - 1; i >= 0; i--) ds.push(addDay(today, -i));
  const res = [];
  for (let i = 0; i < ds.length; i += 31) res.push(...await Promise.all(ds.slice(i, i + 31).map(d => getDay(env, d, today, B))));  // 여러 날을 한꺼번에 (1년도 빨리)
  const mem = await members(env).catch(() => null);
  ds.forEach((d, i) => {
    const s = res[i], mp = Object.fromEntries(Object.entries(s.pages).filter(([p]) => isMy(p))), mv = Object.values(mp).reduce((a, b) => a + b, 0);
    add(myPages, mp);
    if (s.my) { s.my.vids.forEach(v => myAll.add(v)); add(myRefs, s.my.refs); add(myDev, s.my.dev); add(myCtry, s.my.ctry); }
    days.push({ date: d, views: s.views, visitors: s.vids.length, read: s.read || 0, sread: s.sread || 0, svisitors: (s.svids || []).length, joined: mem ? mem.byDay[d] || 0 : 0, sbviews: s.sb ? s.sb.views : 0, sbvisitors: s.sb ? s.sb.vids.length : 0, psviews: s.ps ? s.ps.views : 0, psvisitors: s.ps ? s.ps.vids.length : 0, myviews: mv, myvisitors: s.my ? s.my.vids.length : 0 });
    if (s.ps) { s.ps.vids.forEach(v => psAll.add(v)); add(psPages, s.ps.pages); add(psRefs, s.ps.refs); add(psDev, s.ps.dev); Object.assign(psTitles, s.ps.titles); }
    if (s.sb) { s.sb.vids.forEach(v => sbAll.add(v)); add(sbPages, s.sb.pages); add(sbRefs, s.sb.refs); add(sbDev, s.sb.dev); Object.assign(sbTitles, s.sb.titles); }
    (s.svids || []).forEach(v => sall.add(v));
    add(books, s.books || {}); Object.assign(btitles, s.btitles || {});
    for (const b in (s.breaders || {})) { const set = breaders[b] || (breaders[b] = new Set()); s.breaders[b].forEach(v => set.add(v)); }
    s.vids.forEach(v => all.add(v)); add(pages, s.pages); add(refs, s.refs); add(dev, s.dev); add(ctry, s.ctry); Object.assign(titles, s.titles);
  });
  const top = (o, k = 30) => Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, k);
  // 책 순위: 읽기 화면을 연 횟수(/read/<책>/…, 단순 모드 /simple/book/<책>/read/)도 함께
  const opens = {};
  for (const p in pages) { const m = p.match(/^\/(?:simple\/book\/([A-Z]{1,4}-\d+)\/read|read\/([A-Z]{1,4}-\d+))/); if (m) m[1] = m[1] || m[2]; if (m) { opens[m[1]] = (opens[m[1]] || 0) + pages[p]; if (!btitles[m[1]] && titles[p]) btitles[m[1]] = titles[p].replace(/\s*읽기$/, ''); } }
  const bk = [...new Set([...Object.keys(books), ...Object.keys(opens)])].map(b => ({ id: b, title: btitles[b] || b, read: books[b] || 0, readers: breaders[b] ? breaders[b].size : 0, opens: opens[b] || 0 }))
    .sort((a, b) => b.read - a.read || b.readers - a.readers || b.opens - a.opens);
  const mySec = {}; for (const p in myPages) { const k = p.split('/')[2] || ''; mySec[k] = (mySec[k] || 0) + myPages[p]; }  // 메뉴마다: /my/<첫 폴더>/
  return json({ ready: true, more: B.left, today, days, visitors: all.size, views: days.reduce((a, b) => a + b.views, 0), read: days.reduce((a, b) => a + b.read, 0), sread: days.reduce((a, b) => a + (b.sread || 0), 0), svisitors: sall.size, books: bk, members: mem ? { total: mem.total, joined: ds.reduce((a, d) => a + (mem.byDay[d] || 0), 0), first: Object.keys(mem.byDay).filter(d => d !== '?').sort()[0] || '' } : null,
    pages: top(pages).map(([p, c]) => [p, c, titles[p] || '']), refs: top(refs, 20), dev, ctry: top(ctry, 10),
    my: { visitors: myAll.size, views: days.reduce((a, b) => a + b.myviews, 0), secs: top(mySec), pages: top(myPages).map(([p, c]) => [p, c, titles[p] || '']), refs: top(myRefs, 20), dev: myDev, ctry: top(myCtry, 10) },
    sb: { visitors: sbAll.size, views: days.reduce((a, b) => a + b.sbviews, 0), pages: top(sbPages).map(([p, c]) => [p, c, sbTitles[p] || '']), refs: top(sbRefs, 20), dev: sbDev },
    ps: { visitors: psAll.size, views: days.reduce((a, b) => a + (b.psviews || 0), 0), pages: top(psPages).map(([p, c]) => [p, c, psTitles[p] || '']), refs: top(psRefs, 20), dev: psDev } });
}
