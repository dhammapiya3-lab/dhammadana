/* 불교 용어 사전 화면 (운영자 요청, 2026-12-07 — 공개: 2,000어가 되었을 때, 2026-12-14 운영자 결정)
   app.js 가 처음 쓸 때만 받아 옴(aitr.js 처럼). 자료: /terms/idx.json(가벼운 목록) + /terms/e/<i>.json(항목 하나)
   — 빌드 tools/terms_data.mjs 가 content/terms.json 으로 만듦. 정한 것(운영자):
   · 글을 고르면 '📚 용어 설명 보기' — 문장이면 그 안의 용어 모두, 낱말 하나면 그 낱말만 (사전 먼저)
   · 읽기 화면 '화면' 창 '불교 용어 사전' 켜기(처음엔 꺼짐) — 켜면 용어에 마우스·손가락이 갈 때만 표시, 누르면 설명
   · 카드 순서: 머리 → 쉬운 설명 → 낱말 뜻 → 기준 문헌(빠알리 원전) → 더 자세히 → 참고 자료 → 함께 보기(맨 끝, 누르면 바로 아래에 펼침)
   · 같은 표기 다른 원어는 번호(계목1·계목2), ☆ 책갈피 → 내 서재 '용어'(dd-tbm, 회원 동기화 tbm)
   · 빠알리 찾기는 발음 기호·대소문자·띄어쓰기·줄표 무시 */
