// 「경전으로 배우는 한국어」 TXT(빠알리어 공부 사이트 /suttalog/kmbook/korean-myanmar-full.txt)를 읽어 화면 HTML 로 바꿈.
// 빌드(tools/my_site.mjs — 미리 그려 둠)와 화면(my.js — 원본이 새 판이면 다시 그림)이 같은 코드를 씀.
// TXT 모양은 palistudy 저장소 scripts/kmbook/make_kmbook.py book_txt — 그쪽 모양이 바뀌면 여기도 고친다.
(function (G) {
  const SEP = /^={20,}$/;
  const HANGUL = /[가-힣ㄱ-ㆎ]/;
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  // 한글 덩어리는 lang="ko" 로 (글꼴·화면 낭독기)
  const ml = s => esc(s).replace(/[가-힣ㄱ-ㆎ][가-힣ㄱ-ㆎ0-9 .,·()~+=…“”‘’"'?!\/\-]*/g, m => {
    const t = m.replace(/[ .,·()~+=…“”‘’"'?!\/\-]+$/, ''); return `<span lang="ko">${t}</span>` + m.slice(t.length);
  });
  const mlb = s => ml(s).replace(/\n/g, '<br>');
  // 'A · B' 에서 오른쪽에 한글이 없는 마지막 ' · ' 로 나눔 (한국어 · 미얀마어)
  const splitKoMy = s => {
    const parts = s.split(' · ');
    for (let i = parts.length - 1; i > 0; i--) {
      const r = parts.slice(i).join(' · ');
      if (!HANGUL.test(r)) return [parts.slice(0, i).join(' · '), r];
    }
    return [s, ''];
  };

  // 문장마다 풀이 덩어리 ('문장마다 풀이 — 제N과 …', make_kmbook.py lesson_txt — 운영자 요청 2026-12-20)
  // 문장: ☆?한국어 / ပါဠိ / အသံထွက် / မြန်မာ / ① 대역(조각\t미얀마어) / ② 낱말(낱말 [로마자] (품사 · …)\t뜻, '  꼴', '  풀이') / ③ 문법(■ 이름, '  설명', '  보기') / မှတ်ချက်
  function parseSents(c) {
    const out = { sents: [], stars: [] };
    let s = null, mode = null, w = null, g = null;
    for (const l of c.slice(1)) {
      if (/^-{20,}$/.test(l)) { s = { star: false, ko: '', pali: '', rom: '', my: '', nis: [], vocab: [], gram: [], note: '' }; out.sents.push(s); mode = 'head'; continue; }
      if (/^☆ 이 과의 외울 문장/.test(l)) { s = null; mode = 'stars'; continue; }
      if (mode === 'stars') { if (l.includes('\t')) out.stars.push(l.split('\t')); continue; }
      if (!s || !l.trim()) continue;
      if (mode === 'head') { s.star = l.startsWith('☆ '); s.ko = s.star ? l.slice(2) : l; mode = 'meta'; continue; }
      const kv = l.match(/^(ပါဠိ|အသံထွက်|မြန်မာ|မှတ်ချက်)\t(.*)$/);
      if (kv && (mode === 'meta' || kv[1] === 'မှတ်ချက်')) { s[{ 'ပါဠိ': 'pali', 'အသံထွက်': 'rom', 'မြန်မာ': 'my', 'မှတ်ချက်': 'note' }[kv[1]]] = kv[2]; continue; }
      if (/^① /.test(l)) { mode = 'nis'; continue; }
      if (/^② /.test(l)) { mode = 'voc'; continue; }
      if (/^③ /.test(l)) { mode = 'gram'; continue; }
      if (mode === 'nis') { const i = l.indexOf('\t'); if (i > 0) s.nis.push([l.slice(0, i), l.slice(i + 1)]); continue; }
      if (mode === 'voc') {
        if (l.startsWith('  ')) { if (w) w[w.form == null ? 'form' : 'expl'] = l.slice(2); continue; }
        const m = l.match(/^(.*?) \[([^\]]*)\] \((.*?) · (.*)\)\t(.*)$/);
        if (m) { w = { word: m[1], rom: m[2], pos: m[3], posMy: m[4], mean: m[5], form: null, expl: '' }; s.vocab.push(w); }
        continue;
      }
      if (mode === 'gram') {
        if (l.startsWith('■ ')) { const n = l.slice(2), ref = / \(앞에서 설명\)$/.test(n); g = { name: ref ? n.replace(/ \(앞에서 설명\)$/, '') : n, ref, my: null, ex: '' }; s.gram.push(g); continue; }
        if (g && l.startsWith('  ')) { g[g.my == null ? 'my' : 'ex'] = l.slice(2); }
      }
    }
    return out;
  }

  // 연습 문제 덩어리 ('연습 문제 — 제N과 …', palistudy kmbook_ex.py txt — 운영자 요청 2026-12-20)
  // [n] 제목 / Q\t문제\t힌트\t보기…\t=정답 번호 / M\t문장\t미얀마어, O\t보기…, P\t한국어 조각\t미얀마어 / 정답 · … (사람이 읽는 줄 — 건너뜀)
  function parseEx(c) {
    const ex = []; let sec = null;
    for (const l of c.slice(1)) {
      if (/^정답 · /.test(l)) break;     // 아래는 사람이 읽는 정답 줄
      const h = l.match(/^\[(\d+)\] (.*)$/); if (h) { const [ko, my] = splitKoMy(h[2]); sec = { n: +h[1], ko, my, qs: [], match: null }; ex.push(sec); continue; }
      if (!sec) continue;
      const f = l.split('\t');
      if (f[0] === 'Q' && f.length >= 5) sec.qs.push({ q: f[1], hint: f[2], opts: f.slice(3, -1), a: +String(f[f.length - 1]).replace('=', '') - 1 });
      else if (f[0] === 'M') sec.match = { ko: f[1] || '', my: f[2] || '', opts: [], pairs: [] };
      else if (f[0] === 'O' && sec.match) sec.match.opts = f.slice(1);
      else if (f[0] === 'P' && sec.match) sec.match.pairs.push([f[1] || '', f[2] || '']);
    }
    return ex;
  }

  function parse(txt) {
    const lines = String(txt || '').replace(/\r/g, '').split('\n');
    const chunks = [[]];
    for (const l of lines) { if (SEP.test(l)) chunks.push([]); else chunks[chunks.length - 1].push(l); }
    // 앞부분: 머리 줄 · 일러두기 · 격 대조표 · 알림
    const f = chunks[0], front = { head: [], intro: [], cases: [], notes: [], edition: '' };
    let st = 'head', fpart = null;
    for (const l of f) {
      if (st === 'head') { if (/^일러두기/.test(l)) { st = 'intro'; continue; } if (l.trim()) front.head.push(l); continue; }
      if (l.startsWith('· ')) { front.notes.push(l.slice(2)); continue; }
      if (l.includes('\t') || fpart != null) { st = 'cases'; fpart = fpart == null ? l : fpart + '\n' + l; if ((fpart.match(/\t/g) || []).length >= 2) { front.cases.push(fpart.split('\t')); fpart = null; } continue; }
      if (st === 'intro' && l.trim()) front.intro.push(l);
    }
    const em = front.head.join('\n').match(/(\d{4}년 \d{1,2}월 \d{1,2}일) 판/); if (em) front.edition = em[1];
    const lessons = [], sentsOf = {}, exOf = {}, exParts = {};
    for (const c of chunks.slice(1)) {
      const sm = (c[0] || '').match(/^문장마다 풀이 — 제(\d+)과 /); if (sm) { sentsOf[sm[1]] = parseSents(c); continue; }
      const xm = (c[0] || '').match(/^연습 문제 — 제(\d+)과 /);
      if (xm) {   // 마디 문제는 머리줄에 '· 마디 N/M' (대념처경 — 운영자 결정 2026-12-20): 그 마디 구절 바로 아래에 보임
        const pm = c[0].match(/ · 마디 (\d+)\/\d+ /);
        if (pm) (exParts[xm[1]] = exParts[xm[1]] || {})[pm[1]] = parseEx(c); else exOf[xm[1]] = parseEx(c);
        continue;
      }
      const m = (c[0] || '').match(/^제(\d+)과 (.*)$/); if (!m) continue;
      const [tko, tmy] = splitKoMy(m[2]);
      const L = { no: +m[1], title_ko: tko, title_my: tmy, source: c[1] || '', secs: [] };
      let sec = null, v = null, field = null, g = null, part = null;
      const closeG = () => { if (g) { g.body = g.body.join('\n').trim(); sec.items.push(g); g = null; } };
      for (const l of c.slice(2)) {
        const h = l.match(/^(\d+)\. (.+)$/);
        if (h && part == null && !l.includes('\t') && / · /.test(l)) {
          if (sec && sec.kind === 'gram') closeG();
          const [hk, hm] = splitKoMy(h[2]);
          const kind = /경전 구절/.test(hk) ? 'verse' : /낱말/.test(hk) ? 'vocab' : /어순/.test(hk) ? 'order' : /문법/.test(hk) ? 'gram' : 'text';
          sec = { n: +h[1], ko: hk, my: hm, kind, items: [], rows: [], note: [] }; L.secs.push(sec); v = null; field = null; continue;
        }
        if (!sec) continue;
        if (sec.kind === 'verse') {
          if (!l.trim() && part == null) { field = null; continue; }
          const pt = l.match(/^【마디 (\d+)\/(\d+) · (.*)】$/);   // 마디 제목 '【마디 N/M · 한국어 · အပိုင်း …】'
          if (pt) { const [ko, ...my] = pt[3].split(' · အပိုင်း '); sec.items.push({ part: { n: +pt[1], of: +pt[2], ko, my: my.length ? 'အပိုင်း ' + my.join(' · အပိုင်း ') : '' } }); v = null; continue; }
          const lab = l.match(/^\[(.*)\]$/); if (lab) { sec.items.push({ label: lab[1] }); v = null; continue; }
          if (/^ပါဠိ\t/.test(l)) { if (v) { v.words = []; field = 'words'; } continue; }
          if (field === 'words' && (l.includes('\t') || part != null)) {
            part = part == null ? l : part + '\n' + l;
            if ((part.match(/\t/g) || []).length >= 2) { const [p, k, my] = part.split('\t'); v.words.push({ p, k, my: my || '' }); part = null; }
            continue;
          }
          if (l.startsWith('အသံထွက် ')) { field = null; continue; }   // 구절 전체 로마자 줄은 보이지 않음(문장마다 풀이에 있음 — 운영자 요청 2026-12-20; 예전 TXT 에서는 한국어 칸에 붙어 보였음)
          const pre = [['pali', 'ပါဠိ '], ['ko', '한국어 '], ['my', 'မြန်မာ '], ['tr', 'ပိဋကတ် မြန်မာပြန် ']].find(([, p]) => l.startsWith(p));
          if (pre) {
            if (pre[0] === 'pali') { v = { pali: '', ko: '', my: '', tr: '', words: null }; sec.items.push(v); }
            if (v) { field = pre[0]; v[field] = l.slice(pre[1].length); }
            continue;
          }
          if (v && field && field !== 'words') v[field] += '\n' + l;
          continue;
        }
        if (sec.kind === 'vocab') {
          if (l.includes('\t') || part != null) { part = part == null ? l : part + '\n' + l; if ((part.match(/\t/g) || []).length >= 2) { sec.rows.push(part.split('\t')); part = null; } }
          continue;
        }
        if (sec.kind === 'order') { if (l.includes('\t')) sec.rows.push(l.split('\t')); else if (l.trim()) sec.note.push(l); continue; }
        if (sec.kind === 'gram') {
          if (!l.trim()) { closeG(); continue; }
          if (!g) { const [t, my] = l.split(' — '); g = { title: t, my: l.slice(t.length + 3), body: [], ex: '' }; if (!my) g.my = ''; continue; }
          if (l.startsWith('예 · ဥပမာ — ')) { g.ex = l.slice('예 · ဥပမာ — '.length); continue; }
          g.body.push(l); continue;
        }
        if (l.trim()) sec.note.push(l);
      }
      if (sec && sec.kind === 'gram') closeG();
      lessons.push(L);
    }
    for (const L of lessons) { const x = sentsOf[L.no]; L.sents = x ? x.sents : []; L.stars = x ? x.stars : []; L.ex = exOf[L.no] || []; L.exParts = exParts[L.no] || {}; }
    return { front, lessons };
  }

  const head2 = s => `<h2 class="km-h"><span class="n">${s.n}.</span> <span lang="ko">${esc(s.ko)}</span>${s.my ? ` <span class="km-hm">${esc(s.my)}</span>` : ''}</h2>`;
  // 휴대폰(600px 아래)에서는 줄마다 카드로 보임(my.css .km-card) — 칸 이름은 data-l 로, 표의 뜻은 role 로 지킴
  // 🔊 한국어 소리 단추 (my.js 가 기기의 한국어 음성으로 읽음 — 음성을 못 읽는 기기에서는 숨김, 운영자 요청 2026-12-20)
  const say = t => { t = String(t == null ? '' : t).trim(); return t ? ` <button type="button" class="km-say" data-say="${esc(t)}" aria-label="နားထောင်ရန်: ${esc(t)}">🔊</button>` : ''; };
  // ☆ 문장 수집 · ＋ 단어장 (운영자 요청 2026-12-24) — 「법문집으로 배우는 한국어」와 같은 목록(dd-my-col-s·w), 이 과 이름·주소는 my.js 가 붙임
  const flat = t => String(t == null ? '' : t).replace(/\s+/g, ' ').trim();
  const NOMY = '(미얀마어 번역 없음 · 확인 필요)';
  const add = (t, ko, my) => { ko = flat(ko); my = flat(my); return ko && my && my !== NOMY && /[가-힣]/.test(ko) ? (t === 's'
    ? `<button type="button" class="tl-add km-add" data-col="s" data-ko="${esc(ko)}" data-my="${esc(my)}" aria-pressed="false">☆ <span>ဝါကျ သိမ်းရန်</span></button>`
    : ` <button type="button" class="tl-add km-add" data-col="w" data-ko="${esc(ko)}" data-my="${esc(my)}" aria-pressed="false" aria-label="ဝေါဟာရစာအုပ်ထဲ ထည့်ရန်: ${esc(ko)}">＋</button>`) : ''; };
  // sc: 한국어 칸 번호 — 단어장에 넣을 뜻은 머리글이 'မြန်မာ'인 칸(과 끝 낱말 표는 그 사이에 로마자 칸이 있음)
  const table = (cls, heads, rows, sc, mc = heads.findIndex(h => /^\s*မြန်မာ/.test(String(h)))) => `<div class="km-tw"><table class="${cls} km-card" role="table"><thead role="rowgroup"><tr role="row">${heads.map(h => `<th role="columnheader">${ml(h)}</th>`).join('')}</tr></thead><tbody role="rowgroup">${rows.map(r => `<tr role="row">${r.map((c, i) => `<td role="cell" class="c${i}" data-l="${esc(String(heads[i] == null ? '' : heads[i]))}">${ml(c)}${i === sc ? say(c) + add('w', c, r[mc]) : ''}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;

  // ── 문장마다 풀이 그리기 (PDF 와 같은 차례: 구절 아래, 같은 문장은 '앞과 같음', 문법은 과에서 처음만 설명) ──
  const nsKey = t => String(t || '').replace(/\s+/g, '').replace(/^["“”]+|["“”]+$/g, '');
  const splitKo = ko => {   // make_kmbook.py kmbook_sent.split_ko 와 같은 규칙
    const out = [];
    for (const line of String(ko || '').split('\n')) {
      let buf = '';
      for (const tok of line.trim().split(/(\s+)/)) {
        buf += tok;
        if (/[.?!][”"’)]*$/.test(tok) && !/^\(?\d+\.$/.test(tok)) { out.push(buf.trim()); buf = ''; }
      }
      if (buf.trim()) out.push(buf.trim());
    }
    return out.filter(Boolean);
  };
  // 로마자 발음: 음절 끝 받침에 밑줄 (PDF 와 같게 — 운영자 결정 2026-12-30, 예전에는 빨간 글자)
  const romH = r => esc(r).split(' ').map(w => w.split('-').map(y => { const m = y.match(/^(.*?[aeiouy])(ng|[kntlmp])$/); return m ? `${m[1]}<b class="cd">${m[2]}</b>` : y; }).join('-')).join(' ');
  const SUB = (ko, my) => `<h4 class="km-sub"><span lang="ko">${ko}</span> · ${my}</h4>`;

  function sentHtml(d, id, R, no) {
    let h = `<div class="km-s" id="${id}"><p class="km-sh"><span lang="ko">문장</span>${no ? ` ${no}` : ''}${d.star ? ` <span class="km-star">☆ <span lang="ko">외울 문장</span> · အလွတ်ကျက်ရန်</span>` : ''}${add('s', d.ko, d.my)}</p>`;
    if (d.pali) h += `<p class="km-spali">${esc(d.pali)}</p>`;
    h += `<p class="km-sko" lang="ko">${esc(d.ko)}${say(d.ko)}</p><p class="km-srom"><span class="k">အသံထွက်</span> ${romH(d.rom)}</p><p class="km-smy">${ml(d.my)}</p>`;
    if (d.nis.length) h += SUB('① 대역', 'နိဿယ') + `<div class="km-nis">${d.nis.map(([a, b]) => `<span class="ch"><span class="a" lang="ko">${esc(a)}</span><span class="b">${ml(b)}</span></span>`).join('')}</div>`;
    if (d.vocab.length) h += SUB(`② 낱말 (${d.vocab.length})`, 'ဝေါဟာရ') + d.vocab.map(w => {
      // 다시 나온 낱말(TXT 셋째 줄 '↩ …' — palistudy kmbook_sent REP_TXT): 뜻·이 문장 꼴 + 처음 풀이로 가는 링크 (운영자 요청 2026-12-20 — 문장마다 모든 낱말)
      if (/^↩/.test(w.expl || '') && R.word[w.word]) return `<div class="km-w km-wrep"><p class="km-wh"><b lang="ko">${esc(w.word)}</b>${say(w.word)}${add('w', w.word, w.mean)} <span class="km-wr">${romH(w.rom)}</span> <span class="km-wp"><span lang="ko">${esc(w.pos)}</span> · ${esc(w.posMy)}</span></p>`
        + `<p class="km-wm">${ml(w.mean)}${w.form ? ` · <span class="km-wf">${ml(w.form)}</span>` : ''} <a class="km-wl" href="#${R.word[w.word]}">↩ ရှေ့မှာ လေ့လာခဲ့ပြီး</a></p></div>`;
      const wid = R.word[w.word] = `${id}-w${++R.n}`;
      return `<div class="km-w" id="${wid}"><p class="km-wh"><b lang="ko">${esc(w.word)}</b>${say(w.word)}${add('w', w.word, w.mean)} <span class="km-wr">${romH(w.rom)}</span> <span class="km-wp"><span lang="ko">${esc(w.pos)}</span> · ${esc(w.posMy)}</span></p>`
        + `<p class="km-wm">${ml(w.mean)}</p>${w.form ? `<p class="km-wf">${ml(w.form)}</p>` : ''}${w.expl && !/^↩/.test(w.expl) ? `<p class="km-we">${ml(w.expl)}</p>` : ''}</div>`;
    }).join('');
    if (d.gram.length) h += SUB('③ 문법', 'သဒ္ဒါ') + d.gram.map(g => {
      if (g.ref || R.gram[g.name]) return R.gram[g.name] ? `<p class="km-gref"><span lang="ko">${esc(g.name)}</span> → <a href="#${R.gram[g.name]}"><span lang="ko">앞 설명</span> · ရှေ့တွင် ကြည့်ပါ</a></p>` : `<p class="km-gref"><span lang="ko">${esc(g.name)}</span></p>`;
      const gid = R.gram[g.name] = `${id}-g${++R.n}`;
      return `<div class="km-sg" id="${gid}"><p class="km-sgh" lang="ko">${esc(g.name)}</p><p>${ml(g.my || '')}</p>${g.ex ? `<p class="km-ex">${ml(g.ex)}</p>` : ''}</div>`;
    }).join('');
    if (d.note) h += `<p class="km-snote"><b>မှတ်ချက်</b> · ${ml(d.note)}</p>`;
    return h + `</div>`;
  }

  // 한 구절의 문장 풀이 (접어 둠 — 대념처경처럼 긴 과도 훑어보기 쉽게)
  function verseSents(L, ko, R) {
    const list = splitKo(ko); let h = '', full = 0, refs = [];
    list.forEach((t, i) => {
      const k = nsKey(t);
      if (R.shown[k]) { refs.push(R.shown[k]); h += `<p class="km-sref"><span lang="ko">${esc(t)}</span> — <a href="#${R.shown[k]}"><span lang="ko">앞과 같음</span> · ရှေ့နှင့် အတူတူ</a></p>`; return; }
      const d = R.by[k]; if (!d) return;
      const id = R.shown[k] = `km-s${L.no}-${++R.n}`; full++; R.done.add(d);
      h += sentHtml(d, id, R, `${i + 1} / ${list.length}`);
    });
    if (!h) return '';
    if (!full) return `<p class="km-same">↪ <span lang="ko">이 구절의 문장 풀이는 앞에 있습니다</span> · ဤစာပိုဒ်၏ ဝါကျ ရှင်းလင်းချက်သည် ရှေ့တွင် ရှိသည် — <a href="#${refs[0]}">ရှေ့တွင် ကြည့်ရန်</a></p>`;
    return `<details class="km-ss" open><summary><span lang="ko">문장마다 풀이</span> (${full}) · ဝါကျ တစ်ကြောင်းချင်း ရှင်းလင်းချက်</summary>${h}</details>`;
  }

  function renderLesson(L) {
    const R = { by: {}, shown: {}, gram: {}, word: {}, n: 0, done: new Set() };
    (L.sents || []).forEach(d => { const k = nsKey(d.ko); if (!R.by[k]) R.by[k] = d; });
    let h = `<header class="km-lh"><p class="km-no">သင်ခန်းစာ ${String(L.no).replace(/[0-9]/g, d => '၀၁၂၃၄၅၆၇၈၉'[d])} · <span lang="ko">제${L.no}과</span></p><h1><span class="km-tmy">${esc(L.title_my)}</span> <span class="km-tko" lang="ko">${esc(L.title_ko)}</span></h1><p class="km-src">${ml(L.source)}</p></header>`;
    for (const s of L.secs) {
      h += `<section class="km-sec km-${s.kind}">${head2(s)}`;
      if (s.kind === 'verse') {
        let cur = null;
        for (const it of s.items) {
          if (it.part) {   // 마디: 앞 마디 연습 문제 → 마디 제목 띠
            if (cur && L.exParts[cur.n]) h += exHtml(L, L.exParts[cur.n], cur);
            cur = it.part;
            h += `<h2 class="km-part" id="km-p${cur.n}"><span class="km-pof">${cur.n} / ${cur.of}</span><span lang="ko">마디 ${cur.n} · ${esc(cur.ko)}</span>${cur.my ? `<span class="km-pmy">${ml(cur.my)}</span>` : ''}</h2>`;
            continue;
          }
          if (it.label != null) { h += `<p class="km-label">${ml(it.label)}</p>`; continue; }
          h += `<div class="km-v"><dl>`
            + `<dt>ပါဠိ</dt><dd class="km-pali">${mlb(it.pali)}</dd>`
            + `<dt lang="ko">한국어</dt><dd class="km-ko" lang="ko">${esc(it.ko).replace(/\n/g, '<br>')}${say(it.ko)}</dd>`
            + `<dt>မြန်မာ</dt><dd class="km-my">${it.my === NOMY ? `<span class="muted">${ml(it.my)}</span>` : mlb(it.my)}</dd>`
            + `<dd class="km-trw"><details class="km-trd"><summary>ပိဋကတ် မြန်မာပြန် <span lang="ko" class="muted">· 종교성 번역</span></summary><div class="km-tr">${mlb(it.tr)}</div></details></dd></dl>`; // 종교성 번역은 처음엔 접어 둠 — 펼쳐서 봄 (운영자 요청 2026-12-20)
          if (it.words && it.words.length) h += table('km-words', ['ပါဠိ', '한국어', 'မြန်မာ'], it.words.map(w => [w.p, w.k, w.my]), 1);
          h += verseSents(L, it.ko, R) + `</div>`;
        }
        if (cur && L.exParts[cur.n]) h += exHtml(L, L.exParts[cur.n], cur);
      } else if (s.kind === 'vocab') {
        const [hd, ...rows] = s.rows; h += table('km-vocab', hd || ['한국어', 'မြန်မာ', 'ပါဠိ'], rows, 0);
      } else if (s.kind === 'order') {
        h += `<div class="km-tw"><table class="km-order"><tbody>${s.rows.map(r => `<tr><th>${ml(r[0])}</th>${r.slice(1).map(c => `<td>${ml(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
        if (s.note.length) h += `<p class="km-note">${mlb(s.note.join('\n'))}</p>`;
      } else if (s.kind === 'gram') {
        for (const g of s.items) h += `<div class="km-g"><h3><span lang="ko">${esc(g.title)}</span>${g.my ? ` — ${ml(g.my)}` : ''}</h3><p>${mlb(g.body)}</p>${g.ex ? `<p class="km-ex"><span class="k"><span lang="ko">예</span> · ဥပမာ</span> ${ml(g.ex)}</p>` : ''}</div>`;
      } else if (s.note.length) h += `<p>${mlb(s.note.join('\n'))}</p>`;
      h += `</section>`;
    }
    // 구절에 맞지 않은 문장(없어야 함 — 있으면 과 끝에 모음)
    const rest = (L.sents || []).filter(d => !R.done.has(d) && !R.shown[nsKey(d.ko)]);
    if (rest.length) h += `<section class="km-sec"><details class="km-ss" open><summary><span lang="ko">문장마다 풀이</span> (${rest.length})</summary>${rest.map(d => sentHtml(d, R.shown[nsKey(d.ko)] = `km-s${L.no}-${++R.n}`, R)).join('')}</details></section>`;
    if ((L.stars || []).length) h += `<section class="km-sec km-stars"><h2 class="km-h">☆ <span lang="ko">이 과의 외울 문장</span> <span class="km-hm">အလွတ်ကျက်ရန် ဝါကျများ</span></h2>`
      + L.stars.map(([ko, rom, my]) => `<div class="km-st"><p class="km-sko" lang="ko">${esc(ko)}${say(ko)}</p><p class="km-srom">${romH(rom || '')}</p><p class="km-smy">${ml(my || '')}</p>${add('s', ko, my)}</div>`).join('') + `</section>`;
    if ((L.ex || []).length) h += exHtml(L);
    return h;
  }

  // 연습 문제 — 보기를 누르면 맞고 틀림을 바로 보임, 대역 맞추기는 고른 뒤 '정답 확인' (my.js 가 동작)
  const NUMS = '①②③④⑤⑥⑦⑧⑨', LETS = 'ⓐⓑⓒⓓⓔⓕⓖⓗⓘ';
  function exHtml(L, list, part) {
    const pn = part ? `<span lang="ko"> — 마디 ${part.n}</span>` : '';
    let h = `<section class="km-sec km-ex${part ? ' km-expart' : ''}" id="km-ex${part ? '-' + part.n : ''}"><h2 class="km-h">✎ <span lang="ko">연습 문제</span>${pn} <span class="km-hm">လေ့ကျင့်ခန်း</span></h2>`;
    for (const s of (list || L.ex)) {
      h += `<h3 class="km-exh">[${s.n}] <span lang="ko">${esc(s.ko)}</span>${s.my ? ` · ${ml(s.my)}` : ''}</h3>`;
      s.qs.forEach((q, i) => {
        const hint = /\(　\)/.test(q.hint) ? `<p class="km-qh">↳ ${ml(q.hint)}</p>` : `<span class="km-qr">${romH(q.hint)}</span>`;
        h += `<div class="km-q" data-a="${q.a}"><p class="km-qq"><b>${i + 1}.</b> <span lang="ko">${esc(q.q)}</span>${/\(　\)/.test(q.q) ? '' : say(q.q)} ${/\(　\)/.test(q.hint) ? '' : hint}</p>${/\(　\)/.test(q.hint) ? hint : ''}`
          + `<div class="km-opts" role="group">${q.opts.map((o, j) => `<button type="button" class="km-opt" data-i="${j}">${NUMS[j]} ${ml(o)}</button>`).join('')}</div><p class="km-qres" aria-live="polite"></p></div>`;
      });
      if (s.match) {
        const m = s.match;
        h += `<div class="km-mt"><p class="km-sko" lang="ko">${esc(m.ko)}${say(m.ko)}</p><p class="km-smy">${ml(m.my)}</p><ol class="km-mrows">`
          + m.pairs.map(([k, my]) => `<li><span lang="ko">${esc(k)}</span> <select data-a="${m.opts.indexOf(my)}" aria-label="${esc(k)}"><option value="">—</option>${m.opts.map((o, j) => `<option value="${j}">${LETS[j]} ${esc(o)}</option>`).join('')}</select> <span class="km-mres"></span></li>`).join('')
          + `</ol><button type="button" class="km-mcheck">✔ အဖြေ စစ်ရန် · <span lang="ko">정답 확인</span></button></div>`;
      }
    }
    return h + `</section>`;
  }

  function renderFront(F, tr) {
    let h = `<section class="km-sec"><h2 class="km-h"><span lang="ko">일러두기</span> <span class="km-hm">ဖတ်ရှုရန်</span></h2>`;
    h += F.intro.map(p => `<p>${ml(p)}</p>`).join('');
    if (F.cases.length) { const [hd, ...rows] = F.cases; h += table('km-cases', hd, rows); }
    // 알림 줄: 미얀마어 옮김(tr — content/my-ui.json km_notes)이 있으면 미얀마어를 위에, 한국어 원문은 작게 아래에 (운영자 요청 2026-12-17 '왜 한글로?')
    const key = s => String(s).replace(/\s+/g, ''), T = {}; Object.keys(tr || {}).forEach(k => { T[key(k)] = tr[k]; });
    if (F.notes.length) h += `<ul class="km-notes">${F.notes.map(n => { const m = T[key(n)]; return m ? `<li>${esc(m)}<span class="km-nko" lang="ko">${esc(n)}</span></li>` : `<li lang="ko">${esc(n)}</li>`; }).join('')}</ul>`;
    return h + `</section>`;
  }

  const api = { parse, renderLesson, renderFront, ml };
  G.KMBOOK = api;
})(typeof self !== 'undefined' ? self : this);
