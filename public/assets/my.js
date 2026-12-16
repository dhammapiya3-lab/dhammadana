// 미얀마어 화면 (/my/) — 글자 크기·한국어 번역 보이기를 이 기기에 기억, 방문 통계
(function () {
  const root = document.documentElement;
  const get = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const set = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  document.querySelectorAll('[data-fs]').forEach(b => b.addEventListener('click', () => {
    const now = parseFloat(get('dd-my-fs')) || 18;
    const fs = Math.max(14, Math.min(32, now + 2 * +b.dataset.fs));
    root.style.setProperty('--fs', fs + 'px'); set('dd-my-fs', fs);
  }));
  const ko = document.getElementById('showKo');
  if (ko) {
    ko.checked = !root.classList.contains('no-ko');
    ko.addEventListener('change', () => { root.classList.toggle('no-ko', !ko.checked); set('dd-my-ko', ko.checked ? '1' : '0'); });
  }
  // 방문 통계 — 도서관과 같은 기기 번호(dd-vid), 관리자 기기(dd-notrack)는 보내지 않음
  try {
    if (navigator.sendBeacon && location.protocol === 'https:' && get('dd-notrack') !== 'true') {
      let v = ''; try { v = JSON.parse(get('dd-vid') || '""'); } catch (e) {}
      if (!/^[0-9a-z]{8,24}$/.test(v)) { v = Math.random().toString(36).slice(2, 12) + Date.now().toString(36).slice(-4); set('dd-vid', JSON.stringify(v)); }
      navigator.sendBeacon('/api/hit', JSON.stringify({ p: location.pathname, t: document.title, r: document.referrer, v }));
    }
  } catch (e) {}
})();
