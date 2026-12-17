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
    const lessons = [];
    for (const c of chunks.slice(1)) {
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
          const lab = l.match(/^\[(.*)\]$/); if (lab) { sec.items.push({ label: lab[1] }); v = null; continue; }
          if (/^ပါဠိ\t/.test(l)) { if (v) { v.words = []; field = 'words'; } continue; }
          if (field === 'words' && (l.includes('\t') || part != null)) {
            part = part == null ? l : part + '\n' + l;
            if ((part.match(/\t/g) || []).length >= 2) { const [p, k, my] = part.split('\t'); v.words.push({ p, k, my: my || '' }); part = null; }
            continue;
          }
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
    return { front, lessons };
  }

  const head2 = s => `<h2 class="km-h"><span class="n">${s.n}.</span> <span lang="ko">${esc(s.ko)}</span>${s.my ? ` <span class="km-hm">${esc(s.my)}</span>` : ''}</h2>`;
  // 휴대폰(600px 아래)에서는 줄마다 카드로 보임(my.css .km-card) — 칸 이름은 data-l 로, 표의 뜻은 role 로 지킴
  const table = (cls, heads, rows) => `<div class="km-tw"><table class="${cls} km-card" role="table"><thead role="rowgroup"><tr role="row">${heads.map(h => `<th role="columnheader">${ml(h)}</th>`).join('')}</tr></thead><tbody role="rowgroup">${rows.map(r => `<tr role="row">${r.map((c, i) => `<td role="cell" class="c${i}" data-l="${esc(String(heads[i] == null ? '' : heads[i]))}">${ml(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  const NOMY = '(미얀마어 번역 없음 · 확인 필요)';

  function renderLesson(L) {
    let h = `<header class="km-lh"><p class="km-no">သင်ခန်းစာ ${String(L.no).replace(/[0-9]/g, d => '၀၁၂၃၄၅၆၇၈၉'[d])} · <span lang="ko">제${L.no}과</span></p><h1><span class="km-tmy">${esc(L.title_my)}</span> <span class="km-tko" lang="ko">${esc(L.title_ko)}</span></h1><p class="km-src">${ml(L.source)}</p></header>`;
    for (const s of L.secs) {
      h += `<section class="km-sec km-${s.kind}">${head2(s)}`;
      if (s.kind === 'verse') {
        for (const it of s.items) {
          if (it.label != null) { h += `<p class="km-label">${ml(it.label)}</p>`; continue; }
          h += `<div class="km-v"><dl>`
            + `<dt>ပါဠိ</dt><dd class="km-pali">${mlb(it.pali)}</dd>`
            + `<dt lang="ko">한국어</dt><dd class="km-ko" lang="ko">${esc(it.ko).replace(/\n/g, '<br>')}</dd>`
            + `<dt>မြန်မာ</dt><dd class="km-my">${it.my === NOMY ? `<span class="muted">${ml(it.my)}</span>` : mlb(it.my)}</dd>`
            + `<dt>ပိဋကတ် မြန်မာပြန်</dt><dd class="km-tr">${mlb(it.tr)}</dd></dl>`;
          if (it.words && it.words.length) h += table('km-words', ['ပါဠိ', '한국어', 'မြန်မာ'], it.words.map(w => [w.p, w.k, w.my]));
          h += `</div>`;
        }
      } else if (s.kind === 'vocab') {
        const [hd, ...rows] = s.rows; h += table('km-vocab', hd || ['한국어', 'မြန်မာ', 'ပါဠိ'], rows);
      } else if (s.kind === 'order') {
        h += `<div class="km-tw"><table class="km-order"><tbody>${s.rows.map(r => `<tr><th>${ml(r[0])}</th>${r.slice(1).map(c => `<td>${ml(c)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
        if (s.note.length) h += `<p class="km-note">${mlb(s.note.join('\n'))}</p>`;
      } else if (s.kind === 'gram') {
        for (const g of s.items) h += `<div class="km-g"><h3><span lang="ko">${esc(g.title)}</span>${g.my ? ` — ${ml(g.my)}` : ''}</h3><p>${mlb(g.body)}</p>${g.ex ? `<p class="km-ex"><span class="k"><span lang="ko">예</span> · ဥပမာ</span> ${ml(g.ex)}</p>` : ''}</div>`;
      } else if (s.note.length) h += `<p>${mlb(s.note.join('\n'))}</p>`;
      h += `</section>`;
    }
    return h;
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
