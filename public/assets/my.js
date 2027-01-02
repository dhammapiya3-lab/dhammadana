// 미얀마어 화면 (/my/) — 글자 크기·한국어 번역 보이기를 이 기기에 기억, 방문 통계
(function () {
  const root = document.documentElement;
  const get = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const set = (k, v) => { try { localStorage.setItem(k, v); } catch (e) {} };
  // ── 저지(Zawgyi) 글꼴 (운영자 요청 2026-12-21) ── 이 기기 글꼴 확인 → 저지면 맨 위 안내 띠(닫으면 이 기기에 기억 dd-my-zg-off),
  // /my/font/ 의 '이 기기 확인'·저지 글 → 유니코드 바꾸기, 검색어가 저지면 유니코드로 바꿔 찾기. 바꾸기 도구는 필요할 때만 받음(public/assets/zawgyi.js — Google myanmar-tools).
  const ZGSRC = ((document.currentScript || document.querySelector('script[data-zg]') || {}).dataset || {}).zg || '/assets/zawgyi.js';
  let zgP = null;
  // 유니코드 미얀마어에는 나오지 않는 저지 글자 짜임 — 낱말 첫머리의 ေ·ျ(저지는 자음 앞에 먼저 침), 저지 겹글자 자리(U+1060–1097), 뒤에 자음이 없는 ္(저지의 ်), ံ+ု 순서, ်+모음(저지의 ျ)
  const ZGSIG = s => /(^|[^\u1000-\u102a\u103b-\u103e\u105a-\u105d\u1061\u1065\u1066\u106e-\u1070\u1075-\u1081\u108e])[\u1031\u103b]/.test(s) || /[\u1060-\u1097]/.test(s) || /\u1039(?![\u1000-\u1021])/.test(s) || /\u1036\u102f/.test(s) || /\u103a[\u102b-\u102e\u1032]/.test(s);
  const zgLoad = () => zgP || (zgP = new Promise((ok, no) => { if (window.ddZawgyi) return ok(window.ddZawgyi); const sc = document.createElement('script'); sc.src = ZGSRC; sc.onload = () => window.ddZawgyi ? ok(window.ddZawgyi) : no(); sc.onerror = () => { zgP = null; no(); }; document.head.appendChild(sc); }));
  // 기기 글꼴: 사이트 글꼴이 아닌 기기 글꼴(sans-serif)로 'က္က' 를 그려 폭을 잼 — 유니코드는 겹쳐 그려 좁고(≈ က 하나), 저지는 ္ 를 따로 그려 'ကက' 만큼 넓음.
  // 세 글자 폭이 모두 같으면 미얀마 글꼴이 없어 네모(□)로 그린 것.
  function devFont() {
    try {
      const c = document.createElement('canvas').getContext('2d'); c.font = '40px sans-serif';
      const w = t => c.measureText(t).width, k = w('\u1000'), kk = w('\u1000\u1000'), st = w('\u1000\u1039\u1000');
      if (!k) return '';
      if (Math.abs(w('\u1001') - k) < 0.01 && Math.abs(w('\u1010') - k) < 0.01 && Math.abs(w('\u101d') - k) < 0.01) return 'none';
      return st < kk * 0.8 ? 'uni' : 'zg';
    } catch (e) { return ''; }
  }
  const DEVF = devFont();
  root.dataset.font = DEVF;
  (function () {
    const bar = document.getElementById('zgBar');
    if (!bar || DEVF !== 'zg' || get('dd-my-zg-off') || document.getElementById('myFont')) return;
    bar.hidden = false;
    bar.querySelector('.zg-x').addEventListener('click', () => { bar.hidden = true; set('dd-my-zg-off', '1'); });
  })();
  (function () {
    const F = document.getElementById('myFont'); if (!F) return;
    const say = JSON.parse(F.dataset.say || '{}');
    const ck = F.querySelector('.font-check');
    ck.textContent = say['font_check_' + (DEVF || 'uni')] || '';
    ck.classList.toggle('zg', DEVF === 'zg');
    const inp = document.getElementById('zgIn'), out = document.getElementById('zgOut'), msg = F.querySelector('.zg-msg');
    let t = 0;
    async function go() {
      const v = inp.value; msg.textContent = '';
      if (!v.trim()) { out.value = ''; return; }
      let Z; try { Z = await zgLoad(); } catch (e) { return; }
      if (v !== inp.value) return;
      const p = Z.prob(v);
      if (p >= 0 && (p < 0.05 || (!ZGSIG(v) && p < 0.95))) { out.value = v; msg.textContent = say.font_conv_uni || ''; } else out.value = Z.z2u(v);
    }
    inp.addEventListener('input', () => { clearTimeout(t); t = setTimeout(go, 300); });
    inp.addEventListener('focus', () => { zgLoad().catch(() => {}); }, { once: true });
    document.getElementById('zgGo').addEventListener('click', () => { clearTimeout(t); go(); });
    document.getElementById('zgCopy').addEventListener('click', async () => {
      if (!out.value) return;
      try { await navigator.clipboard.writeText(out.value); } catch (e) { out.select(); try { document.execCommand('copy'); } catch (e2) {} }
      msg.textContent = say.font_copied || '';
    });
  })();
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
  // 영어 번역 보기 — 한국어판이 영어를 옮긴 책만 (dd-my-en, html.no-en — 운영자 요청 2026-12-20)
  const en = document.getElementById('showEn');
  if (en) {
    en.checked = !root.classList.contains('no-en');
    en.addEventListener('change', () => { root.classList.toggle('no-en', !en.checked); set('dd-my-en', en.checked ? '1' : '0'); });
  }
  // 대조 방식: 문단마다 / 문장마다 — 이 기기에 기억(dd-my-vm), html.m-sent (운영자 요청 2026-12-17)
  const vms = document.querySelectorAll('[data-vm]');
  if (vms.length) {
    const vmSet = v => { root.classList.toggle('m-sent', v === 'sent'); vms.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.vm === v))); };
    vmSet(get('dd-my-vm') === 'sent' ? 'sent' : 'para');
    vms.forEach(b => b.addEventListener('click', () => { vmSet(b.dataset.vm); set('dd-my-vm', b.dataset.vm); }));
  }
  let hlGo = null, EN = {};   // hlGo(찾은 말, 줄 첫머리, 문단 묶음) — 찾은 말 표시(맨 아래), EN 영어 불교 용어 → 빠알리어
  // 「법문집으로 배우는 한국어」 문장 수집(☆)·단어장(＋) — 이 기기 localStorage dd-my-col-s · dd-my-col-w, 내 서재(/my/mynotes/)에서 모아 봄 (운영자 요청 2026-12-17)
  const COLK = { s: 'dd-my-col-s', w: 'dd-my-col-w', m: 'dd-my-col-m' }; // m: 한국어 강의 공부 메모
  // 「경전으로 배우는 한국어」 12과·13과 차례를 맞바꿈 (운영자 결정 2026-12-29 — 12과 불타오름 경, 13과 대념처경): 그 전에 모은 문장·낱말과 '배우던 곳'은
  // 예전 과 번호로 적혀 있으므로, 적힌 경 이름을 보고 읽을 때 바른 과로 고침(이름과 번호가 이미 맞으면 그대로)
  const kmNo = (x, u, nm, no) => {
    const m = x && String(x[u] || '').match(/^\/my\/learn\/(12|13)\//); if (!m) return x;
    const s = String(x[nm] || ''), want = s.includes('မဟာသတိပဋ္ဌာန') ? '13' : s.includes('အာဒိတ္တ') ? '12' : m[1];
    if (want === m[1]) return x;
    const my = { 12: '၁၂', 13: '၁၃' };
    return { ...x, [u]: x[u].replace('/learn/' + m[1] + '/', '/learn/' + want + '/'), [no]: String(x[no] || '').replace(no === 'p' ? /^၁[၂၃]/ : /၁[၂၃](?=။ )/, my[want]) };
  };
  // 『생각할 거리를 드립니다』(DL-0005) 빈 첫 장을 없애 장 번호가 하나씩 당겨짐 (운영자 요청 2027-01-02) — 그 전에 적힌 밑줄·책갈피·'배우던 곳'은 적힌 장 이름(s)을 보고 읽을 때 바른 장으로
  const bkNo = x => {
    const m = x && String(x.u || '').match(/^\/my\/read\/DL-0005\/(\d)\//), w = m && { '머리말': 1, 'အမှာစာ': 1, 'သိစရာ တွေးစရာ': 2, '본문': 3 }[x.s];
    if (!w || (+m[1] === w && x.s !== '머리말')) return x;
    return { ...x, u: '/my/read/DL-0005/' + w + '/', ...(x.s === '머리말' ? { s: 'အမှာစာ' } : {}), ...(x.p ? { p: '၁၂၃'[w - 1] + ' / ၃' } : {}) };
  };
  const colGet = t => { try { return JSON.parse(get(COLK[t]) || '[]').map(x => kmNo(x, 'url', 'src', 'src')); } catch (e) { return []; } };
  const redraws = [];   // 다른 기기에서 기록이 들어오면 다시 그릴 것들
  const colSet = (t, a) => { set(COLK[t], JSON.stringify(a)); syncMark('my-col-' + t); };
  const colKey = x => x.my + '\u0001' + x.ko;
  // 회원 동기화 (운영자 요청 2026-12-17): 한국어 도서관과 같은 로그인(dd-acct — 같은 주소라 함께 씀)으로 문장·단어·강의 메모를 서버 acct/data 의 my-col-s·w·m 에.
  // 한국어 도서관 app.js syncNow 와 같은 방식 — 키마다 고친 때(dd-my-synct), 이 계정으로 이 기기에서 처음이면(dd-my-synced ≠ 아이디) 두 쪽 목록을 합치고, 그 뒤로는 나중에 고친 쪽.
  const SK = ['my-col-s', 'my-col-w', 'my-col-m'];
  const acc = () => ({ token: get('dd-acct') || '', id: get('dd-acct-id') || '' });
  const syncT = () => { try { return JSON.parse(get('dd-my-synct') || '{}'); } catch (e) { return {}; } };
  let sTimer = null, syncing = false, again = false;
  // 이어서 배우기 — 교재마다 마지막으로 보던 곳 dd-my-pos-<교재>(서버 my-pos-<교재>), 교재마다 나중에 배운 쪽이 이김. 지우면 null
  const PK = 'dd-my-pos-';
  const posKeys = () => { const a = []; try { for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (k.startsWith(PK)) a.push(k.slice(3)); } } catch (e) {} return a; };
  const posGet = k => { try { return bkNo(kmNo(JSON.parse(get(PK + k) || 'null'), 'u', 's', 'p')); } catch (e) { return null; } };
  const posAll = pre => posKeys().map(k => posGet(k.slice(7))).filter(x => x && x.k && x.u && x.k.startsWith(pre || '')).sort((a, b) => (b.ts || 0) - (a.ts || 0));
  const posSet = (k, v) => { set(PK + k, JSON.stringify(v)); syncMark('my-pos-' + k, v ? 15000 : 2000); };
  let lrFlush = () => {};
  // 책 읽기 밑줄(dd-my-ul)·책갈피(dd-my-bm) (운영자 요청 2026-12-24) — 한국어 도서관의 밑줄·책갈피(ul·bm)와 따로.
  // 하나하나 열쇠 k 와 고친 때 ts 가 있고 지운 것은 {k, d:1, ts} 로 남겨, 두 기기에서 따로 그은 것이 서로 지워지지 않게 하나씩 합침(markMerge)
  const MK = ['my-ul', 'my-bm'];
  const markRaw = k => { try { const a = JSON.parse(get('dd-' + k) || '[]'); return Array.isArray(a) ? a : []; } catch (e) { return []; } };
  const markGet = k => markRaw(k).filter(x => x && !x.d).map(bkNo);
  const markPut = (k, x) => { set('dd-' + k, JSON.stringify([x, ...markRaw(k).filter(y => y.k !== x.k)])); syncMark(k); };
  const markDel = (k, id) => markPut(k, { k: id, d: 1, ts: Date.now() });
  const markMerge = (a, b) => {
    const m = new Map(), old = Date.now() - 180 * 864e5;
    a.concat(b).forEach(x => { if (!x || !x.k) return; const y = m.get(x.k); if (!y || (x.ts || 0) > (y.ts || 0)) m.set(x.k, x); });
    return [...m.values()].filter(x => !(x.d && x.ts < old)).sort((p, q) => (q.ts || 0) - (p.ts || 0) || (p.k < q.k ? 1 : -1));
  };
  function syncMark(k, ms) {
    const m = syncT(); m[k] = Date.now(); set('dd-my-synct', JSON.stringify(m));
    if (!acc().token) return;
    if (ms > 2000 && sTimer) return;   // 보던 곳은 자주 바뀌므로 15초 모아서 (화면을 떠날 때는 바로)
    clearTimeout(sTimer); sTimer = setTimeout(() => { sTimer = null; syncNow(); }, ms || 2000);
  }
  const itemKey = (k, x) => k === 'my-col-m' ? (x.lec + '\u0001' + x.ts + '\u0001' + x.text) : colKey(x);
  async function syncNow() {
    const A = acc(); if (!A.token || !window.fetch) return;
    if (syncing) { again = true; return; } syncing = true;
    try {
      const m = syncT(), first = get('dd-my-synced') !== A.id, data = {};
      const loc = k => { try { return JSON.parse(get('dd-' + k) || '[]'); } catch (e) { return []; } };
      if (!first) SK.forEach(k => { if (m[k]) data[k] = { v: loc(k), t: m[k] }; });
      if (!first) posKeys().forEach(k => { if (m[k]) data[k] = { v: posGet(k.slice(7)), t: m[k] }; });
      const body = JSON.stringify({ op: 'sync', token: A.token, data });
      const r = await fetch('/api/account', { method: 'POST', headers: { 'content-type': 'application/json' }, body, keepalive: new Blob([body]).size < 60000 });
      let j = {}; try { j = await r.json(); } catch (e) {}
      if (j.relogin) { try { localStorage.removeItem('dd-acct'); localStorage.removeItem('dd-acct-id'); } catch (e) {} syncNote(); acctLink(); return; }
      if (!r.ok || j.error || !j.data) return;
      const mm = syncT(); let changed = false;
      if (first) {   // 이 기기에서 처음: 이 기기 목록과 서버 목록을 합침(서버 것 먼저, 이 기기에만 있는 것을 뒤에)
        const up = {};
        SK.forEach(k => {
          const sv = j.data[k], mine = loc(k), srv = sv && Array.isArray(sv.v) ? sv.v : [];
          const seen = new Set(srv.map(x => itemKey(k, x))), add = mine.filter(x => !seen.has(itemKey(k, x)));
          const v = srv.concat(add).sort((a, b) => (b.ts || 0) - (a.ts || 0));
          if (add.length) up[k] = { v, t: Date.now() };
          if (JSON.stringify(v) !== JSON.stringify(mine)) { set('dd-' + k, JSON.stringify(v)); changed = true; }
          mm[k] = add.length ? up[k].t : (sv ? sv.t : (mm[k] || 0));
        });
        posKeys().forEach(k => { const x = j.data[k]; if (mm[k] && (!x || mm[k] > x.t)) up[k] = { v: posGet(k.slice(7)), t: mm[k] }; });
        if (Object.keys(up).length) await fetch('/api/account', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ op: 'sync', token: A.token, data: up }) });
        set('dd-my-synced', A.id);
      } else {
        SK.forEach(k => {   // 서버 쪽이 더 나중에 고친 것이면 이 기기에 씀
          const x = j.data[k]; if (!x || !Array.isArray(x.v) || x.t <= (mm[k] || 0)) return;
          const nv = JSON.stringify(x.v); if (get('dd-' + k) !== nv) { set('dd-' + k, nv); changed = true; } mm[k] = x.t;
        });
      }
      Object.keys(j.data).forEach(k => {
        const x = j.data[k]; if (!k.startsWith('my-pos-') || !x || !(x.t > (mm[k] || 0))) return;
        const nv = JSON.stringify(x.v); if (get('dd-' + k) !== nv) { set('dd-' + k, nv); changed = true; } mm[k] = x.t;
      });
      {   // 밑줄·책갈피: 받은 것과 하나씩 합친 뒤, 서버에 없는 것이 있으면 올림
        const up = {};
        MK.forEach(k => {
          const sv = j.data[k] && Array.isArray(j.data[k].v) ? j.data[k].v : [], mine = markRaw(k), v = markMerge(sv, mine), s = JSON.stringify(v);
          if (s !== JSON.stringify(mine)) { set('dd-' + k, s); changed = true; }
          if (v.length && s !== JSON.stringify(sv)) up[k] = { v, t: Math.max(Date.now(), (j.data[k] ? j.data[k].t : 0) + 1) };
        });
        if (Object.keys(up).length) { const bd = JSON.stringify({ op: 'sync', token: A.token, data: up }); await fetch('/api/account', { method: 'POST', headers: { 'content-type': 'application/json' }, body: bd, keepalive: new Blob([bd]).size < 60000 }); }
      }
      set('dd-my-synct', JSON.stringify(mm));
      if (changed) redraws.forEach(f => { try { f(); } catch (e) {} });
    } catch (e) {} finally { syncing = false; if (again) { again = false; syncNow(); } }
  }
  // 안내 줄: 로그인했으면 '○○ 아이디로 로그인되어…', 아니면 '이 기기에만 저장 · 로그인하면…' 그대로
  const syncNote = () => document.querySelectorAll('.my-sync').forEach(p => {
    const t = p.querySelector('.my-sync-t'), A = acc(); if (!t) return;
    if (!t.dataset.off) t.dataset.off = t.innerHTML;
    if (A.token) { t.textContent = p.dataset.on.replace('{id}', A.id); } else t.innerHTML = t.dataset.off;
  });
  // 맨 위 '로그인' 단추 — 로그인했으면 '👤 아이디'
  const acctLink = () => { const a = document.getElementById('myAcctLink'); if (!a) return; const l = a.querySelector('.hl'); if (!l) return; if (!a.dataset.off) a.dataset.off = l.textContent; const A = acc(); l.textContent = ' ' + (A.token ? A.id : a.dataset.off.trim()); a.setAttribute('aria-label', A.token ? '👤 ' + A.id : a.dataset.off.trim()); };
  acctLink();
  syncNote(); syncNow();
  // 로그인 · 회원 가입 화면 (/my/account/) — 아이디·비밀번호, 한국어 도서관과 같은 회원 (운영자 요청 2026-12-17)
  const ar = document.getElementById('myAcctRoot');
  if (ar) {
    let U = {}; try { U = JSON.parse(ar.dataset.ui || '{}'); } catch (e) {}
    const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    const msg = (t, err) => '<div class="acct-msg' + (err ? ' err' : '') + '" role="' + (err ? 'alert' : 'status') + '">' + esc(t) + '</div>';
    // 서버의 한국어 안내를 미얀마어로 (모르는 것은 일반 안내 + 한국어 원문)
    const ERR = [['아이디 또는 비밀번호', 'err_login'], ['이미 있는 아이디', 'err_taken'], ['아이디는', 'err_id'], ['비밀번호는 8자', 'err_pw'], ['이메일 주소', 'err_email'], ['잠겼습니다', 'err_locked'], ['가입이 많아', 'err_busy']];
    const errOf = m => { const f = ERR.find(([k]) => String(m).includes(k)); return f ? U[f[1]] : U.acct_err + (m && /[가-힣]/.test(m) ? ' (' + m + ')' : ''); };
    const api = async (op, o = {}) => {
      const r = await fetch('/api/account', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ op, token: acc().token, ...o }) });
      let j = {}; try { j = await r.json(); } catch (e) {}
      if (j.relogin) { try { localStorage.removeItem('dd-acct'); localStorage.removeItem('dd-acct-id'); } catch (e) {} }
      if (!r.ok || j.error) throw new Error(j.error || '');
      return j;
    };
    const setAcc = j => { try { localStorage.setItem('dd-acct', j.token); localStorage.setItem('dd-acct-id', j.id); localStorage.removeItem('dd-synced'); } catch (e) {} };
    const F = (n, l, t, x) => '<label>' + esc(l) + '<input name="' + n + '" type="' + (t || 'text') + '" ' + (x || '') + '></label>';
    const form = (id, html, btn) => '<form id="' + id + '" class="acct-form">' + html + '<button class="btn pri" type="submit">' + esc(btn) + '</button><div class="out"></div></form>';
    const on = (id, fn) => { const f = document.getElementById(id); if (!f) return; f.onsubmit = async ev => { ev.preventDefault(); const o = Object.fromEntries(new FormData(f)), out = f.querySelector('.out'), b = f.querySelector('button[type=submit]'); b.disabled = true; out.innerHTML = ''; try { await fn(o, out); } catch (e) { out.innerHTML = msg(e.isMine ? e.message : errOf(e.message), true); } b.disabled = false; }; };
    const after = async () => { await syncNow(); acctLink(); syncNote(); draw(); };
    const IDH = 'autocomplete="username" required minlength="2" maxlength="20" autocapitalize="off" spellcheck="false" lang="en"', PWH = 'autocomplete="new-password" required minlength="8"';
    const draw = () => {
      const A = acc();
      if (A.token) {
        ar.innerHTML = '<div class="acct-card"><h2>👤 ' + esc(A.id) + '</h2><p>' + esc(U.acct_logged.replace('{id}', A.id)) + '</p><p class="btns"><button type="button" class="btn pri" id="maSync">' + esc(U.acct_sync_now) + '</button><button type="button" class="btn" id="maOut">' + esc(U.acct_logout) + '</button><a class="btn" href="/my/mynotes/">' + esc(U.my_notes) + ' →</a></p><div id="maOutMsg"></div><p class="small"><a href="/account/">' + esc(U.acct_more_ko) + ' ↗</a></p></div>';
        api('me').catch(() => { if (!acc().token) { acctLink(); syncNote(); draw(); } });
        document.getElementById('maSync').onclick = async () => { await syncNow(); document.getElementById('maOutMsg').innerHTML = msg(U.acct_synced); };
        document.getElementById('maOut').onclick = async () => { try { await api('logout'); } catch (e) {} try { localStorage.removeItem('dd-acct'); localStorage.removeItem('dd-acct-id'); } catch (e) {} acctLink(); syncNote(); draw(); const m = ar.querySelector('#maMsg'); if (m) m.innerHTML = msg(U.acct_logged_out); };
        return;
      }
      ar.innerHTML = '<div id="maMsg"></div>' +
        '<div class="mn-tabs" role="tablist"><button type="button" role="tab" data-at="in" aria-selected="true">' + esc(U.acct_do_login) + '</button><button type="button" role="tab" data-at="up" aria-selected="false">' + esc(U.acct_do_signup) + '</button></div><div id="maPane" role="tabpanel"></div>' +
        '<p class="small"><a href="/account/#find">' + esc(U.acct_find) + ' ↗</a></p>';
      const pane = t => {
        ar.querySelectorAll('[data-at]').forEach(b => b.setAttribute('aria-selected', String(b.dataset.at === t)));
        const P = document.getElementById('maPane');
        if (t === 'in') {
          P.innerHTML = form('maIn', F('id', U.acct_id, 'text', 'autocomplete="username" required autocapitalize="off" spellcheck="false" lang="en"') + F('pw', U.acct_pw, 'password', 'autocomplete="current-password" required'), U.acct_do_login);
          on('maIn', async o => { setAcc(await api('login', o)); await after(); });
        } else {
          P.innerHTML = '<p class="small">' + esc(U.acct_signup_note) + '</p>' + form('maUp', F('id', U.acct_id_rule, 'text', IDH) + F('pw', U.acct_pw_rule, 'password', PWH) + F('pw2', U.acct_pw2, 'password', PWH) + F('email', U.acct_email, 'email', 'autocomplete="email"'), U.acct_do_signup);
          on('maUp', async o => {
            if (o.pw !== o.pw2) { const e = new Error(U.acct_pw_mismatch); e.isMine = true; throw e; }
            const j = await api('signup', { id: o.id, pw: o.pw, email: o.email }); setAcc(j); syncNow(); acctLink(); syncNote();
            ar.innerHTML = '<div class="acct-card"><h2>' + esc(U.acct_done_signup) + '</h2><p>👤 ' + esc(j.id) + '</p><div class="acct-code"><b lang="en">' + esc(j.recovery) + '</b> <button type="button" class="btn" id="maCopy">' + esc(U.acct_copy) + '</button></div><p class="acct-warn">⚠ ' + esc(U.acct_code_warn) + '</p><p class="btns"><button type="button" class="btn pri" id="maDone">' + esc(U.acct_written) + '</button></p></div>';
            document.getElementById('maCopy').onclick = () => { try { navigator.clipboard.writeText(j.recovery); document.getElementById('maCopy').textContent = U.acct_copied; } catch (e) {} };
            document.getElementById('maDone').onclick = () => draw();
          });
        }
      };
      ar.querySelectorAll('[data-at]').forEach(b => b.onclick = () => pane(b.dataset.at));
      pane(location.hash === '#signup' ? 'up' : 'in');
    };
    draw();
  }
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState !== 'visible') lrFlush();
    if (!acc().token) return;
    if (document.visibilityState === 'visible') syncNow();
    else if (sTimer) { clearTimeout(sTimer); sTimer = null; syncNow(); }   // 떠날 때 남은 것을 바로 보냄
  });
  // 모으기 단추(☆ 문장 · ＋ 낱말) — 「경전으로 배우는 한국어」는 교재를 화면에서 다시 그리므로 누름은 문서 전체에서 받고, 다시 그린 뒤 colShow() (운영자 요청 2026-12-24)
  // 경전 과 화면 단추(.km-add)에는 출처가 없음 → 이 과 이름과 주소(#c=문장·낱말 — 내 서재에서 누르면 그 자리로)를 여기서 붙임
  const flatK = t => String(t || '').replace(/\s+/g, '');
  const colX = b => {
    const x = { my: b.dataset.my, ko: b.dataset.ko, src: b.dataset.src, url: b.dataset.url };
    if (!x.url) {
      let L = {}; try { L = JSON.parse(document.getElementById('main').dataset.lr || '{}'); } catch (e) {}
      const h = document.querySelector('.km-tmy');
      x.src = [L.t, String(L.p || '').split(' / ')[0] + '။ ' + (h ? h.textContent.trim() : L.s || '')].filter(Boolean).join(' · ');
      x.url = location.pathname.replace(/\/?$/, '/') + '#c=' + b.dataset.col + encodeURIComponent(flatK(x.ko).slice(0, 60));
    }
    return x;
  };
  const colShow = () => {
    const has = { s: new Set(colGet('s').map(colKey)), w: new Set(colGet('w').map(colKey)) };
    document.querySelectorAll('.tl-add').forEach(b => {
      const t = b.dataset.col, v = has[t].has(colKey(b.dataset)); b.setAttribute('aria-pressed', String(v));
      const g = t === 's' ? (v ? '★ ' : '☆ ') : v ? '✓' : '＋'; if (b.firstChild.nodeValue !== g) b.firstChild.nodeValue = g;
    });
  };
  colShow(); redraws.push(colShow);
  document.addEventListener('click', e => {
    const b = e.target.closest && e.target.closest('.tl-add'); if (!b) return;
    const t = b.dataset.col, k = colKey(b.dataset); let a = colGet(t);
    if (a.some(y => colKey(y) === k)) a = a.filter(y => colKey(y) !== k); else a.unshift({ ...colX(b), ts: Date.now() });
    colSet(t, a); colShow();
  });
  // 내 서재에서 경전 문장·낱말의 출처를 눌러 왔을 때: 그 문장·낱말 자리로 (교재·글꼴이 늦게 와도 4초 동안 자리를 맞춤, 직접 넘기면 그만)
  const colGo = () => {
    const m = location.hash.match(/^#c=([sw])(.+)$/); if (!m) return;
    let q = ''; try { q = decodeURIComponent(m[2]); } catch (e) { return; }
    let stop = false, at = 0, el = null; const t0 = Date.now();
    ['wheel', 'touchstart', 'pointerdown', 'keydown'].forEach(n => addEventListener(n, () => { stop = true; }, { passive: true, once: true }));
    const step = () => {
      if (stop || Date.now() - t0 > 15000 || (at && Date.now() - at > 4000)) return;
      const b = [...document.querySelectorAll('.km-add[data-col="' + m[1] + '"]')].filter(x => flatK(x.dataset.ko).slice(0, 60) === q), e = b.find(x => x.closest('.km-s')) || b[0];
      if (e) {
        const p = m[1] === 's' ? e.closest('.km-s, .km-st') : e.closest('.km-w, tr');
        if (p !== el) { el = p; at = Date.now(); p.classList.add('q-at'); setTimeout(() => p.classList.remove('q-at'), 6000); p.setAttribute('tabindex', '-1'); try { p.focus({ preventScroll: true }); } catch (x) {} }
        const r = p.getBoundingClientRect(), y = m[1] === 's' ? 90 : innerHeight / 3; if (Math.abs(r.top - y) > 3) scrollBy({ top: r.top - y, behavior: 'instant' });
      }
      setTimeout(step, 150);
    };
    step();
  };
  colGo(); addEventListener('hashchange', colGo);
  // 단락 목록의 장 접기 (.tl-ch): 주소 #c3 이면 그 장을 펼쳐 보이고, 펼쳐 둔 장은 이 창을 닫을 때까지 기억 — 단락을 보고 돌아와도 그대로 (운영자 요청 2026-12-24)
  const chs = [...document.querySelectorAll('.tl-ch')];
  if (chs.length) {
    const K = 'dd-my-tlch-' + location.pathname;
    try { const o = JSON.parse(sessionStorage.getItem(K) || '[]'); chs.forEach(d => { if (o.includes(d.id)) d.open = true; }); } catch (e) {}
    const chGo = () => { const d = chs.find(x => '#' + x.id === location.hash); if (d) { d.open = true; requestAnimationFrame(() => d.scrollIntoView({ block: 'start' })); } };
    chs.forEach(d => d.addEventListener('toggle', () => { try { sessionStorage.setItem(K, JSON.stringify(chs.filter(x => x.open).map(x => x.id))); } catch (e) {} }));
    chGo(); addEventListener('hashchange', chGo);
  }
  // 🔊 한국어 소리 — 기기에 든 한국어 음성으로 (운영자 요청 2026-12-19, 「법문집으로 배우는 한국어」). 음성 읽기를 못 하는 기기면 단추를 숨긴 채 둠
  // 소리가 나지 않으면(한국어 음성이 없는 기기) 까닭을 한 줄로 알림 (이용자 의견 2026-12-26)
  // 안내 창에 기기에 맞는 단추·설치 순서 (운영자 요청 2026-12-26 — 한국어 도서관 app.js voiceHelp 와 짝, 글은 미얀마어로만)
  const SAYEN = false;   // 영어 화면(en.js)에서만 true — 영어 원문도 읽음 (운영자 요청 2026-12-27)
  let sayN = 0, noVE = null;
  const noVoiceMsg = en => {
    if (!LRT.rd_novoice) return; if (noVE) noVE.remove(); document.querySelectorAll('.my-toast.on').forEach(x => x.classList.remove('on'));
    const ua = navigator.userAgent, has = speechSynthesis.getVoices().some(x => (en ? /^en/i : /^ko/i).test(x.lang)), W = t => en ? t.replace(/Korean/g, 'English') : t, back = document.activeElement;
    const os = /Android/i.test(ua) ? 'android' : /iPhone|iPad|iPod/i.test(ua) || (/Macintosh/i.test(ua) && navigator.maxTouchPoints > 1) ? 'ios' : /Windows/i.test(ua) ? 'win' : /Macintosh/i.test(ua) ? 'mac' : /CrOS/i.test(ua) ? '' : /Linux|X11/i.test(ua) ? 'linux' : '';
    const mk = (tag, cls, txt) => { const x = document.createElement(tag); if (cls) x.className = cls; if (txt) x.textContent = txt; return x; }, d = noVE = mk('div', 'my-nv'), bs = mk('div', 'btns');
    const btn = (k, f) => { const x = mk('button', 'btn', LRT[k]); x.type = 'button'; x.onclick = f; bs.append(x); };
    d.setAttribute('role', 'alert'); d.append(mk('p', '', W(has ? LRT.rd_nv_net : LRT.rd_novoice)), bs);
    if (!has && os === 'win') { if (!/Edg\//.test(ua)) btn('rd_nv_edge', () => { location.href = 'microsoft-edge:' + location.href; }); btn('rd_nv_set', () => { location.href = 'ms-settings:speech'; }); }
    btn('rd_nv_x', () => { d.remove(); noVE = null; if (back && back.focus) back.focus(); });
    if (!has && os) { const t = mk('details'), ol = mk('ol'); LRT['rd_nv_' + os].split('|').forEach(x => ol.append(mk('li', '', W(x)))); t.append(mk('summary', '', W(LRT.rd_nv_how) + ' (' + { win: 'Windows', android: 'Android', ios: 'iPhone · iPad', mac: 'Mac', linux: 'Linux' }[os] + ')'), ol); d.append(t); }
    document.body.append(d);
  };
  const sayKo = t => {
    const ss = window.speechSynthesis, my = ++sayN; ss.cancel(); const vs = ss.getVoices(), v = vs.find(x => /^ko/i.test(x.lang)); if (vs.length && !v) return noVoiceMsg();
    const u = new SpeechSynthesisUtterance(t), t0 = performance.now(); u.lang = 'ko-KR'; u.rate = 0.85; if (v) u.voice = v;
    u.onend = () => { if (my === sayN && performance.now() - t0 < 80) noVoiceMsg(); }; u.onerror = e => { if (my === sayN && !/^(canceled|interrupted)$/.test(e.error || '')) noVoiceMsg(); };
    ss.speak(u);
  };
  const says = document.querySelectorAll('.tl-say');
  if (says.length && 'speechSynthesis' in window) {
    says.forEach(b => { b.hidden = false; b.addEventListener('click', e => { e.preventDefault(); e.stopPropagation(); sayKo(b.dataset.say); }); });
  }
  // 「경전으로 배우는 한국어」 과 화면의 🔊 (kmbook.js .km-say) — 교재를 화면에서 다시 그려도 되게 문서 전체에서 받음 (운영자 요청 2026-12-20)
  if ('speechSynthesis' in window) {
    document.documentElement.classList.add('can-say');
    document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('.km-say'); if (!b) return; e.preventDefault(); e.stopPropagation(); sayKo(b.dataset.say.replace(/\n/g, ' ')); });
  }
  // ── 이어서 배우기 (운영자 요청 2026-12-24) ── 다섯 곳(법문집·경전으로 배우는 한국어, 한국어 강의·교재, 책 읽기) 화면의 <main data-lr> 가 교재·과 이름을 알려 줌.
  // 적는 때: 화면을 만진 뒤(넘기기·누르기·키) 1.2초, 또는 새로 연 화면에 5초 넘게 있을 때, 화면을 떠날 때. 주소 끝 ?r=1 로 열면 적어 둔 곳으로.
  const LM = document.getElementById('main'), LRT = (() => { try { return JSON.parse(LM.dataset.lrt || '{}'); } catch (e) { return {}; } })();
  const lrE = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const lrMd = n => String(n).replace(/[0-9]/g, d => '၀၁၂၃၄၅၆၇၈၉'[d]);
  const lrUrl = x => /^\/my\/[\w./-]+$/.test(x.u) ? (x.k === 'lecture' && x.i ? x.u + '#p=' + (+x.i) : x.u + '?r=1') : '/my/';
  const lrHtml = x => {
    const at = x.k === 'lecture' ? (x.i ? (LRT.lec_memo_pg || '').replace('{n}', lrMd(+x.i)) : '') : x.n ? (LRT.lr_sent || '').replace('{n}', lrMd(+x.n)) : '';
    return '<div class="mn-t lr-i">' + (x.c ? '<p class="mn-src">' + lrE(x.c) + '</p>' : '') + '<p class="lr-t">' + lrE(x.t) + (x.ko ? ' <span lang="ko" class="muted small">' + lrE(x.ko) + '</span>' : '') + '</p>' +
      '<p class="lr-s">' + lrE([[x.s, x.p ? '(' + x.p + ')' : ''].filter(Boolean).join(' '), at].filter(Boolean).join(' · ')) + ' <span class="mn-src">' + lrE(new Date(x.ts || 0).toLocaleDateString()) + '</span></p>' +
      '<p class="btns lr-b"><a class="btn pri" href="' + lrE(lrUrl(x)) + '">' + lrE(/^book-/.test(x.k) ? LRT.lr_read : LRT.lr_go) + ' ›</a></p></div>';
  };
  if (LM && LM.dataset.lrb) {   // 목록 화면 맨 위 칸 — 가장 나중에 배운 것 하나
    const box = document.createElement('div'); box.className = 'wrap lr-wrap';
    const drawB = () => { const x = posAll(LM.dataset.lrb)[0]; box.hidden = !x; box.innerHTML = x ? '<section class="lr-box" aria-label="' + lrE(LRT.lr_last) + '"><p class="lr-h">' + lrE(LRT.lr_last) + '</p>' + lrHtml(x) + '</section>' : ''; };
    const hero = LM.querySelector('.hero'), bh = LM.querySelector('.bk-head');
    if (hero) hero.after(box); else if (bh) { box.className = 'lr-wrap'; bh.after(box); } else LM.prepend(box);
    drawB(); redraws.push(drawB);
  }
  if (LM && LM.dataset.lr) {
    const LR = JSON.parse(LM.dataset.lr), kind = LR.k.split('-')[0], path = location.pathname.replace(/\/?$/, '/');
    const SEL = { talk: '.tl-sents > .tl-s', learn: '#kmLesson h2, #kmLesson .km-v, #kmLesson .km-s, #kmLesson .km-g, #kmLesson .km-st', tb: '.tb-body > *', book: '.chap .blk' }[kind];
    const els = () => SEL ? [...LM.querySelectorAll(SEL)] : [];
    const line = () => { const b = LM.querySelector('.rbar'); return (b ? Math.max(0, b.getBoundingClientRect().bottom) : 0) + 16; };
    const snip = el => (kind === 'learn' || kind === 'talk' ? (c => { c.querySelectorAll('button').forEach(b => b.remove()); return c; })(el.cloneNode(true)) : el).textContent.replace(/\s+/g, '').slice(0, 40);
    let touched = false, tm = null;
    const now = () => {   // 화면 맨 위(위 막대 아래) 줄을 지난 마지막 문장·문단
      if (kind === 'lecture') { const c = document.getElementById('lbCur'); return { i: c ? +c.textContent || 0 : 0 }; }
      const a = els(), y = line() + 8; let i = -1;
      a.forEach((el, j) => { const r = el.getBoundingClientRect(); if ((r.width || r.height) && r.top <= y) i = j; });
      return i < 0 ? { i: -1 } : { i, x: snip(a[i]), ...(kind === 'talk' ? { n: i + 1 } : {}) };
    };
    const save = () => {
      clearTimeout(tm); tm = null;
      if (kind === 'learn' && !els().length) return;   // 과 내용을 아직 못 받음
      const w = now(), old = posGet(LR.k); if (old && old.u === path && old.i === w.i && old.x === w.x) return;
      const h = kind === 'learn' ? LM.querySelector('.km-tmy') : null;
      posSet(LR.k, { ...LR, ...(h ? { s: h.textContent.trim() } : {}), u: path, ...w, ts: Date.now() });
    };
    const soon = () => { touched = true; clearTimeout(tm); tm = setTimeout(save, 1200); };
    ['wheel', 'touchstart', 'pointerdown', 'keydown'].forEach(e => addEventListener(e, soon, { passive: true }));
    addEventListener('scroll', () => { if (touched) soon(); }, { passive: true });
    lrFlush = () => { if (tm) save(); };
    // 새로 고침·브라우저가 되살린 옛 화면이 더 새 자리를 덮지 않게, 새로 찾아온 화면만 5초 뒤에 적음
    const nav = performance.getEntriesByType && performance.getEntriesByType('navigation')[0];
    if (!nav || nav.type === 'navigate') setTimeout(() => { if (!touched && document.visibilityState === 'visible') save(); }, 5000);
    if (/[?&]r=1\b/.test(location.search)) {
      const P = posGet(LR.k);
      try { history.replaceState(history.state, '', path + location.hash); } catch (e) {}
      if (P && P.u === path && P.i >= 0 && SEL) {
        const t0 = Date.now(); let el = null, ok = 0;
        // 교재가 고쳐져 순번이 밀렸으면 첫머리 글이 같은 가장 가까운 곳
        const find = () => { const a = els(), e = a[P.i]; if (!P.x || (e && snip(e) === P.x)) return e; return a.map((z, j) => [Math.abs(j - P.i), z]).filter(z => snip(z[1]) === P.x).sort((p, q) => p[0] - q[0]).map(z => z[1])[0] || e; };
        const step = () => {   // 글꼴·그림·과 내용이 늦게 와도 자리를 다시 맞춤, 직접 넘기면 그만
          if (touched || Date.now() - t0 > 15000) return;
          const e = find();
          if (e && e.getClientRects().length) {
            if (e !== el) {
              if (el) el.classList.remove('q-at');
              el = e; ok = Date.now(); e.classList.add('q-at'); setTimeout(() => e.classList.remove('q-at'), 6000);
              if (!e.hasAttribute('tabindex')) e.setAttribute('tabindex', '-1'); try { e.focus({ preventScroll: true }); } catch (x) {}
            }
            const d = e.getBoundingClientRect().top - line(); if (Math.abs(d) > 3) scrollBy({ top: d, behavior: 'instant' });
            if (Date.now() - ok > 4000) return;
          }
          setTimeout(step, 120);
        };
        step();
      }
    }
  }
  // ── 책 읽기: 밑줄 · 메모 · 책갈피 (운영자 요청 2026-12-24) ──
  // 밑줄 기록 {k, id 책, u 쪽 주소, l 말(my·ko·en), g [{i 문단 묶음 순번, x 묶음 첫머리 40자, t 글, n 묶음 안 몇 번째}], t 보일 글, m 메모, b 책 이름, s 장 이름, ts}
  // 글자(빈칸 빼고)로 찾아 '문단마다'·'문장마다' 두 보기에 모두 그음. 문단이 밀리면 첫머리(x)가 같은 묶음, 없으면 그 글이 든 가장 가까운 묶음
  if (LM && LM.dataset.lr && /"k":"book-/.test(LM.dataset.lr)) {
    const LR = JSON.parse(LM.dataset.lr), chap = LM.querySelector('.chap'), path = location.pathname.replace(/\/?$/, '/'), book = LR.k.slice(5);
    const blks = [...chap.querySelectorAll('.blk')], WS = /[\s\u200b\u2060\u00ad]/, flat = t => String(t || '').replace(/[\s\u200b\u2060\u00ad]+/g, '');
    const SKIP = '.opg,.fnl,.tr-l,.sr,button';
    const headOf = b => { const c = b.querySelector('.my'), k = c && [...c.querySelectorAll('p:not(.tr-l),h3')].map(e => e.textContent).join(''); return flat(k || (b.querySelector('.ko,.en') || b).textContent).slice(0, 40); };
    const heads = blks.map(headOf);
    const langOf = e => e.closest('.ko,.sk') ? 'ko' : e.closest('.en,.se') ? 'en' : 'my';
    // 한 묶음·한 보기·한 말의 글자 줄 [{n 글자 마디, i 자리}] (빈칸 빼고)
    const stream = (b, sent, l) => {
      const w = document.createTreeWalker(b, NodeFilter.SHOW_TEXT), at = []; let s = '', n;
      while ((n = w.nextNode())) {
        const p = n.parentElement; if (!!p.closest('.sents') !== sent || langOf(p) !== l || p.closest(SKIP)) continue;
        for (let i = 0; i < n.length; i++) if (!WS.test(n.data[i])) { s += n.data[i]; at.push([n, i]); }
      }
      return { s, at };
    };
    const nth = (s, t, n) => { let j = s.indexOf(t), a = j; while (j >= 0 && n-- > 0) { j = s.indexOf(t, j + 1); if (j >= 0) a = j; } return a; };
    const blkOf = (i, x, t, l) => {
      const has = b => !t || stream(b, false, l).s.includes(t);
      if (blks[i] && heads[i] === x && has(blks[i])) return blks[i];
      const near = f => blks.map((b, j) => [Math.abs(j - i), b, j]).filter(z => f(z[1], z[2])).sort((p, q) => p[0] - q[0]).map(z => z[1])[0];
      return near((b, j) => heads[j] === x && has(b)) || (t ? near(has) : null);
    };
    const wrap = (st, a, z, r) => {   // 글자 줄 a~z 를 <u> 로 — 마디마다
      const by = new Map(); for (let j = a; j < z; j++) { const [n, i] = st.at[j], q = by.get(n); if (q) q[1] = i + 1; else by.set(n, [i, i + 1]); }
      const L = [...by]; L.forEach(([n, [p, q]], j) => {
        const g = document.createRange(); g.setStart(n, p); g.setEnd(n, q);
        const u = document.createElement('u'); u.className = 'my-ul' + (r.m && j === L.length - 1 ? ' has-m' : ''); u.dataset.ul = r.k; u.title = LRT.ul_open; if (!j) { u.tabIndex = 0; u.setAttribute('role', 'button'); } g.surroundContents(u);
      });
    };
    const mark = r => (r.g || []).forEach(g => {
      const b = blkOf(g.i, g.x, g.t, r.l); if (!b) return;
      [false, true].forEach(sent => {
        if (sent && !b.querySelector('.sents')) return;
        let st = stream(b, sent, r.l), p = nth(st.s, g.t, g.n || 0);
        if (p >= 0) { wrap(st, p, p + g.t.length, r); return; }
        // '문장마다'에서 문장 차례가 달라 이어지지 않으면 문장 조각마다 (다른 보기에서 문장 중간까지 고른 것도)
        g.t.split(/(?<=[.?!။”"])/).filter(t => t.length > 3).forEach(t => { st = stream(b, sent, r.l); const q = st.s.indexOf(t); if (q >= 0) wrap(st, q, q + t.length, r); });
      });
    });
    const drawU = () => {
      chap.querySelectorAll('u.my-ul').forEach(u => { const p = u.parentNode; u.replaceWith(...u.childNodes); p.normalize(); });
      markGet('my-ul').filter(r => r.id === book && r.u === path).forEach(mark);
    };
    // 알림 한 줄 (내 서재로 가는 링크)
    const H = document.documentElement, toastE = document.createElement('div'); toastE.className = 'my-toast'; toastE.setAttribute('role', 'status'); H.append(toastE);
    let tT = null; const toast = (t, link) => { toastE.innerHTML = lrE(t) + (link ? ' <a href="/my/mynotes/#' + link + '">' + lrE(LRT.my_notes) + ' ›</a>' : ''); toastE.classList.add('on'); clearTimeout(tT); tT = setTimeout(() => toastE.classList.remove('on'), 4000); };
    // 출처 — 책 · 장 · 원서 쪽, 그 문단으로 가는 주소 (운영자 요청 2026-12-24)
    const srcOf = r => {
      const b = r.g && r.g[0] ? blkOf(r.g[0].i, r.g[0].x, r.g[0].t, r.l) : null, i = b ? blks.indexOf(b) : -1, pg = b && b.dataset.pg;
      const url = 'https://dhammadana.kr' + path + (i >= 0 ? '#b=' + i : ''), src = [LR.t + (r.l === 'ko' && LR.ko ? ' (' + LR.ko + ')' : ''), LR.s, pg ? LRT.orig_page.replace('{n}', pg) : ''].filter(Boolean).join(' · ');
      return { url, q: '“' + r.t + '” — ' + src, all: '“' + r.t + '” — ' + src + ' (' + url + ')' };
    };
    const copyS = (src, ok) => {
      const old = () => { const a = document.createElement('textarea'); a.value = src; a.style.cssText = 'position:fixed;opacity:0'; document.body.append(a); a.select(); try { document.execCommand('copy'); ok(); } catch (e) {} a.remove(); };
      if (navigator.clipboard) navigator.clipboard.writeText(src).then(ok, old); else old(); };
    const copyT = r => copyS(srcOf(r).all, () => toast(LRT.ul_copied));
    // 공유 창 — 미얀마에서 많이 쓰는 앱. 페이스북은 주소만 받으므로 글은 복사해 두고 알림
    const shd = document.createElement('dialog'); shd.className = 'my-dlg my-shd'; shd.setAttribute('aria-labelledby', 'myShdH');
    shd.innerHTML = '<form method="dialog"><h2 id="myShdH">' + lrE(LRT.rd_share) + '</h2><blockquote></blockquote><p class="mn-src"></p><p class="btns">' + (navigator.share ? '<button type="button" class="btn pri" data-s="app">' + lrE(LRT.rd_share_app) + '</button>' : '') + '<a class="btn" data-s="fb" target="_blank" rel="noopener">Facebook</a><a class="btn" data-s="vb">Viber</a><a class="btn" data-s="tg" target="_blank" rel="noopener">Telegram</a><a class="btn" data-s="ml">' + lrE(LRT.rd_mail) + '</a><button type="button" class="btn" data-s="cp">' + lrE(LRT.ul_copy) + '</button><button type="submit" class="btn">' + lrE(LRT.ul_close) + '</button></p></form>'; H.append(shd);
    let shX = null;
    const share = r => {
      shX = srcOf(r); const u = encodeURIComponent, q = shd.querySelector('blockquote'), A = k => shd.querySelector('[data-s="' + k + '"]'); q.textContent = r.t; q.lang = r.l; shd.querySelector('.mn-src').textContent = shX.q.slice(r.t.length + 5);
      A('fb').href = 'https://www.facebook.com/sharer/sharer.php?u=' + u(shX.url); A('vb').href = 'viber://forward?text=' + u(shX.q + '\n' + shX.url); A('tg').href = 'https://t.me/share/url?url=' + u(shX.url) + '&text=' + u(shX.q); A('ml').href = 'mailto:?subject=' + u(LR.t) + '&body=' + u(shX.q + '\n\n' + shX.url);
      if (shd.showModal) shd.showModal(); else shd.setAttribute('open', '');
    };
    shd.addEventListener('click', e => {
      const b = e.target.closest('[data-s]'), k = b && b.dataset.s, shut = () => { if (shd.close) shd.close(); else shd.removeAttribute('open'); };
      if (e.target === shd) return shut(); if (!k) return;
      if (k === 'fb') copyS(shX.all, () => toast(LRT.rd_share_paste)); if (k === 'cp') copyS(shX.all, () => toast(LRT.ul_copied));
      if (k === 'app') navigator.share({ text: shX.q, url: shX.url }).catch(() => {});
      setTimeout(shut, 50);
    });
    // 글을 고르면 뜨는 작은 창
    const pop = document.createElement('div'); pop.className = 'my-pop'; pop.setAttribute('role', 'toolbar'); pop.setAttribute('aria-label', LRT.ul_h); pop.hidden = true;
    const hear = {};   // 여기부터 듣기 — t 기기 음성, a 오디오북 (아래에서 채움, 운영자 요청 2026-12-25: 문장마다 두던 🔊 단추 대신)
    pop.innerHTML = '<button type="button" data-p="t">🔊 ' + lrE(LRT.rd_from) + '</button><button type="button" data-p="a">🎧 ' + lrE(LRT.rd_from_au) + '</button><button type="button" data-p="y" hidden>🔊 ' + lrE(LRT.rd_from_my || '') + '</button><button type="button" data-p="u">' + lrE(LRT.ul_do) + '</button><button type="button" data-p="m">' + lrE(LRT.ul_note) + '</button><button type="button" data-p="c">' + lrE(LRT.ul_copy) + '</button><button type="button" data-p="s">' + lrE(LRT.rd_share) + '</button>'; H.append(pop);
    let sel = null, hold = 0, sT = null;
    const COMB = /[\u102b-\u103e\u1056-\u1059\u105e-\u1060\u1062-\u1064\u1067-\u106d\u1071-\u1074\u1082-\u108d\u109a-\u109d\u0300-\u036f]/;
    const pick = () => {   // 고른 곳 → 처음 고른 말의 글만, 문단 묶음마다
      const S = getSelection(); if (!S || S.isCollapsed || !S.rangeCount) return null;
      const R = S.getRangeAt(0); if (!chap.contains(R.commonAncestorContainer) && !R.intersectsNode(chap)) return null;
      const seen = new Map(); let l = null, sent = null, k = null, k1 = null, y = null;   // k = 고른 글 가운데 처음 나오는 한국어 자리 (미얀마어부터 골랐어도)
      const w = document.createTreeWalker(chap, NodeFilter.SHOW_TEXT); let n;
      while ((n = w.nextNode())) {
        if (!R.intersectsNode(n)) continue;
        const p = n.parentElement, b = p.closest('.blk'); if (!b || p.closest(SKIP) || !p.getClientRects().length) continue;
        let a = n === R.startContainer ? R.startOffset : 0, z = n === R.endContainer ? R.endOffset : n.length; while (a < z && WS.test(n.data[a])) a++; while (z > a && WS.test(n.data[z - 1])) z--; if (z <= a) continue;
        const L = langOf(p); if (!k && L === 'ko' && /[가-힣]/.test(p.closest('p,td,.sk')?.textContent || '')) k = [n, a]; if (!k1) k1 = [n, a]; if (!y && L === 'my') y = [n, a]; if (l == null) { l = L; sent = !!p.closest('.sents'); } if (L !== l) continue;
        const q = seen.get(b); if (q) q.end = [n, z]; else seen.set(b, { start: [n, a], end: [n, z], sent: !!p.closest('.sents') });
      }
      if (!seen.size) return null;
      const g = [], text = [];
      seen.forEach((q, b) => {
        const st = stream(b, q.sent, l);
        let a = st.at.findIndex(([n, i]) => n === q.start[0] && i >= q.start[1]), z = st.at.length;
        while (z > 0 && !(st.at[z - 1][0] === q.end[0] && st.at[z - 1][1] < q.end[1])) z--;
        if (a < 0 || z <= a) return;
        // 미얀마 글자 한 덩어리 가운데에서 끊기지 않게
        while (a > 0 && (COMB.test(st.s[a]) || st.s[a - 1] === '\u1039')) a--;
        while (z < st.s.length && (COMB.test(st.s[z]) || st.s[z - 1] === '\u1039')) z++;
        const t = st.s.slice(a, z); let c = 0, j = st.s.indexOf(t); while (j >= 0 && j < a) { c++; j = st.s.indexOf(t, j + 1); }
        const i = blks.indexOf(b); g.push({ i, x: heads[i], t, ...(c ? { n: c } : {}) });
        // 보일 글: 빈칸을 살려서 (문단·문장이 바뀌면 한 칸)
        let o = ''; for (let k = a; k < z; k++) { const [n, i2] = st.at[k], pv = k > a && st.at[k - 1]; if (pv && (pv[0] === n ? WS.test(n.data[i2 - 1]) && i2 - pv[1] > 1 && /\s/.test(n.data.slice(pv[1] + 1, i2)) : /\s$/.test(pv[0].data) && pv[1] < pv[0].length - 1 || /^\s/.test(n.data) || pv[0].parentElement.closest('p,h3') !== n.parentElement.closest('p,h3') || (n.previousSibling && n.previousSibling.nodeName === 'BR'))) o += ' '; o += n.data[i2]; }
        text.push(o);
      });
      return g.length ? { l, g, k, k1, y, t: text.join(' '), r: R.getBoundingClientRect() } : null;
    };
    const touch = matchMedia('(pointer: coarse)').matches;
    const onSel = () => {
      const p = pick(); if (!p) { if (Date.now() > hold) { pop.hidden = true; sel = null; } return; }
      sel = p; ['t', 'a'].forEach(x => { pop.querySelector('[data-p="' + x + '"]').hidden = !((SAYEN && x === 't' ? p.k1 : p.k) && hear[x]); }); pop.querySelector('[data-p="y"]').hidden = !(p.y && hear.y); pop.hidden = false;
      const pw = pop.offsetWidth, ph = pop.offsetHeight, r = p.r; let y = touch ? r.bottom + 14 : r.top - ph - 8;   // 휴대폰은 위에 기기 복사 메뉴가 뜨므로 아래에
      if (y < 60) y = r.bottom + 14; if (y > innerHeight - ph - 12) y = Math.max(60, Math.min(r.top - ph - 50, innerHeight - ph - 12));
      pop.style.left = Math.max(8, Math.min(innerWidth - pw - 8, r.left + r.width / 2 - pw / 2)) + 'px'; pop.style.top = y + 'px';
    };
    document.addEventListener('selectionchange', () => { clearTimeout(sT); sT = setTimeout(onSel, touch ? 350 : 120); });
    pop.addEventListener('pointerdown', e => { hold = Date.now() + 900; e.preventDefault(); }); pop.addEventListener('mousedown', e => e.preventDefault());
    addEventListener('scroll', () => { if (!pop.hidden && sel) { clearTimeout(sT); sT = setTimeout(onSel, 150); } }, { passive: true });
    pop.addEventListener('click', e => {
      const b = e.target.closest('[data-p]'), p = sel; if (!b || !p) return; hold = 0; pop.hidden = true; sel = null;
      try { getSelection().removeAllRanges(); } catch (x) {}
      if (hear[b.dataset.p]) { hear[b.dataset.p](...(b.dataset.p === 'y' ? p.y : SAYEN && b.dataset.p === 't' ? p.k1 : p.k)); return; }
      if (b.dataset.p === 'c') { copyT(p); return; }
      if (b.dataset.p === 's') { share(p); return; }
      const r = { k: Date.now().toString(36) + Math.random().toString(36).slice(2, 6), id: book, u: path, l: p.l, g: p.g, t: p.t, m: '', b: LR.t, s: LR.s, ts: Date.now() };
      markPut('my-ul', r); drawU(); if (b.dataset.p === 'm') openU(r.k); else toast(LRT.ul_done, 'u');
    });
    // 밑줄을 누르면: 메모 적기 · 복사 · 지우기
    const dlg = document.createElement('dialog'); dlg.className = 'my-dlg'; dlg.setAttribute('aria-labelledby', 'myDlgH');
    dlg.innerHTML = '<form method="dialog"><h2 id="myDlgH">' + lrE(LRT.ul_h) + '</h2><blockquote></blockquote><label>' + lrE(LRT.ul_memo) + '<textarea rows="4"></textarea></label><p class="btns"><button type="button" class="btn pri" data-d="s">' + lrE(LRT.ul_save) + '</button><button type="button" class="btn" data-d="c">' + lrE(LRT.ul_copy) + '</button><button type="button" class="btn" data-d="h">' + lrE(LRT.rd_share) + '</button><button type="button" class="btn" data-d="x">' + lrE(LRT.ul_del) + '</button><button type="submit" class="btn">' + lrE(LRT.ul_close) + '</button></p></form>'; H.append(dlg);
    let cur = null; const TA = dlg.querySelector('textarea');
    const openU = k => { cur = markGet('my-ul').find(x => x.k === k); if (!cur) return; const q = dlg.querySelector('blockquote'); q.textContent = cur.t; q.lang = cur.l; TA.value = cur.m || ''; if (dlg.showModal) dlg.showModal(); else dlg.setAttribute('open', ''); TA.focus(); };
    const closeU = () => { if (dlg.close) dlg.close(); else dlg.removeAttribute('open'); };
    dlg.addEventListener('click', e => {
      if (e.target === dlg) { if (TA.value.trim() === (cur.m || '')) closeU(); return; }
      const b = e.target.closest('[data-d]'); if (!b || !cur) return;
      if (b.dataset.d === 'c') { closeU(); copyT(cur); return; }
      if (b.dataset.d === 'h') { closeU(); share(cur); return; }
      if (b.dataset.d === 's') { markPut('my-ul', { ...cur, m: TA.value.trim(), ts: Date.now() }); toast(LRT.ul_saved, 'u'); } else { markDel('my-ul', cur.k); toast(LRT.ul_deld); }
      closeU(); drawU();
    });
    chap.addEventListener('click', e => { const u = e.target.closest('u.my-ul'); if (u && getSelection().isCollapsed) { e.preventDefault(); openU(u.dataset.ul); } });
    chap.addEventListener('keydown', e => { const u = e.target.closest('u.my-ul'); if (u && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); openU(u.dataset.ul); } });
    // 책갈피 — 위쪽 막대 단추: 화면 맨 위에 보이는 문단 묶음에 꽂고, 그 자리에서 다시 누르면 뺌
    const bb = document.getElementById('bmBtn');
    const topB = () => { const y = (LM.querySelector('.rbar').getBoundingClientRect().bottom || 0) + 24; let i = 0; blks.forEach((b, j) => { const r = b.getBoundingClientRect(); if ((r.width || r.height) && r.top <= y) i = j; }); return i; };
    const bms = () => markGet('my-bm').filter(x => x.id === book && x.u === path);
    let bmE = new Map();
    const bmBtnDraw = () => { const v = bmE.has(blks[topB()]); if (bb.getAttribute('aria-pressed') !== String(v)) bb.setAttribute('aria-pressed', String(v)); };
    const drawB = () => { blks.forEach(b => b.classList.remove('has-bm')); bmE = new Map(); bms().forEach(x => { const b = blkOf(x.i, x.x); if (b) { b.classList.add('has-bm'); bmE.set(b, x.k); } }); bmBtnDraw(); };
    bb.addEventListener('click', () => {
      const i = topB(), b = blks[i], k = bmE.get(b); if (!b) return;
      if (k) { markDel('my-bm', k); toast(LRT.bm_deld); }
      else { const e = [...b.querySelectorAll('.my p:not(.tr-l),.my h3')].find(p => flat(p.textContent)) || b.querySelector('.ko,.en') || b, t = [...e.childNodes].map(n => n.nodeType === 1 && n.matches(SKIP) ? '' : n.nodeName === 'BR' ? ' ' : n.textContent).join('').trim();
        markPut('my-bm', { k: Date.now().toString(36) + Math.random().toString(36).slice(2, 6), id: book, u: path, i, x: heads[i], t: t.length > 110 ? t.slice(0, 110).replace(/[\u1000-\u109f]*$/, m => m.length > 60 ? m : '') + '…' : t, l: langOf(e), b: LR.t, s: LR.s, ts: Date.now() }); toast(LRT.bm_done, 'b'); }
      drawB();
    });
    let bT = null; addEventListener('scroll', () => { if (!bT) bT = setTimeout(() => { bT = null; bmBtnDraw(); }, 200); }, { passive: true });
    drawU(); drawB(); redraws.push(() => { if (!dlg.open && pop.hidden) { drawU(); drawB(); } });
    document.querySelectorAll('[data-vm]').forEach(b => b.addEventListener('click', bmBtnDraw));
    // 내 서재에서 온 주소 #ul=<열쇠> · #bm=<열쇠> → 그 자리로 (글꼴이 늦게 와도 4초 동안 자리를 맞춤, 직접 넘기면 그만)
    const goM = () => {
      const m = location.hash.match(/^#(ul|bm)=(\w+)$/); if (!m) return;
      const r = markGet('my-' + m[1]).find(x => x.k === m[2]); if (!r) return;
      ['ko', 'en'].forEach(l => { const c = document.getElementById(l === 'ko' ? 'showKo' : 'showEn'); if (r.l === l && m[1] === 'ul' && c && !c.checked) c.click(); });
      const vis = e => e && e.getClientRects().length, t0 = Date.now(); let stop = false, el = null;
      const find = () => m[1] === 'bm' ? blkOf(r.i, r.x) : [...chap.querySelectorAll('u.my-ul[data-ul="' + r.k + '"]')].find(vis) || blkOf(r.g[0].i, r.g[0].x);
      ['wheel', 'touchstart', 'pointerdown', 'keydown'].forEach(n => addEventListener(n, () => { stop = true; }, { passive: true, once: true }));
      const step = () => {
        if (stop || Date.now() - t0 > 4000) return; const e = find();
        if (!e) { toast(LRT.ul_lost); return; }
        if (e !== el) { el = e; const o = m[1] === 'bm' ? e : e.closest('.srow,p,h3') || e; o.classList.add('q-at'); setTimeout(() => o.classList.remove('q-at'), 6000); if (m[1] === 'bm') e.setAttribute('tabindex', '-1'); try { e.focus({ preventScroll: true }); } catch (x) {} }
        const y = m[1] === 'bm' ? LM.querySelector('.rbar').getBoundingClientRect().bottom + 14 : innerHeight / 3, d = e.getBoundingClientRect().top - y; if (Math.abs(d) > 3) scrollBy({ top: d, behavior: 'instant' });
        setTimeout(step, 120);
      };
      step();
    };
    goM(); addEventListener('hashchange', goM);
    // ── 읽기 화면 창: 목차 · 이 책에서 찾기(쪽 번호로 가기) · 글자와 간격 · 한국어 오디오북 (운영자 요청 2026-12-24) ──
    const rd = document.getElementById('rdBar'), bar = LM.querySelector('.rbar'), chNo = +path.split('/')[4], bookU = '/my/read/' + book + '/';
    const jget = {}, getJ = k => jget[k] || (jget[k] = fetch('/my/data/' + (k === 'en' ? 'en.json' : book + '.' + k + '.json') + '?v=' + rd.dataset.v).then(r => { if (!r.ok) throw 0; return r.json(); }).catch(e => { delete jget[k]; throw e; }));
    const visE = e => !!(e && e.getClientRects().length);
    // 문단 묶음 i (그 안 h 번째 제목)로 — 글꼴이 늦게 와도 3초 동안 자리를 맞춤, 직접 넘기면 그만
    const goBlk = (i, h, k) => {   // k: 묶음 안 k 번째 원서 문단(쪽 번호로 갈 때)
      const b = blks[i]; if (!b) return;
      if (!visE(b)) ['showKo', 'showEn'].forEach(c => { const x = document.getElementById(c); if (!visE(b) && x && !x.checked) x.click(); });   // 숨긴 번역만 있는 묶음
      let e = b; if (h != null) { const f = [...b.querySelectorAll('.my h3')][h], t = f && flat(f.textContent); e = [...b.querySelectorAll('h3')].find(x => visE(x) && flat(x.textContent) === t) || b; }
      if (k) { const f = [...b.querySelectorAll('.my > p, .my > h3')][k], t = f && flat(f.textContent).slice(0, 24); e = visE(f) ? f : (t && [...b.querySelectorAll('.sents .sm, .sents h3')].find(x => flat(x.textContent).startsWith(t))) || b; }
      const t0 = Date.now(); let stop = false; e.classList.add('q-at'); setTimeout(() => e.classList.remove('q-at'), 6000);
      e.setAttribute('tabindex', '-1'); try { e.focus({ preventScroll: true }); } catch (x) {}
      setTimeout(() => ['wheel', 'touchstart', 'pointerdown', 'keydown'].forEach(n => addEventListener(n, () => { stop = true; }, { passive: true, once: true })), 0);
      const step = () => { if (stop || Date.now() - t0 > 3000) return; const d = e.getBoundingClientRect().top - bar.getBoundingClientRect().bottom - 14; if (Math.abs(d) > 3) scrollBy({ top: d, behavior: 'instant' }); setTimeout(step, 120); };
      step();
    };
    const goTo = (c, i, h, k) => { if (c + 1 === chNo) { rpShut(false); goBlk(i, h, k); } else location.href = bookU + (c + 1) + '/#b=' + i + (h ? '.' + h : k ? 'p' + k : ''); };
    const goB = () => { const m = location.hash.match(/^#b=(\d+)(?:([.p])(\d+))?$/); if (m) goBlk(+m[1], m[2] === '.' ? +m[3] : m[2] ? null : visE(blks[+m[1]] && blks[+m[1]].querySelector('h3')) ? 0 : null, m[2] === 'p' ? +m[3] : 0); };
    goB(); addEventListener('hashchange', goB);
    // 창 하나씩만 열림 — 위 막대 바로 아래
    const RP = {}, LAB = { toc: LRT.contents, find: LRT.rd_find, set: LRT.rd_set, au: LRT.rd_au }; let open = '';
    const mkP = (k, h) => { const d = document.createElement('section'); d.className = 'rp rp-' + k; d.id = 'rp-' + k; d.hidden = true; d.setAttribute('role', 'dialog'); d.setAttribute('aria-labelledby', 'rpH-' + k); d.innerHTML = '<div class="rp-h"><h2 id="rpH-' + k + '" tabindex="-1">' + lrE(LAB[k]) + '</h2><button type="button" class="rp-x" aria-label="' + lrE(LRT.ul_close) + '">✕</button></div><div class="rp-b">' + h + '</div>'; bar.append(d); return (RP[k] = d); };
    const btnOf = k => rd.querySelector('[data-rp="' + k + '"]');
    const rpShut = back => { if (!open) return; const k = open; open = ''; RP[k].hidden = true; btnOf(k).setAttribute('aria-expanded', 'false'); if (back) btnOf(k).focus({ preventScroll: true }); };
    const fit = () => { if (!open) return; const r = bar.getBoundingClientRect(), z = bar.offsetHeight ? r.height / bar.offsetHeight : 1; RP[open].style.maxHeight = Math.max(200, (innerHeight - r.bottom - 10) / z) + 'px'; };
    addEventListener('resize', fit);
    const rpOpen = k => {
      if (open === k) return rpShut(true); rpShut(false); if (!RP[k]) INIT[k]();
      const top = bar.getBoundingClientRect().top; if (top > 0) scrollBy({ top, behavior: 'instant' });   // 막대를 화면 맨 위에 붙여 창 자리를 넓힘
      open = k; RP[k].hidden = false; btnOf(k).setAttribute('aria-expanded', 'true'); fit(); (k === 'find' ? RP[k].querySelector('input') : RP[k].querySelector('h2')).focus({ preventScroll: true }); if (SHOW[k]) SHOW[k]();
    };
    rd.addEventListener('click', e => { const b = e.target.closest('[data-rp]'); if (b) rpOpen(b.dataset.rp); });
    bar.addEventListener('click', e => { if (e.target.closest('.rp-x')) rpShut(true); });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && open && !document.querySelector('dialog[open]')) rpShut(true); });
    document.addEventListener('pointerdown', e => { if (open && !bar.contains(e.target)) rpShut(false); });
    const INIT = {}, SHOW = {}, failP = '<p class="muted">' + lrE(LRT.search_fail) + '</p>', waitP = '<p class="muted">' + lrE(LRT.search_loading) + '</p>';
    // 목차 — 장마다 접기, 지금 장은 펼침, 지금 읽는 제목 표시
    INIT.toc = () => mkP('toc', waitP);
    SHOW.toc = () => {
      const box = RP.toc.querySelector('.rp-b');
      const cur = () => { const i = topB(); box.querySelectorAll('.on').forEach(x => { x.classList.remove('on'); x.removeAttribute('aria-current'); }); const a = [...box.querySelectorAll('[data-c="' + (chNo - 1) + '"][data-b]')].filter(x => +x.dataset.b <= i).pop() || box.querySelector('.tc-l[data-c="' + (chNo - 1) + '"]'); if (a) { a.classList.add('on'); a.setAttribute('aria-current', 'true'); const d = a.closest('details'); if (d) d.open = true; box.parentNode.scrollTop = Math.max(0, a.getBoundingClientRect().top - box.getBoundingClientRect().top - 90); } };
      if (box.dataset.ok) return cur();
      getJ('toc').then(T => {
        box.innerHTML = '<ol class="tc">' + T.ch.map((c, i) => {
          const H = T.h.filter(x => x[0] === i), nm = '<span class="tn">' + lrMd(i + 1) + '</span><span class="tt">' + lrE(c[0]) + (c[1] && c[1] !== c[0] ? '<small lang="ko">' + lrE(c[1]) + '</small>' : '') + '</span>', a = '<a class="tc-l" data-c="' + i + '" href="' + bookU + (i + 1) + '/">' + nm + '</a>';
          return '<li' + (i + 1 === chNo ? ' class="now"' : '') + '>' + (H.length ? '<details' + (i + 1 === chNo ? ' open' : '') + '><summary aria-label="' + lrE(c[0]) + ' (' + H.length + ')"></summary><ul>' + H.map(x => '<li><a href="' + bookU + (i + 1) + '/#b=' + x[1] + (x[2] ? '.' + x[2] : '') + '" data-c="' + i + '" data-b="' + x[1] + '" data-h="' + x[2] + '">' + lrE(x[3]) + (x[4] ? '<small lang="ko">' + lrE(x[4]) + '</small>' : '') + '</a></li>').join('') + '</ul></details>' : '') + a + '</li>';
        }).join('') + '</ol>'; box.dataset.ok = '1'; cur();
      }, () => { box.innerHTML = failP; });
      if (!box.dataset.ev) { box.dataset.ev = '1'; box.addEventListener('click', e => {
        const a = e.target.closest('a[data-c]'); if (!a || e.ctrlKey || e.metaKey || e.shiftKey) return;
        if (+a.dataset.c + 1 === chNo) { e.preventDefault(); if (a.dataset.b != null) goTo(+a.dataset.c, +a.dataset.b, +a.dataset.h); else { rpShut(false); scrollTo({ top: scrollY + chap.getBoundingClientRect().top - bar.offsetHeight, behavior: 'instant' }); } }
      }); }
    };
    // 이 책에서 찾기 — 낱말(미얀마어·한국어·영어·로마자 빠알리), 숫자면 원서 쪽으로 가기
    INIT.find = () => {
      const p = mkP('find', '<form role="search" class="rf"><input type="search" enterkeyhint="search" autocomplete="off" aria-label="' + lrE(LRT.rd_find_ph) + '" placeholder="' + lrE(LRT.rd_find_ph) + '"><button type="submit" class="btn pri">' + lrE(LRT.search_btn) + '</button></form><div class="rf-pg"></div><p class="rf-n muted" role="status"></p><div class="rf-r"></div>');
      const inp = p.querySelector('input'), P = p.querySelector('.rf-pg'), N = p.querySelector('.rf-n'), R = p.querySelector('.rf-r'); let D = null, T = null, tm = null, res = [], lim = 60, mk = [];
      const load = () => D ? Promise.resolve() : Promise.all([getJ('text'), getJ('toc'), getJ('en').catch(() => ({}))]).then(([x, t, en]) => { Object.assign(EN, en); T = t; D = x.map(r => { const n = NZ(r[3]); return [r, n, CP(n), null]; }); });
      const pgName = s => { const m = String(s).match(/^(\d+)권\s*(.*)$/); return LRT.orig_page.replace('{n}', lrMd(m ? 'အတွဲ ' + m[1] + ' — ' + m[2] : s)); };
      const pages = q => {   // '74' · '၇၄' · '74쪽' · 'p.74' → [[보일 이름, 장, 묶음]] 권·책이 여럿이면 여럿
        const m = q.trim().match(/^(?:p\.?|page|စာမျက်နှာ)?\s*([0-9၀-၉]{1,4})\s*(?:쪽|페이지|page)?$/i); if (!m) return null;
        const n = +m[1].replace(/[၀-၉]/g, d => '၀၁၂၃၄၅၆၇၈၉'.indexOf(d)), by = new Map();
        T.pg.forEach(x => { const k = String(x[0]).match(/^(.*?)(\d+)$/); if (!k) return; const a = by.get(k[1]) || []; a.push([+k[2], x]); by.set(k[1], a); });
        const out = []; by.forEach((a, pre) => { const hit = a.find(z => z[0] === n); if (hit) { out.push([pgName(hit[1][0]), hit[1][1], hit[1][2], hit[1][3]]); return; }
          const lo = a.filter(z => z[0] < n).pop(); if (lo && a.some(z => z[0] > n)) out.push([pgName(pre + n), lo[1][1], lo[1][2], lo[1][3]]); });   // 앞쪽에서 시작한 문단이 그 쪽을 다 채운 곳
        return out;
      };
      const find = q => {
        const qn = NZ(q), qc = CP(qn), toks = qn.split(' ').filter(Boolean); if (!qc) return [[], []];
        const rg = romGroups(q), forms = [], out = [];
        D.forEach(d => {
          const [r, ln, lc] = d; let s = hasQ(ln, qn) || hasQ(lc, qc) || (toks.length > 1 && toks.every(t => hasQ(ln, t))), hl = q.trim();
          if (!s && rg && r[2] === 0) { const C = d[3] || (d[3] = (c => [c, c.toLowerCase(), FOLD(c.toLowerCase())])(myRom(r[3].normalize('NFC')))); if (rg.G.every(g => romHit(C[0], C[1], C[2], g))) { const f = romForms(r[3], rg.G.flat()); if (f.length) { s = true; hl = f[0]; f.forEach(x => { if (!forms.includes(x)) forms.push(x); }); } } }
          if (s) out.push([r, hl]);
        });
        return [out, [...new Set([q.trim(), ...toks, ...forms])].filter(Boolean).sort((a, b) => b.length - a.length)];
      };
      const row = ([r, hl], i) => {
        const re = tokRe(mk), m = re && re.exec(r[3]), at = m ? Math.max(0, m.index - 40) : 0; let t = r[3].slice(at, at + 150); if (at) t = '…' + t.replace(/^[\u102b-\u103e]+/, ''); if (at + 150 < r[3].length) t += '…';
        return '<li><a data-i="' + i + '" lang="' + ['my', 'ko', 'en'][r[2]] + '" href="' + bookU + (r[0] + 1) + '/?hl=' + encodeURIComponent(hl) + '&amp;at=' + encodeURIComponent(r[3].slice(0, 40)) + '&amp;b=' + r[1] + '">' + markIn(t, mk) + '</a></li>';
      };
      const draw = () => {
        let c = -1, h = ''; res.slice(0, lim).forEach((x, i) => { if (x[0][0] !== c) { h += (c >= 0 ? '</ul>' : '') + '<h3>' + lrMd(x[0][0] + 1) + ' ' + lrE(T.ch[x[0][0]][0]) + '</h3><ul>'; c = x[0][0]; } h += row(x, i); });
        R.innerHTML = h + (c >= 0 ? '</ul>' : '') + (res.length > lim ? '<button type="button" class="btn rf-m">' + lrE(LRT.search_more.replace('{n}', lrMd(res.length - lim))) + '</button>' : '');
      };
      const run = async () => {
        const q = inp.value; lim = 60; if (!CP(NZ(q))) { P.innerHTML = R.innerHTML = N.textContent = ''; return; }
        if (!D) { N.textContent = LRT.search_loading; try { await load(); } catch (e) { N.textContent = LRT.search_fail; return; } if (q !== inp.value) return; }
        const pg = pages(q); P.innerHTML = pg ? pg.map(x => '<button type="button" class="btn pri" data-c="' + x[1] + '" data-b="' + x[2] + '" data-k="' + x[3] + '">' + lrE(LRT.rd_go.replace('{p}', x[0])) + '</button>').join('') || '<p class="muted">' + lrE(LRT.rd_nopg) + '</p>' : '';
        let [o, k] = find(q);
        if (/[\u1000-\u109f]/.test(q) && ZGSIG(q)) { try { const Z = await zgLoad(); if (Z.prob(q) > 0.5) { const f = find(Z.z2u(q)); if (f[0].length > o.length) [o, k] = f; } } catch (e) {} if (q !== inp.value) return; }
        res = o; mk = k; N.textContent = res.length ? LRT.search_n.replace('{n}', lrMd(res.length)) : pg ? '' : LRT.search_none; draw(); p.scrollTop = 0;
      };
      inp.addEventListener('focus', () => load().catch(() => {}), { once: true });
      inp.addEventListener('input', () => { clearTimeout(tm); tm = setTimeout(run, 250); });
      p.querySelector('form').addEventListener('submit', e => { e.preventDefault(); clearTimeout(tm); run().then(() => { const b = P.querySelector('button'); if (b && P.children.length === 1) b.click(); }); });
      p.addEventListener('click', e => {
        if (e.target.closest('.rf-m')) { const n = lim; lim += 200; draw(); const a = R.querySelector('a[data-i="' + n + '"]'); if (a) a.focus({ preventScroll: true }); return; }
        const g = e.target.closest('.rf-pg button'); if (g) { goTo(+g.dataset.c, +g.dataset.b, null, +g.dataset.k); return; }
        const a = e.target.closest('a[data-i]'); if (!a) return; const [r, hl] = res[+a.dataset.i];
        const c = r[2] && document.getElementById(r[2] === 1 ? 'showKo' : 'showEn'); if (c && !c.checked) c.click();   // 숨긴 번역에서 찾았으면 보이게
        if (r[0] + 1 !== chNo || e.ctrlKey || e.metaKey || e.shiftKey) return;
        e.preventDefault(); rpShut(false); hlGo(hl, r[3].slice(0, 40), blks[r[1]]);
      });
    };
    // 글자와 간격 — 글자 크기 · 줄 간격(dd-my-lh) · 문단 사이(dd-my-pg), 이 기기에 기억. 머리 스크립트가 열 때 바로 적용
    INIT.set = () => {
      const G = (k, l, a) => '<div class="rs" role="radiogroup" aria-label="' + lrE(l) + '"><span>' + lrE(l) + '</span><span class="vmode">' + a.map(([v, t]) => '<button type="button" role="radio" data-' + k + '="' + v + '">' + lrE(t) + '</button>').join('') + '</span></div>';
      const p = mkP('set', '<div class="rs"><span>' + lrE(LRT.font_size) + '</span><span class="rs-f"><button type="button" data-f="-2" aria-label="' + lrE(LRT.smaller) + '">က−</button><output></output><button type="button" data-f="2" aria-label="' + lrE(LRT.bigger) + '">က+</button></span></div>' +
        G('lh', LRT.rd_lh, [['.85', LRT.rd_n0], ['1', LRT.rd_n1], ['1.18', LRT.rd_n2], ['1.36', LRT.rd_n3]]) + G('pg', LRT.rd_pg, [['.4', LRT.rd_n0], ['1', LRT.rd_n1], ['2', LRT.rd_n2], ['3.2', LRT.rd_n3]]));
      const fs = () => parseFloat(get('dd-my-fs')) || 18, show = () => { p.querySelector('output').textContent = lrMd(fs()); ['lh', 'pg'].forEach(k => p.querySelectorAll('[data-' + k + ']').forEach(b => { const v = b.dataset[k] === (get('dd-my-' + k) || '1'); b.setAttribute('aria-checked', String(v)); b.setAttribute('aria-pressed', String(v)); })); };
      const keep = f => { const i = topB(), y = blks[i] ? blks[i].getBoundingClientRect().top : 0; f(); if (blks[i]) scrollBy({ top: blks[i].getBoundingClientRect().top - y, behavior: 'instant' }); show(); };   // 읽던 문단이 달아나지 않게
      p.addEventListener('click', e => {
        const b = e.target.closest('button'); if (!b) return;
        if (b.dataset.f) keep(() => { const v = Math.max(14, Math.min(32, fs() + +b.dataset.f)); root.style.setProperty('--fs', v + 'px'); set('dd-my-fs', v); });
        ['lh', 'pg'].forEach(k => { if (b.dataset[k]) keep(() => { root.style.setProperty('--' + k, b.dataset[k]); set('dd-my-' + k, b.dataset[k]); }); });
      }); show();
    };
    // 🔊 한국어 소리 — 위 막대 🔊(화면 맨 위부터)와 고른 글 창 '여기부터 듣기'(hear.t). 기기의 한국어 음성으로 **이어서** 읽고, 듣는 문단(.rd-now)·문장(CSS.highlights 'rd-sent')을 표시하며 화면이 따라감 (운영자 요청 2026-12-25)
    // 아래 재생 막대(#rdPl): 앞·멈춤·다음, 이어서/하나만(dd-my-scont), 빠르기(dd-my-srate).
    let au = null; const sayAll = rd.querySelector('.rb-say');
    if (!('speechSynthesis' in window) || !(SAYEN || chap.querySelector('.ko'))) { if (sayAll) sayAll.remove(); } else {
      const ss = speechSynthesis, RATES = ['0.7', '0.85', '1', '1.2']; ss.getVoices();
      let el = null, Q = [], qi = 0, seq = 0, playing = false, utt = null, handT = 0, wake = null;
      const cont = () => get('dd-my-scont') !== '0', isEn = e => SAYEN && !!e && langOf(e) !== 'ko', rk = () => isEn(el) ? 'dd-my-erate' : 'dd-my-srate', rate = () => RATES.includes(get(rk())) ? get(rk()) : isEn(el) ? '1' : '0.85';
      // 읽을 말 (영어 화면만): en 영어 · ko 한국어 · both 영어 다음 한국어 — 이 기기에 기억. 번역본에만 있는 장은 늘 한국어
      const mode = () => !SAYEN || chap.classList.contains('only') ? 'ko' : ['ko', 'both'].includes(get('dd-my-slang')) ? get('dd-my-slang') : 'en', okL = e => mode() === 'both' || (mode() === 'en') === isEn(e);
      // 영어 글: 아포스트로피는 살리고, 빠알리어 부호는 떼어 읽음(목소리가 부호를 건너뛰거나 글자 이름으로 읽지 않게)
      const cleanE = t => t.replace(/[ñÑ]/g, 'ny').replace(/nyny/g, 'ny').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[‘’]/g, "'").replace(/(^|[^\p{L}\p{N}])'+|'+(?=[^\p{L}\p{N}]|$)/gu, '$1').replace(/[“”"()\[\]•*※❋_]/g, ' ').replace(/\s+([,.;:?!])/g, '$1').replace(/\s+/g, ' ').trim();
      const clean = t => t.replace(/[(\[（][^()\[\]（）가-힣]*[)\]）]/g, ' ').replace(/[“”‘’"'『』「」※•*]/g, ' ').replace(/\s+/g, ' ').trim();   // 한글이 없는 괄호 풀이(로마자·한자)는 읽지 않음
      // 문단·문장 줄 → [{읽을 글, 그 자리(Range)}] — 문장마다, 긴 문장은 쉼표에서 나눔(크롬이 긴 글을 중간에 멈춤)
      const parts = e => {
        const en = isEn(e), M1 = en ? 130 : 90, M2 = en ? 260 : 180, ABB = /(?:^|[\s(])(?:[A-Z]|Mr|Mrs|Ms|Dr|St|Ven|Rev|vs|No|pp?|e\.g|i\.e|cf|Vol)\.$/;
        const tw = document.createTreeWalker(e, 5, { acceptNode: n => n.nodeType === 1 ? (n.matches('sup,button,.fnl') ? 2 : n.tagName === 'BR' ? 1 : 3) : 1 }), at = []; let s = '';
        for (let n; (n = tw.nextNode());) { if (n.nodeType === 1) { s += '\n'; at.push([null, 0]); } else for (let i = 0; i < n.data.length; i++) { s += n.data[i]; at.push([n, i]); } }
        const cut = []; let b = 0, d = 0;
        for (let i = 0; i < s.length; i++) {
          const c = s[i]; if (/[(\[（]/.test(c)) d++; else if (/[)\]）]/.test(c)) d = Math.max(0, d - 1);
          const len = i + 1 - b, end = i + 1 >= s.length || /\s/.test(s[i + 1]);
          if (end && ((!d && /[.?!…。][”’"')\]」』]*$/.test(s.slice(Math.max(b, i - 3), i + 1)) && len > 4 && !(en && ABB.test(s.slice(b, i + 1)))) || (len > M1 && !d && (c === ',' || (en && /[;:–—]/.test(c)))) || len > M2)) { cut.push([b, i + 1]); b = i + 1; }
        }
        if (b < s.length) cut.push([b, s.length]);
        return cut.map(([x, y]) => { while (x < y && (/\s/.test(s[x]) || !at[x][0])) x++; while (y > x && (/\s/.test(s[y - 1]) || !at[y - 1][0])) y--; const t = (en ? cleanE : clean)(s.slice(x, y)); if (!/[가-힣a-z0-9]/i.test(t)) return null; const r = document.createRange(); r.setStart(at[x][0], at[x][1]); r.setEnd(at[y - 1][0], at[y - 1][1] + 1); return { t, r }; }).filter(Boolean);
      };
      const mark = r => { try { if (window.Highlight && CSS.highlights) { if (r) CSS.highlights.set('rd-sent', new Highlight(r)); else CSS.highlights.delete('rd-sent'); } } catch (e) {} };
      const pl = document.createElement('div'); pl.className = 'rd-pl'; pl.id = 'rdPl'; pl.hidden = true; pl.setAttribute('role', 'group'); pl.setAttribute('aria-label', LRT.rd_say);
      pl.innerHTML = '<button type="button" data-k="prev" aria-label="' + lrE(LRT.rd_sprev) + '">⏮&#xFE0E;</button><button type="button" data-k="pp" class="pp"></button><button type="button" data-k="next" aria-label="' + lrE(LRT.rd_snext) + '">⏭&#xFE0E;</button>' + (SAYEN ? '<button type="button" data-k="lang" class="w"></button>' : '') + '<button type="button" data-k="cont" class="w"></button><button type="button" data-k="rate" class="w"></button><button type="button" data-k="x" aria-label="' + lrE(LRT.ul_close) + '">✕</button>'; H.append(pl);
      const K = k => pl.querySelector('[data-k="' + k + '"]');
      const lockOn = () => { if (playing && cont() && navigator.wakeLock && !wake) navigator.wakeLock.request('screen').then(w => { wake = w; w.addEventListener('release', () => { wake = null; }); if (!playing) w.release(); }, () => {}); }, lockOff = () => { if (wake) wake.release().catch(() => {}); };
      const show = () => {
        pl.hidden = !el; H.classList.toggle('has-rdpl', !!el);
        K('pp').textContent = playing ? '❚❚' : '▶\uFE0E'; K('pp').setAttribute('aria-label', playing ? LRT.rd_stop : LRT.rd_say);
        K('cont').textContent = cont() ? LRT.rd_cont : LRT.rd_one; if (SAYEN) { K('lang').textContent = LRT['rd_l_' + mode()]; K('lang').setAttribute('aria-label', LRT.rd_l_h + ': ' + LRT['rd_l_' + mode()]); K('lang').hidden = chap.classList.contains('only'); } K('rate').textContent = (SAYEN && mode() === 'both' ? (isEn(el) ? 'EN ' : 'KO ') : '') + lrMd(rate()) + '×'; K('rate').setAttribute('aria-label', LRT.rd_rate + ' ' + lrMd(rate()));
        chap.querySelectorAll('.rd-now').forEach(e => { if (e !== el) e.classList.remove('rd-now'); }); if (el) el.classList.add('rd-now');
        if (sayAll) { sayAll.classList.toggle('on', playing); sayAll.setAttribute('aria-pressed', String(playing)); }
        if (playing) lockOn(); else lockOff();
      };
      const halt = () => { seq++; ss.cancel(); playing = false; }, pause = () => { if (playing) { halt(); show(); } }, shut = () => { halt(); el = null; mark(null); show(); };
      const ALL = [...chap.querySelectorAll('.ko > p, .sk' + (SAYEN ? ',.my > p:not(.tr-l):not(.sep),.my > h3,.sm,.sents .mh,.sents > p:not(.sep)' : ''))].filter(e => (isEn(e) ? /[a-z0-9]/i : /[가-힣]/).test(e.textContent)), use = e => visE(e) && okL(e), list = () => ALL.filter(use);
      const step = d => { const L = ALL, i = L.indexOf(el); for (let j = i + d; j >= 0 && j < L.length; j += d) if (use(L[j])) return L[j]; return null; };
      // 읽는 문장이 막대에 가리거나 화면 밖이면 옮김 — 직접 넘긴 뒤 8초는 그대로 둠(한국어 도서관 오디오북과 같음)
      ['wheel', 'touchmove'].forEach(n => addEventListener(n, e => { if (!(e.target.closest && e.target.closest('.rd-pl'))) handT = Date.now(); }, { passive: true })); addEventListener('keydown', e => { if (/^(Arrow(Up|Down)|Page(Up|Down)|Home|End)$/.test(e.key)) handT = Date.now(); });
      const follow = (r, now) => { if (!now && Date.now() - handT < 8000) return; const a = r.getBoundingClientRect(), t = bar.getBoundingClientRect().bottom, b = innerHeight - pl.offsetHeight - 24; if (!a.height || (a.top >= t + 6 && a.bottom <= b)) return; scrollBy({ top: a.top - t - Math.min(90, (b - t) / 4), behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'instant' : 'smooth' }); };
      const fin = () => {   // 한 문단·문장 줄을 다 읽음
        const n1 = step(1), n = (cont() || (SAYEN && mode() === 'both' && isEn(el) && n1 && !isEn(n1))) && n1; if (n) return play(n, 0);   // '하나씩'이어도 영어 다음 한국어 짝은 함께
        const nx = cont() && !n && chap.querySelector('.chnav a[rel="next"]'); halt(); show(); mark(null);
        if (nx) location.href = nx.getAttribute('href') + '?say=1';   // 다음 장으로 — 브라우저가 저절로 소리 내는 것을 막으면 ▶ 를 한 번 누르게
      };
      let quiet = 0;   // 사람이 들을 수 없게 빨리(한 글자 0.018초 아래) 끝난 문장이 두 번 이어지면 소리 없음으로 보고 멈춤 (2026-12-26, app.js TOO_FAST 와 같음)
      const say = auto => {
        const p = Q[qi], my = ++seq; if (!p) return fin();
        const en = isEn(el), vs = ss.getVoices(), v = en ? vs.find(x => x.default && /^en/i.test(x.lang)) || vs.find(x => /^en[-_]US/i.test(x.lang)) || vs.find(x => /^en/i.test(x.lang)) : vs.find(x => /^ko/i.test(x.lang)); if (vs.length && !v) { noVoiceMsg(en); return shut(); }
        const u = utt = new SpeechSynthesisUtterance(p.t); u.lang = en ? 'en-US' : 'ko-KR'; u.rate = +rate(); if (v) u.voice = v;
        let ok = false; const t0 = performance.now(), blocked = () => { pause(); if (auto || v) toast(LRT.rd_press); else noVoiceMsg(en); }; u.onstart = () => { ok = true; };
        u.onend = () => { if (my !== seq) return; if (!ok && performance.now() - t0 < 80) return blocked(); const n = (p.t.match(/[\p{L}\p{N}]/gu) || []).length; if (n >= 5) { quiet = performance.now() - t0 < n * (en ? 9 : 18) / Math.max(1, u.rate) ? quiet + 1 : 0; if (quiet >= 2) { quiet = 0; pause(); return noVoiceMsg(en); } } qi++; say(); };   // 소리를 막은 브라우저는 오류 없이 바로 '끝남'만 알림 — 줄줄이 넘어가지 않게
        u.onerror = e => { if (my !== seq || /^(canceled|interrupted)$/.test(e.error || '')) return; if (/language|voice|synthesis/.test(e.error || '')) noVoiceMsg(en); if (e.error === 'not-allowed') blocked(); else pause(); };
        if (auto) setTimeout(() => { if (!ok && my === seq) blocked(); }, 2500);
        mark(p.r); follow(p.r, auto); ss.speak(u);
      };
      const play = (e, i, auto) => { seq++; ss.cancel(); rd.dispatchEvent(new Event('rd-say')); if (au) { au.pause(); rd.dispatchEvent(new Event('rd-tts')); } if (e !== el || !Q.length) { el = e; Q = parts(e); } qi = i || 0; if (!Q.length) { playing = true; return fin(); } playing = true; show(); say(auto); };
      const fromTop = auto => {   // 화면 맨 위에 보이는 한국어부터
        if (mode() !== 'en' && !list().length) { const c = document.getElementById('showKo'); if (c && !c.checked) c.click(); }
        const L = list(), y = bar.getBoundingClientRect().bottom + 4, e = L.find(x => x.getBoundingClientRect().bottom > y + 12) || L[L.length - 1]; if (e) play(e, 0, auto);
      };
      hear.t = (n, o) => {   if (SAYEN && mode() !== 'both') set('dd-my-slang', isEn(n.parentElement) ? 'en' : 'ko');   // 고른 글이 든 문장부터 (표 안처럼 읽지 않는 곳이면 바로 다음 문단부터)
        const L = list(), e = L.find(x => x.contains(n)) || L.find(x => n.compareDocumentPosition(x) & 4); if (!e) return; handT = 0;
        const P = parts(e), j = e.contains(n) ? P.findIndex(p => p.r.comparePoint(n, o) <= 0 && !(p.r.endContainer === n && p.r.endOffset === o)) : 0; el = null; play(e, Math.max(0, j)); };
      if (sayAll) sayAll.addEventListener('click', () => { handT = 0; rpShut(false); if (!get('dd-my-shint')) { set('dd-my-shint', '1'); toast(LRT.rd_from_tip); } if (playing) pause(); else if (el && use(el) && Q[qi]) { const r = el.getBoundingClientRect(); if (r.bottom > 0 && r.top < innerHeight) play(el, qi); else fromTop(); } else fromTop(); });
      pl.addEventListener('click', e => {
        const b = e.target.closest('[data-k]'), k = b && b.dataset.k; if (!k) return; if (k !== 'cont' && k !== 'rate') handT = 0;
        if (k === 'lang') {   // 말을 바꾸면 읽던 문장의 짝부터
          const was = playing; halt(); set('dd-my-slang', { en: 'ko', ko: 'both', both: 'en' }[mode()]); if (mode() !== 'en' && !ALL.some(e => !isEn(e) && visE(e))) { const c = document.getElementById('showKo'); if (c && !c.checked) c.click(); }
          const e2 = use(el) ? el : isEn(el) ? step(1) || step(-1) : step(-1) || step(1); if (e2 !== el) { el = e2; Q = e2 ? parts(e2) : []; qi = 0; } else qi = Math.min(qi, Math.max(0, Q.length - 1));
          if (!el) return shut(); return was ? play(el, qi) : (mark(Q[qi] && Q[qi].r), show());
        }
        if (k === 'x') return shut(); if (k === 'pp') return playing ? pause() : use(el) ? play(el, Q[qi] ? qi : 0) : fromTop();
        if (k === 'cont') { set('dd-my-scont', cont() ? '0' : '1'); return show(); }
        if (k === 'rate') { set(rk(), RATES[(RATES.indexOf(rate()) + 1) % RATES.length]); return playing ? play(el, qi) : show(); }
        if (k === 'next') { if (Q[qi + 1]) return play(el, qi + 1); const n = step(1); return n ? play(n, 0) : undefined; }
        if (k === 'prev') { if (qi > 0) return play(el, Math.min(qi, Q.length) - 1); const n = step(-1); if (n) { play(n, 0); if (Q.length > 1) play(n, Q.length - 1); } else play(el, 0); }
      });
      document.addEventListener('visibilitychange', () => { if (!document.hidden) lockOn(); });
      addEventListener('pagehide', () => { halt(); }); rd.addEventListener('rd-au', shut);
      if (new URLSearchParams(location.search).get('say') === '1') { history.replaceState(null, '', location.pathname); const go = () => setTimeout(() => { const L = list(); if (L[0]) play(L[0], 0, true); }, 400); if (document.readyState === 'complete') go(); else addEventListener('load', go); }
    }
    // 🔊 미얀마어 듣기 (운영자 요청 2027-01-02) — 미리 만든 mp3(Azure Nilar, 장마다 하나)를 틀고 듣는 문장을 노랗게, 문단을 .au-now 로. 아래 막대 #maPl, 빠르기 dd-my-mrate
    // 문장 시각은 /my/data/<책>.mau-<장>.json [[묶음, 문단, 초, 길이, [[초, 문장]…]]…], 문장은 글자만 견주어 화면에서 찾음('문단마다'·'문장마다' 모두)
    const mb = rd.querySelector('.rb-mau'); if (mb) {
      const CH = JSON.parse(rd.dataset.mau), A = new Audio(), MR = ['0.7', '0.85', '1', '1.2', '1.5'], LT = /[\p{L}\p{M}\p{N}]/u, lt = s => [...s].filter(c => LT.test(c)).join(''); A.preload = 'none';
      const noJump = /iP(hone|ad|od)/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && /Safari/.test(navigator.userAgent) && !/Chrom/.test(navigator.userAgent));
      let F = null, n = chNo, j = -1, on = false, seek = null, hand = 0, self = false, getting = null, leaving = false, told = false;
      const rate = () => MR.includes(get('dd-my-mrate')) ? get('dd-my-mrate') : '1', setR = () => { A.defaultPlaybackRate = A.playbackRate = +rate(); };
      const load = m => fetch('/my/data/' + book + '.mau-' + m + '.json?v=' + (rd.dataset.v || '')).then(r => { if (!r.ok) throw 0; return r.json(); }).then(d => d.flatMap(([b, p, , , s]) => s.map(([t, x]) => ({ t, b, p, x: lt(x) }))));
      const ready = () => F ? Promise.resolve(F) : getting || (getting = load(n).then(d => (F = d), e => { getting = null; throw e; }));
      (window.requestIdleCallback || (f => setTimeout(f, 1500)))(() => ready().catch(() => {}));
      const pl = document.createElement('div'); pl.className = 'rd-pl'; pl.id = 'maPl'; pl.hidden = true; pl.setAttribute('role', 'group'); pl.setAttribute('aria-label', LRT.rd_my);
      pl.innerHTML = '<button type="button" data-k="prev" aria-label="' + lrE(LRT.rd_sprev) + '">⏮&#xFE0E;</button><button type="button" data-k="pp" class="pp"></button><button type="button" data-k="next" aria-label="' + lrE(LRT.rd_snext) + '">⏭&#xFE0E;</button><button type="button" data-k="go" class="w" hidden>📍 ' + lrE(LRT.rd_au_go) + '</button><button type="button" data-k="rate" class="w"></button><button type="button" data-k="x" aria-label="' + lrE(LRT.ul_close) + '">✕</button>'; H.append(pl);
      const K = k => pl.querySelector('[data-k="' + k + '"]');
      const show = () => { pl.hidden = !on; if (on) H.classList.add('has-rdpl'); const p = !A.paused; K('pp').textContent = p ? '❚❚' : '▶\uFE0E'; K('pp').setAttribute('aria-label', p ? LRT.rd_stop : LRT.rd_my); K('rate').textContent = lrMd(rate()) + '×'; K('rate').setAttribute('aria-label', LRT.rd_rate + ' ' + lrMd(rate())); mb.classList.toggle('on', p); mb.setAttribute('aria-pressed', String(p)); K('go').hidden = n === chNo; };
      const hl = L => { try { if (window.Highlight && CSS.highlights) { if (L && L.length) CSS.highlights.set('rd-sent', new Highlight(...L)); else CSS.highlights.delete('rd-sent'); } } catch (e) {} };
      const clear = () => { chap.querySelectorAll('.au-now').forEach(e => e.classList.remove('au-now')); hl(null); };
      const off = () => { if (!on) return; on = false; A.pause(); j = -1; clear(); pl.hidden = true; H.classList.remove('has-rdpl'); show(); };
      // 묶음의 미얀마어 글자마다 화면 자리 → 그 묶음 문장들의 [문장, 처음, 끝]
      const inBlk = b => {
        const k = b < 0 ? chap.querySelector('.ch-t') : blks[b], at = []; if (!k) return [];   // b −1 = 장 제목
        let E = b < 0 ? [k] : [...k.querySelectorAll('.my > p:not(.tr-l):not(.sep):not(.fn),.my > h3')].filter(visE); if (!E.length) E = [...k.querySelectorAll('.sents > .srow > .sm,.sents > .srow > .mh')].filter(visE);
        E.forEach(e => { const w = document.createTreeWalker(e, 5, { acceptNode: x => x.nodeType === 1 ? (x.matches('sup,button,.fnl,.opg,.chn,.ch-t small') ? 2 : 3) : 1 }); for (let x; (x = w.nextNode());) for (let c = 0; c < x.data.length; c++) if (LT.test(x.data[c])) at.push([x, c, e]); });
        const z = at.map(([x, c]) => x.data[c]).join(''); let cur = 0;
        return F.filter(f => f.b === b).map(f => { let i = f.x ? z.indexOf(f.x, cur) : -1; if (i < 0 && f.x) i = z.indexOf(f.x); if (i < 0) return { f }; cur = i + f.x.length; const P = at.slice(i, cur), E = [...new Set(P.map(x => x[2]))]; return { f, E, R: E.map(e => { const q = P.filter(x => x[2] === e); return [q[0], q[q.length - 1]]; }) }; });   // 한 문장이 두 줄에 걸치면 줄마다 따로(사이의 번역은 칠하지 않게)
      };
      const rngs = q => !q || !q.R ? [] : q.R.map(([A0, Z0]) => { const r = document.createRange(); let [x, c] = A0, [y, d] = Z0; while (c > 0 && /[“‘"'(\[]/.test(x.data[c - 1])) c--; while (d + 1 < y.data.length && !/\s/.test(y.data[d + 1]) && !LT.test(y.data[d + 1])) d++; r.setStart(x, c); r.setEnd(y, d + 1); return r; }), rng = q => rngs(q)[0] || null;
      const look = now => {
        if (!on || document.hidden || n !== chNo || j < 0) return; const f = F[j], q = inBlk(f.b).find(x => x.f === f), r = rng(q), E = q && q.E || [blks[f.b]].filter(Boolean);
        chap.querySelectorAll('.au-now').forEach(e => { if (!E.includes(e)) e.classList.remove('au-now'); }); E.forEach(e => e.classList.add('au-now')); hl(rngs(q));
        if (!now && Date.now() - hand < 8000) return; const R = (r || E[0]) && (r || E[0]).getBoundingClientRect(), t = Math.max(0, bar.getBoundingClientRect().bottom), b = innerHeight - pl.offsetHeight - 24; if (!R || !R.height || (R.top >= t + 6 && (R.bottom <= b || R.top < t + (b - t) / 3))) return;
        scrollBy({ top: R.top - t - Math.min(90, (b - t) / 4), behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'instant' : 'smooth' });
      };
      const tick = now => { if (!F || seek != null) return; let a = 0, z = F.length; while (a < z) { const m = (a + z) >> 1; if (F[m].t <= A.currentTime + 0.05) a = m + 1; else z = m; } a = Math.max(0, a - 1); if (a !== j || now) { j = a; look(now); } };
      const go = () => { self = true; if (au) au.pause(); rd.dispatchEvent(new Event('rd-tts')); rd.dispatchEvent(new Event('rd-au')); self = false; on = true; show(); const p = A.play(); if (p) p.catch(e => { if (e && e.name === 'AbortError') return; show(); toast(e && e.name === 'NotAllowedError' ? LRT.rd_au_press : LRT.rd_au_fail); }); };
      const src = m => { n = m; const c = CH.find(x => x[0] === m); A.src = c[1]; setR(); if ('mediaSession' in navigator) try { navigator.mediaSession.metadata = new MediaMetadata({ title: LR.t, artist: lrMd(m), album: 'dhammadana.kr' }); } catch (e) {} };
      const at = t => { hand = 0; if (A.getAttribute('src') && A.readyState > 0) { seek = null; A.currentTime = t; } else { if (!A.getAttribute('src')) src(n); seek = t; } j = -1; go(); tick(true); };
      const jump = () => { leaving = true; const t = Math.floor(A.currentTime); A.pause(); location.href = bookU + n + '/?mau=' + t; };
      const fromTop = () => { const y = bar.getBoundingClientRect().bottom + 8, i0 = topB(); for (let b = i0 > 0 ? i0 : -1; b < blks.length; b++) for (const q of inBlk(b)) { const r = rng(q); if (r && r.getBoundingClientRect().bottom > y + 8) return at(q.f.t - 0.02); } at(0); };
      A.addEventListener('loadedmetadata', () => { if (seek != null) { A.currentTime = Math.max(0, seek); seek = null; } tick(true); });
      A.addEventListener('play', show); A.addEventListener('pause', show); A.addEventListener('seeked', () => tick()); A.addEventListener('timeupdate', () => tick()); setInterval(() => { if (on && !A.paused && !document.hidden) tick(); }, 100);
      A.addEventListener('error', () => { if (on && A.getAttribute('src')) { show(); toast(LRT.rd_au_fail); } });
      A.addEventListener('ended', () => { const c = CH.find(x => x[0] > n); if (!c) return off(); if (!document.hidden && !noJump) { leaving = true; location.href = bookU + c[0] + '/?mau=0'; return; }   // 화면이 꺼져 있으면 소리만 다음 장으로 이어 감
        clear(); F = null; getting = null; src(c[0]); seek = null; j = -1; go(); ready().then(() => tick(true), () => {}); });
      const start = f => ready().then(f, () => toast(LRT.rd_au_fail));
      mb.addEventListener('click', () => { rpShut(false); if (!told && !get('dd-my-mai')) { told = true; set('dd-my-mai', '1'); toast(LRT.rd_my_ai); } if (!A.paused) return A.pause(); start(() => { if (on && n === chNo && j >= 0) { const q = inBlk(F[j].b).find(x => x.f === F[j]), r = rng(q); if (r) { const R = r.getBoundingClientRect(); if (R.bottom > 0 && R.top < innerHeight) return go(); } } if (n !== chNo) return go(); fromTop(); }); });
      hear.y = (x, o) => start(() => { if (n !== chNo) { src(chNo); F = null; getting = null; return start(() => hear.y(x, o)); } const b = blks.indexOf(x.parentElement.closest('.blk')); for (let i = b; i >= 0 && i < blks.length; i++) for (const q of inBlk(i)) { const L = rngs(q); if (L.length && (i > b || L.some(r => r.comparePoint(x, o) <= 0 && !(r.endContainer === x && r.endOffset === o)))) return at(q.f.t - 0.02); } });
      pl.addEventListener('click', e => { const b = e.target.closest('[data-k]'), k = b && b.dataset.k; if (!k) return; if (k === 'x') return off(); if (k === 'go') return jump(); if (k === 'pp') { hand = 0; return A.paused ? go() : A.pause(); }
        if (k === 'rate') { set('dd-my-mrate', MR[(MR.indexOf(rate()) + 1) % MR.length]); setR(); return show(); } if (!F) return; const d = k === 'next' ? j + 1 : A.currentTime - (F[j] || { t: 0 }).t > 2 ? j : j - 1; if (F[d]) at(F[d].t); else if (d < 0) at(0); });
      if ('mediaSession' in navigator) A.addEventListener('play', () => { try { navigator.mediaSession.setActionHandler('previoustrack', () => K('prev').click()); navigator.mediaSession.setActionHandler('nexttrack', () => K('next').click()); } catch (e) {} });
      ['wheel', 'touchmove'].forEach(t => addEventListener(t, e => { if (!(e.target.closest && e.target.closest('.rd-pl'))) hand = Date.now(); }, { passive: true })); addEventListener('keydown', e => { if (/^(Arrow(Up|Down)|Page(Up|Down)|Home|End)$/.test(e.key)) hand = Date.now(); });
      document.addEventListener('visibilitychange', () => { if (!document.hidden && on) { show(); if (n !== chNo) { clear(); if (!A.paused && !noJump && !leaving) jump(); } else tick(true); } });
      rd.addEventListener('click', e => { if (e.target.closest('[data-vm]') && on) setTimeout(() => look(true), 50); });
      ['rd-say', 'rd-au'].forEach(t => rd.addEventListener(t, () => { if (!self) off(); }));
      const m0 = new URLSearchParams(location.search).get('mau'); if (m0 != null) { history.replaceState(null, '', location.pathname); start(() => at(+m0 || 0)); }
    }
    // ⛶ 전체 화면으로 읽기 (운영자 요청 2026-12-25 — 한국어 도서관처럼): 브라우저 주소창·사이트 머리·위 막대를 가림. 휴대폰은 글을 한 번 누르면, 컴퓨터는 마우스를 맨 위로 올리면 막대가 나옴
    // 전체 화면을 못 쓰는 브라우저(아이폰)는 사이트 머리·막대만 가림. 장을 넘기면 브라우저가 전체 화면을 끄므로 이 탭에 적어 두고(sessionStorage) 다음 화면을 처음 누를 때 다시 켬
    const fb = rd.querySelector('.rb-full'); if (fb) {
      const fsE = () => document.fullscreenElement || document.webkitFullscreenElement, SS = v => { try { if (v === undefined) return sessionStorage.getItem('dd-my-full') === '1'; if (v) sessionStorage.setItem('dd-my-full', '1'); else sessionStorage.removeItem('dd-my-full'); } catch (e) { return false; } };
      const canF = !!(H.requestFullscreen || H.webkitRequestFullscreen), touch = matchMedia('(hover:none)').matches; let full = false, going = false, again = false;
      const enter = () => { if (!canF || fsE()) return; try { const p = (H.requestFullscreen || H.webkitRequestFullscreen).call(H); if (p && p.catch) p.catch(() => {}); } catch (e) {} };
      const hide = v => H.classList.toggle('rd-hide', full && v && !open && !(bar.contains(document.activeElement) && document.activeElement.matches(':focus-visible')));
      const setF = (v, first) => {
        const i = topB(), y = blks[i] ? blks[i].getBoundingClientRect().top : 0, deep = scrollY > 0; full = v; H.classList.toggle('rd-full', v); fb.setAttribute('aria-pressed', String(v)); fb.setAttribute('aria-label', v ? LRT.rd_unfull : LRT.rd_full); SS(v);
        if (deep && blks[i]) scrollBy({ top: blks[i].getBoundingClientRect().top - y, behavior: 'instant' });
        if (v) { if (first) toast(touch ? LRT.rd_full_t : LRT.rd_full_m); setTimeout(() => hide(true), first ? 700 : 0); } else hide(false);
      };
      fb.addEventListener('click', () => { rpShut(false); if (full) { setF(false); if (fsE()) (document.exitFullscreen || document.webkitExitFullscreen).call(document); } else { again = false; enter(); setF(true, true); fb.blur(); } });
      ['fullscreenchange', 'webkitfullscreenchange'].forEach(n => document.addEventListener(n, () => { if (!fsE() && full && !going) setF(false); }));   // Esc·뒤로 가기로 나감
      addEventListener('beforeunload', () => { going = true; }); addEventListener('pagehide', () => { going = true; }); addEventListener('pageshow', () => { going = false; });
      document.addEventListener('keydown', e => { if (e.key === 'Escape' && full && !fsE() && !open && !document.querySelector('dialog[open]')) setF(false); });
      let ty = 0; addEventListener('touchstart', e => { ty = e.touches[0].clientY; }, { passive: true }); addEventListener('touchmove', e => { if (full && Math.abs(e.touches[0].clientY - ty) > 12 && !(e.target.closest && e.target.closest('.rbar'))) hide(true); }, { passive: true });
      addEventListener('wheel', e => { if (full && !(e.target.closest && e.target.closest('.rbar'))) hide(true); }, { passive: true });
      if (!touch) document.addEventListener('mousemove', e => { if (!full) return; if (e.clientY < 40) hide(false); else if (!bar.contains(e.target) && e.clientY > bar.getBoundingClientRect().bottom + 30) hide(true); });
      bar.addEventListener('focusin', () => { if (full) hide(false); });
      document.addEventListener('click', e => {
        if (!full) return; if (again) { again = false; if (!e.target.closest('a')) enter(); }
        if (touch && chap.contains(e.target) && !e.target.closest('a,button,u,summary,input,label,sup') && !String(getSelection())) hide(!H.classList.contains('rd-hide'));
      });
      if (SS()) { again = true; setF(true); }
    }
    // 🎧 한국어 오디오북 — 장 고르기·듣던 곳 기억(dd-my-au-<책>)·빠르기(dd-my-aur). 듣는 문단(.au-now)을 표시하고 화면이 따라감: sync 의 '쪽:문단' = 한국어 문단 data-k, 다른 장이면 그 장으로(/my/data/<책>.au.json) — 운영자 요청 2026-12-25. 아래 막대 #auPl
    let auGo = false, auFrom = null;
    // 고른 글자의 [문단 열쇠, 그 문단에서 몇째 글자] (data-k·data-h)
    const lp = (e, n, o) => {
      const cnt = d => { d.querySelectorAll('sup,button,.fnl').forEach(x => x.remove()); return (d.textContent.match(/[\p{L}\p{N}]/gu) || []).length; }, g = document.createRange(); g.setStart(e, 0); g.setEnd(n, o); let c = cnt(g.cloneContents());
      const ks = e.dataset.k.split(' '); if (!e.dataset.h) return [ks[0], c]; const hs = e.dataset.h.split(' ').map(x => x.split('-').map(Number)); for (let j = 0; j < ks.length; j++) { const w = hs[j][1] - hs[j][0]; if (c < w || j === ks.length - 1) return [ks[j], hs[j][0] + c]; c -= w; } };
    if (rd.dataset.au) hear.a = (n, o) => {   // 고른 글이 든 문단에서, 글자 수로 어림한 자리의 조금 앞부터
      const E = [...chap.querySelectorAll('[data-k]')].filter(visE), e = E.find(x => x.contains(n)) || E.find(x => n.compareDocumentPosition(x) & 4); if (!e) return;
      const key = e.dataset.k.split(' ')[0], R = E.filter(x => x.dataset.k.split(' ').includes(key)), len = x => x.textContent.length; let at = 0; for (const x of R) { if (x === e) break; at += len(x); }
      if (e.contains(n)) { const g = document.createRange(); g.setStart(e, 0); g.setEnd(n, o); at += g.toString().length; }
      auFrom = [E.slice(E.indexOf(e)).flatMap(x => x.dataset.k.split(' ')).filter((x, j, a) => a.indexOf(x) === j), at / Math.max(1, R.reduce((a, x) => a + len(x), 0)), e.contains(n) ? lp(e, n, o) : null];
      if (RP.au) rd.dispatchEvent(new Event('rd-from')); else INIT.au(); };
    INIT.au = () => {
      const p = mkP('au', '<p class="ra-k muted small"></p><p class="ra-t" lang="ko"></p><audio controls preload="none"></audio><div class="rs" role="radiogroup" aria-label="' + lrE(LRT.rd_rate) + '"><span>' + lrE(LRT.rd_rate) + '</span><span class="vmode">' + ['0.7', '0.85', '1', '1.2', '1.5'].map(v => '<button type="button" role="radio" data-r="' + v + '">' + lrMd(v) + '×</button>').join('') + '</span></div><p class="muted small">' + lrE(LRT.rd_au_note) + '</p><ol class="ra-l" lang="ko"></ol>');
      const A = p.querySelector('audio'), L = p.querySelector('.ra-l'), K = 'dd-my-au-' + book, B = btnOf('au'); let C = [], i = -1, seek = 0, last = 0, from = () => false; au = A; const stuck = e => { if (e && e.name === 'AbortError') return; rd.dispatchEvent(new Event('rd-stuck')); toast(LRT.rd_au_press); };   // 브라우저가 소리를 막으면 ▶ 를 누르게
      const saved = () => { try { return JSON.parse(get(K) || 'null'); } catch (e) { return null; } }, keepA = () => { if (i >= 0 && C[i]) set(K, JSON.stringify({ n: C[i].n, t: Math.floor(A.currentTime || seek) })); };
      const rate = v => { A.defaultPlaybackRate = A.playbackRate = +v; p.querySelectorAll('[data-r]').forEach(b => { const o = b.dataset.r === v; b.setAttribute('aria-checked', String(o)); b.setAttribute('aria-pressed', String(o)); }); };
      const mm = s => Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0');
      const pickA = (j, t, go) => { i = j; seek = t || 0; A.src = C[j].url; rate(get('dd-my-aur') || '1'); p.querySelector('.ra-t').textContent = C[j].title + (seek ? ' · ' + mm(seek) : ''); L.querySelectorAll('button').forEach((b, x) => { b.classList.toggle('on', x === j); if (x === j) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
        if ('mediaSession' in navigator) try { navigator.mediaSession.metadata = new MediaMetadata({ title: C[j].title, artist: LR.ko || LR.t, album: LR.t }); } catch (e) {}
        if (go) A.play().catch(() => {}); };
      A.addEventListener('loadedmetadata', () => { if (seek) { A.currentTime = seek; seek = 0; } });
      A.addEventListener('timeupdate', () => { if (Math.abs(A.currentTime - last) > 5) { last = A.currentTime; keepA(); } });
      A.addEventListener('play', () => { rd.dispatchEvent(new Event('rd-au')); B.classList.add('on'); }); A.addEventListener('pause', () => { B.classList.remove('on'); keepA(); });
      A.addEventListener('ended', () => { if (i + 1 < C.length) pickA(i + 1, 0, true); }); A.addEventListener('error', () => { if (A.getAttribute('src')) toast(LRT.rd_au_fail); });
      addEventListener('pagehide', keepA);
      p.addEventListener('click', e => { const r = e.target.closest('[data-r]'), l = e.target.closest('[data-j]'); if (r) { rate(r.dataset.r); set('dd-my-aur', r.dataset.r); auShow(); } if (l) { last = 0; pickA(+l.dataset.j, 0, true); p.scrollTop = 0; } });
      // 듣는 문단 표시·따라가기. 화면이 꺼져 있는 동안에는 소리만(장을 옮기지 않음). 직접 넘기면 8초 그대로
      let KC = null, on = false, k = -1, hand = 0, moved = 0, leaving = false;
      const AR = ['0.7', '0.85', '1', '1.2', '1.5'], ap = document.createElement('div'); ap.className = 'rd-pl'; ap.id = 'auPl'; ap.hidden = true; ap.setAttribute('role', 'group'); ap.setAttribute('aria-label', LRT.rd_au);
      ap.innerHTML = '<button type="button" data-k="prev" aria-label="' + lrE(LRT.rd_pprev) + '">⏮&#xFE0E;</button><button type="button" data-k="pp" class="pp"></button><button type="button" data-k="next" aria-label="' + lrE(LRT.rd_pnext) + '">⏭&#xFE0E;</button><button type="button" data-k="go" class="w" hidden>📍 ' + lrE(LRT.rd_au_go) + '</button><button type="button" data-k="rate" class="w"></button><button type="button" data-k="x" aria-label="' + lrE(LRT.ul_close) + '">✕</button>'; H.append(ap);
      const AK = x => ap.querySelector('[data-k="' + x + '"]'), noJump = /iP(hone|ad|od)/.test(navigator.userAgent) || (/Macintosh/.test(navigator.userAgent) && /Safari/.test(navigator.userAgent) && !/Chrom/.test(navigator.userAgent));   // 사파리는 화면을 옮기면 소리를 막으므로 저절로 장을 옮기지 않고 📍 단추로
      const auShow = () => { ap.hidden = !on; if (on) H.classList.add('has-rdpl'); AK('pp').textContent = A.paused ? '▶\uFE0E' : '❚❚'; AK('pp').setAttribute('aria-label', A.paused ? LRT.rd_au : LRT.rd_stop); const v = get('dd-my-aur') || '1'; AK('rate').textContent = lrMd(v) + '×'; AK('rate').setAttribute('aria-label', LRT.rd_rate + ' ' + lrMd(v)); };
      const unmark = () => chap.querySelectorAll('.au-now').forEach(e => e.classList.remove('au-now')), auOff = () => { on = false; k = q = -1; unmark(); hl([]); AK('go').hidden = true; ap.hidden = true; H.classList.remove('has-rdpl'); };
      const sy = () => (C[i] || {}).sync || [], keyOf = j => sy()[j][1] + ':' + sy()[j][2];
      const kAt = t => { const S = sy(); let q = -1; for (let j = 0; j < S.length && S[j][0] <= t + 0.05; j++) q = j; return q; };
      const chAt = j => { const S = sy(); for (; j < S.length; j++) { const c = KC && KC[keyOf(j)]; if (c != null) return c; } return null; };   // 장 제목처럼 화면에 자리가 없는 곳은 바로 다음 문단의 장
      // 듣는 문장 (운영자 요청 2026-12-25): ss [[초, 쪽, 문단, 글자 a, 글자 b, …]] 의 글자·숫자 자리를 화면 글에서 찾아 노란 표시 — 이어 듣기와 같은 모양(rd-sent)
      let q = -1, sR = []; const ssOf = () => (C[i] || {}).ss || [], LETR = /[\p{L}\p{N}]/u, hl = L => { sR = L; try { if (window.Highlight && CSS.highlights) { if (L.length) CSS.highlights.set('rd-sent', new Highlight(...L)); else CSS.highlights.delete('rd-sent'); } } catch (e) {} };
      const sAt = t => { const S = ssOf(); let a = 0, z = S.length; while (a < z) { const m = (a + z) >> 1; if (S[m][0] <= t + 0.05) a = m + 1; else z = m; } a--; return a >= 0 && k >= 0 && S[a][0] >= sy()[k][0] - 0.05 ? a : -1; };   // 지금 문단의 문장만
      const spans = r => { const o = []; for (let j = 1; j + 3 < r.length; j += 4) if (r[j + 3] > r[j + 2]) o.push([r[j] + ':' + r[j + 1], r[j + 2], r[j + 3]]); return o; };
      const rngs = r => spans(r).flatMap(([key, a, b]) => [...chap.querySelectorAll('[data-k~="' + key + '"]')].filter(visE).flatMap(e => {
        const ks = e.dataset.k.split(' '), hs = (e.dataset.h || '').split(' ').map(x => x.split('-').map(Number)), at = [], s = [];
        const w = document.createTreeWalker(e, 5, { acceptNode: n => n.nodeType === 1 ? (n.matches('sup,button,.fnl') ? 2 : n.tagName === 'BR' ? 1 : 3) : 1 }); for (let n; (n = w.nextNode());) if (n.nodeType === 1) s.push(null); else for (let c = 0; c < n.data.length; c++) { const lo = /[\uDC00-\uDFFF]/.test(n.data[c]); if (!lo && LETR.test(String.fromCodePoint(n.data.codePointAt(c)))) at.push(s.length); s.push([n, c]); }
        let base = 0; const out = [];
        ks.forEach((x, j) => {
          const [h0, h1] = e.dataset.h ? hs[j] : [0, at.length], u = Math.max(a, h0), v = Math.min(b, h1);
          if (x === key && v > u) { let p = at[base + u - h0], z = at[base + v - h0 - 1]; const ch = c => s[c] ? s[c][0].data[s[c][1]] : '\n'; if (p != null && z != null) {
            while (p > 0 && !/\s/.test(ch(p - 1)) && !LETR.test(ch(p - 1))) p--; while (z + 1 < s.length && !/\s/.test(ch(z + 1)) && !LETR.test(ch(z + 1))) z++;
            const g = document.createRange(); g.setStart(s[p][0], s[p][1]); g.setEnd(s[z][0], s[z][1] + 1); out.push(g); } }
          base += h1 - h0;
        }); return out; }));
      const jump = () => { const c = chAt(Math.max(0, k)); if (c == null || leaving) return; leaving = true; keepA(); location.href = bookU + (c + 1) + '/?au=1'; };
      const look = force => {
        if (!on || document.hidden || k < 0 || leaving || seek) return;
        const c = chAt(k), free = force || Date.now() - hand > 8000, other = c != null && c !== chNo - 1; AK('go').hidden = !other;
        if (other) { unmark(); hl([]); const c2 = chAt(k + 1); if (free && !A.paused && !noJump && (c2 == null || c2 === c)) jump(); return; }
        const S1 = q >= 0 ? spans(ssOf()[q]) : [], E = (S1.length ? S1.map(x => x[0]) : [keyOf(k)]).flatMap(x => [...chap.querySelectorAll('[data-k~="' + x + '"]')]); let L = E.filter(visE); if (!L.length && E.length) L = [E[0].closest('.blk')].filter(x => x && visE(x));   // 한국어 번역을 숨겨 두었으면 그 묶음에
        chap.querySelectorAll('.au-now').forEach(e => { if (!L.includes(e)) e.classList.remove('au-now'); }); L.forEach(e => e.classList.add('au-now')); hl(S1.length ? rngs(ssOf()[q]) : []);
        if (!L.length || !free || (A.paused && !force) || Date.now() - moved < 1200) return;
        const S = sy(), t0 = S[k][0], t1 = k + 1 < S.length ? S[k + 1][0] : C[i].dur || t0 + 1, fr = Math.min(1, Math.max(0, (A.currentTime - t0) / Math.max(1, t1 - t0)));
        // 여러 문장 줄이면 글자 수로 지금 줄을 어림해 화면에 둠, 화면보다 긴 문단은 읽는 만큼 글을 올림
        const n = L.map(e => e.textContent.length), all = n.reduce((a, b) => a + b, 0); let w = 0, g = fr * all; while (w < L.length - 1 && g > n[w]) g -= n[w++];
        const r = (sR[0] || L[w]).getBoundingClientRect(), t = bar.getBoundingClientRect().bottom, t2 = Math.max(0, t), b = innerHeight - ap.offsetHeight - 24, v = b - t2; if (!r.height) return;
        let y = null; if (r.height > v * 0.6) { const l = r.top + r.height * (sR.length ? 0 : Math.min(1, g / Math.max(1, n[w]))); if (l < t2 + 10 || l > t2 + v * 0.7) y = l - t2 - v / 4; } else if (r.top < t2 + 6 || r.bottom > b) y = r.top - t2 - Math.min(90, v / 4);
        if (y != null && Math.abs(y) > 4) { moved = Date.now(); scrollBy({ top: y, behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'instant' : 'smooth' }); }
      };
      const tick = force => { const j = kAt(A.currentTime); if (j !== k) { k = j; moved = 0; } const s = sAt(A.currentTime); if (s !== q) { q = s; moved = 0; } look(force); };
      setInterval(() => { if (on && !A.paused && !document.hidden && !seek && ssOf().length && (sAt(A.currentTime) !== q || kAt(A.currentTime) !== k)) tick(); }, 100);   // timeupdate(0.25초)보다 빨리 문장을 바꿈
      from = () => {
        if (!auFrom || !C.length) return false; const [ks, fr, L] = auFrom; auFrom = null;
        if (L) for (let j = 0; j < C.length; j++) { const r = (C[j].ss || []).find(r => spans(r).some(([key, a, b]) => key === L[0] && a <= L[1] && L[1] < b)); if (!r) continue; const t = Math.max(0, r[0] - 0.02); hand = moved = last = 0; if (j === i && A.readyState > 0) A.currentTime = t; else pickA(j, t); A.play().catch(stuck); return true; }   // 문장 시각이 있으면 그 문장 처음부터
        for (let q = 0; q < ks.length; q++) for (let j = 0; j < C.length; j++) {
          const S = C[j].sync || [], x = S.findIndex(z => z[1] + ':' + z[2] === ks[q]); if (x < 0) continue;
          const t0 = S[x][0], t1 = x + 1 < S.length ? S[x + 1][0] : C[j].dur || t0, t = q ? t0 : Math.max(t0, t0 + (t1 - t0) * fr - (fr > 0.02 ? 1.5 : 0)); hand = 0; moved = 0; last = 0;
          if (j === i && A.readyState > 0) { A.currentTime = t; A.play().catch(stuck); } else { pickA(j, t); A.play().catch(stuck); } return true;
        }
        return false;
      }; rd.addEventListener('rd-from', () => from());
      const goK = j => { hand = 0; const S = sy(); if (S[j]) { A.currentTime = S[j][0]; tick(true); if (A.paused) A.play().catch(() => {}); } };
      ['wheel', 'touchmove'].forEach(n => addEventListener(n, e => { if (!(e.target.closest && e.target.closest('.rd-pl'))) hand = Date.now(); }, { passive: true })); addEventListener('keydown', e => { if (/^(Arrow(Up|Down)|Page(Up|Down)|Home|End)$/.test(e.key)) hand = Date.now(); });
      A.addEventListener('play', () => { on = true; hand = 0; if (open === 'au') rpShut(false); auShow(); }); A.addEventListener('pause', auShow); A.addEventListener('timeupdate', () => tick()); A.addEventListener('seeked', () => tick()); A.addEventListener('loadstart', () => { k = q = -1; });
      document.addEventListener('visibilitychange', () => { if (!document.hidden) tick(); }); rd.addEventListener('rd-tts', auOff); rd.addEventListener('rd-stuck', () => { on = true; auShow(); tick(); });
      ap.addEventListener('click', e => {
        const b = e.target.closest('[data-k]'), x = b && b.dataset.k; if (!x) return;
        if (x === 'x') { A.pause(); return auOff(); } if (x === 'go') return jump();
        if (x === 'pp') { hand = 0; return A.paused ? void A.play().catch(() => {}) : A.pause(); }
        if (x === 'rate') { const v = AR[(AR.indexOf(get('dd-my-aur') || '1') + 1) % AR.length]; rate(v); set('dd-my-aur', v); return auShow(); }
        if (x === 'next') { if (sy()[k + 1]) return goK(k + 1); if (i + 1 < C.length) pickA(i + 1, 0, true); return; }
        if (k >= 0 && A.currentTime - sy()[k][0] > 3) return goK(k); if (k > 0) return goK(k - 1); if (i > 0) pickA(i - 1, 0, true); else goK(0);   // 문단 처음에서 3초 안이면 앞 문단
      });
      fetch('/my/data/' + book + '.au.json?v=' + (rd.dataset.v || '')).then(r => r.ok ? r.json() : null).then(d => { KC = d; tick(); }, () => {});
      fetch(rd.dataset.au).then(r => { if (!r.ok) throw 0; return r.json(); }).then(d => {
        C = d.chapters; p.querySelector('.ra-k').textContent = /사람|스님|녹음/.test(d.voice) && !/기계/.test(d.voice) ? LRT.rd_au_h : LRT.rd_au_m;
        const kt = flat((chap.querySelector('.ch-t small') || {}).textContent), here = kt.length > 1 ? C.findIndex(c => c.title.split(' · ').some(x => flat(x) === kt || (flat(x).length > 4 && (kt.includes(flat(x)) || flat(x).includes(kt))))) : -1;   // 지금 읽는 장
        L.innerHTML = C.map((c, j) => '<li><button type="button" data-j="' + j + '"><span>' + lrE(c.title) + (j === here ? ' <em lang="my">' + lrE(LRT.rd_here) + '</em>' : '') + '</span><small>' + mm(c.dur) + '</small></button></li>').join('');
        const s = saved(), sj = s ? C.findIndex(c => c.n === s.n) : -1; if (sj >= 0) pickA(sj, s.t); else pickA(Math.max(0, here), 0);
        if (from()) return; if (auGo) { auGo = false; A.play().catch(stuck); }   // 듣다가 이 장으로 옮겨 온 것 — 이어서 재생
      }).catch(() => { L.innerHTML = '<li lang="my">' + lrE(LRT.rd_au_fail) + '</li>'; });
    };
    if (rd.dataset.au && new URLSearchParams(location.search).get('au') === '1') { history.replaceState(null, '', location.pathname); auGo = true; RP.au || INIT.au(); }
  }
  const mn = document.getElementById('myNotes');
  if (mn) {
    const list = document.getElementById('mnList'), esc = s => String(s || '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
    let tab = posAll().length ? 'r' : 's';
    const draw = () => {
      mn.querySelectorAll('[data-tab]').forEach(b => b.setAttribute('aria-selected', String(b.dataset.tab === tab)));
      ['s', 'w', 'm'].forEach(t => { const n = mn.querySelector('[data-n="' + t + '"]'); if (n) n.textContent = '(' + colGet(t).length + ')'; });
      { const P = posAll(), n = mn.querySelector('[data-n="r"]'); if (n) n.textContent = '(' + P.length + ')';
        ['u', 'b'].forEach(t => { const n = mn.querySelector('[data-n="' + t + '"]'); if (n) n.textContent = '(' + markGet(t === 'u' ? 'my-ul' : 'my-bm').length + ')'; });
        if (tab === 'u' || tab === 'b') {
          const M = markGet(tab === 'u' ? 'my-ul' : 'my-bm').sort((a, b) => parseInt(b.k.slice(0, 8), 36) - parseInt(a.k.slice(0, 8), 36));
          list.innerHTML = M.length ? M.map(x => '<div class="mn-item"><div class="mn-t"><p class="mn-q" lang="' + esc(x.l) + '">' + (tab === 'b' ? '🔖 ' : '') + esc(x.t) + '</p>' + (x.m ? '<p class="mn-memo mn-um">✎ ' + esc(x.m) + '</p>' : '') + '<a class="mn-src" href="' + esc(/^\/my\/read\/[\w./-]+$/.test(x.u) ? x.u + (tab === 'u' ? '#ul=' : '#bm=') + x.k : '/my/') + '">' + esc([x.b, x.s].filter(Boolean).join(' · ')) + '</a> <span class="mn-src">' + esc(new Date(parseInt(x.k.slice(0, 8), 36)).toLocaleDateString()) + '</span></div><button type="button" data-mdel="' + esc(x.k) + '">' + esc(LRT.mn_del) + '</button></div>').join('') : '<p class="muted">' + esc(tab === 'u' ? LRT.mn_ul_empty : LRT.mn_bm_empty) + '</p>'; return;
        }
        if (tab === 'r') { list.innerHTML = P.length ? P.map(x => '<div class="mn-item">' + lrHtml(x) + '<button type="button" data-pdel="' + esc(x.k) + '" aria-label="' + esc(LRT.mn_del + ': ' + x.t) + '">' + esc(LRT.mn_del) + '</button></div>').join('') : '<p class="muted">' + esc(LRT.lr_empty) + '</p>'; return; } }
      const a = colGet(tab), md = n => String(n).replace(/[0-9]/g, d => '၀၁၂၃၄၅၆၇၈၉'[d]);
      if (tab === 'm') { list.innerHTML = a.length ? a.map((x, i) => '<div class="mn-item"><div class="mn-t"><p class="mn-memo">' + esc(x.text) + '</p><a class="mn-src" href="' + esc(x.url) + '">' + esc(x.src) + (x.pg ? ' · ' + esc(mn.dataset.pg.replace('{n}', md(x.pg))) : '') + '</a> <span class="mn-src">' + esc(new Date(x.ts).toLocaleDateString()) + '</span></div><button type="button" data-del="' + i + '">' + esc(mn.dataset.del) + '</button></div>').join('') : '<p class="muted">' + esc(mn.dataset.mempty) + '</p>'; return; }
      list.innerHTML = a.length ? a.map((x, i) => '<div class="mn-item"><div class="mn-t">' + (tab === 's' ? '<p style="margin:0">' + esc(x.my) + '</p><p lang="ko" style="margin:2px 0">' + esc(x.ko) + '</p>' : '<p style="margin:0"><b lang="ko">' + esc(x.ko) + '</b> — ' + esc(x.my) + '</p>') + '<a class="mn-src" href="' + esc(x.url) + '">' + esc(x.src) + '</a></div><button type="button" data-del="' + i + '">' + esc(mn.dataset.del) + '</button></div>').join('') : '<p class="muted">' + esc(mn.dataset.empty) + '</p>';
    };
    mn.addEventListener('click', e => {
      const tb = e.target.closest('[data-tab]'); if (tb) { tab = tb.dataset.tab; draw(); return; }
      const md = e.target.closest('[data-mdel]'); if (md) { markDel(tab === 'u' ? 'my-ul' : 'my-bm', md.dataset.mdel); draw(); return; }
      const pd = e.target.closest('[data-pdel]'); if (pd) { posSet(pd.dataset.pdel, null); draw(); return; }
      const d = e.target.closest('[data-del]'); if (d) { const a = colGet(tab); a.splice(+d.dataset.del, 1); colSet(tab, a); draw(); }
    });
    if (/^#[mub]$/.test(location.hash)) tab = location.hash[1];
    draw(); redraws.push(draw);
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
      // 고른 미얀마어 번역 — /my/learn/ 의 고르기 줄에서 고르고 이 기기에 기억, 과 화면 '이 과 내려받기'도 따름
      let kvSel = ''; try { kvSel = localStorage.getItem('dd-my-kmvar') || ''; } catch (e) {}
      const vOf = x => (kvSel && x.variants && x.variants[kvSel]) || x;
      // Word·TXT 도 고른 번역을 따름 (운영자 요청 2026-12-21) — 번역 하나 판에 docx·txt 가 있으면 그 파일, 없으면 두 번역 함께 판
      const kmWT = (el, x, v) => ['docx', 'txt'].forEach(t => { const a = el.querySelector('a[href$=".' + t + '"]'); const f = v[t] || x[t]; if (a && f) a.href = base + f; });
      // 과마다 내려받기 — palistudy index.json 에 lessons 가 있을 때만 보임 (운영자 요청 2026-12-20). 과마다 PDF 도 고른 번역을 따름(같은 날)
      const lessonDraw = () => {
        if (!ix.lessons || !ix.lessons.length) return;
        const pgT = (km && km.dataset.pg) || ((document.getElementById('kmLdl') || {}).dataset || {}).pg, pgOf = x => pgT ? pgT.replace('{n}', md(x.pages)) + ' · ' + md((x.bytes / 1048576).toFixed(1)) + ' MB' : '';
        const fill = (el, x) => {
          const v = vOf(x), pg = el.querySelector('.km-pg'); if (pg) pg.textContent = pgOf(v);
          const a = el.querySelector('a.pri'); if (a) a.href = base + (v.pdf || x.pdf);
          if (!x.docx) el.querySelectorAll('a[href$=".docx"]').forEach(a => a.remove());
          kmWT(el, x, v);
        };
        const one = document.getElementById('kmLdl');
        if (one) {
          const x = ix.lessons.find(y => y.no === +one.dataset.no);
          if (x) { one.hidden = false; fill(one, x); const vn = one.querySelector('.km-vn'); if (vn) { const t = x.variants && x.variants[kvSel] && one.dataset['v' + kvSel]; vn.hidden = !t; vn.textContent = t || ''; } }
        }
        const all = document.getElementById('kmLdlAll');
        if (all) { all.hidden = false; all.querySelectorAll('li[data-no]').forEach(li => { const x = ix.lessons.find(y => y.no === +li.dataset.no); if (!x) { li.remove(); return; } fill(li, x); }); }
      };
      if (km) {
        // index.json 에 아직 없는 판(새로 더한 판이 만들어지기 전)은 숨김 — 누르면 없는 파일이 되지 않게 (2026-12-20)
        km.querySelectorAll('li[data-key]').forEach(li => { li.hidden = !ix.books.some(b => b.key === li.dataset.key); });
        // 미얀마어 번역 고르기 (운영자 요청 2026-12-20) — 판에 variants(easy·pitaka)가 있으면 고르기 줄을 보이고, 고른 번역에 맞춰 PDF 주소·쪽 수를 바꿈
        const kv = document.getElementById('kmVar'), pgTx = x => km.dataset.pg.replace('{n}', md(x.pages)) + ' · ' + md((x.bytes / 1048576).toFixed(1)) + ' MB';
        const kmDraw = () => {
          ix.books.forEach(b => {
            const li = km.querySelector('[data-key="' + b.key + '"]'); if (!li) return;
            const x = vOf(b);
            const pg = li.querySelector('.km-pg'); if (pg) pg.textContent = pgTx(x);
            const a = li.querySelector('a.pri'); if (a) a.href = base + (x.pdf || b.key + '.pdf');
            kmWT(li, b, x);
          });
          if (kv) kv.querySelectorAll('.km-vb').forEach(bt => bt.setAttribute('aria-checked', bt.dataset.v === kvSel ? 'true' : 'false'));
          lessonDraw();
        };
        if (kv && ix.books.some(b => b.variants)) {
          kv.hidden = false;
          kv.addEventListener('click', ev => { const bt = ev.target.closest('.km-vb'); if (!bt) return; kvSel = bt.dataset.v; try { localStorage.setItem('dd-my-kmvar', kvSel); } catch (e) {} kmDraw(); });
          kv.addEventListener('keydown', ev => { // 고르기 줄 안 ← → 로 옮기기 (radiogroup)
            if (ev.key !== 'ArrowRight' && ev.key !== 'ArrowLeft') return;
            const bs = [...kv.querySelectorAll('.km-vb')], i = bs.indexOf(document.activeElement); if (i < 0) return;
            const n = bs[(i + (ev.key === 'ArrowRight' ? 1 : bs.length - 1)) % bs.length]; n.focus(); n.click(); ev.preventDefault();
          });
        } else kvSel = '';
        kmDraw();
      } else lessonDraw();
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
          if (box && L) { box.innerHTML = K.renderLesson(L); colShow(); if (L.title_my) document.title = L.title_my + ' · ' + document.title.split(' · ').slice(-2).join(' · '); }
          else if (waiting()) fail();
        }
        kmR.dataset.kmKey = key;
      });
    }).catch(() => { if (waiting()) fail(); });
  }
  // 「경전으로 배우는 한국어」 연습 문제 (kmbook.js exHtml — 운영자 요청 2026-12-20): 보기를 누르면 바로 맞고 틀림, 대역 맞추기는 '정답 확인'
  document.addEventListener('click', ev => {
    const o = ev.target.closest && ev.target.closest('.km-opt');
    if (o) {
      const q = o.closest('.km-q'), a = +q.dataset.a, i = +o.dataset.i, res = q.querySelector('.km-qres');
      q.querySelectorAll('.km-opt').forEach(b => { b.classList.remove('ok', 'bad'); b.setAttribute('aria-pressed', 'false'); });
      o.setAttribute('aria-pressed', 'true');
      const good = q.querySelector(`.km-opt[data-i="${a}"]`);
      if (i === a) { o.classList.add('ok'); res.textContent = '✓ မှန်ပါသည်'; res.className = 'km-qres ok'; }
      else { o.classList.add('bad'); if (good) good.classList.add('ok'); res.textContent = '✗ မှားသည် — အဖြေ: ' + (good ? good.textContent : ''); res.className = 'km-qres bad'; }
      return;
    }
    const c = ev.target.closest && ev.target.closest('.km-mcheck');
    if (c) {
      c.closest('.km-mt').querySelectorAll('select[data-a]').forEach(sel => {
        const r = sel.parentNode.querySelector('.km-mres'), a = sel.dataset.a, ok = sel.value === a;
        r.textContent = ok ? '✓' : '✗ ' + (sel.options[+a + 1] ? sel.options[+a + 1].textContent : '');
        r.className = 'km-mres ' + (ok ? 'ok' : 'bad');
      });
    }
  });
  // 문장마다 풀이의 '앞과 같음'·'앞 설명' 링크: 접힌 풀이 안이면 펼치고 그곳으로 (운영자 요청 2026-12-20)
  document.addEventListener('click', ev => {
    const a = ev.target.closest && ev.target.closest('a[href^="#km-s"]'); if (!a) return;
    const t = document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1))); if (!t) return;
    ev.preventDefault();
    for (let d = t.closest('details'); d; d = d.parentElement && d.parentElement.closest('details')) d.open = true;
    t.scrollIntoView({ block: 'start' }); history.replaceState(null, '', a.getAttribute('href'));
    if (!t.hasAttribute('tabindex')) t.setAttribute('tabindex', '-1'); t.focus({ preventScroll: true });
  });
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
    draw(); redraws.push(draw);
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
  // 「한국의 미얀마 사원」 (/my/temples/) — 주소 복사 · '이 절 정보 고치기' · 알려 주기 보내기 (운영자 요청 2026-12-17)
  // 보낸 글은 /api/mytemple 이 비공개 창고에 두고 운영자에게 메일 — 운영자가 확인한 뒤에만 페이지에 올라감
  {
    const form = document.getElementById('tpForm');
    if (form) {
      const M = JSON.parse(form.dataset.msg || '{}'), msg = document.getElementById('tpMsg'), t0 = Date.now();
      const say = (t, bad) => { msg.textContent = t; msg.className = bad ? 'bad' : 'ok'; };
      document.addEventListener('click', e => {
        const c = e.target.closest('.tp-copy');
        if (c) { const done = () => { const o = c.textContent; c.textContent = '✓'; setTimeout(() => { c.textContent = o; }, 1500); };
          if (navigator.clipboard) navigator.clipboard.writeText(c.dataset.copy).then(done, () => {}); return; }
        const f = e.target.closest('.tp-fix');
        if (f) { form.kind.value = 'fix'; form.temple.value = f.dataset.temple || ''; setTimeout(() => form.body.focus(), 50); }
      });
      form.addEventListener('submit', async e => {
        e.preventDefault();
        const body = form.body.value.trim();
        if (!body) { say(M.empty, 1); form.body.focus(); return; }
        const btn = form.querySelector('button[type=submit]'); btn.disabled = true; say(M.busy);
        try {
          const r = await fetch('/api/mytemple', { method: 'POST', headers: { 'content-type': 'application/json' },
            body: JSON.stringify({ action: 'create', kind: form.kind.value, temple: form.temple.value, body, contact: form.contact.value, website: form.website.value, t: t0 }) });
          const j = await r.json().catch(() => ({}));
          if (j.ok) { say(M.ok); form.reset(); }
          else say(j.code === 'slow' ? M.slow : j.code === 'many' ? M.many : j.code === 'empty' ? M.empty : M.err, 1);
        } catch (er) { say(M.err, 1); }
        btn.disabled = false;
      });
    }
  }
  // 「한국어 교재」 영상·소리 그 자리에서 재생 + 따라 쓰기 (운영자 요청 2026-12-19) — tools/my_textbook.mjs 가 만든 .tb-media·.tb-tr
  const tbBody = document.querySelector('.tb-body');
  if (tbBody) {
    const D = tbBody.dataset;
    // ① 영상·소리: 단추를 누르면 그 자리에 재생기(iframe), 다시 누르면 닫음 — 한 번에 하나만 열어 둠
    const closeM = box => { const m = box.closest('.tb-media'); m.classList.remove('on'); box.innerHTML = ''; const b = m.querySelector('.tb-mbtn'); b.textContent = b.dataset.t; b.setAttribute('aria-expanded', 'false'); };
    tbBody.querySelectorAll('.tb-media').forEach(m => {
      const b = m.querySelector('.tb-mbtn'), box = m.querySelector('.tb-mbox');
      b.dataset.t = b.textContent; b.setAttribute('aria-expanded', 'false');
      b.addEventListener('click', () => {
        if (m.classList.contains('on')) { closeM(box); return; }
        tbBody.querySelectorAll('.tb-media.on .tb-mbox').forEach(closeM);
        const f = document.createElement('iframe');
        f.src = m.dataset.src; f.title = (m.querySelector('.tb-mlab') || b).textContent.trim();
        f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true;
        f.referrerPolicy = 'strict-origin-when-cross-origin';
        box.appendChild(f); m.classList.add('on');
        b.textContent = '✕ ' + (D.mClose || 'Close'); b.setAttribute('aria-expanded', 'true');
      });
    });
    // ①-2 빈칸 입력 칸: 이 기기에 저장(dd-my-tb-ans {'주소#순번': 답}) — 원서에 정답이 없어 채점은 하지 않음
    // ①-3 답 쓰는 방법 (운영자 요청 2026-12-19 '하얀 캔버스와 타자 두 가지 모두'): 쓰기 자리마다 손글씨 칸과 입력 칸을 둘 다 두고
    //      (2026-12-20: 맨 위 한꺼번에 바꾸기 줄은 없앰 — 아래 ①-3b 문제마다 단추). 흐린 글자가 있는 따라 쓰기 칸은 늘 손글씨.
    const mk = (t, c) => { const e = document.createElement(t); if (c) e.className = c; return e; };
    const orig = [...tbBody.querySelectorAll('input.tb-blank')];
    // ①-4 정답 (운영자 요청 2026-12-19): 원서 부록에 실린 정답(data-ans: {절 번호: [빈칸 차례대로]})을 '연습 문제' 칸의 빈칸에, 음절 표는 빌드가 계산해 둔 data-ans
    try {
      const AN = D.ans ? JSON.parse(D.ans) : null;
      if (AN) {
        let key = '', prac = false, i = 0;
        [...tbBody.children].forEach(n => {
          if (n.tagName === 'H2') { const m = n.textContent.trim().match(/^(\d+-\d+)\s/); key = m ? m[1] : ''; prac = false; i = 0; return; }
          if (n.tagName === 'H3') { prac = /^연습 문제/.test(n.textContent.trim()); return; }
          if (!prac || !AN[key]) return;
          n.querySelectorAll('input.tb-blank').forEach(inp => { const a = AN[key][i++]; if (a) { inp.dataset.ans = a; inp.dataset.grp = key; } });
        });
      }
    } catch (e) {}
    orig.forEach((el, i) => {
      el.dataset.k = location.pathname + '#' + i;
      const c = mk('span', 'tb-tr tb-tr-in'); c.dataset.g = '';
      const sz = +el.getAttribute('size') || 0;
      if (el.classList.contains('tb-blank-l') || el.classList.contains('tb-blank-c')) c.classList.add('wide');
      else c.style.width = `min(100%, ${Math.max(5, sz * 1.15 + 2.5)}em)`;
      if (el.dataset.ans) { c.dataset.ans = el.dataset.ans; c.dataset.grp = el.dataset.grp; if (el.dataset.ex) c.dataset.ex = '1'; }
      el.after(c);
    });
    const frees = [...tbBody.querySelectorAll('.tb-tr')].filter(el => !el.dataset.g && !el.classList.contains('tb-tr-in'));
    frees.forEach((el, i) => {
      el.classList.add('tb-free');
      const inp = mk('input', 'tb-blank tb-free-in');
      Object.assign(inp, { type: 'text', autocomplete: 'off', spellcheck: false });
      inp.setAttribute('autocapitalize', 'off'); inp.lang = 'ko'; inp.dataset.k = location.pathname + '#c' + i;
      if (el.dataset.ans) { inp.dataset.ans = el.dataset.ans; if (el.dataset.grp) inp.dataset.grp = el.dataset.grp; if (el.dataset.ex) inp.dataset.ex = '1'; }
      el.after(inp);
    });
    const bls = tbBody.querySelectorAll('input.tb-blank');
    if (bls.length) {
      let A = {}; try { A = JSON.parse(get('dd-my-tb-ans') || '{}') || {}; } catch (e) {}
      const first0 = tbBody.querySelector('input.tb-blank, .tb-tr').closest('p, li, table, .tb-dlg, .tb-tw, .tb-wr');
      const topOf = el => { let n = el; while (n && n.parentElement !== tbBody) n = n.parentElement; return n; };
      const first = first0 && (topOf(first0) || first0);
      // ①-3b 문제마다 손글씨·자판 바꾸기 (운영자 요청 2026-12-20): 제목(##·###) 사이를 한 문제로 보고, 쓰기 자리가 있는 문제마다 첫 쓰기 자리 앞에 '✎ 손으로 · ⌨️ 자판으로' 단추.
      //      고른 것은 이 기기에 기억(dd-my-tb-qwm {'주소#q문제 순번': 'pen'|'key'}) — 짝 칸에 tb-qp·tb-qk.
      const QS = []; {
        const qOf = new Map(); let q = 0;
        [...tbBody.children].forEach(n => { if (n.tagName === 'H2' || n.tagName === 'H3') q++; qOf.set(n, q); });
        const M = new Map();
        const add = (el, typ) => { const t = topOf(el); if (!t) return; const qi = qOf.get(t); if (!M.has(qi)) M.set(qi, { qi, s: [] }); M.get(qi).s.push([el, el.nextElementSibling, typ]); };
        orig.forEach(el => add(el, 'in')); frees.forEach(el => add(el, 'free'));
        M.forEach(o => { o.s.sort((x, y) => x[0].compareDocumentPosition(y[0]) & 4 ? -1 : 1); o.top = topOf(o.s[0][0]); QS.push(o); });
      }
      let QW = {}; try { QW = JSON.parse(get('dd-my-tb-qwm') || '{}') || {}; } catch (e) {}
      const qKey = o => location.pathname + '#q' + o.qi;
            const qApply = o => {
        const m = QW[qKey(o)] || '';
        o.s.forEach(([a, b]) => [a, b].forEach(x => { if (!x) return; x.classList.toggle('tb-qp', m === 'pen'); x.classList.toggle('tb-qk', m === 'key'); }));
        if (!o.bt) return;
        let eff = m;
        if (!eff) { const ins = o.s.filter(x => x[2] === 'in').length; eff = ins === o.s.length ? 'key' : ins === 0 ? 'pen' : ''; }
        o.bt.forEach(x => x.setAttribute('aria-pressed', String(x.dataset.v === eff)));
      };
      const qAll = () => QS.forEach(qApply);
      // 2026-12-20 운영자 요청: 맨 위 '답 쓰는 방법'(모두 한꺼번에 바꾸기) 줄은 없앰 — 문제마다 단추로만 바꿈.
      if (first && D.blHint && !tbBody.querySelector('.tb-blhint')) { const h = mk('p', 'tb-blhint'); h.textContent = '✏️ ' + D.blHint; first.before(h); }
      QS.forEach(o => {
        const box = mk('div', 'tb-qwm'); box.setAttribute('role', 'group'); box.setAttribute('aria-label', D.qwm || '');
        o.bt = [['pen', D.qwmPen], ['key', D.qwmKey]].map(([v, t]) => { const x = mk('button'); x.type = 'button'; x.dataset.v = v; x.textContent = t || v; box.append(x); return x; });
        o.bt.forEach(x => x.addEventListener('click', () => { QW[qKey(o)] = x.dataset.v; set('dd-my-tb-qwm', JSON.stringify(QW)); qApply(o); }));
        const t = o.top;
        t.before(box);
      });
      qAll();
      let tmr = 0;
      bls.forEach((el, i) => {
        const k = el.dataset.k;
        el.setAttribute('aria-label', `${D.blLab || ''} ${i + 1}`);
        if (A[k]) el.value = A[k];
        const fit = () => { if (el.classList.contains('tb-free-in')) return; el.style.width = el.value ? `max(${el.getAttribute('size')}ch, ${el.value.length * 1.15 + 1.5}em)` : ''; };
        fit();
        el.addEventListener('input', () => {
          fit(); const v = el.value; if (v) A[k] = v; else delete A[k];
          clearTimeout(tmr); tmr = setTimeout(() => set('dd-my-tb-ans', JSON.stringify(A)), 400);
        });
        el.addEventListener('keydown', e => {
          if (e.key !== 'Enter') return; e.preventDefault();
          const vis = [...bls].filter(x => x.offsetParent); const n = vis[vis.indexOf(el) + 1]; if (n) n.focus(); else el.blur();
        });
      });
    }
    // ② 따라 쓰기: 흐린 글자(data-g) 위를 손가락·마우스로 그림, 지우기 단추. 그린 선은 0~1 자리로 적어 두어 화면 크기가 바뀌어도 다시 그림.
    const trs = tbBody.querySelectorAll('.tb-tr');
    if (trs.length) {
      const t0 = [...trs].find(x => x.dataset.g), first = t0 && t0.closest('.tb-tw, .tb-wr');
      if (first && D.trHint) { const h = document.createElement('p'); h.className = 'tb-trhint'; h.textContent = '✍ ' + D.trHint; first.before(h); }
      const fontK = getComputedStyle(document.body).getPropertyValue('--ko-font') || '';
      trs.forEach(el => {
        const g = el.dataset.g || '';
        const cv = document.createElement('canvas');
        cv.setAttribute('role', 'img'); cv.setAttribute('aria-label', `${D.trLab || ''} — ${g}`);
        const btn = document.createElement('button');
        btn.type = 'button'; btn.className = 'tb-trclr'; btn.textContent = '⌫'; btn.title = D.trClear || ''; btn.setAttribute('aria-label', `${D.trClear || ''} — ${g}`);
        el.append(cv, btn);
        const strokes = []; let cur = null, W = 0, H = 0;
        const ctx = cv.getContext('2d');
        const draw = () => {
          const g = el.dataset.g || '';
          const r = cv.getBoundingClientRect(); const dpr = window.devicePixelRatio || 1;
          W = r.width; H = r.height; if (!W || !H) return;
          cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
          ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
          const col = getComputedStyle(el).color;
          // 가운데 점선(쓰기 칸 느낌)
          ctx.save(); ctx.strokeStyle = col; ctx.globalAlpha = .18; ctx.setLineDash([4, 4]); ctx.lineWidth = 1;
          ctx.beginPath(); ctx.moveTo(0, H / 2); ctx.lineTo(W, H / 2); ctx.stroke(); ctx.restore();
          // 흐린 본 글자 — 칸 높이의 70%, 넓이를 넘으면 줄임
          let fs = H * .7; ctx.font = `500 ${fs}px ${fontK || ''} "Noto Sans KR","Noto Sans CJK KR","Apple SD Gothic Neo","Malgun Gothic",sans-serif`;
          const tw = ctx.measureText(g).width; if (tw > W * .92) { fs *= W * .92 / tw; ctx.font = ctx.font.replace(/[\d.]+px/, fs + 'px'); }
          ctx.save(); ctx.fillStyle = col; ctx.globalAlpha = .2; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillText(g, W / 2, H / 2 + fs * .04); ctx.restore();
          // 따라 쓴 선
          ctx.save(); ctx.strokeStyle = getComputedStyle(el).getPropertyValue('--tr-ink').trim() || col; ctx.lineCap = ctx.lineJoin = 'round'; ctx.lineWidth = Math.max(3, fs / 12);
          strokes.forEach(s => { ctx.beginPath(); s.forEach((p, i) => i ? ctx.lineTo(p[0] * W, p[1] * H) : ctx.moveTo(p[0] * W, p[1] * H)); if (s.length === 1) ctx.lineTo(s[0][0] * W + .1, s[0][1] * H); ctx.stroke(); });
          ctx.restore();
        };
        const pt = e => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height]; };
        cv.addEventListener('pointerdown', e => { e.preventDefault(); cv.setPointerCapture(e.pointerId); cur = [pt(e)]; strokes.push(cur); draw(); });
        cv.addEventListener('pointermove', e => { if (!cur) return; e.preventDefault(); cur.push(pt(e)); draw(); });
        const end = () => { cur = null; };
        cv.addEventListener('pointerup', end); cv.addEventListener('pointercancel', end);
        btn.addEventListener('click', () => { strokes.length = 0; draw(); });
        el._draw = draw;
        new ResizeObserver(draw).observe(cv);
        if (document.fonts && document.fonts.ready) document.fonts.ready.then(draw);
      });
    }
  }
  // ②-5 듣고 동그라미 = 하나 고르기 (운영자 요청 2026-12-19): 누르면 그 글자에 동그라미, 다시 누르면 풂, ← → 로 옮김. 이 기기에 저장(dd-my-tb-ans '주소#ch<장-절>-<번호>')
  if (tbBody) {
    const chs = [...tbBody.querySelectorAll('.tb-ch')];
    if (chs.length) {
      let A = {}; try { A = JSON.parse(get('dd-my-tb-ans') || '{}') || {}; } catch (e) {}
      const save = () => set('dd-my-tb-ans', JSON.stringify(A));
      chs.forEach(g => {
        const k = location.pathname + '#ch' + g.dataset.grp + '-' + g.dataset.i;
        const ops = [...g.querySelectorAll('.tb-opt')];
        const pick = (o, keep) => {
          ops.forEach(x => x.setAttribute('aria-checked', String(x === o)));
          ops.forEach(x => x.tabIndex = (o ? x === o : x === ops[0]) ? 0 : -1);
          if (!keep) { if (o) A[k] = o.textContent; else delete A[k]; save(); }
          g.dispatchEvent(new Event('tbpick'));
        };
        pick(ops.find(x => x.textContent === A[k]) || null, true);
        ops.forEach((o, i) => {
          o.addEventListener('click', () => pick(o.getAttribute('aria-checked') === 'true' ? null : o));
          o.addEventListener('keydown', e => {
            const d = e.key === 'ArrowRight' || e.key === 'ArrowDown' ? 1 : e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 0;
            if (!d) return; e.preventDefault();
            const t = ops[(i + d + ops.length) % ops.length]; pick(t); t.focus();
          });
        });
      });
    }
  }
  // ③ 정답 확인 (운영자 요청 2026-12-19): 정답이 있는 쓰기 자리 묶음(연습 문제 절·음절 표)마다 '정답 확인' 단추 —
  //    자판 칸은 ✓·✗ 와 정답, 손글씨 칸은 정답 글자를 흐리게 깔아 스스로 견줌. 다시 누르면 숨김. 정답은 원서 부록·한글 짜임으로만(지어내지 않음).
  if (tbBody) {
    const D = tbBody.dataset;
    const items = [...tbBody.querySelectorAll('[data-ans]')].filter(x => x.tagName === 'INPUT' || x.classList.contains('tb-tr') || x.classList.contains('tb-ch'));
    const groups = new Map();
    items.forEach(x => {
      const box = x.closest('.tb-tw') || null;
      const gk = box ? box : 'g:' + (x.dataset.grp || '');
      if (!groups.has(gk)) groups.set(gk, []);
      groups.get(gk).push(x);
    });
    const nrm = v => String(v || '').normalize('NFC').replace(/[\s.,!?·~\-"“”'‘’()]/g, '');
    const okAns = (v, a) => {
      const u = nrm(v);
      if (a === '∅') return !u; // 비워 두는 것이 정답 (예: 시간 낱말 '오늘'·'내일' 뒤 '-에')
      if (!u) return null;
      return a.split('|').some(x => { const t = nrm(x); return u === t || u.replace(/(이|가|은|는|을|를)$/, '') === t || (t.length > 1 && u.endsWith(t)); });
    };
    groups.forEach(list => {
      const last = list[list.length - 1];
      const at = last.closest('.tb-tw, p, li, .tb-wr, .tb-dlg, .tb-ch') || last;
      const bar = document.createElement('div'); bar.className = 'tb-ck';
      const b = document.createElement('button'); b.type = 'button'; b.textContent = '✔ ' + (D.ck || '');
      const out = document.createElement('span'); out.className = 'tb-ckout'; out.setAttribute('aria-live', 'polite');
      bar.append(b, out); at.after(bar);
      let on = false;
      const clear = () => {
        list.forEach(x => {
          x.classList.remove('ck-ok', 'ck-bad');
          x.querySelectorAll && x.querySelectorAll('.tb-opt').forEach(o => o.classList.remove('ck-ok', 'ck-bad', 'ck-right'));
          if (x._badge) { x._badge.remove(); x._badge = null; }
          if (x.classList.contains('tb-tr') && x._draw) { x.dataset.g = ''; x._draw(); }
        });
        out.textContent = ''; b.textContent = '✔ ' + (D.ck || ''); on = false;
      };
      b.addEventListener('click', () => {
        if (on) return clear();
        let n = 0, m = 0, pen = 0;
        list.forEach(x => {
          if (!x.offsetParent) return; // 숨은 짝 칸은 건너뜀
          const a = x.dataset.ans, show = a === '∅' ? (D.ckNone || '∅') : a.split('|')[0];
          // 예시 답 (운영자 결정 2026-12-20): 답이 여럿일 수 있는 칸은 맞고 틀림을 따지지 않고 보기 답만 보임
          if (x.dataset.ex && x.tagName === 'INPUT') {
            const s = document.createElement('span'); s.className = 'tb-ckb ex'; s.setAttribute('lang', 'ko');
            s.textContent = `${D.ckEx || ''}: ${show}`; x.after(s); x._badge = s; return;
          }
          if (x.classList.contains('tb-ch')) {
            const sel = x.querySelector('.tb-opt[aria-checked="true"]'), r = sel ? okAns(sel.textContent, a) : null; m++;
            x.querySelectorAll('.tb-opt').forEach(o => { if (a.split('|').some(t => nrm(t) === nrm(o.textContent))) o.classList.add('ck-right'); });
            if (sel) sel.classList.add(r ? 'ck-ok' : 'ck-bad');
            if (r) n++;
            const s = document.createElement('span'); s.className = 'tb-ckb ' + (r ? 'ok' : r === null ? 'emp' : 'bad');
            s.textContent = r ? '✓' : r === null ? `${D.ckAns || ''}: ${show}` : `✗ ${D.ckAns || ''}: ${show}`; s.setAttribute('lang', 'ko');
            x.append(s); x._badge = s;
          } else if (x.tagName === 'INPUT') {
            const r = okAns(x.value, a); m++;
            if (r) { n++; x.classList.add('ck-ok'); }
            else x.classList.add('ck-bad');
            const s = document.createElement('span'), inT = !!x.closest('.tb-tw');
            s.className = 'tb-ckb ' + (r ? 'ok' : r === null ? 'emp' : 'bad');
            s.textContent = r ? '✓' : r === null ? (inT ? show : `${D.ckAns || ''}: ${show}`) : (inT ? `✗ ${show}` : `✗ ${D.ckAns || ''}: ${show}`); s.setAttribute('lang', 'ko');
            x.after(s); x._badge = s;
          } else if (x._draw) { x.dataset.g = show; x._draw(); pen++; }
        });
        out.textContent = [m ? (D.ckScore || '{n} / {m}').replace('{n}', n).replace('{m}', m) : '', pen ? (D.ckPen || '') : ''].filter(Boolean).join(' · ');
        b.textContent = D.ckHide || ''; on = true;
      });
    });
  }
  // 방문 통계 — 도서관과 같은 기기 번호(dd-vid), 관리자 기기(dd-notrack)는 보내지 않음
  // 관리자 열쇠가 저장된 기기는 아직 표시(dd-notrack)가 없어도 저절로 뺌 (운영자 요청 2026-12-24 — '다시 세기'를 고른 기기('false')는 그대로 셈)
  try {
    if (get('dd-notrack') === null && (get('dd-gh-token') || Object.keys(localStorage).some(k => /sveltia/i.test(k) && /"token"\s*:\s*"[^"]+"/.test(get(k) || '')))) set('dd-notrack', 'true');
    if (navigator.sendBeacon && location.protocol === 'https:' && get('dd-notrack') !== 'true') {
      let v = ''; try { v = JSON.parse(get('dd-vid') || '""'); } catch (e) {}
      if (!/^[0-9a-z]{8,24}$/.test(v)) { v = Math.random().toString(36).slice(2, 12) + Date.now().toString(36).slice(-4); set('dd-vid', JSON.stringify(v)); }
      navigator.sendBeacon('/api/hit', JSON.stringify({ p: location.pathname, t: document.title, r: document.referrer, v }));
    }
  } catch (e) {}
  // ── 검색 (운영자 요청 2026-12-20) ── 찾기 파일 /my/search.json (tools/my_search.mjs) 을 받아 이 기기에서 찾음.
  // 미얀마어는 빈칸·문장부호를 빼고도 견주고(띄어쓰기 차이), 겹글자 순서 차이(့်/့)·ဦ 를 맞춤. 로마자는 ā=a 처럼 부호를 무시.
  const NZ = s => String(s).normalize('NFC').replace(/[\u200b-\u200d\ufeff\u00ad]/g, '')
    .replace(/\u103a\u1037/g, '\u1037\u103a').replace(/\u1025\u102e/g, '\u1026').toLowerCase()
    .replace(/[a-z\u00c0-\u024f\u1e00-\u1eff]+/g, w => w.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ṁ|ṃ/g, 'm'))
    .replace(/\s+/g, ' ').trim();
  const CP = s => s.replace(/[\s\u104a\u104b.,;:!?'"“”‘’()\[\]{}·…\-–—_/|*#~<>«»「」『』〈〉《》]/g, '');
  // 미얀마어는 글자 묶음(음절) 가운데에서 끊긴 자리는 찾은 것으로 치지 않음 — 'ဒါန' 로 'ဒါန်'·'ဒါန္တ'·'ကာ' 앞 'က' 가 잡히지 않게 (ံ ့ း 는 붙어도 됨: ဒါနံ)
  const MYM = /[\u102b-\u1035\u1039-\u103e\u1056-\u1059\u105e-\u1060\u1062-\u1064\u1067-\u106d\u1071-\u1074\u1082-\u108d\u108f\u109a-\u109d]/;
  const hasQ = (h, q) => {
    if (!/[\u1000-\u109f]/.test(q)) return h.includes(q);
    for (let i = h.indexOf(q); i >= 0; i = h.indexOf(q, i + 1)) if (!MYM.test(h.charAt(i + q.length)) && h.charAt(i - 1) !== '\u1039') return true;
    return false;
  };
  const reEsc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
  const escH = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const MYDJ = n => String(n).replace(/[0-9]/g, d => '၀၁၂၃၄၅၆၇၈၉'[d]);
  const MYLA = x => /[\u1000-\u109f]/.test(x) ? '(?!' + MYM.source + ')' : '';
  const tokRe = toks => toks.length ? new RegExp(toks.map(x => reEsc(x) + MYLA(x)).join('|'), 'gi') : null;
  const markIn = (t, toks) => { const h = escH(t); if (!toks.length) return h; return h.replace(new RegExp(toks.map(x => reEsc(escH(x)) + MYLA(x)).join('|'), 'gi'), m => `<mark>${m}</mark>`); };
  // 로마자 빠알리 → 미얀마 문자로 적힌 빠알리도 찾기 (운영자 요청 2026-12-20 '영어나 빠알리어로도 검색')
  // 미얀마 문자 줄을 '접은 로마자'(부호 없는 a~z)로 바꿔 견줌 — 음절 첫 글자는 대문자(음절 가운데에서 시작·끝나는 곳은 찾은 것으로 치지 않음),
  // 미얀마 고유어 음절(ို·ဲ·ော် 등)과 다른 글자는 빈칸. 끝 a 가 없는 미얀마 꼴(နိဗ္ဗာန် = nibbān)은 찾을 말 끝 a 를 뗀 꼴로, 그 음절이 ် 로 끝날 때만.
  // 긴 모음은 á í ú 로 적어 둠 — 찾을 말에 ā ī ū 가 있으면 길이까지 맞춤(dāna 로 ဝေဒနာ vedanā 가 잡히지 않게), 부호 없이 쓰면(dana) 길이는 보지 않음.
  const RC = { 'က': 'k', 'ခ': 'kh', 'ဂ': 'g', 'ဃ': 'gh', 'င': 'n', 'စ': 'c', 'ဆ': 'ch', 'ဇ': 'j', 'ဈ': 'jh', 'ဉ': 'n', 'ည': 'nn', 'ဋ': 't', 'ဌ': 'th', 'ဍ': 'd', 'ဎ': 'dh', 'ဏ': 'n', 'တ': 't', 'ထ': 'th', 'ဒ': 'd', 'ဓ': 'dh', 'န': 'n', 'ပ': 'p', 'ဖ': 'ph', 'ဗ': 'b', 'ဘ': 'bh', 'မ': 'm', 'ယ': 'y', 'ရ': 'r', 'လ': 'l', 'ဝ': 'v', 'သ': 's', 'ဟ': 'h', 'ဠ': 'l', 'အ': '', 'ဿ': 'ss' };
  const RIV = { 'ဣ': 'i', 'ဤ': 'í', 'ဥ': 'u', 'ဦ': 'ú', 'ဧ': 'e', 'ဩ': 'o' }, RMED = { 'ျ': 'y', 'ြ': 'r', 'ွ': 'v', 'ှ': 'h' };
  // s(NFC) → 접은 로마자, map 이면 글자마다 [원글 시작, 끝]
  function myRom(s, map) {
    let out = '';
    const pos = []; { let o = 0; for (const c of s) { pos.push(o); o += c.length; } pos.push(o); }
    const ch = [...s]; let i = 0, prev = false;
    const sep = () => { if (out && out[out.length - 1] !== ' ') { out += ' '; if (map) map.push([pos[i], pos[i]]); } prev = false; };
    while (i < ch.length) {
      const c = ch[i];
      if (RC[c] === undefined && !RIV[c]) { sep(); i++; continue; }
      const st = i; let cons = RIV[c] ? '' : RC[c], vow = RIV[c] || 'a', bad = 0, nas = 0;
      i++;
      if (ch[i] === '\u1039' || (c === 'င' && ch[i] === '\u103a' && ch[i + 1] === '\u1039')) {   // 겹자음 앞 자음·kinzi — 앞 음절 받침
        const n = c === 'င' && ch[i] === '\u103a' ? 2 : 1, add = c === 'င' ? 'n' : cons;
        if (prev && add) { out += add; if (map) for (let k = 0; k < add.length; k++) map.push([pos[st], pos[st + n + 1]]); } else sep();
        i += n; continue;
      }
      let med = ''; while (RMED[ch[i]]) { med += RMED[ch[i]]; i++; }
      let e = 0;
      for (; i < ch.length; i++) {
        const m = ch[i];
        if (m === 'ေ') { e = 1; vow = 'e'; } else if (m === 'ာ' || m === 'ါ') vow = e ? 'o' : 'á';
        else if (m === 'ိ') vow = 'i'; else if (m === 'ီ') vow = 'í'; else if (m === 'ု') { if (vow === 'i') bad = 1; vow = 'u'; } else if (m === 'ူ') vow = 'ú';
        else if (m === 'ံ') nas = 1; else if (m === '\u103a') { if (e) bad = 1; else vow = ''; }
        else if (m === 'း' || m === '့') {} else if (m === 'ဲ' || m === 'ၚ') bad = 1; else break;
      }
      let r = cons + med + vow + (nas ? 'm' : '');
      if (bad || !r) { sep(); continue; }
      if (prev && out.endsWith('m') && /^[kgcjtd]/.test(r)) out = out.slice(0, -1) + 'n';   // ံ + 자음 → n (သံဃာ = sangha)
      r = r[0].toUpperCase() + r.slice(1);
      out += r; if (map) for (let k = 0; k < r.length; k++) map.push([pos[st], pos[i]]);
      prev = true;
    }
    return out;
  }
  const FOLD = s => s.replace(/á/g, 'a').replace(/í/g, 'i').replace(/ú/g, 'u');
  // 찾을 말 → [꼴, 끝 a 뗌, 길이까지 맞춤]
  const QF = q => String(q).normalize('NFC').toLowerCase().replace(/ā/g, '1').replace(/ī/g, '2').replace(/ū/g, '3').normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/1/g, 'á').replace(/2/g, 'í').replace(/3/g, 'ú').replace(/[^a-záíú]/g, '').replace(/m(?=[kgcjtd])/g, 'n').replace(/w/g, 'v');
  const qVars = q => {
    const ex = /[āīūĀĪŪ]/.test(String(q).normalize('NFC')), f0 = QF(q), f = ex ? f0 : FOLD(f0); if (f.length < 3) return [];
    const v = [[f, 0, ex]]; if (f.length >= 4 && f.endsWith('a')) v.push([f.slice(0, -1), 1, ex]); return v;
  };
  const isU = x => !!x && x !== ' ' && x !== x.toLowerCase();
  const isB = (C, k) => k >= C.length || C[k] === ' ' || isU(C[k]);
  const VW = /[AEIOUÁÍÚ]/;
  // 한 줄에서 찾기 — 음절 첫머리에서 시작해 음절 끝에서 끝나고, 가운데에 모음만인 음절(အ…)이 끼지 않게. 낱말 첫머리면 2, 낱말 가운데면 1
  function romAt(C, L, F, v, cut, ex, cb) {
    const H = ex ? L : F;
    for (let i = H.indexOf(v); i >= 0; i = H.indexOf(v, i + 1)) {
      const e = i + v.length;
      if (!isU(C[i]) || !isB(C, e) || (cut && !isU(C[e - 1]))) continue;
      let ok = true; for (let k = i + 1; k < e; k++) if (VW.test(C[k])) { ok = false; break; }
      if (ok && cb(i, e) === false) return;
    }
  }
  function romHit(C, L, F, vars) {
    let best = 0;
    for (const [v, cut, ex] of vars) romAt(C, L, F, v, cut, ex, i => { best = Math.max(best, !i || C[i - 1] === ' ' ? 2 : 1); if (best === 2) return false; });
    return best;
  }
  // 줄에서 로마자로 찾은 곳의 미얀마 글자들
  function romForms(raw, vars) {
    const s = raw.normalize('NFC'), map = [], C = myRom(s, map), L = C.toLowerCase(), out = [];
    for (const [v, cut, ex] of vars) romAt(C, L, FOLD(L), v, cut, ex, (i, e) => { const f = s.slice(map[i][0], map[e - 1][1]); if (f && !out.includes(f)) out.push(f); });
    return out;
  }
  // 로마자 찾기 묶음 — 찾을 말 낱말마다 [접은 로마자 꼴…] (영어 불교 용어면 그 빠알리어 꼴도), 미얀마·한글이 들면 쓰지 않음
  function romGroups(q) {
    if (!/[a-z\u00c0-\u024f\u1e00-\u1eff]/i.test(q) || /[\u1000-\u109f\uac00-\ud7a3]/.test(q)) return null;
    const lo = q.toLowerCase().replace(/\s+/g, ' ').trim(), enOf = w => EN[w] || (w.length > 3 && /s$/.test(w) && EN[w.slice(0, -1)]) || null, used = [];
    const grp = (w, pali) => { const v = qVars(w); (pali || []).forEach(p => qVars(p).forEach(x => { x[2] = true; if (!v.some(y => y[0] === x[0])) v.push(x); })); /* 목록의 빠알리어는 길이까지 맞춤 */ if (pali) used.push([w, pali]); return v; };
    let G;
    if (enOf(lo) || lo.indexOf(' ') < 0) G = [grp(lo, enOf(lo))];
    else G = lo.split(' ').map(w => grp(w, enOf(w)));
    G = G.filter(g => g.length);
    return G.length ? { G, used } : null;
  }
  const SR = document.getElementById('mySearch');
  if (SR) {
    const cats = JSON.parse(SR.dataset.cats || '[]'), say = JSON.parse(SR.dataset.say || '{}');
    const sayN = (k, n) => (say[k] || '').replace('{n}', MYDJ(n));
    const inp = SR.querySelector('input[name=q]'), sum = SR.querySelector('.srch-sum'), res = SR.querySelector('.srch-res'), chips = SR.querySelector('.srch-cats');
    let IX = null, ixP = null, cat = '', last = null, timer = null, ROM = false;
    const load = () => ixP || (ixP = fetch(SR.dataset.src).then(r => { if (!r.ok) throw 0; return r.json(); }).then(d => {
      EN = d.en || {};
      IX = d.p.map(([u, t, c, ls]) => ({ u, t, c, ls, n: ls.map(l => { const n = NZ(l); return [n, CP(n)]; }), tn: NZ(t) }));
      return IX;
    }).catch(e => { ixP = null; throw e; }));
    const pq = new URLSearchParams(location.search);
    if (pq.get('q')) inp.value = pq.get('q');
    if (pq.get('c')) cat = pq.get('c');
    function search(q) {
      const qn = NZ(q), qc = CP(qn), toks = qn.split(' ').filter(Boolean);
      if (!qc) return null;
      const rg = romGroups(q);
      if (rg && !ROM) { IX.forEach(pg => { pg.r = pg.ls.map(l => { if (!/[\u1000-\u109f]/.test(l)) return null; const C = myRom(l.normalize('NFC')), L = C.toLowerCase(); return [C, L, FOLD(L)]; }); }); ROM = true; }
      const out = [];
      IX.forEach((pg, pi) => {
        const hits = [], rh = {}; let sc = 0;
        pg.n.forEach(([ln, lc], li) => {
          let s = hasQ(ln, qn) ? 3 : hasQ(lc, qc) ? 2 : (toks.length > 1 && toks.every(t => hasQ(ln, t))) ? 1 : 0;
          if (rg && pg.r[li]) {
            const [C, L, F] = pg.r[li]; let w = 2;
            if (rg.G.every(g => { const h = romHit(C, L, F, g); if (h) { w = Math.min(w, h); return true; } return hasQ(ln, FOLD(g[0][0])); })) { if (!s) s = w; rh[li] = 1; }
          }
          if (s) { hits.push(li); sc += s; }
        });
        if (hasQ(pg.tn, qn) || hasQ(CP(pg.tn), qc)) sc += 5;
        if (hits.length || sc) out.push({ pg, pi, hits, sc, rh });
      });
      return { q, toks, out, rg };
    }
    function draw() {
      if (!last) { res.innerHTML = ''; sum.textContent = ''; chips.hidden = true; return; }
      const { q, toks, out, rg } = last, mt0 = [...new Set([q.trim(), ...toks])].filter(Boolean);
      // 로마자로 찾은 미얀마 글자 꼴 — 보이는 줄마다 (찾은 말 표시·결과 위 안내)
      const allV = rg ? rg.G.flat() : [], FM = new Map(), fOf = (x, li) => { if (!rg || !x.rh[li]) return []; const k = x.pg.u + '#' + li; if (!FM.has(k)) FM.set(k, romForms(x.pg.ls[li], allV)); return FM.get(k); };
      const seenF = [];
      if (rg) out.forEach(x => x.hits.slice(0, 3).forEach(li => fOf(x, li).forEach(f => { if (!seenF.includes(f)) seenF.push(f); })));
      const mt = [...new Set([...mt0, ...seenF])].sort((a, b) => b.length - a.length), re = tokRe(mt);
      const by = {}; out.forEach(x => (by[x.pg.c] = by[x.pg.c] || []).push(x));
      const places = out.reduce((n, x) => n + Math.max(1, x.hits.length), 0);
      sum.textContent = out.length ? `${sayN('search_n', places)} · ${sayN('search_pages', out.length)}` : say.search_none;
      if (rg && (rg.used.length || seenF.length)) {
        const ex = [];
        if (rg.used.length) ex.push((say.search_en || '{w}').replace('{w}', rg.used.map(([w, p]) => w + ' → ' + p.join(', ')).join(' · ')));
        if (seenF.length) ex.push((say.search_also || '{w}').replace('{w}', seenF.slice(0, 12).join('၊ ') + (seenF.length > 12 ? ' …' : '')));
        ex.forEach(t => { const d = document.createElement('span'); d.className = 'srch-also'; d.textContent = t; sum.append(document.createElement('br'), d); });
      }
      if (last.zg) { const d = document.createElement('span'); d.className = 'srch-also'; d.textContent = (say.search_zg || '{w}').replace('{w}', last.zg); sum.append(document.createElement('br'), d); }
      if (cat && !by[cat]) cat = '';
      chips.hidden = !out.length;
      chips.innerHTML = [['', say.search_all, out.length], ...cats.filter(([k]) => by[k]).map(([k, l]) => [k, l, by[k].length])]
        .map(([k, l, n]) => `<button type="button" data-c="${k}" aria-pressed="${k === cat}">${escH(l)} <span class="n">${MYDJ(n)}</span></button>`).join('');
      const hlOf = (x, li) => { const f = fOf(x, li); return encodeURIComponent((f.length && !hasQ(x.pg.n[li][0], NZ(q)) ? f[0] : q).trim()); };
      const pageH = x => {
        const pg = x.pg, hl = x.hits.length ? hlOf(x, x.hits[0]) : encodeURIComponent(q.trim()), sn = x.hits.slice(0, 3).map(li => {
          const raw = pg.ls[li]; let t = raw; const hl = hlOf(x, li);
          const m = re && re.exec(raw); if (re) re.lastIndex = 0;
          if (t.length > 160) { const at = m ? Math.max(0, m.index - 50) : 0; t = (at ? '…' : '') + t.slice(at, at + 150) + (at + 150 < raw.length ? '…' : ''); }
          return `<li><a href="${pg.u}?hl=${hl}&amp;at=${encodeURIComponent(raw.slice(0, 40))}">${markIn(t, mt)}</a></li>`;
        }).join('');
        const more = x.hits.length > 3 ? `<li class="muted small">+ ${MYDJ(x.hits.length - 3)}</li>` : '';
        return `<li class="sr-pg"><a class="sr-t" href="${pg.u}?hl=${hl}">${markIn(pg.t || pg.u, mt)}</a>${sn || more ? `<ul class="sr-sn">${sn}${more}</ul>` : ''}</li>`;
      };
      const LIM = cat ? 50 : 8;
      res.innerHTML = cats.filter(([k]) => by[k] && (!cat || cat === k)).map(([k, l]) => {
        const xs = by[k].slice().sort((a, b) => b.sc - a.sc || a.pi - b.pi);
        return `<section class="sr-cat" data-c="${k}"><h2>${escH(l)} <span class="n muted">${MYDJ(xs.length)}</span></h2><ol class="sr-list">${xs.slice(0, LIM).map(pageH).join('')}</ol>${xs.length > LIM ? `<button type="button" class="btn sr-more" data-c="${k}" data-lim="${LIM}">${escH(sayN('search_more', xs.length - LIM))}</button>` : ''}</section>`;
      }).join('');
      res._by = by; res._pageH = pageH;
    }
    res.addEventListener('click', e => {
      const b = e.target.closest('.sr-more'); if (!b) return;
      const xs = res._by[b.dataset.c].slice().sort((a, c) => c.sc - a.sc || a.pi - c.pi), lim = +b.dataset.lim;
      const ol = b.previousElementSibling, first = xs.length > lim ? lim : 0;
      ol.insertAdjacentHTML('beforeend', xs.slice(lim).map(res._pageH).join(''));
      const f = ol.children[first]; b.remove(); if (f) { const a = f.querySelector('a'); if (a) a.focus(); }
    });
    chips.addEventListener('click', e => { const b = e.target.closest('[data-c]'); if (!b) return; cat = b.dataset.c; draw(); url(); });
    const url = () => { try { const u = new URL(location.href); const v = inp.value.trim(); v ? u.searchParams.set('q', v) : u.searchParams.delete('q'); cat ? u.searchParams.set('c', cat) : u.searchParams.delete('c'); history.replaceState(null, '', u); } catch (e) {} };
    async function run() {
      const q = inp.value;
      if (!CP(NZ(q))) { last = null; draw(); url(); return; }
      if (!IX) { sum.textContent = say.search_loading; try { await load(); } catch (e) { sum.textContent = say.search_fail; return; } }
      if (q !== inp.value) return;
      if (!ROM && romGroups(q)) { sum.textContent = say.search_loading; await new Promise(r => setTimeout(r, 30)); if (q !== inp.value) return; }   // 처음 로마자로 찾을 때 미얀마 글을 로마자로 바꾸는 동안
      // 저지 자판으로 친 말이면 유니코드로 바꿔 찾음 (운영자 요청 2026-12-21) — 바꾼 말로 하나도 없으면 친 말 그대로
      // 저지로 보는 것: 알아보기 점수 > 0.5 이고 유니코드에는 없는 글자 짜임이 있을 때(ZGSIG) — 짧은 유니코드 낱말을 저지로 잘못 보는 일이 많아서.
      // 그래도 바꾼 말로 찾은 곳이 친 말 그대로 찾은 곳보다 적으면 친 말 그대로.
      let zq = '';
      if (/[\u1000-\u109f]/.test(q) && ZGSIG(q)) { try { const Z = await zgLoad(); if (Z.prob(q) > 0.5) { const c = Z.z2u(q); if (c !== q) zq = c; } } catch (e) {} if (q !== inp.value) return; }
      last = search(q);
      if (zq) { const r = search(zq), n = x => x ? x.out.reduce((a, y) => a + Math.max(1, y.hits.length), 0) : 0; if (r && n(r) > n(last)) { r.zg = zq; last = r; } }
      draw(); url();
    }
    inp.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(run, 250); });
    inp.addEventListener('focus', () => { load().catch(() => {}); }, { once: true });
    SR.querySelector('form').addEventListener('submit', e => { e.preventDefault(); clearTimeout(timer); run(); });
    if (inp.value) run(); else inp.focus();
  }
  // 첫 화면 찾기 칸을 누르면 찾기 파일을 미리 받아 둠
  const hq = document.getElementById('hero-srch-q');
  if (hq) hq.addEventListener('focus', () => { try { const l = document.createElement('link'); l.rel = 'prefetch'; l.href = '/my/search/'; document.head.appendChild(l); } catch (e) {} }, { once: true });

  // 검색 결과에서 온 쪽 — ?hl=찾은 말 &at=그 줄 첫머리 : 찾은 말을 노랗게, 그 줄로 가서 가운데에 (닫힌 접기 칸은 펼침)
  (function () {
    const pq = new URLSearchParams(location.search), q = (pq.get('hl') || '').trim(), at = pq.get('at') || '';
    const main = document.getElementById('main');
    if (!main || document.getElementById('mySearch')) return;
    hlGo = (q, at, box) => {
    main.querySelectorAll('mark.q-hl').forEach(m => { const p = m.parentNode; m.replaceWith(...m.childNodes); p.normalize(); });
    main.querySelectorAll('.q-at').forEach(e => e.classList.remove('q-at'));
    const toks = [...new Set([q, ...q.split(/\s+/)])].filter(t => t.length > 0).sort((a, b) => b.length - a.length);
    const re = new RegExp(toks.map(x => reEsc(x) + MYLA(x)).join('|'), 'gi');
      const tw = document.createTreeWalker(main, NodeFilter.SHOW_TEXT, { acceptNode: n => n.parentNode.closest('script,style,mark,textarea,select,button') ? 2 : 1 });
      const reT = new RegExp(re.source, 'i'), ns = []; while (tw.nextNode()) if (reT.test(tw.currentNode.nodeValue)) ns.push(tw.currentNode);
      ns.forEach(n => { re.lastIndex = 0; const f = document.createDocumentFragment(), t = n.nodeValue; let i = 0, m;
        while ((m = re.exec(t))) { if (!m[0]) { re.lastIndex++; continue; } f.append(t.slice(i, m.index)); const mk = document.createElement('mark'); mk.className = 'q-hl'; mk.textContent = m[0]; f.append(mk); i = m.index + m[0].length; }
        f.append(t.slice(i)); n.parentNode.replaceChild(f, n); });
      const vis = el => !!(el.offsetParent || el.getClientRects().length) && !el.closest('details:not([open]) > :not(summary)');
      const C = s => s.replace(/\s+/g, '');
      let tgt = null;
      if (at) {
        const a = C(at), cand = [...(box || main).querySelectorAll('p,h1,h2,h3,h4,li,td,th,dd,dt,summary,figcaption,.srow')].filter(el => C(el.textContent).includes(a));
        tgt = cand.find(vis) || cand[0] || null;
      }
      if (!tgt || !vis(tgt)) tgt = [...(box || main).querySelectorAll('mark.q-hl')].find(vis) || (box && vis(box) ? box : null) || tgt || main.querySelector('mark.q-hl');
      if (!tgt) return;
      for (let d = tgt.closest('details'); d; d = d.parentElement && d.parentElement.closest('details')) d.open = true;
      const blk = tgt.closest('p,h1,h2,h3,h4,li,td,dd,.srow,.blk') || tgt;
      blk.classList.add('q-at'); if (!blk.hasAttribute('tabindex')) blk.setAttribute('tabindex', '-1');
      blk.scrollIntoView({ block: 'center' }); try { blk.focus({ preventScroll: true }); } catch (e) {}
      setTimeout(() => blk.classList.remove('q-at'), 6000);
    };
    // 교재처럼 화면이 그린 뒤에 내용이 바뀌는 쪽도 있으니 조금 뒤에
    if (!q) return;
    const bx = /^\d+$/.test(pq.get('b') || '') ? main.querySelectorAll('.chap .blk')[+pq.get('b')] : null, go = () => hlGo(q, at, bx);   // b: 책 안 찾기에서 온 문단 묶음 순번
    if (document.readyState === 'complete') setTimeout(go, 60); else addEventListener('load', () => setTimeout(go, 60));
  })();
})();
