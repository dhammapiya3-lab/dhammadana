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
  const COLK = { s: 'dd-my-col-s', w: 'dd-my-col-w', m: 'dd-my-col-m' }; // m: 한국어 강의 공부 메모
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
      ['s', 'w', 'm'].forEach(t => { const n = mn.querySelector('[data-n="' + t + '"]'); if (n) n.textContent = '(' + colGet(t).length + ')'; });
      const a = colGet(tab), md = n => String(n).replace(/[0-9]/g, d => '၀၁၂၃၄၅၆၇၈၉'[d]);
      if (tab === 'm') { list.innerHTML = a.length ? a.map((x, i) => '<div class="mn-item"><div class="mn-t"><p class="mn-memo">' + esc(x.text) + '</p><a class="mn-src" href="' + esc(x.url) + '">' + esc(x.src) + (x.pg ? ' · ' + esc(mn.dataset.pg.replace('{n}', md(x.pg))) : '') + '</a> <span class="mn-src">' + esc(new Date(x.ts).toLocaleDateString()) + '</span></div><button type="button" data-del="' + i + '">' + esc(mn.dataset.del) + '</button></div>').join('') : '<p class="muted">' + esc(mn.dataset.mempty) + '</p>'; return; }
      list.innerHTML = a.length ? a.map((x, i) => '<div class="mn-item"><div class="mn-t">' + (tab === 's' ? '<p style="margin:0">' + esc(x.my) + '</p><p lang="ko" style="margin:2px 0">' + esc(x.ko) + '</p>' : '<p style="margin:0"><b lang="ko">' + esc(x.ko) + '</b> — ' + esc(x.my) + '</p>') + '<a class="mn-src" href="' + esc(x.url) + '">' + esc(x.src) + '</a></div><button type="button" data-del="' + i + '">' + esc(mn.dataset.del) + '</button></div>').join('') : '<p class="muted">' + esc(mn.dataset.empty) + '</p>';
    };
    mn.addEventListener('click', e => {
      const tb = e.target.closest('[data-tab]'); if (tb) { tab = tb.dataset.tab; draw(); return; }
      const d = e.target.closest('[data-del]'); if (d) { const a = colGet(tab); a.splice(+d.dataset.del, 1); colSet(tab, a); draw(); }
    });
    if (location.hash === '#m') tab = 'm';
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
  let lecAt = () => 0, lecGo = null;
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
    prev.disabled = true; { const h = /^#p=(\d+)$/.exec(location.hash); go(h ? +h[1] : 1); } { const p = new Image(); p.src = src(2); }
    lecAt = () => at; lecGo = i => { go(i); lb.scrollIntoView({ block: 'nearest' }); };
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
  // 한국어 강의 공부 메모 — 과마다 영상·교재 아래 칸에 적어 저장(이 기기 dd-my-col-m), 쓰던 글은 저장 전에도 남겨 둠(dd-my-lecdraft-<과>), 내 서재 '강의 메모'에서 모아 봄 (운영자 요청 2026-12-17)
  const lm = document.getElementById('lecMemo');
  if (lm) {
    const no = +lm.dataset.no, ta = document.getElementById('lecMemoT'), pgc = document.getElementById('lecMemoPg'), msg = document.getElementById('lecMemoMsg'), lst = document.getElementById('lecMemoList');
    const DK = 'dd-my-lecdraft-' + no, md = n => String(n).replace(/[0-9]/g, d => '၀၁၂၃၄၅၆၇၈၉'[d]);
    const esc = s => String(s || '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    ta.value = get(DK) || '';
    ta.addEventListener('input', () => { set(DK, ta.value); msg.textContent = ''; });
    const draw = () => {
      const a = colGet('m').map((x, i) => [x, i]).filter(([x]) => x.lec === no);
      lst.innerHTML = a.length ? a.map(([x, i]) => '<div class="mn-item"><div class="mn-t"><p class="mn-memo">' + esc(x.text) + '</p><span class="mn-src">' + (x.pg ? '<button type="button" class="lm-go" data-go="' + x.pg + '" title="' + esc(lm.dataset.go) + '">' + esc(lm.dataset.pg.replace('{n}', md(x.pg))) + '</button> · ' : '') + esc(new Date(x.ts).toLocaleString()) + '</span></div><button type="button" data-del="' + i + '">' + esc(lm.dataset.del) + '</button></div>').join('') : '';
    };
    document.getElementById('lecMemoSave').addEventListener('click', () => {
      const t = ta.value.trim(); if (!t) { ta.focus(); return; }
      const pg = pgc && pgc.checked ? lecAt() : 0;
      const a = colGet('m'); a.unshift({ lec: no, title: lm.dataset.title, src: lm.dataset.src, url: '/my/lecture/' + no + '/' + (pg ? '#p=' + pg : ''), pg, text: t, ts: Date.now() }); colSet('m', a);
      ta.value = ''; try { localStorage.removeItem(DK); } catch (e) {}
      msg.textContent = lm.dataset.saved; draw();
    });
    lst.addEventListener('click', e => {
      const g = e.target.closest('[data-go]'); if (g && lecGo) { lecGo(+g.dataset.go); return; }
      const d = e.target.closest('[data-del]'); if (d) { const a = colGet('m'); a.splice(+d.dataset.del, 1); colSet('m', a); draw(); }
    });
    draw();
  }
  // 한국어 강의 보기 방식 — 나란히(처음 값) / 위아래, 이 기기에 기억 dd-my-lec (운영자 요청 2026-12-17)
  const lays = document.querySelectorAll('[data-lay]');
  if (lays.length) {
    const laySet = v => { root.classList.toggle('lec-stack', v === 'stack'); lays.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.lay === v))); };
    laySet(get('dd-my-lec') === 'stack' ? 'stack' : 'side');
    lays.forEach(b => b.addEventListener('click', () => { laySet(b.dataset.lay); set('dd-my-lec', b.dataset.lay); }));
  }
  // 교재 35과 한꺼번에 내려받기 — 사이트의 PDF 35개를 받아 zip 하나로 묶음(압축 없이 담기, 이름은 UTF-8) (운영자 요청 2026-12-17)
  const zb = document.getElementById('lecZip');
  if (zb) {
    const msg = document.getElementById('lecZipMsg');
    const CRC = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
    const crc32 = u => { let c = 0xFFFFFFFF; for (let i = 0; i < u.length; i++) c = CRC[(c ^ u[i]) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
    const zip = files => {
      const enc = new TextEncoder(), parts = [], cen = []; let off = 0;
      const d = new Date(), dt = ((d.getHours() << 11) | (d.getMinutes() << 5) | (d.getSeconds() >> 1)) & 0xFFFF, dd = (((d.getFullYear() - 1980) << 9) | ((d.getMonth() + 1) << 5) | d.getDate()) & 0xFFFF;
      for (const [name, data] of files) {
        const nm = enc.encode(name), crc = crc32(data), h = new DataView(new ArrayBuffer(30));
        h.setUint32(0, 0x04034b50, true); h.setUint16(4, 20, true); h.setUint16(6, 0x0800, true); h.setUint16(8, 0, true); h.setUint16(10, dt, true); h.setUint16(12, dd, true);
        h.setUint32(14, crc, true); h.setUint32(18, data.length, true); h.setUint32(22, data.length, true); h.setUint16(26, nm.length, true); h.setUint16(28, 0, true);
        parts.push(h.buffer, nm, data);
        const c = new DataView(new ArrayBuffer(46));
        c.setUint32(0, 0x02014b50, true); c.setUint16(4, 20, true); c.setUint16(6, 20, true); c.setUint16(8, 0x0800, true); c.setUint16(10, 0, true); c.setUint16(12, dt, true); c.setUint16(14, dd, true);
        c.setUint32(16, crc, true); c.setUint32(20, data.length, true); c.setUint32(24, data.length, true); c.setUint16(28, nm.length, true); c.setUint32(42, off, true);
        cen.push(c.buffer, nm); off += 30 + nm.length + data.length;
      }
      const cs = cen.reduce((a, b) => a + b.byteLength, 0), e = new DataView(new ArrayBuffer(22));
      e.setUint32(0, 0x06054b50, true); e.setUint16(8, files.length, true); e.setUint16(10, files.length, true); e.setUint32(12, cs, true); e.setUint32(16, off, true);
      return new Blob(parts.concat(cen, [e.buffer]), { type: 'application/zip' });
    };
    const md = n => String(n).replace(/[0-9]/g, x => '၀၁၂၃၄၅၆၇၈၉'[x]);
    zb.addEventListener('click', async () => {
      let list = []; try { list = JSON.parse(zb.dataset.files || '[]'); } catch (e) {}
      zb.disabled = true; const out = [];
      try {
        for (let i = 0; i < list.length; i++) {
          msg.textContent = zb.dataset.busy + ' ' + md(i + 1) + ' / ' + md(list.length);
          const r = await fetch(list[i][0]); if (!r.ok) throw new Error(r.status);
          out.push([list[i][1], new Uint8Array(await r.arrayBuffer())]);
        }
        const url = URL.createObjectURL(zip(out)), a = document.createElement('a');
        a.href = url; a.download = zb.dataset.name || 'lessons.zip'; document.body.appendChild(a); a.click(); a.remove();
        setTimeout(() => URL.revokeObjectURL(url), 60000);
        msg.textContent = zb.dataset.done;
      } catch (e) { msg.textContent = zb.dataset.fail; }
      zb.disabled = false;
    });
  }
  // 맨 위 '화면 모드'·'글자 크기' — 한국어 도서관과 같은 기억(dd-mode·dd-sitefs, 값은 JSON) (운영자 요청 2026-12-17)
  const jget = (k, d) => { try { const v = get(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
  const MODES = ['day', 'mono', 'night', 'contrast'];
  const modeNow = () => { let m = jget('dd-mode', 'auto'); if (m === 'bday') m = 'day'; if (m === 'bnight') m = 'night'; return MODES.includes(m) ? m : 'auto'; };
  const modeSet = m => { MODES.forEach(x => root.classList.remove('mode-' + x)); if (m !== 'auto') root.classList.add('mode-' + m); set('dd-mode', JSON.stringify(m)); };
  const fsSet = n => { root.classList.remove('sfs-1', 'sfs-2'); if (n > 0) root.classList.add('sfs-' + n); set('dd-sitefs', JSON.stringify(n)); };
  // 창이 화면 밖으로 나가지 않게 옆으로 옮김 (휴대폰에서 단추가 왼쪽에 있으면 창이 왼쪽 밖으로 잘리던 것 — 운영자 알림 2026-12-17)
  const fit = pop => { pop.style.transform = ''; const r = pop.getBoundingClientRect(), W = document.documentElement.clientWidth, z = parseFloat(getComputedStyle(document.body).zoom) || 1, m = 8;
    let dx = 0; if (r.left < m) dx = m - r.left; else if (r.right > W - m) dx = W - m - r.right; if (dx) pop.style.transform = 'translateX(' + (dx / z) + 'px)'; };
  window.addEventListener('resize', () => document.querySelectorAll('.hpop:not([hidden])').forEach(fit));
  const menu = (btnId, popId, attr, now, apply) => {
    const btn = document.getElementById(btnId), pop = document.getElementById(popId); if (!btn || !pop) return;
    const items = [...pop.querySelectorAll('button')];
    const mark = () => { const v = String(now()); items.forEach(b => b.setAttribute('aria-checked', String(b.dataset[attr] === v))); };
    const close = f => { pop.hidden = true; btn.setAttribute('aria-expanded', 'false'); if (f) btn.focus(); };
    const open = () => { document.querySelectorAll('.hpop').forEach(p => { if (p !== pop) { p.hidden = true; const b = p.previousElementSibling; if (b) b.setAttribute('aria-expanded', 'false'); } }); mark(); pop.hidden = false; btn.setAttribute('aria-expanded', 'true'); fit(pop); (items.find(b => b.getAttribute('aria-checked') === 'true') || items[0]).focus(); };
    btn.addEventListener('click', e => { e.stopPropagation(); pop.hidden ? open() : close(); });
    items.forEach(b => b.addEventListener('click', e => { e.stopPropagation(); apply(b.dataset[attr]); mark(); close(true); }));
    pop.addEventListener('keydown', e => {
      const i = items.indexOf(document.activeElement);
      if (e.key === 'Escape') { e.preventDefault(); close(true); }
      else if (e.key === 'ArrowDown') { e.preventDefault(); items[(i + 1) % items.length].focus(); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); items[(i - 1 + items.length) % items.length].focus(); }
    });
    document.addEventListener('click', e => { if (!pop.hidden && !pop.contains(e.target)) close(); });
    mark();
  };
  menu('myModeBtn', 'myModePop', 'mode', modeNow, modeSet);
  menu('myFsBtn', 'myFsPop', 'sfs', () => +jget('dd-sitefs', 0) || 0, v => fsSet(+v));
  // 방문 통계 — 도서관과 같은 기기 번호(dd-vid), 관리자 기기(dd-notrack)는 보내지 않음
  try {
    if (navigator.sendBeacon && location.protocol === 'https:' && get('dd-notrack') !== 'true') {
      let v = ''; try { v = JSON.parse(get('dd-vid') || '""'); } catch (e) {}
      if (!/^[0-9a-z]{8,24}$/.test(v)) { v = Math.random().toString(36).slice(2, 12) + Date.now().toString(36).slice(-4); set('dd-vid', JSON.stringify(v)); }
      navigator.sendBeacon('/api/hit', JSON.stringify({ p: location.pathname, t: document.title, r: document.referrer, v }));
    }
  } catch (e) {}
})();
