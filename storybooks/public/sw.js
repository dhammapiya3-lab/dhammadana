// 붓다담마 그림책 — '홈 화면에 추가'(앱처럼 설치)를 하려면 필요한 최소한의 서비스 워커 (운영자 요청, 2026-12-06)
// 아무것도 저장하지 않고 늘 인터넷에서 받음 — 예전 화면이 남는 일이 없게
// 화면 이동 빠르게 (운영자 알림 2026-12-07 '눌러도 바로 안 넘어감'): 예전에는 빈 fetch 처리기가 있어 링크를 누를 때마다
// 서비스 워커가 깨어나기를 기다린 뒤에야 페이지를 받기 시작했음 → navigation preload 로 깨어나는 동안 페이지 받기를 먼저 시작하고 그 응답을 그대로 씀
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil((async () => {
  if (self.registration.navigationPreload) { try { await self.registration.navigationPreload.enable(); } catch (err) {} }
  await self.clients.claim();
})()));
self.addEventListener('fetch', e => {
  if (e.request.mode !== 'navigate') return;  // 그림·글 파일 등은 브라우저가 그대로 받음
  e.respondWith((async () => (await e.preloadResponse) || fetch(e.request))());
});
