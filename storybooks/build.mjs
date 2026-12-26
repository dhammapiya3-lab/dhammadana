// 붓다담마 그림책 (storybooks.dhammadana.kr) — data/ 를 읽어 dist/ 를 만든다.
// 원작: Dharma Storybooks (dharma-storybooks.net, Bhante Ānandajoti, CC BY-SA 4.0)
import fs from 'node:fs';
import path from 'node:path';

const ROOT = path.dirname(new URL(import.meta.url).pathname);
const rd = f => JSON.parse(fs.readFileSync(path.join(ROOT, 'data', f), 'utf8'));
const CAT = rd('catalog.json');      // 원 사이트 구조 (영어 원문)
// 우리가 새로 그린 책(원 사이트에 없음)은 따로 둠 — 매주 원 사이트 목록으로 catalog.json 을 덮어써도 사라지지 않게 (2026-11-30, 새로 그린 자따까가 사라졌던 일)
if (fs.existsSync(path.join(ROOT, 'data', 'own_books.json'))) Object.assign(CAT.books, rd('own_books.json'));
const KO = rd('ko.json');            // 한국어 번역
const READY = rd('ready.json');
const DL = (() => { try { return rd('dl.json'); } catch (e) { return {}; } })();  // 내려받기 파일 크기 (그림책 작업이 만듦)
const TEXTS = (() => { try { return rd('texts.json'); } catch (e) { return {}; } })();  // '글로 보기' 쪽별 글 (그림책 작업이 만듦)
const STAMP = (() => { try { return rd('stamp.json'); } catch (e) { return {}; } })();  // 이야기마다 그림 판 번호 (?v=)      // 한글 그림이 준비된 이야기 { "책/이야기": 그림 수 }
const S = KO.site, U = KO.ui;
const OUT = path.join(ROOT, 'dist');
const V = Date.now().toString(36);

fs.rmSync(OUT, { recursive: true, force: true });
const put = (p, s) => { const f = path.join(OUT, p); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, s); };
const copyDir = (a, b) => fs.existsSync(a) && fs.cpSync(a, b, { recursive: true });
copyDir(path.join(ROOT, 'public'), OUT);

