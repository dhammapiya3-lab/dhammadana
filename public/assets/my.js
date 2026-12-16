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
  // 대조 방식: 문단마다 / 문장마다 — 이 기기에 기억(dd-my-vm), html.m-sent (운영자 요청 2026-12-17)
  const vms = document.querySelectorAll('[data-vm]');
  if (vms.length) {
    const vmSet = v => { root.classList.toggle('m-sent', v === 'sent'); vms.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.vm === v))); };
    vmSet(get('dd-my-vm') === 'sent' ? 'sent' : 'para');
    vms.forEach(b => b.addEventListener('click', () => { vmSet(b.dataset.vm); set('dd-my-vm', b.dataset.vm); }));
  }
  // 「경전으로 배우는 한국어」 — 빠알리어 공부 사이트의 index.json 을 받아 ① 내려받기 칸에 쪽 수·크기·만든 날 ② 판이 빌드 때와 다르면
  // (원본 교재가 고쳐졌으면) TXT 를 받아 과 목록·일러두기·과 내용을 새로 그림(kmbook.js). 못 받으면 빌드 때 그린 것 그대로.
  const kmR = document.getElementById('kmRoot');
  if (kmR && window.fetch) {
    const base = kmR.dataset.kmBase, md = n => String(n).replace(/[0-9]/g, d => '၀၁၂၃၄၅၆၇၈၉'[d]);
    const km = document.querySelector('.km[data-km]');
    const waiting = () => !!kmR.querySelector('.km-wait');
    const fail = () => kmR.querySelectorAll('.km-wait').forEach(w => { w.textContent = kmR.dataset.fail; });
    fetch(base + 'index.json', { cache: 'no-cache' }).then(r => r.ok ? r.json() : null).then(ix => {
      if (!ix || !ix.books) { if (waiting()) fail(); return; }
      if (km) {
        ix.books.forEach(b => {
          const li = km.querySelector('[data-key="' + b.key + '"] .km-pg');
          if (li) li.textContent = km.dataset.pg.replace('{n}', md(b.pages)) + ' · ' + md((b.bytes / 1048576).toFixed(1)) + ' MB';
        });
      }
      const key = [ix.edition].concat(ix.books.map(b => b.bytes)).join('|');
      if (key === kmR.dataset.kmKey && !waiting()) return;
      return fetch(base + 'korean-myanmar-full.txt', { cache: 'no-cache' }).then(r => r.ok ? r.text() : null).then(txt => {
        const K = window.KMBOOK; if (!txt || !K) { if (waiting()) fail(); return; }
        const D = K.parse(txt); if (!D.lessons.length) { if (waiting()) fail(); return; }
        const esc = t => String(t).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
        if (kmR.dataset.kmPage === 'list') {
          const list = document.getElementById('kmList');
          if (list) list.innerHTML = D.lessons.map(L => '<li><a href="/my/learn/' + L.no + '/"><span class="tn">' + md(L.no) + '</span><span class="tt">' + esc(L.title_my) + '</span><span class="tk" lang="ko">' + esc(L.title_ko) + '</span></a></li>').join('');
          const fr = document.getElementById('kmFront'); if (fr) { let tr = {}; try { tr = JSON.parse(fr.dataset.tr || '{}'); } catch (e) {} fr.innerHTML = K.renderFront(D.front, tr); }
          const ed = kmR.querySelector('.km-ed'); if (ed && D.front.edition) ed.innerHTML = '(<span lang="ko">' + esc(D.front.edition) + ' 판</span>)';
        } else {
          const L = D.lessons.find(x => x.no === +kmR.dataset.no), box = document.getElementById('kmLesson');
          if (box && L) { box.innerHTML = K.renderLesson(L); if (L.title_my) document.title = L.title_my + ' · ' + document.title.split(' · ').slice(-2).join(' · '); }
          else if (waiting()) fail();
        }
        kmR.dataset.kmKey = key;
      });
    }).catch(() => { if (waiting()) fail(); });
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
