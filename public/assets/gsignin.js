// 구글 계정으로 로그인 단추 — 한국어 도서관(/account/, /simple/account/)과 미얀마어 화면(/my/account/)이 함께 씀 (운영자 요청 2026-12-17)
// 서버(/api/account op 'gcfg')에 구글 클라이언트 ID(Pages 환경 변수 GOOGLE_CLIENT_ID)가 있을 때만 단추가 보임.
// 구글이 준 ID 토큰을 서버(op 'google')로 보내 확인 → 같은 회원 저장소에 로그인(처음이면 새 아이디를 만들어 줌).
// window.ddGoogle(상자, { locale: 'ko'|'my', done(j), fail(메시지) }) → 단추를 그렸으면 true
(function () {
  let cfgP = null, gisP = null;
  const post = o => fetch('/api/account', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(o) }).then(r => r.json().catch(() => ({})).then(j => (r.ok && !j.error ? j : Promise.reject(new Error(j.error || 'error')))));
  const cfg = () => cfgP || (cfgP = post({ op: 'gcfg' }).then(j => j.clientId || '').catch(() => ''));
  const gis = () => gisP || (gisP = new Promise((ok, no) => {
    if (window.google && google.accounts && google.accounts.id) return ok();
    const s = document.createElement('script'); s.src = 'https://accounts.google.com/gsi/client'; s.async = true; s.onload = () => ok(); s.onerror = () => { gisP = null; no(new Error('gis')); };
    document.head.appendChild(s);
  }));
  window.ddGoogle = async (box, o = {}) => {
    if (!box) return false;
    const id = await cfg(); if (!id) { box.hidden = true; return false; }
    try { await gis(); } catch (e) { box.hidden = true; return false; }
    google.accounts.id.initialize({
      client_id: id, ux_mode: 'popup', auto_select: false, cancel_on_tap_outside: true,
      callback: async r => {
        try {
          const j = await post({ op: 'google', cred: r.credential });
          try { localStorage.setItem('dd-acct', j.token); localStorage.setItem('dd-acct-id', j.id); localStorage.removeItem('dd-synced'); } catch (e) {}
          o.done && o.done(j);
        } catch (e) { o.fail && o.fail(e.message); }
      }
    });
    const slot = box.querySelector('.g-btn') || box;
    const w = Math.max(200, Math.min(360, slot.clientWidth || 320));
    google.accounts.id.renderButton(slot, { type: 'standard', theme: 'outline', size: 'large', text: 'continue_with', shape: 'pill', width: w, locale: o.locale || 'ko' });
    box.hidden = false; return true;
  };
})();
