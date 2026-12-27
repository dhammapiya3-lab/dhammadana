// 인터넷 없이 읽기: 한 번 연 페이지와 책 본문을 이 기기에 저장해 둡니다.
// 인터넷이 되면 늘 새 내용을 먼저 받고(그리고 저장), 안 되면 저장해 둔 것을 보여 줍니다.
const CACHE = 'dd-offline-v2';
const CORE = ['/', '/library/', '/mynotes/', '/offline.html', '/assets/site.css', '/assets/app.js', '/images/icon.svg', '/images/logo.png', '/data/site.json'];
const SKIP = /^\/(admin|api|download|members|study|archive|cdn-cgi)(\/|$)/;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE).then(c => Promise.all(CORE.map(u => c.add(u).catch(() => {})))).then(() => self.skipWaiting()));
});
self.addEventListener('activate', e => {
  // 페이지를 열 때 서비스 워커가 깨어나는 동안 기다리지 않도록, 그 사이에 페이지 받기를 먼저 시작함 (운영자 알림 2026-12-07 '눌러도 바로 안 넘어감')
  if (self.registration.navigationPreload) e.waitUntil(self.registration.navigationPreload.enable().catch(() => {}));
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('dd-offline-') && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});

// /read/DL-0007/30 처럼 쪽 번호가 붙은 주소는 같은 읽기 화면(/read/DL-0007/)으로 저장
const keyOf = url => {
  const m = url.pathname.match(/^\/read\/(DL-\d{4})\/\d+$/);
  if (m) return new URL(`/read/${m[1]}/`, url.origin).href;
  return url.origin + url.pathname + (url.pathname.startsWith('/assets/') ? url.search : '');
};
const FONT = /^https:\/\/fonts\.(googleapis|gstatic)\.com$/;

self.addEventListener('fetch', e => {
  const req = e.request; if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (FONT.test(url.origin)) { // 글꼴: 저장해 둔 것을 먼저
    // 인터넷이 약하거나 없을 때 글꼴을 오래 기다리지 않도록 4초가 지나면 기본 글꼴로 보여 줌
    e.respondWith(caches.open(CACHE).then(async c => {
      const hit = await c.match(req); if (hit) return hit;
      const ctl = new AbortController(); const to = setTimeout(() => ctl.abort(), 4000);
      try { const r = await fetch(req, { signal: ctl.signal }); clearTimeout(to); if (r.ok) c.put(req, r.clone()); return r; }
      catch (err) { return new Response('', { status: 504, headers: { 'content-type': url.hostname.startsWith('fonts.googleapis') ? 'text/css' : 'font/woff2' } }); }
    }));
    return;
  }
  if (url.origin !== location.origin || SKIP.test(url.pathname)) return;
  if (url.pathname.startsWith('/search/') && /^\?v=/.test(url.search)) { // 판 표시가 붙은 찾기 파일(본문·원서, 수 MB): 저장해 둔 것을 먼저, 기다림 제한 없이, 옛 판은 지움 (2026-12-13 '검색이 느림')
    e.respondWith(caches.open(CACHE).then(async c => {
      const key = url.origin + url.pathname + url.search, hit = await c.match(key); if (hit) return hit;
      const r = await fetch(req);
      if (r.ok) { c.put(key, r.clone()); for (const k of await c.keys()) { const u = new URL(k.url); if (u.pathname === url.pathname && u.search !== url.search) c.delete(k); } }
      return r;
    }));
    return;
  }
  if (/^\/terms\/.+\.json$/.test(url.pathname) && /^\?v=\w/.test(url.search)) { // 용어 사전 자료: 이 판에서 한 번 받은 것은 기기에 저장한 것을 바로 씀 (2026-12-27 '표제어를 눌렀을 때 더 빠르게'). 판마다 창고가 따로라 새 판이 오면 옛 판을 통째로 지움
    const TC = 'dd-terms-' + url.search.slice(3), key = url.origin + url.pathname;
    e.respondWith((async () => {
      const isNew = !(await caches.has(TC)), c = await caches.open(TC), hit = await c.match(key); if (hit) return hit;
      if (isNew) e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith('dd-terms-') && k !== TC).map(k => caches.delete(k)))));
      try { const r = await fetch(req); if (r.ok) e.waitUntil(c.put(key, r.clone()).catch(() => {})); return r; }
      catch (err) { const old = await (await caches.open(CACHE)).match(key, { ignoreSearch: true }); if (old) return old; throw err; }
    })());
    return;
  }
  if (url.pathname.startsWith('/assets/') && url.search) { // 버전이 붙은 디자인·동작 파일: 저장해 둔 것을 먼저
    e.respondWith(caches.open(CACHE).then(async c => (await c.match(keyOf(url))) || fetch(req).then(r => { if (r.ok) c.put(keyOf(url), r.clone()); return r; })));
    return;
  }
  const nav = req.mode === 'navigate';
  e.respondWith((async () => {
    const key = keyOf(url), cP = caches.open(CACHE);
    // 새 내용을 먼저 받되, 화면 이동은 인터넷이 느리면(3초) 저장해 둔 페이지를 먼저 보여 주고 받은 것은 저장만 해 둠 (다음에 열 때 새것)
    const net = (async () => {
      const ctl = new AbortController(); const to = setTimeout(() => ctl.abort(), nav ? 15000 : 6000);
      try {
        const r = (nav && await e.preloadResponse) || await fetch(req, { signal: ctl.signal });
        if (r && r.ok && (r.type === 'basic' || r.type === 'default')) { const cl = r.clone(); cP.then(c => c.put(key, cl)).catch(() => {}); }
        return r;
      } finally { clearTimeout(to); }
    })();
    e.waitUntil(net.catch(() => {}));
    const cached = async () => { const c = await cP; return (await c.match(key)) || (await c.match(key, { ignoreSearch: true })); };
    try {
      if (!nav) return await net;
      const slow = new Promise(res => setTimeout(() => res('slow'), 3000));
      const first = await Promise.race([net, slow]);
      if (first !== 'slow') return first;
      const hit = await cached(); if (hit) return hit;
      return await net;
    } catch (err) {
      const hit = await cached(); if (hit) return hit;
      if (nav) return (await (await cP).match(location.origin + '/offline.html')) || Response.error();
      return Response.error();
    }
  })());
});
