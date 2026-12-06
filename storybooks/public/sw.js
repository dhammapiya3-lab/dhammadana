// 붓다담마 그림책 — '홈 화면에 추가'(앱처럼 설치)를 하려면 필요한 최소한의 서비스 워커 (운영자 요청, 2026-12-06)
// 아무것도 저장하지 않고 늘 인터넷에서 받음 — 예전 화면이 남는 일이 없게
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', () => {});