const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const paras = s => String(s || '').split(/\n\s*\n/).map(p => `<p>${esc(p).replace(/\n/g, '<br>')}</p>`).join('');
const sid = f => f.replace(/\.html?$/, '');
const mb = n => n >= 1e6 ? (n / 1e6).toFixed(n >= 1e8 ? 0 : 1) + 'MB' : Math.max(1, Math.round(n / 1e3)) + 'KB';
const fname = s => String(s).replace(/[\\/:*?"<>|]/g, '·');
const dlUrl = (p, name) => `/dl/${p}?n=${encodeURIComponent(fname(name))}`;
const wheel = cls => `<svg class="${cls}" viewBox="0 0 40 40" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.4"><circle cx="20" cy="20" r="15"/><circle cx="20" cy="20" r="3.2"/><path d="M20 5v30M5 20h30M9.4 9.4l21.2 21.2M30.6 9.4L9.4 30.6"/></g></svg>`;

// 책 정보 모으기 (번역이 없으면 영어 원문을 쓰고 표시)
const homeOf = Object.fromEntries(CAT.categories.flatMap(c => c.books.map(b => [b.slug, b])));
function bookInfo(slug) {
  const b = CAT.books[slug], h = homeOf[slug] || {}, k = KO.books[slug] || {}, d = KO.book_detail[slug] || {};
  const stories = Object.values(b.stories);
  const unit = /Chapters/.test((h.lines || []).join(' ')) ? U.chapters : U.stories;
  const nImg = stories.reduce((n, s) => n + s.items.filter(i => i.img).length, 0);
  const ready = stories.filter(s => READY[`${slug}/${sid(s.file)}`]).length;
  const enReady = stories.filter(s => READY[`${slug}/${sid(s.file)}-en`]).length; // 영어판 편 수 (운영자 요청, 2026-12-20)
  return {
    slug, en: b.title, title: k.title || b.title, sub: k.sub ?? '', style: KO.styles[b.style] || b.style,
    intro: d.intro || '', introEn: b.intro, unit, nStory: stories.length, nImg, ready, enReady,
    tags: (h.tags || []).map(t => KO.tags[t] || t), cover: `${S.img_base}/covers/${slug}.jpg`, d,
  };
}
// 번역을 마친 책만 공개 (운영자 요청, 2026-11-10). ko.json site.only_ready=false 로 끄면 46권 모두 보임.
const ONLY = S.only_ready !== false;
const PUB = new Set(Object.keys(CAT.books).filter(slug => !ONLY || Object.values(CAT.books[slug].stories).some(s => READY[`${slug}/${sid(s.file)}`])));
const storyTitle = (slug, s) => KO.book_detail[slug]?.stories?.[s.file]?.title || s.title;

// 첫 화면 찾기 단추 (인물·주제·동물) — 공개한 이야기의 제목·줄거리에 나오는 낱말을 모두 단추로 (운영자 요청, 2026-11-21)
// 후보는 ko.json search_terms (min: 나와야 하는 이야기 수 — 현생 인물 1편, 전생·과거 인물 2편). 새 시리즈가 공개되면 빌드 때 저절로 늘어남.
const qnorm = s => String(s || '').normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[\s·.,:;!?'"“”‘’()\[\]『』「」<>~—–-]+/g, '');
const EXAMPLES = (() => {
  const T = KO.search_terms; if (!T?.groups) return (KO.search_examples || []).map(([g, ws]) => ({ g, ws: ws.map(w => ({ w, q: w })), show: 99 }));
  const docs = [...PUB].flatMap(slug => Object.values(CAT.books[slug].stories).map(s => ({ slug, n: qnorm(storyTitle(slug, s) + ' ' + (KO.book_detail[slug]?.stories?.[s.file]?.intro || '')) })));
  const covered = new Set();
  const out = T.groups.map(G => {
    let cs = G.lists.flatMap(L => L.words.map(w => { const q = qnorm(w); const hit = docs.filter(d => d.n.includes(q)); return { w, q, n: hit.length, hit, min: L.min ?? 1 }; }))
      .filter(c => c.q && c.n >= c.min);
    // 한 낱말이 다른 낱말을 품으면(목갈라나 ⊂ 마하목갈라나) 짧은 것만 — 짧은 것으로 찾으면 긴 것의 이야기도 다 나옴
    cs = cs.filter((c, i) => !cs.some((o, j) => j !== i && o.q !== c.q && c.q.includes(o.q)) && cs.findIndex(o => o.q === c.q) === i);
    cs.sort((a, b) => b.n - a.n || a.w.localeCompare(b.w, 'ko'));
    cs.forEach(c => c.hit.forEach(d => covered.add(d.slug)));
    return { g: G.name, ws: cs.map(({ w }) => ({ w, q: w.replace(/\s+/g, '') })), show: T.show || 12 };
  }).filter(x => x.ws.length);
  console.log('찾기 단추:', out.map(x => `${x.g} ${x.ws.length}개`).join(' · '));
  const miss = [...PUB].filter(b => !covered.has(b)); if (miss.length) console.warn('찾기 단추에 잡히지 않은 책:', miss.join(', '), '— ko.json search_terms 에 그 책의 인물·주제·동물을 더하세요');
  return out;
})();

function layout({ title, body, desc = '', page = '', image = '', noindex = false }) {
  const t = title ? `${title} · ${S.title}` : `${S.title} — 법을 담은 그림책`;
  return `<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(t)}</title>
${noindex ? '<meta name="robots" content="noindex">\n' : ''}<meta name="description" content="${esc(desc || S.intro)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="${esc(S.title)}">
<meta property="og:title" content="${esc(t)}">
<meta property="og:description" content="${esc(desc || S.intro)}">
${image ? `<meta property="og:image" content="${esc(image)}">` : ''}
<link rel="icon" href="/icon.svg" type="image/svg+xml">
<link rel="manifest" href="/manifest.webmanifest"><link rel="apple-touch-icon" href="/icon-192.png">
<meta name="theme-color" content="#F7F1E5">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif:wght@400;600;700&family=Noto+Sans:wght@400;500;700&family=Noto+Serif+KR:wght@400;600;700&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/sb.css?v=${V}">
<!-- 사이트 안 링크에 마우스를 올리거나 누르기 시작하면 다음 화면을 미리 받아 둠 (지원하는 브라우저만, 운영자 알림 2026-12-07) -->
<script type="speculationrules">{"prefetch":[{"source":"document","where":{"and":[{"href_matches":"/*"},{"not":{"href_matches":["/dl/*","/login/*","/api/*"]}},{"not":{"selector_matches":"[download],[target]"}}]},"eagerness":"moderate"}]}</script>
</head>
<body data-page="${page}">
<header class="site"><div class="wrap head-row">
  <a class="brand" href="/">${wheel('brand-mark')}<span><span class="brand-name">${esc(S.title)}</span><span class="brand-sub">${esc(S.sub)}</span></span></a>
  <nav class="head-nav"><a href="/">${U.home}</a><a href="/about/">소개</a><a href="/shelf/">내 서재</a><a id="acctBtn" href="/login/">로그인</a><a class="lib" href="${esc(S.library_url)}">법보시 도서관 ↗</a></nav>
</div></header>
<main>${body}</main>
<footer class="site"><div class="wrap">
  <p>${esc(S.credit)}</p>
  <p><a rel="license" href="https://creativecommons.org/licenses/by-sa/4.0/deed.ko">CC BY-SA 4.0</a> · <a href="${esc(S.orig_url)}">dharma-storybooks.net</a> · <a href="${esc(S.library_url)}">붓다담마 법보시 도서관</a></p>
  <p class="sadhu">이 법보시의 공덕을 모든 존재와 함께 나눕니다. Sādhu! Sādhu! Sādhu!</p>
</div></footer>
<script src="/sb.js?v=${V}" defer></script>
<script src="https://dhammadana.kr/assets/sbhit.js" defer></script>
</body>
</html>`;
}

const card = b => `<a class="bcard" href="/${b.slug}/" data-q="${esc([b.title, b.sub, b.en, b.style, ...b.tags, KO.search_alias?.[b.slug] || '', KO.book_detail[b.slug]?.sections ? Object.values(KO.book_detail[b.slug].sections).join(' ') : ''].join(' '))}">
  <div class="bcover"><img src="${esc(b.cover)}" alt="" loading="lazy" onerror="this.parentNode.classList.add('nocover')"><span class="ph">${esc(b.title)}</span></div>
  <div class="bmeta"><h3>${esc(b.title)}</h3><span class="tn">${b.ready || b.nStory}편</span>${b.sub ? `<p class="sub">${esc(b.sub)}</p>` : ''}
  <p class="cnt">${esc(b.style)} · ${b.unit} ${b.nStory}편 · ${U.posters} ${b.nImg.toLocaleString()}장</p>
  <div class="badges">${b.ready ? `<span class="badge ko">${U.ko_ready} ${b.ready}편</span>` : `<span class="badge">${U.en_only}</span>`}${b.enReady ? `<span class="badge en" lang="en">English ${b.enReady} ${b.enReady === 1 ? 'story' : 'stories'}</span>` : ''}</div></div></a>`;

// 첫 화면
put('index.html', layout({ page: 'home', body: `<section class="hero"><div class="wrap">
  <h1>법을 담은 그림책</h1><p>${esc(S.intro)}</p>
  <div class="filter"><input id="q" type="search" placeholder="${U.filter}" aria-label="${U.filter}"><button id="qReset" type="button">${U.reset}</button></div>
  ${EXAMPLES.length ? `<div class="qex">${EXAMPLES.map(({ g, ws, show }) => `<p class="qrow"><span class="qg">${esc(g)}</span>${ws.map(({ w, q }, i) => `<button type="button" data-q="${esc(q)}" data-i="${i}"${i >= show ? ' class="qmore" hidden' : ''}>${esc(w)}</button>`).join('')}${ws.length > show ? `<button type="button" class="qtog">＋ 더 보기</button>` : ''}</p>`).join('')}</div>` : ''}
</div></section>
<div class="wrap"><section id="sres" hidden><h2 class="tier-h">이야기 <span id="sresN"></span></h2><div id="sbk" class="sbk" role="group" aria-label="그림책별로 보기" hidden></div><div id="sgrps"></div></section></div>
<div class="wrap"><div class="vsw" id="vsw" role="group" aria-label="목록 보는 방법"><span class="vsw-n">그림책 ${PUB.size}권</span><button type="button" data-v="pic" aria-pressed="true">그림으로 보기</button><button type="button" data-v="title" aria-pressed="false">제목만 보기</button></div>
<script>/* 고른 보기를 목록이 그려지기 전에 적용(깜빡임 없게) */try{if(localStorage.getItem('sb-list')==='title')document.documentElement.classList.add('titles')}catch(e){}</script>
${(() => { const listed = new Set(KO.tiers.flatMap(t => t.sections.flatMap(x => x[1]))); const fresh = Object.keys(CAT.books).filter(b => !listed.has(b) && PUB.has(b));
  return fresh.length ? `<div class="tier"><h2 class="tier-h">새로 들어온 그림책</h2><p class="muted tier-note">원 사이트에 새로 올라온 책입니다. 곧 알맞은 자리로 옮깁니다.</p><section class="cat"><div class="grid">${fresh.map(b => card(bookInfo(b))).join('')}</div></section></div>` : ''; })()}
${KO.tiers.map(t => ({ ...t, sections: t.sections.map(([n, bs]) => [n, bs.filter(b => CAT.books[b] && PUB.has(b))]).filter(x => x[1].length) })).filter(t => t.sections.length).map((t, ti) => `<div class="tier t${ti}"><h2 class="tier-h">${esc(t.name)}</h2><p class="muted tier-note">${esc(t.note)}</p>
${t.sections.map(([name, books]) => `<section class="cat">${name ? `<h3>${esc(name)}</h3>` : ''}
  <div class="grid">${books.map(b => card(bookInfo(b))).join('')}</div></section>`).join('')}</div>`).join('')}
${ONLY ? `<p class="muted soon">다른 그림책들도 우리말로 옮기는 대로 하나씩 더합니다.</p>` : ''}
<p id="noRes" class="muted" hidden>${U.no_result}</p></div>` }));

// 찾기용 이야기 목록 (공개한 책의 이야기: 제목·줄거리) — 첫 화면 찾기 칸이 받아 씀
put('search.json', JSON.stringify([...PUB].flatMap(slug => { const B = CAT.books[slug], d = KO.book_detail[slug] || {}, bt = KO.books[slug]?.title || B.title;
  return Object.values(B.stories).map(s => { const k = d.stories?.[s.file] || {}; return { b: bt + ' ' + (KO.search_alias?.[slug] || ''), bt, t: storyTitle(slug, s), u: `/${slug}/${sid(s.file)}/`, x: k.intro || '', e: s.title, r: READY[`${slug}/${sid(s.file)}`] ? 1 : 0 }; }); })));
// 본문 찾기 (운영자 요청, 2026-12-19 '주제어 말고도 제목과 본문 글 전체에서 검색'): search.json 과 같은 차례로 이야기마다 쪽별 그림 속 글(texts.json).
// 크기가 커서 따로 두고, 찾기 칸을 누를 때 함께 받음. 한 쪽의 여러 글상자는 한 줄로 이음. 글이 없는 이야기는 빈 배열.
put('search-text.json', JSON.stringify([...PUB].flatMap(slug => Object.values(CAT.books[slug].stories).map(s => (TEXTS[`${slug}/${sid(s.file)}`] || []).map(pg => (Array.isArray(pg) ? pg : [pg]).join(' ').replace(/\s+/g, ' ').trim())))));

// 책 화면 · 이야기 화면
for (const slug of Object.keys(CAT.books).filter(b => PUB.has(b))) {
  const B = CAT.books[slug], b = bookInfo(slug), d = b.d;
  const list = Object.values(B.stories);
  const toc = B.toc.filter(t => t.h || t.story).map(t => t.h
    ? `<li class="sec">${esc(d.sections?.[t.h] || t.h)}</li>`
    : (() => { const s = B.stories[t.story]; const r = READY[`${slug}/${sid(s.file)}`];
      return `<li><a href="/${slug}/${sid(s.file)}/">${esc(storyTitle(slug, s))}</a>${r ? `<span class="badge ko">${U.ko_ready}</span>` : ''}${READY[`${slug}/${sid(s.file)}-en`] ? `<a class="badge en" href="/${slug}/${sid(s.file)}-en/" lang="en">English</a>` : ''}</li>`; })()).join('');
  put(`${slug}/index.html`, layout({ title: b.title, page: 'book', desc: b.sub || b.title, body: `<div class="wrap book">
  <nav class="crumb"><a href="/">${U.home}</a></nav>
  <div class="book-head"><div class="bcover big"><img src="${esc(b.cover)}" alt="" onerror="this.parentNode.classList.add('nocover')"><span class="ph">${esc(b.title)}</span></div>
  <div><h1>${esc(b.title)}</h1>${b.sub ? `<p class="sub">${esc(b.sub)}</p>` : ''}<p class="en">${esc(b.en)}</p>
  <p class="cnt">${esc(b.style)} · ${b.unit} ${b.nStory}편 · ${U.posters} ${b.nImg.toLocaleString()}장</p>
  <p class="tags">${b.tags.map(t => `<span>${esc(t)}</span>`).join('')}</p></div></div>
  ${KO.about_work?.[slug]?.length ? `<aside class="work"><h2>문헌 정보</h2><dl>${KO.about_work[slug].map(([a, v]) => `<dt>${esc(a)}</dt><dd>${esc(v)}</dd>`).join('')}</dl></aside>` : ''}
  ${KO.notes?.[slug]?.length ? `<aside class="work note"><h2>일러두기</h2>${KO.notes[slug].map(t => `<p>${esc(t)}</p>`).join('')}</aside>` : ''}
  <div class="prose">${b.intro || B.own ? paras(b.intro) : `<p class="muted">책 소개를 우리말로 옮기는 중입니다. 아래는 영어 원문입니다.</p><p lang="en">${esc(b.introEn)}</p>`}</div>
  <div id="resume" data-slug="${esc(slug)}" hidden></div>
  ${fs.existsSync(path.join(ROOT, 'data', 'making', `${slug}.html`)) ? `<p class="making-link"><a class="btn" href="/${slug}/making/">이 그림책을 만든 방법 · 프롬프트 공개 →</a></p>` : ''}
  ${DL[slug] ? `<aside class="dl"><h2>책 전체 내려받기</h2><p class="muted">한글판 이야기 ${DL[slug].stories}편, 그림 ${DL[slug].n}장. 맨 끝에 출처(CC BY-SA 4.0) 쪽이 있습니다.</p>
  <p class="dl-row"><a class="btn" href="${dlUrl(`${slug}/_book.pdf`, `${b.title} (인쇄용).pdf`)}">PDF 인쇄용 <small>${mb(DL[slug].pdf)}</small></a><a class="btn" href="${dlUrl(`${slug}/_book_s.pdf`, `${b.title} (보기용).pdf`)}">PDF 보기용 <small>${mb(DL[slug].pdfs)} · 작은 그림</small></a><a class="btn" href="${dlUrl(`${slug}/_book.zip`, `${b.title} (그림 파일).zip`)}">그림 파일 ZIP <small>${mb(DL[slug].zip)}</small></a></p>${DL[`${slug}-en`] ? `
  <p class="muted">영어판 (English edition) — 이야기 ${DL[`${slug}-en`].stories}편, 그림 ${DL[`${slug}-en`].n}장</p>
  <p class="dl-row" lang="en"><a class="btn" href="${dlUrl(`${slug}/_book-en.pdf`, `${B.title} (print).pdf`)}">PDF for print <small>${mb(DL[`${slug}-en`].pdf)}</small></a><a class="btn" href="${dlUrl(`${slug}/_book_s-en.pdf`, `${B.title} (screen).pdf`)}">PDF for screen <small>${mb(DL[`${slug}-en`].pdfs)}</small></a><a class="btn" href="${dlUrl(`${slug}/_book-en.zip`, `${B.title} (images).zip`)}">Images ZIP <small>${mb(DL[`${slug}-en`].zip)}</small></a></p>` : ''}</aside>` : ''}
  <h2>차례</h2>${KO.toc_note?.[slug] ? `<p class="muted toc-note">${esc(KO.toc_note[slug])}</p>` : ''}<ol class="toc">${toc}</ol>
  ${B.own ? '' : `<p class="orig"><a href="${S.orig_url}${slug}/index.htm">${U.en_link} ↗</a></p>`}</div>` }));

  list.forEach((s, i) => {
    // 우리가 새로 그린 책은 이야기마다 영어판(키 끝 -en)이 있을 수 있음 → 같은 이야기 안에서 한국어/English 바꿔 보기 (운영자 요청, 2026-11-21)
    const base = `${slug}/${sid(s.file)}`, langs = [['ko', '']].concat(READY[`${base}-en`] ? [['en', '-en']] : []);
    for (const [lang, sfx] of langs) {
    const key = base + sfx, n = READY[key]; const vq = STAMP[key] ? `?v=${STAMP[key]}` : '';
    const k0 = d.stories?.[s.file] || {}, k = lang === 'en' ? { title: k0.title_en, intro: k0.intro_en } : k0;
    const prev = list[i - 1], next = list[i + 1];
    const ST = (x) => lang === 'en' ? (d.stories?.[x.file]?.title_en || x.title) : storyTitle(slug, x);
    const href = (x) => `/${slug}/${sid(x.file)}${lang === 'en' && READY[`${slug}/${sid(x.file)}-en`] ? '-en' : ''}/`;
    const langsw = langs.length > 1 ? `<p class="langsw">${langs.map(([l, sf]) => l === lang ? `<b>${l === 'en' ? 'English' : '한국어'}</b>` : `<a href="/${base}${sf}/"${l === 'en' ? ' lang="en"' : ''}>${l === 'en' ? 'English' : '한국어'}</a>`).join(' · ')}</p>` : '';
    const imgs = n ? Array.from({ length: n }, (_, j) => String(j + 1).padStart(2, '0')) : [];
    const viewer = n ? `<div class="sv" id="sv" data-key="${esc(key)}" data-book="${esc(slug)}" data-book-title="${esc(b.title)}" data-cover="${esc(b.cover)}" data-title="${esc(ST(s))}"${next && READY[`${slug}/${sid(next.file)}`] ? ` data-next="${href(next)}" data-next-title="${esc(ST(next))}"` : ''}${prev && READY[`${slug}/${sid(prev.file)}`] ? ` data-prev="${href(prev)}" data-prev-title="${esc(ST(prev))}"` : ''} tabindex="0" aria-label="그림책 보기 (← → 키로 넘기기)">
  <div class="sv-track">${imgs.map((x, j) => `<figure class="sv-page"><img src="${S.img_base}/${key}/big/${x}.jpg${vq}" data-big="${S.img_base}/${key}/big/${x}.jpg${vq}" data-s="${S.img_base}/${key}/s/${x}.jpg${vq}" alt="${j + 1}쪽" ${j > 1 ? 'loading="lazy"' : ''}></figure>`).join('')}</div>
  <button class="sv-btn prev" aria-label="앞 그림"><svg viewBox="0 0 24 24" width="42" height="42" aria-hidden="true"><path d="M15 4 7 12l8 8" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></button><button class="sv-btn next" aria-label="다음 그림"><svg viewBox="0 0 24 24" width="42" height="42" aria-hidden="true"><path d="M9 4l8 8-8 8" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg></button>
  <div class="sv-bar"><span class="sv-count">1 / ${n}</span><button class="sv-auto" aria-pressed="false">▶ 자동<span class="lg"> 넘김</span></button><button class="sv-save" aria-pressed="false" title="작은 그림으로 보아 휴대폰 데이터를 아낍니다"><span class="lg">데이터 </span>절약</button><button class="sv-full">⛶ 전체<span class="lg"> 화면</span></button>${TEXTS[key] ? '<button class="sv-say" aria-pressed="false" title="글을 소리 내어 읽어 주고, 다 읽으면 다음 그림으로 넘어갑니다 (전체 화면에서도)">🔊 듣기</button>' : ''}${TEXTS[key] ? '<button class="sv-txt" title="그림 아래에 글을 큰 글씨로 함께 보여 줍니다">글<span class="lg">과 함께 보기</span></button>' : ''}<button class="sv-mark" aria-pressed="false" title="이 그림을 책갈피에 넣어 내 서재에서 모아 봅니다">☆<span class="lg"> 책갈피</span></button><a class="sv-dl" href="#" title="지금 보는 그림을 원본 크기로 내려받습니다" data-name="${esc(fname(`${b.title} - ${ST(s)}`))}">⬇<span class="lg"> 이 그림</span></a></div></div>
  <div class="sv-thumbs">${imgs.map((x, j) => `<button data-i="${j}"><img src="${S.img_base}/${key}/s/${x}.jpg${vq}" alt="${j + 1}쪽" loading="lazy"></button>`).join('')}</div>`
      : B.own ? `<div class="notyet"><p>이 이야기의 그림은 지금 새로 그리고 있습니다. 완성되는 대로 올립니다.</p></div>`
      : `<div class="notyet"><p>이 이야기의 그림은 아직 우리말로 옮기는 중입니다.</p><p><a class="btn" href="${S.orig_url}${slug}/${encodeURI(s.src || s.file)}">${U.en_link} ↗</a></p></div>`;
    // 아래 이전·다음 이야기 링크는 늘 1쪽부터(#p1) — 전에 보다 만 쪽에서 열려 엉뚱한 중간 그림이 나왔음 (운영자 알림, 2026-12-25). 이어 읽기는 차례·내 서재에서
    put(`${key}/index.html`, layout({ title: `${ST(s)} — ${b.title}`, page: 'story', desc: k.intro || s.intro, body: `<div class="wrap story">
  <nav class="crumb"><a href="/">${U.home}</a> › <a href="/${slug}/">${esc(b.title)}</a></nav>
  <h1${lang === 'en' ? ' lang="en"' : ''}>${esc(ST(s))}</h1>
  ${langsw}
  ${viewer}
  ${n && DL[key] ? (lang === 'en' ? `<p class="dl-row story-dl" lang="en"><span class="muted">Download this story</span><a class="btn" href="${dlUrl(`${key}.pdf`, `${B.title} - ${ST(s)}.pdf`)}">PDF <small>${mb(DL[key].pdf)}</small></a><a class="btn" href="${dlUrl(`${key}.zip`, `${B.title} - ${ST(s)} (images).zip`)}">Images ZIP <small>${mb(DL[key].zip)}</small></a></p>`
    : `<p class="dl-row story-dl"><span class="muted">이 이야기 내려받기</span><a class="btn" href="${dlUrl(`${key}.pdf`, `${b.title} - ${ST(s)}.pdf`)}">PDF <small>${mb(DL[key].pdf)}</small></a><a class="btn" href="${dlUrl(`${key}.zip`, `${b.title} - ${ST(s)} (그림 파일).zip`)}">그림 파일 ZIP <small>${mb(DL[key].zip)}</small></a></p>`) : ''}
  <div class="prose"${lang === 'en' ? ' lang="en"' : ''}>${k.intro ? paras(k.intro) : (s.intro ? `<p lang="en" class="muted">${esc(s.intro)}</p>` : '')}</div>
  <nav class="pn">${prev ? `<a href="${href(prev)}#p1">← ${esc(ST(prev))}</a>` : '<span></span>'}${next ? `<a href="${href(next)}#p1">${esc(ST(next))} →</a>` : '<span></span>'}</nav>
  ${B.own ? '' : `<p class="orig"><a href="${S.orig_url}${slug}/${encodeURI(s.src || s.file)}">${U.en_link} ↗</a></p>`}</div>` }));
    }
  });
}

// 우리가 새로 그린 책: 만든 방법·프롬프트 공개 쪽 (data/making/<책>.html, 운영자 요청 2026-11-21)
for (const slug of Object.keys(CAT.books).filter(b => PUB.has(b))) {
  const f = path.join(ROOT, 'data', 'making', `${slug}.html`); if (!fs.existsSync(f)) continue;
  const b = bookInfo(slug);
  put(`${slug}/making/index.html`, layout({ title: `만든 방법 — ${b.title}`, page: 'making', desc: `${b.title}을 만든 지침과 프롬프트`, body: `<div class="wrap"><nav class="crumb"><a href="/">${U.home}</a> › <a href="/${slug}/">${esc(b.title)}</a></nav><article class="prose making">${fs.readFileSync(f, 'utf8')}</article></div>` }));
}

// 소개
put('about/index.html', layout({ title: '소개', page: 'about', body: `<div class="wrap"><article class="prose">
<h1>붓다담마 그림책 소개</h1>
<p>${esc(S.intro)}</p>
<h2>원작</h2><p>이 그림책들은 아난다조띠 스님(Bhante Ānandajoti)이 기획하고 이끈 『Dharma Storybooks』(<a href="${S.orig_url}">dharma-storybooks.net</a>)를 우리말로 옮긴 것입니다. 원작의 그림은 스님의 지도로 Gemini Notebook이 만들었습니다. 스님은 1987년부터 아시아에서 지내며 1996년 테라와다 전통에서 비구계를 받았습니다.</p>
<h2>한국어판</h2><p>그림 속 말풍선과 설명 상자의 영어를 지우고 우리말을 넣었습니다. 그림 자체는 원작 그대로입니다. 책 소개와 줄거리도 우리말로 옮겼습니다. 원작의 다른 그림책들도 우리말로 옮기는 대로 하나씩 더합니다. 번역은 <a href="${S.library_url}">붓다담마 법보시 도서관</a>(我無말들)이 맡았습니다.</p>
<h2>번역 방법</h2><p>이 한국어판은 Anthropic의 AI인 Claude(클로드)를 사용해 번역했습니다. 그림 속 영어 글자를 찾아 지우고 우리말을 넣는 작업도 Claude가 도왔습니다. 빠알리어 고유명사와 불교 용어는 정해 둔 음역 규칙과 번역 원칙에 맞추었고, 번역한 그림은 한 장씩 눈으로 검수했습니다. 잘못된 곳을 알려 주시면 고치겠습니다.</p>
<h2>라이선스</h2><p>${esc(S.license)}</p>
</article></div>` }));

// 내 서재: 읽던 그림책만 (기기에 저장된 기록으로 sb.js 가 그림)
put('shelf/index.html', layout({ title: '내 서재', page: 'shelf', noindex: true, body: `<div class="wrap shelf">
<h1>내 서재</h1><p class="muted">읽던 그림책을 읽던 곳에서 이어 읽을 수 있습니다.</p>
<p id="shelfLogin" class="note" hidden>지금은 기록이 이 기기에만 저장됩니다. <a href="/login/">로그인</a>하면 휴대폰·컴퓨터 어느 기기에서나 읽던 곳을 이어 읽을 수 있습니다.</p>
<div id="shelf"></div>
<p id="shelfEmpty" class="muted" hidden>아직 펼쳐 본 그림책이 없습니다. <a href="/">그림책 목록</a>에서 책을 골라 보세요.</p>
<section id="marksWrap" hidden><h2>☆ 그림 책갈피</h2><p class="muted">그림을 보다가 ☆ 책갈피를 누르면 여기에 모입니다. 그림을 누르면 그 쪽이 바로 열립니다.</p><div id="marks" class="mk-grid"></div></section>
<div id="installBox"></div></div>` }));

// 로그인: 법보시 도서관(dhammadana.kr)과 같은 회원 (가입·찾기는 도서관에서)
put('login/index.html', layout({ title: '로그인', page: 'login', noindex: true, body: `<div class="wrap login">
<h1>로그인</h1>
<div id="loginOut" hidden><p><b id="meId"></b> 님, 로그인되어 있습니다.</p><p class="muted">읽던 곳이 이 회원으로 저장되어, 어느 기기에서나 내 서재에서 이어 읽을 수 있습니다.</p>
<p class="sh-act"><a class="btn" href="/shelf/">내 서재로</a> <button type="button" id="logout">로그아웃</button></p></div>
<form id="loginForm" hidden><p class="muted">붓다담마 법보시 도서관(dhammadana.kr)의 회원 아이디로 로그인합니다.</p>
<label>아이디<input name="id" autocomplete="username" required></label>
<label>비밀번호<input name="pw" type="password" autocomplete="current-password" required></label>
<p id="loginMsg" class="err" hidden></p>
<button class="btn" type="submit">로그인</button>
<p class="muted small">회원이 아니신가요? <a href="https://dhammadana.kr/account/">법보시 도서관에서 회원가입 ↗</a><br>아이디·비밀번호를 잊으셨으면 <a href="https://dhammadana.kr/account/">법보시 도서관에서 찾기 ↗</a></p></form>
</div>` }));

for (const [k, v] of Object.entries(TEXTS)) put(`t/${k}.json`, JSON.stringify(v));  // 글로 보기
// 도서관(dhammadana.kr) 첫 화면의 '새로 올라온 그림책' 칸이 읽는 목록 — 테라와다 불교 묶음(tiers[0])의 공개한 책만, 처음 공개한 날 늦은 순 (운영자 요청, 2026-11-24)
// 날짜는 data/published.json (책 이름: 처음 공개한 날). 거기 없는 새 책은 빌드한 날로 보고 경고 — published.json 에 날짜를 더할 것
{ const PD = rd('published.json'), today = new Date(Date.now() + 9 * 3600e3).toISOString().slice(0, 10);
  const th = KO.tiers[0].sections.flatMap(s => s[1]).filter(b => PUB.has(b));
  const miss = th.filter(b => !PD[b]); if (miss.length) console.warn('published.json 에 처음 공개한 날이 없는 책:', miss.join(', '));
  const list = th.map((slug, i) => { const b = bookInfo(slug); return { slug, title: b.title, sub: b.sub, cover: b.cover, ready: b.ready, unit: b.unit, date: PD[slug] || today, url: `${S.url}/${slug}/`, i }; })
    .sort((a, b) => b.date.localeCompare(a.date) || a.i - b.i).map(({ i, ...x }) => x);
  put('new.json', JSON.stringify({ tier: KO.tiers[0].name, books: list, total: { books: PUB.size, stories: Object.keys(READY).length, images: Object.values(READY).reduce((a, b) => a + b, 0) } }));  // total: 도서관 '함께 운영하는 사이트' 칸의 규모
  const cors = p => `${p}\n  Access-Control-Allow-Origin: *\n  Cache-Control: public, max-age=600\n`;
  put('_headers', ['/new.json', '/simple.json', '/t/*', '/scene/*'].map(cors).join('\n')); }
// 도서관 단순 화면(시각장애인용)의 '그림책 이야기' 폴더가 읽는 목록 (운영자 요청, 2026-12-24): 분류 → 책 → 이야기. 이야기 글은 /t/<책>/<이야기>.json, 그림 해설은 /scene/<책>/<이야기>.json
// 한글 그림과 '글로 보기' 글이 준비된 이야기만 — 새 이야기는 저절로 더해짐. 책을 넓힐 때는 SIMPLE_BOOKS 에 책 이름을 더함(지금은 새로 그린 자따까만 시험).
// 그림 해설: data/scene/<책>/<이야기>.json = 장마다 한두 문장의 배열(보이는 것만, 글과 겹치지 않게). 장 수가 글과 다르면 싣지 않고 경고. 파일이 없으면 도서관에 해설 줄이 안 보임.
{ const SIMPLE_BOOKS = ['New-Jataka'];
  // 해설을 쓴(다시 본) 때의 그림 판 번호(stamp.json 값) — 그 뒤 그림이 바뀌었으면 빌드 기록에 경고 (운영자 요청, 2026-12-24)
  const SEEN = (() => { try { return rd('scene/_stamp.json'); } catch (e) { return {}; } })();
  const scene = (key, n) => { const f = path.join(ROOT, 'data', 'scene', key + '.json'); if (!fs.existsSync(f)) return 0;
    const L = JSON.parse(fs.readFileSync(f, 'utf8')); if (L.length !== n || L.some(x => !x)) { console.warn('그림 해설 장 수가 글과 다름:', key, L.length, n); return 0; }
    if (SEEN[key] !== STAMP[key]) console.warn('그림이 바뀐 뒤 해설을 다시 보지 않음:', key, '— 그림과 맞춰 보고 data/scene/_stamp.json 을', STAMP[key], '로');
    put(`scene/${key}.json`, JSON.stringify(L)); return 1; };
  const cats = KO.tiers.flatMap(t => t.sections.map(([name, bs]) => ({ name: name || t.name, books: bs.filter(b => SIMPLE_BOOKS.includes(b) && PUB.has(b)).map(slug => ({ slug, title: bookInfo(slug).title, sub: bookInfo(slug).sub,
    stories: CAT.books[slug].toc.filter(x => x.story).map(x => CAT.books[slug].stories[x.story]).map(s => ({ s, id: sid(s.file), k: `${slug}/${sid(s.file)}` })).filter(x => READY[x.k] && (TEXTS[x.k] || []).length)
      .map(x => ({ id: x.id, t: storyTitle(slug, x.s), n: TEXTS[x.k].length, d: scene(x.k, TEXTS[x.k].length) })) })).filter(b => b.stories.length) }))).filter(c => c.books.length);
  put('simple.json', JSON.stringify({ cats })); }
put('robots.txt', `User-agent: *\nAllow: /\nSitemap: ${S.url}/sitemap.xml\n`);
const urls = ['/', '/about/', ...[...PUB].flatMap(s => [`/${s}/`, ...Object.values(CAT.books[s].stories).map(x => `/${s}/${sid(x.file)}/`)])];
put('sitemap.xml', `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${urls.map(u => `<url><loc>${S.url}${u}</loc></url>`).join('')}</urlset>\n`);
console.log('pages', urls.length, 'ready stories', Object.keys(READY).length);