(function () {
  const V = (document.currentScript && (document.currentScript.src.match(/[?&]v=([^&]+)/) || [])[1]) || '';
  /* 다른 사이트에서 이 모듈을 받아 쓸 때(그림책 사이트 '글과 함께 보기', 운영자 요청 2026-12-22): 자료·링크·그림 주소를 이 파일이 있는 사이트(dhammadana.kr)로.
     같은 사이트에서는 B = '' 라 예전과 똑같음. 자료 받기는 _headers 의 /terms/* Access-Control-Allow-Origin 이 있어야 됨 */
  const B = (() => { try { const o = new URL(document.currentScript.src).origin; return o === location.origin ? '' : o; } catch (e) { return ''; } })();
  const U = u => (B && /^\/(?!\/)/.test(u) ? B + u : u);
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const fold = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[\s\-·‐ṁ]+/g, m => /ṁ/.test(m) ? 'm' : '');
  const lang = e => e.olang ? e.olang : e.kind === '미얀마어' ? 'my' : e.kind === '태국어' ? 'th' : '';
  const num = n => Number(n).toLocaleString('ko-KR');
  // 출처 쪽 표시를 낭독기용 글로 (운영자 요청 2026-12-15): 'M1.0016 · V1.0015 §14' → '미얀마 판 1권 16쪽, VRI 판 1권 15쪽, 14번 문단'
  //   M = 미얀마 6차 결집본 인쇄 판 쪽, V = VRI 판 쪽(6차 결집본 CST 의 쪽 표시 ⟦M⟧·⟦V⟧ 와 같음), 앞 숫자 = 권(0 은 한 권짜리라 권을 읽지 않음), § = 문단 번호.
  //   화면 글자는 그대로 두고(aria-hidden) 낭독기에만 이 글을 들려줌.
  const srcSay = t => String(t || '')
    .replace(/([MV])(\d+)\.(\d{3,4})(?:~(\d{3,4}))?/g, (m, ed, v, a, b) => `${ed === 'M' ? '미얀마 판' : 'VRI 판'} ${+v ? +v + '권 ' : ''}${+a}쪽${b ? `부터 ${+b}쪽` : ''}`)
    .replace(/§\s?(\d+)(?:[-–](\d+))?/g, (m, a, b) => { if (!b) return `${a}번 문단`; if (b.length < a.length) b = a.slice(0, a.length - b.length) + b; return `${a}번부터 ${b}번 문단`; })
    .replace(/\s+·\s+/g, ', ').replace(/(쪽|문단) (?=(?:미얀마|VRI) 판|\d+번)/g, '$1, ');
  const srcHtml = t => `<span aria-hidden="true">${esc(t)}</span><span class="sr">${P(srcSay(t))}</span>`;
  /* 카드를 빨리 열기 (운영자 요청 2026-12-27 '표제어를 눌렀을 때 더 빠르게'): 한글 소리에 쓰는 낱말 목록(2.8MB)을 기다리지 않고 설명을 먼저 보임.
     목록이 아직 없으면 자리만 표시해(data-lat) 두었다가, 카드가 보인 뒤 목록을 받아 그 자리를 채움(latFill) — 다 채운 모양은 예전과 같음. */
  let LEXOK = false, lexP = null;
  const P = t => LEXOK || !/[A-Za-z]/.test(String(t ?? '')) ? H.lat(esc(t)) : `<span data-lat>${esc(t)}</span>`;
  const latFill = () => setTimeout(() => (lexP || (lexP = Promise.resolve(H.lex()).catch(() => {}))).then(() => {
    LEXOK = true; document.querySelectorAll('[data-lat]').forEach(x => { const d = document.createElement('template'); d.innerHTML = H.lat(esc(x.textContent)); x.replaceWith(d.content); });
  }), 60);
  // P: 화면은 그대로, 로마자 빠알리어는 낭독기에 한글 소리(단순 화면 용어 설명과 같게)
  let IDX = null, BYID = null, FORMS = null, idxP = null;
  const full = new Map();
  let H = { store: null, toast: m => {}, sync: () => {}, lat: h => h, lex: () => Promise.resolve() };   // lat·lex: app.js 의 latMark·loadLex — 글 속 로마자 빠알리어를 낭독기에 한글 소리로 (2026-12-15)

  function load() {
    return idxP || (idxP = fetch(B + '/terms/idx.json' + (V ? '?v=' + V : '')).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(L => {
      IDX = L; BYID = new Map(L.map(e => [e.id, e]));
      for (const e of L) if (e.nn) for (const [f, a] of Object.entries(e.nn)) NOTNEXT[f] = (NOTNEXT[f] || []).concat(a);
      const F = [];
      // 띄어 쓴 표기는 붙여 쓴 꼴로도 찾음 — 색인 '양심없음'이 '양심'이 아니라 '양심 없음'(ahirika)으로 이어지게 (운영자 요청 2026-12-19)
      for (const e of L) for (const f of new Set([...(e.forms || []), String(e.ko || '').split(' · ')[0]])) if (f && f.length > 1) { F.push([f, e.i]); if (/\s/.test(f)) F.push([f.replace(/\s+/g, ''), e.i]); }
      F.sort((a, b) => b[0].length - a[0].length); FORMS = F; return L;
    }).catch(e => { idxP = null; throw e; }));
  }
  /* 찾기를 가볍게 (운영자 요청 2026-12-27 '용어를 검색할 때 무거운 느낌'): 용어마다 찾을 말(표기·원어·음역 …)을 한 번만 다듬어 한 줄로 이어 둠.
     전에는 글자를 넣을 때마다 용어 3천여 개의 모든 표기를 다시 다듬어(fold) 견주었음. SEP 는 다듬어도 남는 글자라 두 표기에 걸쳐 찾아지지 않음 */
  const SEP = '\u0001', KEYS = new Map(), KEYSP = new Map();
  const keysOf = e => [e.ko, e.hd, e.pali, e.id, e.orig || '', ...(e.forms || []), ...(e.prev || []), ...(e.alt || []), ...(e.pv || []), ...(e.tlf || []), ...(e.sx || []), e.say || '', ...(e.sk || [])];
  const line = (M, e, L) => { let v = M.get(e); if (v == null) M.set(e, v = SEP + fold(L().join(SEP)) + SEP); return v; };
  const keyLine = e => line(KEYS, e, () => keysOf(e));   // 사이트 검색·단순 화면
  const keyLineP = e => line(KEYSP, e, () => [...keysOf(e), ...Object.values(e.fl || {}), ...(e.pub || []), ...(e.en || []).map(x => x[0]), ...(e.my || []).map(x => x[0]), ...(e.mp || [])]);   // /terms/ 쪽
  // 설명 글 찾기 (운영자 요청 2026-12-17): 찾기 칸에 글을 넣으면 txt.json 을 한 번 받아, 표제어·표기 결과 아래에 '용어 설명에서 찾은 곳'을 따로 보임
  let TXT = null, txtP = null;
  const loadTxt = () => txtP || (txtP = fetch(B + '/terms/txt.json' + (V ? '?v=' + V : '')).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(async L => {
    const o = []; let t0 = performance.now();   // 설명 글 2MB 를 한 번에 다듬으면 화면이 멈칫하므로 조금씩 나눠서 [글, 다듬은 글, 소문자 글]
    for (const t of L) { o.push(t ? [t, fold(t), t.toLowerCase()] : null); if (performance.now() - t0 > 12) { await new Promise(r => setTimeout(r)); t0 = performance.now(); } }
    return (TXT = o);
  }).catch(e => { txtP = null; throw e; }));
  // 설명 글에서 찾은 용어 [[항목, 앞뒤 글], …] — 책에 많이 나온 용어 먼저 (/terms/ 와 사이트 검색이 함께 씀)
  const descHits = (raw, f, seen) => {
    const hits = [], low = raw.toLowerCase();
    for (const e of IDX) {
      const T = TXT[e.i]; if (!T || seen.has(e.i)) continue;
      let k = T[0].indexOf(raw); if (k < 0) k = T[2].indexOf(low);
      if (k < 0 && !T[1].includes(f)) continue;
      const st = Math.max(0, k - 30), line = T[0].slice(st, Math.max(k, 0) + raw.length + 50).replace(/\n/g, ' ');
      hits.push([e, (st ? '…' : '') + line + '…']);
    }
    return hits.sort((x, y) => (y[0].n || 0) - (x[0].n || 0));
  };
  /* 항목 파일은 목록 차례(i)로 받음. 화면을 열어 둔 채 사전이 새로 올라가면 이 화면이 가진 옛 목록(IDX)의 i 와 서버의 새 파일 차례가
     어긋나 다른 항목이 열렸음(2026-12-20 '스물네 분 부처님 → 길상초', '소금덩이 경 → 마하수닷사나 경' — 사이트 서버는 ?v= 를 보지 않고 늘 새 파일을 줌).
     그래서 받은 항목의 id 가 목록의 id 와 다르면 새 목록을 받아 id 로 바른 파일을 다시 받음 */
  let FRESH = null;   // 새 목록: id → 새 차례
  const getJ = u => fetch(u).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); });
  const freshMap = () => FRESH || (FRESH = getJ(B + '/terms/idx.json?f=' + Date.now()).then(L => new Map(L.map(x => [x.id, x.i]))).catch(e => { FRESH = null; throw e; }));
  const getE = i => full.get(i) || (full.set(i, (async () => {
    const want = IDX && IDX[i] && IDX[i].id;
    if (want && FRESH) { const j = (await freshMap()).get(want); if (j == null) throw new Error('gone'); return getJ(B + '/terms/e/' + j + '.json?f=' + Date.now()); }
    const e = await getJ(B + '/terms/e/' + i + '.json' + (V ? '?v=' + V : ''));
    if (!want || e.id === want) return e;
    const j = (await freshMap()).get(want); if (j == null) throw new Error('gone');
    const e2 = await getJ(B + '/terms/e/' + j + '.json?f=' + Date.now());
    if (e2.id !== want) throw new Error('stale'); return e2;
  })().catch(e => { full.delete(i); throw e; })), full.get(i));

  // 뒤에 붙은 말로 용어가 아닌 곳 빼기 — 불치병·불치의 병(amoha 아님), 부진한(adosa 아님) (2026-12-19)
  // 목록은 content/terms-notnext.json (idx 항목의 nn — {표기: [뒤에 오는 글…]}), 찾는 도구 tools/terms_notnext.py (2026-12-20 원리적으로: '바구니'≠bhagu 같은 곳을 책 전체에서 찾아 넣음)
  const NOTNEXT = {};
  const notNext = (f, t, k) => { const a = NOTNEXT[f]; if (!a) return false; const r = t.slice(k + f.length, k + f.length + 8); return a.some(x => r.startsWith(x)); };
  // 글 속 용어 찾기: 긴 표기부터, 앞 글자가 한글이 아닌 곳만(낱말 가운데는 빼고), 한 곳은 한 번만
  function find(t) {
    t = String(t || ''); const used = new Uint8Array(t.length), hit = [];
    for (const [f, i] of FORMS) {
      let k = 0; while ((k = t.indexOf(f, k)) >= 0) {
        if (!/[가-힣]/.test(t[k - 1] || '') && !notNext(f, t, k) && !used.subarray(k, k + f.length).some(Boolean)) { used.fill(1, k, k + f.length); hit.push([k, i, f]); }
        k += f.length;
      }
    }
    // 로마자 빠알리 낱말(sati, kamma …)도 — 발음 기호 무시
    if (/[a-zāīūṃṁṅñṭḍṇḷ]/i.test(t)) {
      const words = t.match(/[A-Za-zĀĪŪāīūṃṁṅñṭḍṇḷṄÑṬḌṆḶ\-]{2,}/g) || [];
      for (const w of words) { const fw = fold(w); const e = IDX.find(x => fold(x.pali) === fw || fold(x.id) === fw); if (e) hit.push([t.indexOf(w), e.i, w]); }
    }
    hit.sort((a, b) => a[0] - b[0]); const seen = new Set();
    return hit.filter(h => !seen.has(h[1]) && seen.add(h[1]));
  }

  /* ── 책갈피 ── */
  const tbl = () => { const v = H.store ? H.store.get('tbm', []) : []; return Array.isArray(v) ? v : []; };
  const tbHas = id => tbl().some(x => x.id === id);
  function tbToggle(id) {
    let L = tbl(); const on = !L.some(x => x.id === id);
    L = on ? [...L, { id, at: Date.now() }] : L.filter(x => x.id !== id);
    if (H.store) H.store.set('tbm', L);
    document.querySelectorAll(`[data-tbm="${CSS.escape(id)}"]`).forEach(x => { x.setAttribute('aria-pressed', on); x.textContent = on ? '★ 책갈피됨' : '☆ 책갈피'; });
    H.toast(on ? '내 서재 ‘용어’에 넣었습니다' : '용어 책갈피를 뺐습니다');
    if (window.ddTermsTbChanged) window.ddTermsTbChanged();
  }

  /* ── 전체 복사 · 공유 · 업데이트한 날 (운영자 요청 2026-12-26) ──
     전체 복사: 접어 둔 칸까지 설명 전부를 글로(함께 보기는 이름만), 끝에 업데이트한 날·출처·주소. 공유: 용어 + 쉬운 설명 + 주소.
     주소는 번호(#t12)가 아니라 id(#id=) — 번호는 사전을 올릴 때마다 바뀔 수 있음. 다른 사이트(그림책)에서는 단추를 보이지 않음(B) */
  const dayKo = d => { const m = /^(\d{4})-(\d\d)-(\d\d)$/.exec(d || ''); return m ? `${m[1]}년 ${+m[2]}월 ${+m[3]}일` : ''; };
  const linkOf = e => 'https://dhammadana.kr/terms/#id=' + encodeURIComponent(e.id);
  const headTxt = e => `${e.hd || e.ko}${e.gl ? `(${e.gl})` : ''}` + (e.pali || e.orig ? ` — ${[e.orig, e.pali && (e.orig ? '빠알리 어원 ' : '') + e.pali + (e.say ? ` (${e.say})` : '')].filter(Boolean).join(' · ')}` : '');
  function textOf(e) {
    const fl = e.fl || {}, out = [], uq = t => String(t || '').replace(/^"|"$/g, '');
    const sec = (h, L) => { L = L.filter(Boolean); if (L.length) out.push(`[${h}]\n${L.join('\n')}`); };
    const bs = b => [`“${uq(b.t)}”`, b.pi, b.src && `— ${b.src}`].filter(Boolean).join('\n');
    const gap = L => L.map((x, i) => (i ? '\n' : '') + x);   // 근거끼리는 한 줄 띄움
    out.push([headTxt(e), e.kind,
      (e.forms || []).length && `책 속 표기: ${e.forms.map(f => fl[f] || f).join(' · ')}${e.n ? ` — 도서관 책 ${num(e.n)}회${e.nb ? ` · ${e.nb}권` : ''}` : ''}`,
      (e.alt || []).length && `참고 번역어: ${e.alt.join(' · ')}`, (e.tlf || []).length && `책 속 음역: ${e.tlf.join(' · ')}`,
      (e.sbe || []).length && `원작 영어 그림책의 번역어: ${e.sbe.join(' · ')}`, (e.pv || []).length && `다른 빠알리 표기: ${e.pv.join(' · ')}`,
      ...(e.homl || []).map(h => `같은 표기, 다른 원어 — ‘${h.w}’: ${h.all.map(x => `${h.w}${x.no} ${x.pali}${x.id === e.id ? ' (이 용어)' : x.ko && x.ko !== h.w ? ` · ${x.ko}` : ''}`).join(' / ')}`)].filter(Boolean).join('\n'));
    if (e.easy) out.push(e.easy);
    (e.img || []).forEach(m => { const c = [m.cap, m.credit].filter(Boolean).join(' — '); if (c) out.push(`[그림] ${c}`); });
    sec('낱말 뜻', [e.word]);
    if (e.modern) { sec(`원전 근거 없음 — ${/^(후대 (인물|문헌)|테라와다 밖 문헌)$/.test(e.kind || '') ? e.kind : '현대 이름'}${(e.bk || []).length ? ' · 도서관 책 속 설명' : ''}`, (e.bk || []).length ? gap(e.bk.map(bs)) : ['빠알리 원전에는 나오지 않습니다.']); sec('관련 빠알리 원전 (6차 결집본 — 이 이름 자체는 없음)', gap((e.basis || []).map(bs))); }
    else sec('기준 문헌 (빠알리 원전 — 6차 결집본)', gap((e.basis || []).map(bs)));
    sec('비슷한 빠알리 말과 다른 점', gap(Object.entries(e.pvn || {}).map(([w, x]) => [`${w} — ${x.note}`, ...(x.basis || []).map(bs)].join('\n'))));
    const more = e.more || [];
    sec(`더 자세히 — 뜻이 ${more.length}가지`, more.map((m, i) => [`${i + 1}. ${m}`, (e.more_src || [])[i] && e.more_src[i].length && `   근거: ${e.more_src[i].join(' / ')}`, (e.more_ref || [])[i] && `   참고: ${e.more_ref[i]}`].filter(Boolean).join('\n')));
    sec('미얀마 글자 빠알리 표기', [(e.mp || []).map(x => Array.isArray(x) ? x[0] : x).join(' · ')]);
    sec('원서의 영어·미얀마어 낱말 (숫자는 짝지은 문장 수)', (e.oeq || []).map(([f, en, my]) => `${fl[f] || f}: ${[...en.map(x => `${x[0]} ${num(x[1])}`), ...my.map(x => `${x[0]}${x[3] && x[2] ? ` (${x[3]})` : ''} ${num(x[1])}`)].join(' · ')}`));
    sec('참고 자료', (e.ref || []).map(r => `· ${r}`));
    sec('함께 보기', [(e.see || []).map(s => s.label).join(' · ')]);
    out.push([e.upd && `마지막 업데이트: ${dayKo(e.upd)}`, '출처: 법보시 도서관 불교 용어 사전 (CC BY-NC-SA 4.0)', linkOf(e)].filter(Boolean).join('\n'));
    return out.join('\n\n');
  }
  const shareTxt = e => `${headTxt(e)}\n\n${e.easy || ''}\n\n— 법보시 도서관 불교 용어 사전`;
  function copyT(t, msg) {
    const no = () => H.toast('복사하지 못했습니다. 글을 길게 눌러 직접 복사해 주세요');
    const old = () => { const f = document.activeElement, ta = document.createElement('textarea'); ta.value = t; ta.style.cssText = 'position:fixed;opacity:0'; document.body.appendChild(ta); ta.select(); let ok = false; try { ok = document.execCommand('copy'); } catch (e) {} ta.remove(); if (f && f.focus) f.focus({ preventScroll: true }); ok ? H.toast(msg) : no(); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(() => H.toast(msg), old); else old();
  }
  const entOf = async id => { await load(); const x = BYID.get(id); if (!x) throw new Error('gone'); return getE(x.i); };
  const copyAll = id => entOf(id).then(e => copyT(textOf(e), `‘${e.hd || e.ko}’ 설명 전체를 복사했습니다`)).catch(() => H.toast('용어 설명을 불러오지 못했습니다'));
  function shareBox(btn) {
    const card = btn.closest('.t-card'), old = card.querySelector(':scope > .t-share');
    if (old) { old.remove(); btn.setAttribute('aria-expanded', 'false'); return; }
    const d = document.createElement('div'); d.className = 't-share'; d.setAttribute('role', 'group'); d.setAttribute('aria-label', '용어 설명 공유하기');
    d.innerHTML = `<div class="share-btns">${navigator.share ? '<button type="button" class="sh-main" data-tsh="app">📱 카카오톡·문자 등 앱으로 보내기</button>' : ''}${[['kakao', '카카오톡'], ['band', '네이버 밴드'], ['x', 'X(트위터)'], ['fb', '페이스북'], ['mail', '이메일'], ['link', '주소만 복사']].map(([k, v]) => `<button type="button" data-tsh="${k}">${v}</button>`).join('')}</div><p class="muted small">용어와 쉬운 설명, 이 설명으로 바로 오는 주소를 보냅니다.</p>`;
    d.addEventListener('keydown', ev => { if (ev.key === 'Escape') { ev.stopPropagation(); shareBox(btn); btn.focus(); } });
    card.querySelector(':scope > .t-head').after(d); btn.setAttribute('aria-expanded', 'true'); if (H.kakaoPre) H.kakaoPre();
    d.querySelector('button').focus({ preventScroll: true }); d.scrollIntoView({ block: 'nearest' });
  }
  async function shareTo(k, id) {
    let e; try { e = await entOf(id); } catch (x) { H.toast('용어 설명을 불러오지 못했습니다'); return; }
    const url = linkOf(e), t = shareTxt(e), full = `${t}\n${url}`, open = u => window.open(u, '_blank', 'noopener,width=620,height=640');
    const cut = (s, n) => s.length > n ? s.slice(0, n - 1) + '…' : s;
    if (k === 'app' || (k === 'kakao' && navigator.share && matchMedia('(pointer: coarse)').matches)) { try { await navigator.share({ title: `${e.hd || e.ko} — 불교 용어 사전`, text: t, url }); } catch (x) {} return; }
    if (k === 'kakao') { if (H.kakao && H.kakao(cut(t, 200), url, '용어 설명 보기')) { if (t.length > 200) H.toast('카카오톡은 200자까지만 보낼 수 있어 앞부분만 보냈습니다. 나머지는 주소를 누르면 볼 수 있습니다'); return; } copyT(full, '복사했습니다. 카카오톡 대화창에 붙여넣기(Ctrl+V) 하세요'); return; }
    if (k === 'band') return open(`https://band.us/plugin/share?body=${encodeURIComponent(full)}&route=${encodeURIComponent('dhammadana.kr')}`);
    if (k === 'x') return open(`https://x.com/intent/post?text=${encodeURIComponent(cut(`${headTxt(e)}\n\n${e.easy || ''}`, 120))}&url=${encodeURIComponent(url)}`);
    if (k === 'fb') { copyT(full, '글과 주소를 복사했습니다. 페이스북 글쓰기 칸에 붙여넣기 하세요'); return open(`https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(url)}`); }
    if (k === 'mail') { location.href = `mailto:?subject=${encodeURIComponent(`‘${e.hd || e.ko}’ — 불교 용어 사전`)}&body=${encodeURIComponent(full)}`; return; }
    if (k === 'copy') return copyT(full, '쉬운 설명과 주소를 복사했습니다. 보낼 곳에 붙여넣기 하세요');
    if (k === 'link') copyT(url, '이 설명의 주소를 복사했습니다');
  }

  /* ── 카드 ── */
  function card(e, lv = 0) {
    const L = lang(e), fl = e.fl || {};
    const hom = (e.homl || []).map(h => `<div class="t-hom"><b>같은 표기, 다른 원어 — ‘${esc(h.w)}’</b>${h.all.map(x => x.id === e.id
      ? `<span class="cur">${esc(h.w)}${x.no} <span class="pi">${P(x.pali)}</span> (이 용어)${x.n != null ? ` · ${num(x.n)}회` : ''}</span>`
      : `<button type="button" data-tgo="${esc(x.id)}">${esc(h.w)}${x.no} <span class="pi">${P(x.pali)}</span>${x.ko && x.ko !== h.w ? ' · ' + esc(x.ko) : ''}${x.n != null ? ` · ${num(x.n)}회` : ''}</button>`).join('')}<span class="muted small">${h.unk == null ? '한 글자 표기라 뜻별로 세지 않았습니다.' : `책 문맥으로 뜻을 가리지 못한 곳 ${num(h.unk)}회`}</span></div>`).join('');
    // 근거마다 한 묶음(우리말 · 빠알리어 · 출처) — 출처 끝과 다음 근거 문장이 낭독기에서 이어 읽히지 않게 (2026-12-15)
    const bHtml = b => `<div class="t-b1"><p class="t-q"><q>${P(String(b.t).replace(/^"|"$/g, ''))}</q></p>${b.pi ? `<p class="pi">${P(b.pi)}</p>` : ''}<p class="t-src"><cite>${srcHtml(b.src)}</cite></p></div>`;
    const pvn = e.pvn ? Object.entries(e.pvn).map(([w, x]) => `<div class="t-pvn1"><p><b class="pi">${P(w)}</b> — ${P(x.note)}</p>${(x.basis || []).map(bHtml).join('')}</div>`).join('') : '';
    const basis = (e.basis || []).map(b => `<div class="t-b1"><p class="t-q"><q>${P(String(b.t).replace(/^"|"$/g, ''))}</q></p>${b.pi ? `<p class="pi">${P(b.pi)}</p>` : ''}<p class="t-src"><cite>${srcHtml(b.src)}</cite></p></div>`).join('');
    const more = e.more && e.more.length ? `<details class="t-more"><summary>더 자세히 알아보기 — 뜻이 ${e.more.length}가지</summary><ul>${e.more.map((m, i) => `<li>${P(m)}${e.more_src && e.more_src[i] && e.more_src[i].length ? `<span class="t-msrc">근거: ${e.more_src[i].map(srcHtml).join(' / ')}</span>` : ''}${e.more_ref && e.more_ref[i] ? `<span class="t-msrc">참고: ${P(e.more_ref[i])}</span>` : ''}</li>`).join('')}</ul></details>` : '';
    const mpl = e.mp && e.mp.length ? `<p class="t-mp"><span class="t-ol">미얀마 글자 빠알리 표기</span> ${e.mp.map(x => `<span class="t-ow" lang="my">${esc(Array.isArray(x) ? x[0] : x)}</span>`).join(' · ')}</p>` : '';
    const oeq = e.oeq && e.oeq.length ? `<details class="t-more t-oeq"><summary>원서의 영어·미얀마어 낱말 — 표기 ${e.oeq.length}가지</summary><p class="t-msrc">원서 대조가 있는 책과 본문에 원문이 함께 실린 책에서 이 표기가 든 한국어 문장과 짝지은 원서 문장에 함께 나온 낱말입니다. 숫자는 짝지은 문장 수, 기울인 글씨는 원서에 그대로 쓴 빠알리어입니다.</p><ul>${e.oeq.map(([f, en, my]) => `<li><b>${esc(fl[f] || f)}</b>${en.length ? ` <span class="t-ol">영어</span> ${en.map(x => `<span class="t-ow${x[2] ? ' t-opi' : ''}" lang="${x[2] ? 'pi' : 'en'}">${esc(x[0])}</span><span class="t-on">${x[1].toLocaleString()}</span>`).join(' · ')}` : ''}${my.length ? ` <span class="t-ol">미얀마어</span> ${my.map(x => `<span class="t-ow" lang="my">${esc(x[0])}</span>${x[3] && x[2] ? ` <span class="t-on" lang="pi">(${esc(x[3])})</span>` : ''}<span class="t-on">${x[1].toLocaleString()}</span>`).join(' · ')}` : ''}</li>`).join('')}</ul></details>` : '';
    const ref = e.ref && e.ref.length ? `<div class="t-sec"><h4>참고 자료</h4><ul class="t-ref">${e.ref.map(r => `<li>${P(r)}</li>`).join('')}</ul></div>` : '';
    const see = e.see && e.see.length && lv < 3 ? `<div class="t-sec"><h4>함께 보기 <span class="muted small">— 누르면 바로 아래에 펼쳐집니다</span></h4><div class="t-see">${e.see.map(s => `<button type="button" aria-expanded="false" data-tsee="${esc(s.id || '')}">${esc(s.label)}</button>`).join('')}</div><div class="t-subs"></div></div>` : '';
    const upd = dayKo(e.upd) ? `<p class="t-upd"${B ? ' style="font-size:12px"' : ''}>마지막 업데이트: <time datetime="${esc(e.upd)}">${dayKo(e.upd)}</time></p>` : '';
    const H4 = lv ? 'h4' : 'h3';
    return `<article class="t-card" data-tid="${esc(e.id)}"><div class="t-head"><${H4} class="t-hd" tabindex="-1">${esc(e.hd || e.ko)}${e.gl ? `<span class="t-gl">(${esc(e.gl)})</span>` : ''}${e.kind ? `<span class="t-kind">${esc(e.kind)}</span>` : ''}</${H4}><div class="t-acts"><button type="button" class="t-tbm" data-tbm="${esc(e.id)}" aria-pressed="${tbHas(e.id)}" aria-label="${esc(e.hd || e.ko)} 용어 책갈피">${tbHas(e.id) ? '★ 책갈피됨' : '☆ 책갈피'}</button>${B ? '' : `<button type="button" class="t-act" data-tcopy="${esc(e.id)}" aria-label="전체 복사, ${esc(e.hd || e.ko)} 설명">📋 전체 복사</button><button type="button" class="t-act" data-tshare="${esc(e.id)}" aria-expanded="false" aria-label="공유, ${esc(e.hd || e.ko)} 설명">📤 공유</button>`}</div></div>
<div class="t-pl">${e.orig ? `<span lang="${L}">${esc(e.orig)}</span>${e.pali ? ' · 빠알리 어원 ' : ''}` : ''}${e.pali ? `<span class="pi" lang="pi" aria-hidden="true">${esc(e.pali)}</span> <span class="sr">빠알리어 </span>${e.say ? `<span class="muted">(${esc(e.say)})</span>` : ''}` : ''}</div>
<div class="t-forms muted">책 속 표기: ${(e.forms || []).map(f => esc(fl[f] || f)).join(' · ')}${e.n ? ` — 도서관 책 ${num(e.n)}회${e.nb ? ` · ${e.nb}권` : ''}` : ''}</div>${e.alt && e.alt.length ? `<div class="t-alt muted">참고 번역어: ${e.alt.map(esc).join(' · ')}</div>` : ''}${e.tlf && e.tlf.length ? `<div class="t-tlf muted">책 속 음역: ${e.tlf.map(esc).join(' · ')}</div>` : ''}${e.sbe && e.sbe.length ? `<div class="t-sbe muted">원작 영어 그림책의 번역어: <span lang="en">${e.sbe.map(esc).join(' · ')}</span></div>` : ''}${e.pv && e.pv.length ? `<div class="t-pv muted">다른 빠알리 표기: <span class="pi">${e.pv.map(x => P(x)).join(' · ')}</span></div>` : ''}${hom}
<p class="t-easy">${P(e.easy)}</p>
${(e.img || []).map(m => `<figure class="t-fig"><a href="${esc(U(m.src))}" target="_blank" rel="noopener"><img src="${esc(U(m.src))}" alt="${esc(m.alt || '')}" loading="lazy"${m.w ? ` width="${m.w}" height="${m.h}"` : ''}></a><figcaption>${m.cap ? `<span class="t-fcap">${P(m.cap)}</span>` : ''}${m.credit ? `<span class="t-fcr">${P(m.credit)}</span>` : ''}</figcaption></figure>`).join('')}
${e.word ? `<div class="t-sec"><h4>낱말 뜻</h4><div>${P(e.word)}</div></div>` : ''}
${e.modern ? `<div class="t-sec"><h4>원전 근거 없음 <span class="muted small">— ${esc(/^(후대 (인물|문헌)|테라와다 밖 문헌)$/.test(e.kind || '') ? e.kind : '현대 이름')}${(e.bk || []).length ? ' · 도서관 책 속 설명' : ''}</span></h4><div class="t-basis">${(e.bk || []).map(b => `<div class="t-b1"><p class="t-q"><q>${P(b.t)}</q></p><p class="t-src"><cite>${esc(b.src)}</cite></p></div>`).join('')}</div></div>${(e.basis || []).length ? `<div class="t-sec"><h4>관련 빠알리 원전 <span class="muted small">(6차 결집본 — 이 이름 자체는 없음)</span></h4><div class="t-basis">${basis}</div></div>` : ''}` : `<div class="t-sec"><h4>기준 문헌 <span class="muted small">(빠알리 원전 — 6차 결집본)</span></h4><div class="t-basis">${basis}</div></div>`}${pvn ? `<div class="t-sec"><h4>비슷한 빠알리 말과 다른 점</h4><div class="t-basis">${pvn}</div></div>` : ''}
${more}${mpl}${oeq}${ref}${upd}${see}</article>`;
  }
  const cardFor = (i, lv) => getE(i).then(e => { (e.see || []).forEach(x => pre(x.id)); return card(e, lv); });   // 함께 보기도 미리 받아 둠
  /* ── 누르기 전에 미리 받기 (운영자 요청 2026-12-27) ──
     설명 파일 하나(약 2KB)를 누른 뒤에 받으면 서버까지 다녀오는 0.5초쯤을 늘 기다림 → 화면에 보이는 표제어와 마우스·손가락·커서가 간 용어를 먼저 받아 둠.
     '데이터 절약'을 켠 기기에서는 하지 않음. 한 번에 6개씩만. */
  const SAVE = !!(navigator.connection && navigator.connection.saveData), preQ = []; let preN = 0;
  const preRun = () => { while (preN < 6 && preQ.length) { const i = preQ.shift(); if (full.has(i)) continue; preN++; getE(i).catch(() => {}).then(() => { preN--; preRun(); }); } };
  // first: 마우스·손가락이 간 것은 줄을 서지 않고 바로
  function pre(key, first) {
    if (SAVE || !IDX) return; const x = typeof key === 'number' ? IDX[key] : BYID.get(key); if (!x || full.has(x.i)) return;
    if (first) getE(x.i).catch(() => {}); else if (!preQ.includes(x.i)) { preQ.push(x.i); preRun(); }
  }
  const preEv = ev => {
    const t = ev.target.closest && ev.target.closest('[data-ti],[data-tsee],[data-tgo]'); if (!t) return;
    if (t.dataset.ti) pre(+t.dataset.ti, true); else pre(t.dataset.tsee || t.dataset.tgo, true);
  };
  ['pointerover', 'pointerdown', 'focusin'].forEach(k => document.addEventListener(k, preEv, { passive: true }));
  // 목록에서 화면에 0.15초 넘게 보인 표제어 (빨리 넘기는 동안에는 받지 않음)
  const seeIO = new Map(), seeT = new Map();
  // more: 앞에 지켜보던 것에 더함(글 속 용어·목록 뒷부분). 아니면 그 자리를 새로 그린 것이므로 앞 목록은 그만 지켜봄
  function preSeen(root, sel = 'a[data-ti]', more = false) {
    if (SAVE || !('IntersectionObserver' in window)) return;
    let io = seeIO.get(more ? sel : root);
    if (io && !more) { io.disconnect(); io = null; seeT.forEach((t, a) => { if (!a.isConnected) { clearTimeout(t); seeT.delete(a); } }); }
    if (!io) {
      const me = io = new IntersectionObserver(L => L.forEach(x => {
        const a = x.target; clearTimeout(seeT.get(a)); seeT.delete(a);
        if (x.isIntersecting) seeT.set(a, setTimeout(() => { seeT.delete(a); if (a.isConnected) { me.unobserve(a); pre(+a.dataset.ti); } }, 150));
      }), { rootMargin: '400px 0px', scrollMargin: '300px 0px' });   // scrollMargin: 스스로 넘기는 목록 상자 안의 바로 다음 줄들까지. 휴대폰은 안내 글 아래에 목록이 있어, 내려오기 조금 전부터
      seeIO.set(more ? sel : root, io);
    }
    (Array.isArray(root) ? root : root.querySelectorAll(sel)).forEach(a => io.observe(a));
  }
  // 읽기 화면에서 글을 고르면(누르기 전) 목록과 그 글 속 용어를 미리 받음
  let preTT = 0;
  const preText = t => { if (SAVE) return; clearTimeout(preTT); preTT = setTimeout(() => load().then(() => find(String(t || '').slice(0, 600).replace(/\s+/g, ' ').trim()).slice(0, 12).forEach(h => pre(h[1]))).catch(() => {}), 250); };

  /* ── 설명 창(아래에서 올라오는 창) ── */
  let pop, popB, back = null;
  function ensurePop() {
    if (pop) return;
    pop = document.createElement('div'); pop.id = 'termPop'; pop.className = 't-pop'; pop.setAttribute('role', 'dialog'); pop.setAttribute('aria-modal', 'false'); pop.setAttribute('aria-labelledby', 'tpT');
    pop.innerHTML = `<div class="t-pop-bar"><h5 id="tpT" tabindex="-1">용어 설명</h5><a class="t-all" href="${B}/terms/"${B ? ' target="_blank" rel="noopener"' : ''}>용어 사전 전체 ↗</a><button type="button" class="t-x" aria-label="용어 설명 닫기">닫기</button></div><div class="t-pop-b"></div>`;
    document.body.appendChild(pop); popB = pop.querySelector('.t-pop-b');
    pop.querySelector('.t-x').onclick = close;
    pop.addEventListener('keydown', ev => { if (ev.key === 'Escape') { ev.stopPropagation(); close(); } });
  }
  function show(title, html) {
    ensurePop(); pop.querySelector('#tpT').textContent = title; popB.innerHTML = html; pop.classList.add('on'); popB.scrollTop = 0; latFill();
    document.documentElement.classList.add('t-pop-open');
    setTimeout(() => pop.querySelector('#tpT').focus({ preventScroll: true }), 30);
  }
  function close() { if (!pop || !pop.classList.contains('on')) return; pop.classList.remove('on'); if (/^#(t\d+|id=)/.test(location.hash)) history.replaceState(null, '', location.pathname + location.search); /* 닫으면 주소의 #t번호를 지움 — 남아 있으면 F5(새로고침) 때 그 설명이 다시 열렸음 (2026-12-15) */ document.documentElement.classList.remove('t-pop-open'); if (back && back.focus && document.contains(back)) back.focus({ preventScroll: true }); back = null; }
  const isOpen = () => !!(pop && pop.classList.contains('on'));
  const busy = () => show('용어 설명', '<p class="muted">불러오는 중…</p>');
  const fail = () => show('용어 설명', '<p>용어 사전을 불러오지 못했습니다. 인터넷 연결을 확인해 주세요.</p>');

  async function openText(text, from) {
    back = from || document.activeElement; busy();
    try {
      await load(); const t = String(text || '').replace(/\s+/g, ' ').trim(); const hs = find(t);
      if (!hs.length) { show('용어 설명', `<p>고른 글 ‘${esc(t.length > 40 ? t.slice(0, 40) + '…' : t)}’에서 용어 사전에 있는 불교 용어를 찾지 못했습니다.</p><p><a class="btn ghost" href="${B}/terms/?q=${encodeURIComponent(t.slice(0, 30))}">용어 사전에서 찾아보기</a></p>`); return; }
      const top = hs.slice(0, 12), cards = await Promise.all(top.map(h => cardFor(h[1], 1)));
      if (hs.length === 1) show(`‘${hs[0][2]}’ 용어 설명`, cards[0]);
      else show(`고른 글의 불교 용어 ${hs.length}개`, `<p class="t-chips">${hs.map((h, k) => k < top.length ? `<button type="button" data-tgo="${k}">${esc(h[2])}</button>` : '').join('')}</p>` + cards.map((c, k) => `<div id="tc-${k}" class="t-one" tabindex="-1">${c}</div>`).join('') + (hs.length > top.length ? `<p class="muted">처음 ${top.length}개만 보였습니다.</p>` : ''));
    } catch (e) { fail(); }
  }
  async function openId(key, from, label, lv = 1) {
    back = from || document.activeElement; busy();
    try { await load(); const x = typeof key === 'number' ? IDX[key] : BYID.get(key); if (!x) { show('용어 설명', '<p>아직 사전에 없는 말입니다.</p>'); return; }
      show(`‘${label || x.hd}’ 용어 설명`, await cardFor(x.i, lv)); } catch (e) { fail(); }
  }

  // 함께 보기·같은 표기 단추·책갈피 (창 안과 /terms/ 쪽 모두)
  document.addEventListener('click', async ev => {
    // 위쪽 용어 단추: 주소를 바꾸지 않고(읽기 화면을 떠나지 않게) 창 안에서 그 설명으로 (운영자 요청 2026-12-15)
    const go = ev.target.closest('[data-tgo]');
    if (go) { ev.preventDefault(); const box = go.closest('.t-pop') || document, el = box.querySelector('#tc-' + go.dataset.tgo); if (el) { el.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); el.focus({ preventScroll: true }); } return; }
    const tb = ev.target.closest('[data-tbm]'); if (tb) { ev.preventDefault(); tbToggle(tb.dataset.tbm); return; }
    const cp = ev.target.closest('[data-tcopy]'); if (cp) { ev.preventDefault(); copyAll(cp.dataset.tcopy); return; }
    const sh = ev.target.closest('[data-tshare]'); if (sh) { ev.preventDefault(); shareBox(sh); return; }
    const st = ev.target.closest('[data-tsh]'); if (st) { ev.preventDefault(); shareTo(st.dataset.tsh, st.closest('.t-card').dataset.tid); return; }
    const sb = ev.target.closest('[data-tsee]');
    if (sb) {
      ev.preventDefault(); const sec = sb.closest('.t-sec'), subs = sec.querySelector('.t-subs'), id = sb.dataset.tsee;
      const old = subs.querySelector(`.t-sub[data-for="${CSS.escape(id)}"]`);
      if (old) { old.remove(); sb.setAttribute('aria-expanded', 'false'); return; }
      const lv = sb.closest('.t-sub') ? +sb.closest('.t-sub').dataset.lv + 1 : 1;
      const d = document.createElement('div'); d.className = 't-sub'; d.dataset.for = id; d.dataset.lv = lv; d.innerHTML = '<p class="muted">불러오는 중…</p>';
      subs.appendChild(d); sb.setAttribute('aria-expanded', 'true');
      try { await load(); const x = BYID.get(id); d.innerHTML = x ? await cardFor(x.i, lv + 1) : `<p class="muted">‘${esc(sb.textContent)}’ — 아직 쓰지 않은 말입니다.</p>`; }
      catch (e) { d.innerHTML = '<p class="muted">불러오지 못했습니다.</p>'; }
      latFill(); const h = d.querySelector('.t-hd'); if (h) h.focus({ preventScroll: true }); d.scrollIntoView({ block: 'nearest', behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' });
      return;
    }
    const hb = ev.target.closest('[data-tgo]'); if (hb) { ev.preventDefault(); openId(hb.dataset.tgo, hb); }
  });

  /* ── 읽기 화면 '불교 용어 사전' 켜기: 글 속 용어를 <span class="tg"> 로 감쌈 (표시는 마우스·손가락이 갈 때만, CSS) ── */
  const SKIP = 'a,button,input,textarea,select,sup,.tg,.fnref,.ph-say,[aria-hidden="true"],.pmark,.ch-head,.r-toc,script,style';
  /* 글 조각을 이어서 찾기 (2026-12-20 운영자 알림 — 『마하사띠빳타나 숫따』 '빅쿠니'에 마우스를 대면 '빅쿠'만, '바구니'는 '바구'만 잡힘):
     밑줄(u.ul)·찾은 말 표시(mark)·굵게처럼 글 속 꾸밈이 한 낱말을 둘로 가르면, 예전에는 조각마다 따로 찾아 앞 조각('빅쿠')만 용어로 잡았음.
     이제 한 문단 안에서 이웃한 글 조각을 이어 한 줄로 찾고(뒤 글자·앞 글자 검사도 이은 글로), 낱말이 조각에 걸치면 조각마다 span.tg 를 만들어
     같은 묶음(data-tgk)으로 함께 표시·누름. 문단·줄 바꿈·숨은 글(낭독기용 소리 등, SKIP)에서는 잇지 않음. */
  const BLOCK = /^(P|DIV|LI|UL|OL|TD|TH|TR|TABLE|THEAD|TBODY|H[1-6]|BLOCKQUOTE|DD|DT|DL|SECTION|ARTICLE|ASIDE|FIGURE|FIGCAPTION|BR|HR|IMG|DETAILS|SUMMARY)$/;
  let GID = 0;
  function runsOf(root) {
    const runs = []; let cur = [];
    const brk = () => { if (cur.length) runs.push(cur); cur = []; };
    const walk = n => {
      for (let c = n.firstChild; c; c = c.nextSibling) {
        if (c.nodeType === 3) { cur.push(c); continue; }
        if (c.nodeType !== 1) continue;
        if (c.matches(SKIP)) { brk(); continue; }
        if (BLOCK.test(c.tagName)) { brk(); walk(c); brk(); } else walk(c);
      }
    };
    walk(root); brk();
    return runs;
  }
  async function mark(root) {
    await load(); if (!root) return 0;
    setTimeout(() => preSeen(root, 'span.tg', true));   // 화면에 보이는 글 속 용어도 누르기 전에 미리 받음 — 휴대폰은 마우스가 먼저 가지 않으므로 (2026-12-27)
    let cnt = ixMark(root);
    for (const nodes of runsOf(root)) {
      const t = nodes.map(x => x.nodeValue).join('');
      if (t.trim().length < 2) continue;
      const used = new Uint8Array(t.length), hit = [];
      for (const [f, i] of FORMS) { if (f.length > t.length) continue; let k = 0; while ((k = t.indexOf(f, k)) >= 0) { if (!/[가-힣]/.test(t[k - 1] || '') && !notNext(f, t, k) && !used.subarray(k, k + f.length).some(Boolean)) { used.fill(1, k, k + f.length); hit.push([k, f, i]); } k += f.length; } }
      if (!hit.length) continue; hit.sort((a, b) => a[0] - b[0]); cnt += hit.length;
      // 찾은 곳을 글 조각마다 나눔
      const st = []; let o = 0; for (const x of nodes) { st.push(o); o += x.nodeValue.length; }
      const per = nodes.map(() => []);
      for (const [k, f, i] of hit) {
        const e = k + f.length, parts = [];
        for (let j = 0; j < nodes.length; j++) { const a = Math.max(k, st[j]), b = Math.min(e, st[j] + nodes[j].nodeValue.length); if (a < b) parts.push([j, a - st[j], b - st[j]]); }
        const g = parts.length > 1 ? ++GID : 0;
        for (const [j, a, b] of parts) per[j].push([a, b, i, g, f]);
      }
      nodes.forEach((node, j) => {
        const L = per[j]; if (!L.length || !node.parentNode) return;
        const s0 = node.nodeValue, frag = document.createDocumentFragment(); let p = 0;
        for (const [a, b, i, g, f] of L) {
          if (a > p) frag.appendChild(document.createTextNode(s0.slice(p, a)));
          const s = document.createElement('span'); s.className = 'tg'; s.dataset.ti = i; s.textContent = s0.slice(a, b);
          if (g) { s.dataset.tgk = g; s.dataset.tw = f; }
          frag.appendChild(s); p = b;
        }
        if (p < s0.length) frag.appendChild(document.createTextNode(s0.slice(p)));
        node.parentNode.replaceChild(frag, node);
      });
    }
    return cnt;
  }
  // 여러 조각에 걸친 용어는 마우스·커서가 한 조각에 가도 모두 함께 표시
  const tgGroup = (s, on) => { const k = s && s.dataset && s.dataset.tgk; if (!k) return; document.querySelectorAll(`span.tg[data-tgk="${k}"]`).forEach(x => x.classList.toggle('tg-on', on)); };
  ['mouseover', 'focusin'].forEach(ev => document.addEventListener(ev, e => tgGroup(e.target.closest && e.target.closest('span.tg[data-tgk]'), true)));
  ['mouseout', 'focusout'].forEach(ev => document.addEventListener(ev, e => tgGroup(e.target.closest && e.target.closest('span.tg[data-tgk]'), false)));
  // 색인 표(『빠알리어-한국어-영어 색인』 등)는 줄의 빠알리어로 항목을 찾아 그 줄의 번역어를 그 항목에 이음 — '양심없음'(ahirika)이 '양심'(hiri)으로,
  // '두려움없음'(anottappa)이 '두려움'(ottappa)으로 잡히던 것 (운영자 요청 2026-12-19). 줄의 빠알리어 항목을 못 찾을 때만 번역어가 꼭 같은(빈칸 무시) 다른 항목으로.
  function ixMark(root) {
    let cnt = 0; const nsp = x => String(x || '').replace(/\s+/g, '');
    if (!FORMS.ex) { FORMS.ex = new Map(); for (const [f, i] of FORMS) { const k = nsp(f); if (!FORMS.ex.has(k)) FORMS.ex.set(k, i); } }
    if (!FORMS.pm) { FORMS.pm = new Map(); for (const x of IDX) for (const v of [x.pali, String(x.id).replace(/_\d+$/, ''), ...(x.pv || [])]) { const k = fold(v); if (k && !FORMS.pm.has(k)) FORMS.pm.set(k, x.i); } }
    const byPali = p => { const fp = fold(p); return fp && FORMS.pm.has(fp) ? FORMS.pm.get(fp) : null; };
    root.querySelectorAll('.ix-t tbody tr').forEach(tr => {
      const pc = tr.querySelector('td.c-pali'); if (!pc) return;
      const ri = byPali(pc.textContent); const kc = tr.querySelector('td.c-ko');
      if (ri != null && !pc.querySelector('.tg')) { const s = document.createElement('span'); s.className = 'tg'; s.dataset.ti = ri; while (pc.firstChild) s.appendChild(pc.firstChild); pc.appendChild(s); cnt++; }
      if (!kc || kc.querySelector('.tg')) return;
      const t = kc.textContent; if (!t.trim()) return;
      const frag = document.createDocumentFragment(); let any = false;
      for (const part of t.split(/([.,;]\s*)/)) {
        if (!part || /^[.,;]\s*$/.test(part)) { frag.appendChild(document.createTextNode(part)); continue; }
        const key = nsp(part.replace(/\[[^\]]*\]|\([^)]*\)/g, ''));
        const i = ri != null ? ri : (FORMS.ex.has(key) ? FORMS.ex.get(key) : null);   // 줄 항목이 있으면 늘 그 항목으로(두려움없음 → anottappa, abhaya 아님)
        if (i == null) { frag.appendChild(document.createTextNode(part)); continue; }
        const s = document.createElement('span'); s.className = 'tg'; s.dataset.ti = i; s.textContent = part; frag.appendChild(s); any = true; cnt++;
      }
      if (any) { kc.textContent = ''; kc.appendChild(frag); }
    });
    return cnt;
  }
  function unmark(root) { (root || document).querySelectorAll('span.tg').forEach(s => { const p = s.parentNode; p.replaceChild(document.createTextNode(s.textContent), s); p.normalize(); }); }

  /* ── /terms/ 용어 사전 쪽 ── */
  async function initPage() {
    const list = document.getElementById('tList'), q = document.getElementById('tq'), view = document.getElementById('tView'), cnt = document.getElementById('tCnt');
    if (!list) return;
    let mode = 'k', letter = '', page = 1, freq = false;
    const PER = 200, abc = document.getElementById('tAbc'), pg = document.getElementById('tPg');
    try { await load(); } catch (e) { list.innerHTML = '<li>용어 사전을 불러오지 못했습니다. 인터넷 연결을 확인해 주세요.</li>'; return; }
    // 첫 글자 줄 (운영자 요청 2026-12-15): 번역어는 ㄱ ㄴ ㄷ…(된소리는 예사소리와 함께), 빠알리어는 로마자 a b c…(발음 기호는 빼고)
    const KO = ['ㄱ', 'ㄴ', 'ㄷ', 'ㄹ', 'ㅁ', 'ㅂ', 'ㅅ', 'ㅇ', 'ㅈ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ'];
    const CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ', BASE = { 'ㄲ': 'ㄱ', 'ㄸ': 'ㄷ', 'ㅃ': 'ㅂ', 'ㅆ': 'ㅅ', 'ㅉ': 'ㅈ' };
    const PI = 'a b c d e g h i j k l m n o p r s t u v y'.split(' ');
    // 영어로·미얀마어로 (운영자 요청 2026-12-16): 원서 대조 책의 영어 낱말 a~z, 미얀마어 낱말 က ခ ဂ…(홀소리 글자 ဣ ဥ ဧ 등은 အ 에 함께)
    const EN = 'a b c d e f g h i j k l m n o p q r s t u v w x y z'.split(' ');
    const MY = [...'\u1000\u1001\u1002\u1003\u1004\u1005\u1006\u1007\u1008\u100A\u100B\u100C\u100D\u100E\u100F\u1010\u1011\u1012\u1013\u1014\u1015\u1016\u1017\u1018\u1019\u101A\u101B\u101C\u101D\u101E\u101F\u1020\u1021'];
    const isMy = t => /[\u1000-\u109F]/.test(t || '');
    const mf = t => (t || '').normalize('NFC').replace(/\s+/g, '');
    const first = t => { t = (t || '').trim(); const c = t.charCodeAt(0); if (c >= 0xAC00 && c <= 0xD7A3) { const j = CHO[Math.floor((c - 0xAC00) / 588)]; return BASE[j] || j; } if (c >= 0x1000 && c <= 0x109F) return MY.includes(t[0]) ? t[0] : '\u1021'; return fold(t).charAt(0); };
    const drawAbc = () => {
      const L = { k: KO, p: PI, e: EN, m: MY }[mode], LN = { k: '', p: 'pi', e: 'en', m: 'my' }[mode];
      abc.innerHTML = `<span class="t-abc-h">${{ k: '번역어 첫 글자', p: '빠알리어 첫 글자', e: '영어 낱말 첫 글자', m: '미얀마어 낱말 첫 글자' }[mode]}</span>` + ['', ...L].map(x => `<button type="button" data-l="${x}" aria-pressed="${x === letter}"${LN && x ? ` lang="${LN}"` : ''}>${x || '전체'}</button>`).join('');
    };
    abc.addEventListener('click', ev => { const b = ev.target.closest('button[data-l]'); if (!b) return; letter = b.dataset.l; if (letter) last = q.value = ''; page = 1; drawAbc(); draw(true); });
    // 줄 [보일 말, 둘째 줄, 항목, 글꼴, 숫자, 표제어 줄인지]은 고른 목록마다 한 번만 만들어 차례대로 세워 두고(BASE_ROWS), 찾을 때는 거르기만 함 — 거른 뒤에도 차례는 그대로
    const BASE_ROWS = {}, F1 = new Map(), LOC = { k: 'ko', p: 'en', e: 'en', m: 'my' };
    const f1 = t => { let v = F1.get(t); if (v == null) F1.set(t, v = fold(t)); return v; };
    const baseRows = () => {
      const key = mode + (freq ? 'f' : ''); if (BASE_ROWS[key]) return BASE_ROWS[key];
      const rows = [];
      for (const e of IDX) {
        // 영어로·미얀마어로: 낱말마다 한 줄 (같은 낱말이 여러 용어에 있으면 용어마다) — 숫자는 짝지은 원서 문장 수
        if (mode === 'e' || mode === 'm') {
          for (const w of (mode === 'e' ? e.en : e.my) || []) rows.push([w[0], `${w[2] ? '(' + w[2] + ') ' : ''}→ ${e.hd} · ${e.pali} · ${w[1] ? '원서 ' + num(w[1]) + '문장' : '원작 영어 그림책'}`, e.i, mode === 'e' ? 'en' : 'my', w[1]]);
          if (mode === 'm') for (const w of e.mp || []) if (!(e.my || []).some(x => x[0] === w)) rows.push([w, `→ ${e.hd} · ${e.pali} · 빠알리 표기`, e.i, 'my', 0]);
          continue;
        }
        // 자주 나오는 순(운영자 요청 2026-12-15): 용어 하나에 한 줄 — 도서관 책에 나온 횟수·책 수
        if (freq) { const c = e.n ? ` · 책에 ${num(e.n)}번${e.nb ? ` (${num(e.nb)}권)` : ''}` : ''; if (mode === 'k') rows.push([e.hd, (e.pali || e.orig || '') + c, e.i, '', e.n || 0]); else if (e.pali) rows.push([e.pali, e.hd + c, e.i, 'pi', e.n || 0]); continue; }
        if (mode === 'k') { const fs = e.forms || [], inF = fs.includes(e.ko), pl = [e.pali, e.orig].filter(Boolean).join(' · '); /* 표제어가 책 속 표기에 없으면(땀바빤니 디빠·외도의 교단처럼 자체 표제어, 운영자 요청 2026-12-20) 표제어 줄을 따로. 책 속 표기가 하나도 없는 용어는 원어·찾기 전용 표기로 찾아도 표제어 줄을 (2026-12-26) */ if (!inF) rows.push([e.hd, pl, e.i, '', 0, fs.length ? e : null]); for (const k of fs) rows.push([(e.fl || {})[k] || k, (inF && k === fs[0] ? '' : '→ ' + e.hd + ' · ') + pl, e.i, '']); }
        else if (e.pali) rows.push([e.pali, (e.forms || []).join(' · '), e.i, 'pi']);
      }
      const col = new Intl.Collator(LOC[mode]).compare;
      rows.sort(freq ? (a, b) => b[4] - a[4] || col(a[0], b[0]) : (a, b) => col(a[0], b[0]));
      return (BASE_ROWS[key] = rows);
    };
    const MYL = new Map(), myLine = e => { let v = MYL.get(e); if (v == null) MYL.set(e, v = [...keysOf(e), ...Object.values(e.fl || {}), ...(e.pub || []), ...(e.my || []).map(x => x[0]), ...(e.mp || [])].filter(isMy).map(mf).join(SEP)); return v; };
    const FIRST = 60; let restT = 0, descT = 0;
    const draw = (jump, typing) => {
      clearTimeout(restT); clearTimeout(descT);
      const f = fold(q.value), qm = isMy(q.value) ? mf(q.value) : '';
      const hit = k => qm ? mf(k).includes(qm) : f1(k).includes(f);
      if (f && letter) { letter = ''; drawAbc(); }
      let all = baseRows();
      if (f && (mode === 'e' || mode === 'm')) all = all.filter(r => hit(r[0]));
      else if (f) {
        const ok = new Set(); for (const e of IDX) if (qm ? myLine(e).includes(qm) : keyLineP(e).includes(f)) ok.add(e.i);
        all = all.filter(r => ok.has(r[2]) && (!r[5] || hit(r[5].ko) || hit(r[5].hd)));   // r[5]: 책 속 표기가 따로 있는 용어의 표제어 줄
      }
      if (letter) all = all.filter(r => first(r[0]) === letter);
      if (f && !freq) {   // 찾은 말로 시작하는 줄 먼저, 그 안에서 대표 표기 줄 먼저 — 나머지는 세워 둔 차례 그대로
        const g = [[], [], [], []]; for (const r of all) g[((qm ? mf(r[0]).startsWith(qm) : f1(r[0]).startsWith(f)) ? 0 : 2) + (/^→ /.test(r[1]) ? 1 : 0)].push(r);
        all = [].concat(...g);
      }
      const np = Math.max(1, Math.ceil(all.length / PER)); if (page > np) page = np;
      const shown = all.slice((page - 1) * PER, page * PER);
      const rowH = r => `<li><a href="#t${r[2]}" data-ti="${r[2]}"><b class="${r[3]}"${r[3] ? ` lang="${r[3]}"` : ''}>${esc(r[0])}</b><span>${esc(r[1])}</span></a></li>`;
      // 처음 60줄(화면에 보이는 것보다 많음)을 먼저 그리고 나머지는 글자 넣기가 멈춘 뒤에
      list.innerHTML = shown.slice(0, FIRST).map(rowH).join('') || '<li class="muted">찾은 용어가 없습니다.</li>'; preQ.length = 0; preSeen(list);   // 아직 받지 않은 지난 결과는 버림 — 글자마다 쌓이지 않게
      if (shown.length > FIRST) restT = setTimeout(() => { const n = list.children.length; list.insertAdjacentHTML('beforeend', shown.slice(FIRST).map(rowH).join('')); preSeen([...list.children].slice(n).map(x => x.firstChild), 'a[data-ti]', true); }, typing ? 200 : 0);
      const where = np > 1 ? ` · ${num((page - 1) * PER + 1)}~${num((page - 1) * PER + shown.length)}번째 (${page} / ${np}쪽)` : '';
      const WN = { e: '영어 낱말', m: '미얀마어 낱말' }[mode];
      cnt.textContent = (WN ? `${f ? '찾은 ' : letter ? `첫 글자 ‘${letter}’ ` : ''}${WN} ${num(all.length)}개 · 원서 대조·원문이 실린 책에서 모음${freq ? ' · 자주 나오는 순' : ''}` : freq ? `${f ? '찾은 용어' : letter ? `첫 글자 ‘${letter}’ 용어` : '용어'} ${num(all.length)}개 · 책에 자주 나오는 순` : f ? `찾은 표기 ${num(all.length)}개` : letter ? `첫 글자 ‘${letter}’ 표기 ${num(all.length)}개` : `용어 ${num(IDX.length)}개 · 표기 ${num(all.length)}개`) + where;
      // 쪽 넘기기: 이전 · 쪽 번호(지금 쪽 둘레, 처음·끝) · 다음
      if (np < 2) { pg.innerHTML = ''; }
      else {
        const nums = new Set([1, np]); for (let k = page - 2; k <= page + 2; k++) if (k >= 1 && k <= np) nums.add(k);
        const arr = [...nums].sort((a, b) => a - b); let h = `<button type="button" data-p="${page - 1}"${page === 1 ? ' disabled' : ''}>‹ 이전</button>`, prev = 0;
        for (const k of arr) { if (k - prev > 1) h += '<span aria-hidden="true">…</span>'; h += k === page ? `<span class="pg-now" aria-current="page">${k}</span>` : `<button type="button" data-p="${k}" aria-label="${k}쪽">${k}</button>`; prev = k; }
        h += `<button type="button" data-p="${page + 1}"${page === np ? ' disabled' : ''}>다음 ›</button>`;
        pg.innerHTML = h;
      }
      const dd = () => drawDesc(f, qm, new Set(all.map(r => r[2])));
      redesc = dd; if (typing) descT = setTimeout(dd, 200); else dd();   // 설명 글에서 찾기는 글자 넣기가 멈춘 뒤에
      if (jump) { list.scrollTop = 0; }
    };
    // 용어 설명에서 찾은 곳 — 위 목록에 이미 나온 용어는 빼고, 설명 글 속 찾은 말 앞뒤를 보임 (번역어로·빠알리어로 찾을 때)
    const desc = document.getElementById('tDesc');
    let descMore = 30, redesc = () => {};
    const drawDesc = (f, qm, seen) => {
      if (!desc) return;
      if (!f || qm || (mode !== 'k' && mode !== 'p') || [...q.value.trim()].length < 2) { desc.hidden = true; desc.innerHTML = ''; return; }
      if (!TXT) { desc.hidden = false; desc.innerHTML = '<p class="muted small">용어 설명에서도 찾는 중…</p>'; loadTxt().then(() => redesc()).catch(() => { desc.innerHTML = '<p class="muted small">용어 설명은 찾지 못했습니다(인터넷 연결을 확인해 주세요).</p>'; }); return; }
      const raw = q.value.trim(), hits = descHits(raw, f, seen);
      if (!hits.length) { desc.hidden = false; desc.innerHTML = `<h2 class="t-desc-h">용어 설명에서 찾은 곳</h2><p class="muted small">다른 용어의 설명 글에서는 찾지 못했습니다.</p>`; return; }
      const mark = h => { const t = h[1], k = t.toLowerCase().indexOf(raw.toLowerCase()); return k < 0 ? esc(t) : esc(t.slice(0, k)) + '<mark>' + esc(t.substr(k, raw.length)) + '</mark>' + esc(t.slice(k + raw.length)); };
      desc.hidden = false;
      desc.innerHTML = `<h2 class="t-desc-h">용어 설명에서 찾은 곳 <span class="muted small">${num(hits.length)}개 용어</span></h2><ul class="t-list t-desc">` +
        hits.slice(0, descMore).map(h => `<li><a href="#t${h[0].i}" data-ti="${h[0].i}"><b>${esc(h[0].hd)}</b><span>${esc(h[0].pali)}</span><small>${mark(h)}</small></a></li>`).join('') + '</ul>' +
        (hits.length > descMore ? `<p><button type="button" class="btn small" id="tDescMore">${num(hits.length - descMore)}개 더 보기</button></p>` : ''); preSeen(desc);
    };
    if (desc) {
      desc.addEventListener('click', ev => {
        if (ev.target.id === 'tDescMore') { const n = descMore; descMore += 50; redesc(); const li = desc.querySelectorAll('li a')[n]; li && li.focus(); return; }
        const a = ev.target.closest('a[data-ti]'); if (!a) return; ev.preventDefault(); history.replaceState(null, '', '#t' + a.dataset.ti); showOne(+a.dataset.ti, a);
      });
    }
    pg.addEventListener('click', ev => { const b = ev.target.closest('button[data-p]'); if (!b || b.disabled) return; page = +b.dataset.p; draw(true); const top = list.getBoundingClientRect().top; if (top < 0 || top > innerHeight * .5) abc.scrollIntoView({ block: 'start' }); });
    // 용어를 고르면 화면 아래에서 설명 창이 올라옴 (검토용 미리보기와 같은 방식 — 운영자 요청 2026-12-15)
    const showOne = async (i, from) => { const x = IDX[i]; if (!x) return; await openId(i, from || list, x.hd, 0); document.title = `${x.hd} — 불교 용어 사전 · 법보시 도서관`; };
    const bk = document.getElementById('tbk'), bp = document.getElementById('tbp');
    const be = document.getElementById('tbe'), bm = document.getElementById('tbm');
    const sa = document.getElementById('tsa'), sf = document.getElementById('tsf');
    const press = () => {
      [[bk, 'k'], [bp, 'p'], [be, 'e'], [bm, 'm']].forEach(([b, m]) => b && b.setAttribute('aria-pressed', mode === m));
      sa && sa.setAttribute('aria-pressed', !freq); sf && sf.setAttribute('aria-pressed', freq);
    };
    const setMode = m => { mode = m; letter = ''; page = 1; press(); drawAbc(); draw(true); };
    bk.onclick = () => setMode('k'); bp.onclick = () => setMode('p');
    if (be) be.onclick = () => setMode('e'); if (bm) bm.onclick = () => setMode('m');
    const setSort = v => { freq = v; page = 1; press(); draw(true); };
    // 컴퓨터·휴대폰 같은 단추 (운영자 요청 2026-12-16) — '가나다순'은 고른 목록 안에서 글자 차례(빠알리 a b c, 영어 ABC, 미얀마어 က ခ ဂ)
    if (sa && sf) { sa.onclick = () => setSort(false); sf.onclick = () => setSort(true); }
    const qs = new URLSearchParams(location.search).get('q'); if (qs) q.value = qs;
    let last = q.value;
    q.addEventListener('input', () => { if (q.value === last) return; last = q.value; page = 1; descMore = 30; draw(true, true); });
    // 찾기 칸을 누르면 설명 글 자료를 미리 받고, 찾을 말도 쉬는 틈에 다듬어 둠 — 첫 글자부터 가볍게
    q.addEventListener('focus', () => {
      if (!SAVE) loadTxt().catch(() => {});
      let i = 0; const step = () => { const t0 = performance.now(); while (i < IDX.length && performance.now() - t0 < 12) keyLineP(IDX[i++]); if (i < IDX.length) setTimeout(step); }; step();
    }, { once: true });
    list.addEventListener('click', ev => { const a = ev.target.closest('a[data-ti]'); if (!a) return; ev.preventDefault(); history.replaceState(null, '', '#t' + a.dataset.ti); showOne(+a.dataset.ti, a); });
    const fromHash = () => { const m = location.hash.match(/^#t(\d+)$/) || location.hash.match(/^#id=(.+)$/); if (!m) return; const i = /^\d+$/.test(m[1]) ? +m[1] : (BYID.get(decodeURIComponent(m[1])) || {}).i; if (i != null) showOne(i); };
    window.addEventListener('hashchange', fromHash);
    drawAbc(); draw(); fromHash();
  }

  /* ── 사이트 검색(/search/) 칸: 용어 사전에서 찾은 것 ── */
  async function search(qs, max = 12) {
    await load(); const f = fold(qs); if (!f) return [];
    const out = [];
    for (const e of IDX) {
      const L = keyLine(e), sc = !L.includes(f) ? 9 : L.includes(SEP + f + SEP) ? 0 : L.includes(SEP + f) ? 1 : 2;
      if (sc < 9) out.push([sc, e]);
    }
    out.sort((a, b) => a[0] - b[0] || (b[1].n || 0) - (a[1].n || 0));
    return out.slice(0, max).map(x => x[1]);
  }
  // 사이트 검색(/search/)의 '용어 설명에서 찾은 곳' (운영자 요청 2026-12-19) — 위 용어 칸에 나온 용어(seen)는 뺌, 두 글자 넘을 때만
  async function searchDesc(qs, seen = new Set()) {
    const raw = String(qs || '').trim(), f = fold(raw); if (!f || [...raw].length < 2) return [];
    await load(); await loadTxt(); return descHits(raw, f, seen);
  }
  const listFor = ids => load().then(() => ids.map(id => BYID.get(id)).filter(Boolean));

  window.ddTerms = { init(h) { H = { ...H, ...h }; }, load, find, preText, openText, openId, close, isOpen, mark, unmark, initPage, search, searchDesc, listFor, card, fold, srcSay, getE, copyAll, shareTo, dayKo };
})();
