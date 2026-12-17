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
  // 「법문집으로 배우는 한국어」 문장 수집(☆)·단어장(＋) — 이 기기 localStorage dd-my-col-s · dd-my-col-w, 내 서재(/my/mynotes/)에서 모아 봄 (운영자 요청 2026-12-17)
  const COLK = { s: 'dd-my-col-s', w: 'dd-my-col-w' };
  const colGet = t => { try { return JSON.parse(get(COLK[t]) || '[]'); } catch (e) { return []; } };
  const colSet = (t, a) => set(COLK[t], JSON.stringify(a));
  const colKey = x => x.my + '\u0001' + x.ko;
  document.querySelectorAll('.tl-add').forEach(b => {
    const t = b.dataset.col, x = { my: b.dataset.my, ko: b.dataset.ko, src: b.dataset.src, url: b.dataset.url };
    const on = () => colGet(t).some(y => colKey(y) === colKey(x));
    const show = () => { const v = on(); b.setAttribute('aria-pressed', String(v)); if (t === 's') b.firstChild.textContent = v ? '★ ' : '☆ '; else b.textContent = v ? '✓' : '＋'; };
    show();
    b.addEventListener('click', () => { let a = colGet(t); if (on()) a = a.filter(y => colKey(y) !== colKey(x)); else a.unshift({ ...x, ts: Date.now() }); colSet(t, a); show(); });
  });
  const mn = document.getElementById('myNotes');
  if (mn) {
    const list = document.getElementById('mnList'), esc = s => String(s || '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    let tab = 's';
    const draw = () => {
      mn.querySelectorAll('[data-tab]').forEach(b => b.setAttribute('aria-selected', String(b.dataset.tab === tab)));
      ['s', 'w'].forEach(t => { const n = mn.querySelector('[data-n="' + t + '"]'); if (n) n.textContent = '(' + colGet(t).length + ')'; });
      const a = colGet(tab);
      list.innerHTML = a.length ? a.map((x, i) => '<div class="mn-item"><div class="mn-t">' + (tab === 's' ? '<p style="margin:0">' + esc(x.my) + '</p><p lang="ko" style="margin:2px 0">' + esc(x.ko) + '</p>' : '<p style="margin:0"><b lang="ko">' + esc(x.ko) + '</b> — ' + esc(x.my) + '</p>') + '<a class="mn-src" href="' + esc(x.url) + '">' + esc(x.src) + '</a></div><button type="button" data-del="' + i + '">' + esc(mn.dataset.del) + '</button></div>').join('') : '<p class="muted">' + esc(mn.dataset.empty) + '</p>';
    };
    mn.addEventListener('click', e => {
      const tb = e.target.closest('[data-tab]'); if (tb) { tab = tb.dataset.tab; draw(); return; }
      const d = e.target.closest('[data-del]'); if (d) { const a = colGet(tab); a.splice(+d.dataset.del, 1); colSet(tab, a); draw(); }
    });
    draw();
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
  // 한국어 강의 교재 넘겨 보기 — ‹ › 단추·막대·← → 키·손가락 밀기, 앞뒤 쪽은 미리 받아 둠 (운영자 요청 2026-12-17)
  const lb = document.getElementById('lecBook');
  if (lb) {
    const n = +lb.dataset.n, base = lb.dataset.base, img = document.getElementById('lbImg'), cur = document.getElementById('lbCur'), rng = document.getElementById('lbRange');
    const prev = lb.querySelector('[data-lb="-1"]'), next = lb.querySelector('[data-lb="1"]');
    const src = i => base + String(i).padStart(2, '0') + '.webp';
    let at = 1;
    const go = i => {
      i = Math.max(1, Math.min(n, i)); if (i === at && img.getAttribute('src') === src(i)) return;
      at = i; img.src = src(i); img.alt = img.alt.replace(/\d+ \/ \d+$/, i + ' / ' + n); cur.textContent = i; rng.value = i;
      prev.disabled = i === 1; next.disabled = i === n;
      [i + 1, i - 1].forEach(j => { if (j >= 1 && j <= n) { const p = new Image(); p.src = src(j); } });
    };
    prev.disabled = true; go(1); { const p = new Image(); p.src = src(2); }
    prev.addEventListener('click', () => go(at - 1));
    next.addEventListener('click', () => go(at + 1));
    rng.addEventListener('input', () => go(+rng.value));
    document.addEventListener('keydown', e => {
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      const t = e.target; if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) return;
      if (e.key === 'ArrowRight' || e.key === 'PageDown') { go(at + 1); e.preventDefault(); }
      else if (e.key === 'ArrowLeft' || e.key === 'PageUp') { go(at - 1); e.preventDefault(); }
    });
    const st = lb.querySelector('.lb-stage'); let sx = null, sy = 0;
    st.addEventListener('touchstart', e => { if (e.touches.length === 1) { sx = e.touches[0].clientX; sy = e.touches[0].clientY; } }, { passive: true });
    st.addEventListener('touchend', e => {
      if (sx == null) return; const t = e.changedTouches[0], dx = t.clientX - sx, dy = t.clientY - sy; sx = null;
      if (Math.abs(dx) > 40 && Math.abs(dy) < Math.abs(dx) * 0.6) go(at + (dx < 0 ? 1 : -1));
    });
    st.addEventListener('click', e => { const r = st.getBoundingClientRect(); go(at + (e.clientX - r.left < r.width / 3 ? -1 : 1)); });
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
