// 영어 화면 /en/ (운영자 요청, 2026-12-27) — 영어 원서와 한국어 번역을 문장마다 나란히 읽고, 영어 원본 교재로 한국어를 배우는 화면.
// 미얀마어 화면(tools/my_site.mjs)의 부품을 함께 씀: 책 짜기 myBook · 교재 textbookPages · 검색 searchIndex · 화면 동작 my.js · 꾸밈 my.css.
// 부품들은 '/my/' 주소·'dd-my-' 기억으로 만들어지므로 마지막에 한꺼번에 '/en/'·'dd-en-' 으로 바꿈(toEn·enJs) — 미얀마어 화면을 고치면 이쪽도 따라 바뀜.
// 책 목록·본문 열고 닫기: content/en-site.json · 글자: content/en-ui.json · 교재: content/en-textbook.json. 자세한 것은 docs/guides/en-site.md
import fs from 'fs';
import path from 'path';
import crypto from 'crypto';
import { myBook, noMark, paras } from './my_site.mjs';
import { textbookPages } from './my_textbook.mjs';
import { searchIndex } from './my_search.mjs';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const rd = f => fs.readFileSync(path.join(root, f), 'utf8');
const J = f => JSON.parse(rd(f));
const md5 = s => crypto.createHash('md5').update(s).digest('hex').slice(0, 8);
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const has = f => fs.existsSync(path.join(root, f));

/* ---------- my.js → en.js ---------- */
// 미얀마어 화면 동작 파일에서 말에 묶인 곳만 바꿈. 바꿀 곳을 못 찾으면 빌드가 멈춤(my.js 를 고쳤을 때 알아채게).
export function enJs() {
  let s = rd('public/assets/my.js');
  const rep = (a, b, min = 1) => { const n = s.split(a).length - 1; if (n < min) throw new Error('en.js: my.js 에서 찾지 못함 — ' + a); s = s.split(a).join(b); };
  rep("'၀၁၂၃၄၅၆၇၈၉'[d]", "'0123456789'[d]", 3); rep("'၀၁၂၃၄၅၆၇၈၉'[x]", "'0123456789'[x]");
  rep('/my/', '/en/', 5); rep('\\/my\\/', '\\/en\\/'); rep('dd-my-', 'dd-en-', 20);
  s = s.replace(/(['"`^(|])my-(col-|ul|bm|pos-)/g, '$1en-$2');
  rep("'အတွဲ '", "'Vol. '"); rep("+ '။ ' +", "+ '. ' +"); rep('>က−<', '>A−<'); rep('>က+<', '>A+<');
  rep('✓ မှန်ပါသည်', '✓ Correct'); rep('✗ မှားသည် — အဖြေ: ', '✗ Not quite — answer: '); rep(".join('၊ ')", ".join(', ')");
  rep('const SAYEN = false;', 'const SAYEN = true;');   // 영어 원문도 듣기 (운영자 요청 2026-12-27)
  // 처음 값은 문장마다 (운영자 요청 2026-12-27 '영어 원서와 한국어 문장을 나란히')
  rep("vmSet(get('dd-en-vm') === 'sent' ? 'sent' : 'para')", "vmSet(get('dd-en-vm') === 'para' ? 'para' : 'sent')");
  return '// 저절로 만든 파일 — public/assets/my.js 를 tools/en_site.mjs 가 영어 화면용으로 바꾼 것. 여기서 고치지 말 것.\n' + s;
}
const enCss = () => rd('public/assets/my.css') + '\n' + rd('tools/en_site.css');

// 영어 원서 문단 → 화면 글 (각주 번호는 \u0002번호\u0003, 화면에서 위첨자)
const clean = t => {
  const m = String(t || '').match(/^\[\^([^\]]*)\]:\s?/);
  return { fn: !!m, no: m ? m[1] : '', t: String(t || '').replace(/^\[\^[^\]]*\]:\s?/, '').replace(/\[\^([^\]]*)\]/g, '\u0002$1\u0003').replace(/\*\*/g, '').trim() };
};
const fnNo = n => String(n).replace(/^p\d+-(?=\d+$)/, '').replace(/^\*\d+$/, '*');
const br = s => esc(s).replace(/__(?!_)/g, '').replace(/\n/g, '<br>').replace(/\u0002([^\u0003]*)\u0003/g, (m, n) => `<sup class="kn">${fnNo(n)}</sup>`).replace(/[\u0002\u0003]/g, '');
const same = (a, b) => noMark(a || '').replace(/[\s.:]+/g, '').toLowerCase() === noMark(b || '').replace(/[\s.:]+/g, '').toLowerCase();

// 문장 짝이 덮지 않은 글을 채움 — 문장 보기를 모든 묶음에서 쓰려고 (짝 자료 파일은 그대로, 영어 화면에서만).
//   낱말 끝 조각(쪽이 넘어가며 갈린 '면'·'하고' 등, 빈칸 뺀 12자까지) → 바로 앞 문장에 이어 붙임 · 그보다 긴 글(옮기지 않은 문장) → 짝 없는 줄로 따로.
const bare = t => t.replace(/\[\^[^\]]*\]:?|\*\*|\s/g, '');
export function fillGaps(par, text) {
  const koT = {}; text.pages.forEach((pg, i) => paras(pg.text).forEach((t, j) => { koT[`${i + 1}:${j}`] = t; }));
  let joined = 0, added = 0;
  for (const side of ['or', 'ko']) {
    const by = new Map(), other = side === 'or' ? 'ko' : 'or';
    par.groups.forEach(g => { if (g.toc || !(g.ko || []).length || !(g.or || []).length) return; (g.s || []).forEach(x => (x[side] || []).forEach(r => { if (!by.has(r[0])) by.set(r[0], []); by.get(r[0]).push({ r, x, g }); })); });
    for (const [k, rs] of by) {
      const t = side === 'or' ? (par.orig[k] || {}).t || '' : koT[k] || '';
      if (side === 'or' && /^\[\^/.test(t)) continue;
      rs.sort((a, b) => a.r[1] - b.r[1]);
      const put = (a, e, prev, next) => {
        const w = bare(t.slice(a, e)); if (!w) return;
        if (w.length <= 12 || !/[\p{L}\p{N}]/u.test(w)) { if (prev) prev.r[2] = e; else next.r[1] = a; joined++; return; }
        const at = prev || next, i = at.g.s.indexOf(at.x);
        at.g.s.splice(prev ? i + 1 : i, 0, { [side]: [[side === 'or' ? +k : k, a, e]], [other]: [] }); added++;
      };
      let end = 0, prev = null;
      for (const q of rs) { if (q.r[1] > end) { const o = q.r[1]; put(end, o, prev, q); } if (!prev || q.r[2] >= end) { end = Math.max(end, q.r[2]); prev = q; } }
      if (end < t.length) put(end, t.length, prev, null);
    }
  }
  return { joined, added };
}

// 영어 화면은 영어 원서가 기준 — 지침 (운영자 요청 2026-12-28): 한국어 짝이 없는 글도 모두, 인쇄된 순서대로.
//   ① 짝 자료의 원서 문단을 PDF 쪽 차례로(각주는 붙어 있던 문단 뒤 그대로) ② 짝 자료에 없는 원서 쪽(판권·머리말·표·찾아보기 등)을 content/en-extra/<ID>.txt 에서 읽어 인쇄 자리에 끼움.
//   짝 자료 파일은 그대로 — 여기서 번호를 다시 매긴 사본만 씀. 형식은 docs/guides/en-site.md
export function readExtra(txt) {
  const runs = []; let at = null, sec = null;
  for (const b of txt.replace(/\r/g, '').split(/\n(?=@@ |=== )|\n{2,}/).map(x => x.trimEnd()).filter(x => x.trim())) {
    let m = b.match(/^=== (.*?) \| (.*)$/); if (m) { sec = { ko_t: m[1], my_t: m[2] }; continue; }
    m = b.match(/^@@ PDF (\d+)(?: \| ([^|]*?))?(?: \| (.*))?$/); if (m) { at = { pdf: +m[1], pg: m[2] || 'p' + m[1], before: m[3] || '' }; continue; }
    if (/^(@@|===)/.test(b) || !at) throw new Error('en-extra: 읽지 못하는 줄 — ' + b.slice(0, 60));
    const o = { pg: at.pg, pdf: at.pdf, before: at.before, x: true };
    if ((m = b.match(/^!\[(.*)\]\((\S+)\)$/))) Object.assign(o, { k: 'img', t: m[1], src: m[2] });
    else if (/^# /.test(b)) Object.assign(o, { k: 'h', t: b.slice(2) }); else if (/^% /.test(b)) Object.assign(o, { k: 'toc', t: b.slice(2) });
    else Object.assign(o, { k: /^\[\^[^\]]*\]:/.test(b) ? 'fn' : 'p', t: b });
    if (sec) { o.sec = sec; sec = null; }
    runs.push(o);
  }
  return runs;
}
export function printOrder(par, extra) {
  const isFn = o => o.k === 'fn' || /^\[\^[^\]]*\]:/.test(o.t || ''), units = [];
  par.orig.forEach((o, i) => { if (isFn(o) && units.length) units[units.length - 1].os.push(i); else units.push({ pdf: o.pdf, os: [i] }); });
  let p = 0; units.forEach((u, n) => { u.n = n; if (typeof u.pdf === 'number') p = u.pdf; else u.pdf = p; });
  units.sort((a, b) => a.pdf - b.pdf || a.n - b.n);
  const list = units.flatMap(u => u.os.map((i, j) => ({ i, pdf: j ? null : u.pdf })));
  for (const e of extra) {
    let q = e.before ? list.findIndex(x => x.i != null && par.orig[x.i].t.startsWith(e.before)) : list.findIndex(x => x.i != null && x.pdf != null && x.pdf > e.pdf);
    if (q < 0) { if (e.before) throw new Error('en-extra: 끼울 자리를 찾지 못함 — ' + e.before); q = list.length; }
    list.splice(q, 0, { e });
  }
  const to = {}; list.forEach((x, n) => { if (x.i != null) to[x.i] = n; });
  const secs = []; let cur = null;
  const orig = list.map((x, n) => { if (!x.e) { cur = null; return par.orig[x.i]; } if (x.e.sec) secs.push(cur = { ...x.e.sec, a: n, b: n }); else if (cur) cur.b = n; return x.e; });
  const mv = r => (r || []).map(o => to[o]);
  return { par: { ...par, orig, groups: par.groups.map(g => ({ ...g, or: mv(g.or), s: (g.s || []).map(s => ({ ...s, or: (s.or || []).map(([o, a, e]) => [to[o], a, e]), ko: (s.ko || []).map(r => [...r]) })) })) }, secs };
}

export function enPages({ OUT, BOOKS, TEXTS, formats, DOWNLOADS = {}, AUDIO = {} }) {
  const MYUI = J('content/my-ui.json'), EN = J('content/en-ui.json'), SITE = J('content/en-site.json');
  // UI.<열쇠>.my = 영어 — 함께 쓰는 부품이 .my 를 읽음. 영어가 없는 열쇠를 쓰면 빌드가 멈춤
  const UI = new Proxy({}, { get: (o, k) => typeof k !== 'string' || k === 'toJSON' ? undefined : EN[k] != null ? { my: EN[k], ko: (MYUI[k] || {}).ko || '' } : (() => { throw new Error('content/en-ui.json 에 없는 글자: ' + k); })(), ownKeys: () => Object.keys(EN), getOwnPropertyDescriptor: () => ({ enumerable: true, configurable: true }) });
  const T = (k, n) => esc(UI[k].my).replace('{n}', n == null ? '' : n);
  const id0 = x => String(x);
  const pages = {}, js = enJs(), css = enCss(), JV = md5(js), CV = md5(css);

  /* ----- 책 ----- */
  const list = [];
  for (const e of SITE.books) {
    const b = BOOKS.find(x => x.id === e.id);
    if (!b || b.hidden || !TEXTS[e.id] || !has(`content/parallel/${e.id}.en.json`)) { console.warn('영어 화면: 건너뜀(숨김이거나 자료 없음) ' + e.id); continue; }
    let par = J(`content/parallel/${e.id}.en.json`); const pe = (b.parallel_editions || []).find(x => x.lang === 'en') || {};
    let secs = [];
    if (e.open) { ({ par, secs } = printOrder(par, has(`content/en-extra/${e.id}.txt`) ? readExtra(rd(`content/en-extra/${e.id}.txt`)) : [])); fillGaps(par, TEXTS[e.id]); }
    // 한국어판이 장 순서를 바꾼 책은 영어 원서의 장을 en-site.json chapters [[그 장 첫 원서 제목(문단 첫머리), 한국어 이름, 영어 장 이름(적지 않으면 그 장 첫 원서 제목)], …] 으로 정함 (DL-0091 — 한국어 장으로 나누면 맨 끝으로 옮긴 장 뒤가 모두 한 장이 됨, 2026-12-28)
    let xt = null;
    if (e.chapters) {
      const st = []; let at = 0;
      for (const [t] of e.chapters) { const i = par.orig.findIndex((o, n) => n >= at && o.k !== 'toc' && o.t.replace(/\s+/g, ' ').startsWith(t)); if (i < 0) throw new Error(`영어 화면 ${e.id}: 장 첫머리 '${t}' 를 찾지 못함`); st.push(i); at = i + 1; }
      xt = { front_or: st.map((x, i) => [i ? x : 0, i + 1 < st.length ? st[i + 1] - 1 : par.orig.length - 1]), front: e.chapters.map(([, k, m]) => ({ ko_t: k || '', my_t: m || '' })) };
    }
    if (!xt && secs.length) xt = { front_or: secs.map(x => [x.a, x.b]), front: secs };
    const chapters = e.open ? myBook(e.id, par, TEXTS[e.id], xt, null, { order: par.orig.map((x, i) => i) }, { clean, koIn: true }) : [];
    const cover = b.cover && has('public' + decodeURI(b.cover)) ? encodeURI(decodeURI(b.cover)) : has(`public/covers/${b.id}.jpg`) ? `/covers/${b.id}.jpg` : '';
    list.push({ e, b, par, pe, chapters, cover, title: pe.title || par.title, by: String(pe.by || par.by || '').replace(/\s*\([^()]*[가-힣][^()]*\)/g, '') });
  }
  const WHEEL = '<svg class="brand-mark" width="24" height="24" viewBox="0 0 40 40" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.4"><circle cx="20" cy="20" r="15"/><circle cx="20" cy="20" r="3.2"/><path d="M20 5v30M5 20h30M9.4 9.4l21.2 21.2M30.6 9.4L9.4 30.6"/></g></svg>';
  const NAVS = [['home', '/my/', 'home'], ['books', '/my/#books', 'books'], ['textbook', '/my/textbook/', 'ko_textbook']];
  const navOf = c => /tb-page/.test(c) ? 'textbook' : /mine|srch/.test(c) ? '' : c === 'home' ? 'home' : 'books';
  const srchForm = (cls) => `<form class="srch-form ${cls}" action="/my/search/" method="get" role="search"><label class="sr" for="${cls}-q">${T('search_ph')}</label><input type="search" id="${cls}-q" name="q" placeholder="${T('search_ph')}" autocomplete="off" enterkeyhint="search"><button type="submit" class="btn pri">${T('search_btn')}</button></form>`;
  const LRK = ['lr_go', 'lr_read', 'lr_last', 'lr_sent', 'lr_empty', 'lec_memo_pg', 'mn_del', 'rd_novoice', 'mn_ul_empty', 'mn_bm_empty', ...Object.keys(EN).filter(k => /^rd_(nv|l)_/.test(k))];
  const RDK = Object.keys(EN).filter(k => /^(ul_|bm_|rd_|search_)/.test(k)).concat(['my_notes', 'contents', 'font_size', 'smaller', 'bigger', 'orig_page']);
  const layout = ({ title, body, desc = '', cls = '', lr = null, lrb = '' }) => `<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title ? title + ' · ' + EN.site_name : EN.site_name)}</title>
<meta name="description" content="${esc(desc || EN.tagline)}">
<meta property="og:type" content="website">
<meta property="og:title" content="${esc(title || EN.site_name)}">
<meta property="og:description" content="${esc(desc || EN.tagline)}">
<meta property="og:site_name" content="${esc(EN.site_name)}">
<meta property="og:locale" content="en_US">
<link rel="icon" href="/images/icon.svg" type="image/svg+xml">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:ital,wght@0,400;0,600;0,700;1,400&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/en.css?v=${CV}">
<script>try{var r=document.documentElement,m=localStorage.getItem('dd-mode');m=m?JSON.parse(m):'auto';if(m==='bday')m='day';if(m==='bnight')m='night';if(m!=='auto')r.classList.add('mode-'+m);var z=+JSON.parse(localStorage.getItem('dd-sitefs')||'0');if(z>0)r.classList.add('sfs-'+z)}catch(e){}try{var f=localStorage.getItem('dd-my-fs');if(f)r.style.setProperty('--fs',f+'px');['lh','pg'].forEach(function(k){var v=localStorage.getItem('dd-my-'+k);if(v)r.style.setProperty('--'+k,v)});if(localStorage.getItem('dd-my-ko')==='0')r.classList.add('no-ko');if(localStorage.getItem('dd-my-vm')!=='para')r.classList.add('m-sent')}catch(e){}</script>
</head>
<body class="${cls}">
<a class="skip" href="#main">${T('skip_main')}</a>
<header class="top"><div class="wrap">
<div class="head-row">
<a class="brand" href="/my/">${WHEEL}<span><span class="brand-name">${T('site_name')}</span><span class="brand-sub">붓다담마 법보시 도서관 · dhammadana.kr</span></span></a>
<span class="head-r"><a class="hbtn" id="mySrch" href="/my/search/" aria-label="${T('search')}">🔍<span class="hl"> ${T('search')}</span></a><span class="hmenu"><button type="button" class="hbtn" id="myModeBtn" aria-haspopup="true" aria-expanded="false" aria-label="${T('screen_mode')}"><svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" style="vertical-align:-2px"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 3a9 9 0 0 1 0 18z" fill="currentColor"/></svg><span class="hl"> ${T('screen_mode')}</span></button><span class="hpop" id="myModePop" role="menu" hidden>${['auto', 'day', 'mono', 'night', 'contrast'].map(m => `<button type="button" role="menuitemradio" aria-checked="false" data-mode="${m}">${T('mode_' + m)}</button>`).join('')}</span></span><span class="hmenu"><button type="button" class="hbtn" id="myFsBtn" aria-haspopup="true" aria-expanded="false" aria-label="${T('site_fs')}">A<span style="font-size:1.25em">A</span></button><span class="hpop" id="myFsPop" role="menu" hidden>${[0, 1, 2].map(n => `<button type="button" role="menuitemradio" aria-checked="false" data-z="${n}">${T('fs_' + n)}</button>`).join('')}</span></span><a class="hbtn" href="/my/mynotes/">☆<span class="hl"> ${T('my_notes')}</span></a><a class="hbtn" id="myAcct" href="/my/account/" aria-label="${T('login')}">👤<span class="hl"> ${T('login')}</span></a><a class="hbtn" href="/" lang="ko" hreflang="ko">한국어</a></span>
</div>
<nav class="main" aria-label="Main">${NAVS.map(([k, h, l]) => `<a href="${h}"${k === navOf(cls) ? ' class="on" aria-current="page"' : ''}>${T(l)}</a>`).join('')}</nav>
</div></header>
<main id="main" tabindex="-1"${lr ? ` data-lr="${esc(JSON.stringify(lr))}"` : ''}${lrb ? ` data-lrb="${esc(lrb)}"` : ''}${lr || lrb || cls === 'mine' ? ` data-lrt="${esc(JSON.stringify(Object.fromEntries([...LRK, ...(lr && /^book-/.test(lr.k) ? RDK : [])].map(k => [k, EN[k]]))))}"` : ''}>
${body}
</main>
<footer class="foot"><div class="wrap"><p>${T('footer')}</p><p class="contact"><b>${T('contact_label')}</b> · <span class="nw">${T('contact_admin')}</span> · <span class="nw">${T('contact_email')} <a href="mailto:dhammapiya3@gmail.com">dhammapiya3@gmail.com</a></span> · <span class="nw">${T('contact_phone')} <a href="tel:+821032395401">+82 10-3239-5401</a></span></p><p><a href="/my/">${T('site_name')}</a> · <a href="/" lang="ko">붓다담마 법보시 도서관 (한국어)</a></p></div></footer>
<script src="/assets/en.js?v=${JV}" defer></script>
</body>
</html>`;

  const card = x => `<li class="bk"><a href="/my/book/${x.b.id}/">${x.cover ? `<img src="${x.cover}" alt="" loading="lazy" width="150" height="212">` : '<span class="nocover"></span>'}<span class="bk-t">${esc(x.title)}</span><span class="bk-by">${esc(x.by)}</span><span class="bk-ko" lang="ko">${esc(x.b.title)}</span>${x.e.open ? '' : `<span class="bk-wait">${T('en_closed_tag')}</span>`}</a></li>`;
  const open = list.filter(x => x.e.open), shut = list.filter(x => !x.e.open);
  const TBK = J('content/en-textbook.json').books;
  pages['my/index.html'] = layout({ title: '', cls: 'home', body: `<section class="hero"><div class="wrap"><h1>${T('site_name')}</h1><p>${T('tagline')}</p>${srchForm('hero-srch')}</div></section>
<section class="wrap sec" id="books"><h2>${T('books_head')}</h2><p class="muted">${T('books_note')} · ${T('book_count', open.length)}</p>
<ul class="bk-grid">${open.map(card).join('')}</ul>
${shut.length ? `<h3 class="bk-shut-h">${T('en_closed_tag')} · ${T('book_count', shut.length)}</h3><p class="muted">${T('en_closed')}</p><ul class="bk-grid">${shut.map(card).join('')}</ul>` : ''}</section>
${TBK.length ? `<section class="wrap sec" id="learn"><h2>${T('ko_textbook')}</h2><p class="muted">${T('tb_desc')}</p><ul class="en-tbs">${TBK.map(t => `<li><a href="/my/textbook/${t.slug}/0/"><b>${esc(t.title)}</b><span lang="ko">${esc(t.title_ko)}</span><span>${esc(t.desc_my)}</span></a></li>`).join('')}</ul></section>` : ''}` });

  const LIC = { 'CC BY-NC-ND': ['bk_lic_nd', 'by-nc-nd'], 'CC BY-NC-SA': ['bk_lic_sa', 'by-nc-sa'] };
  const site = u => { try { return new URL(u).hostname.replace(/^www\./, ''); } catch (e) { return u; } };
  for (const x of list) {
    const { b, par, chapters, e, pe } = x, id = b.id, n = chapters.length;
    chapters.forEach(c => {
      let t = noMark(c.my_t || '').replace(/\s+/g, ' ').trim();
      if (!t && c.only !== 'ko') { const p = c.blocks.flatMap(q => q.my).find(o => o.t); t = p ? noMark(p.t).split(/\s+/).slice(0, 8).join(' ') + '…' : ''; }
      c.en_t = c.only === 'ko' ? EN.tr_only_ko : t || (c.ko_t || '').trim();
      if (c.only === 'ko') c.ko_s = c.blocks.map(q => q.sec).filter(Boolean).join(' · ');   // 그 자리에 든 한국어 글 이름 — 차례에 작게
    });
    const enF = (b.originals || []).some(o => o.lang === '영어' && o.mode === 'file' && o.url);
    const urls = [...new Set([...(b.parallel_editions || []).filter(q => q.lang === 'en').map(q => q.url), ...(b.originals || []).filter(o => o.lang === '영어').flatMap(o => [].concat(o.sources || [], o.source || []))].filter(Boolean))];
    const L = LIC[String(b.license || '').trim()];
    const pdf = (formats ? formats(b) : []).find(f => f.k === 'PDF');
    const toc = `<ol class="toc">${chapters.map((c, i) => `<li><a href="/my/read/${id}/${i + 1}/"><span class="tn">${i + 1}</span><span class="tt">${esc(c.en_t)}</span>${(c.only === 'ko' ? c.ko_s : c.ko_t) ? `<span class="tk" lang="ko">${esc((c.only === 'ko' ? c.ko_s : c.ko_t).trim())}</span>` : ''}</a></li>`).join('')}</ol>`;
    // 판본 글(edition)에는 우리말 설명이 섞여 있어 한글이 든 조각은 뺌
    const ed = String(pe.edition || '').split(' · ').filter(s => !/[가-힣]/.test(s)).join(' · ');
    pages[`my/book/${id}/index.html`] = layout({ title: x.title, desc: `${x.title} — ${x.by}`, lrb: `book-${id}`, body: `<div class="wrap book">
<div class="bk-head">${x.cover ? `<img src="${x.cover}" alt="" width="200" height="283">` : ''}<div>
<h1>${esc(x.title)}</h1>
<dl class="meta"><dt>${T('author')}</dt><dd>${esc(x.by)}</dd><dt>${T('korean_translation')}</dt><dd lang="ko">『${esc(b.title)}』</dd>${b.translator ? `<dt>${T('translator')}</dt><dd lang="ko">${esc(b.translator)}</dd>` : ''}${n ? `<dt>${T('contents')}</dt><dd>${T('chapter_count', n)}</dd>` : ''}</dl>
${e.open ? '' : `<p class="en-wait">ⓘ ${T('en_closed')}</p>`}
<p class="btns">${n ? `<a class="btn pri" href="/my/read/${id}/1/">${T('read_start')}</a>` : ''}${e.open && enF ? `<a class="btn" href="/download/${id}/${(DOWNLOADS[id] || {}).orig_en_zip ? 'orig_en_zip' : 'orig_en'}">${T('download_orig')}</a>` : ''}${pdf ? `<a class="btn" href="${esc(pdf.url)}"${pdf.ext ? ' target="_blank" rel="noopener"' : ''}>${T('download_ko_pdf')}${pdf.ext ? ' ↗' : ''}</a>` : ''}<a class="btn" href="/book/${id}/" hreflang="ko">${T('korean_page')}</a></p>
</div></div>
${n ? `<h2>${T('contents')}</h2>${toc}` : ''}
<section class="km-lic" aria-labelledby="bkSrc"><h2 id="bkSrc">${T('src_h')}</h2><p><b>${esc(x.title)}</b> — ${esc(x.by)}${ed ? `<br><span class="small">${esc(ed)}</span>` : ''}</p>${urls.length ? `<p class="small">${T('src_link')}: ${urls.map(u => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(site(u))} ↗</a>`).join(' · ')}</p>` : ''}${e.open && e.terms ? `<p class="small"><b>${T('en_terms_h')}</b>: ${esc(e.terms)}</p>` : ''}</section>
${L ? `<section class="km-lic" aria-labelledby="bkLic"><h2 id="bkLic">${T('bk_lic_h')}</h2><p><a href="https://creativecommons.org/licenses/${L[1]}/4.0/" rel="noopener license">${esc(b.license)} 4.0</a> · ${T(L[0])} ${T('bk_lic_orig')}</p></section>` : ''}</div>` });

    // 읽기 — 장마다
    const RT = { ch: chapters.map(c => [c.en_t, c.only ? '' : (c.ko_t || '').trim()]), h: [], pg: [] }, RX = [];
    const rowsOf = (ci, bi, l, h) => h.replace(/<sup class="kn">[^<]*<\/sup>/g, '').replace(/<span class="(?:opg|fnl)">[^<]*<\/span>/g, '').replace(/<p class="tr-l">[^<]*<\/p>/g, '').replace(/<br>/g, ' ').split(/<\/(?:p|h3|td)>/).forEach(q => {
      const t = q.replace(/<[^>]+>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
      if (t.length > 1) RX.push([ci, bi, l, t]);
    });
    const kAt = k => { const A = [].concat(k || []).map(q => Array.isArray(q) ? q : [q]); return A.length ? ` data-k="${A.map(q => q[0]).join(' ')}"${A.some(q => q.length > 1) ? ` data-h="${A.map(q => q[1] + '-' + q[2]).join(' ')}"` : ''}` : ''; };
    const koP = (t, k) => `<p${kAt(k)}>${br(t)}</p>`;
    chapters.forEach((c, i) => {
      let lastPg = null, curPg = '';
      const f0 = c.blocks[0];   // 장 첫 제목이 장 이름과 같으면 되풀이하지 않음
      if (f0 && !f0.tr && f0.my.length === 1 && f0.my[0].k === 'h' && same(f0.my[0].t, c.en_t) && (!f0.ko.length || (f0.ko.length === 1 && same(f0.ko[0], c.ko_t)))) c.blocks = c.blocks.slice(1);
      const blocks = c.blocks.map((bl, bi) => {
        const nt = bl.nk ? `<p class="ord ko-n">※ ${esc(EN.ord_ko.replace('{p}', bl.nk2 && bl.nk2 !== bl.nk ? `${bl.nk}–${bl.nk2}` : bl.nk).replace(/쪽/g, ''))}</p>` : '';
        if (bl.tr) {
          const k = `<div class="ko" lang="ko">${bl.items.map(q => q.h ? `<p class="kh3"${kAt(q.k)}>${br(q.t)}</p>` : q.fn ? `<p class="fn"${kAt(q.k)}><span class="fnl">각주 ${esc(q.fn)}</span> ${br(q.t)}</p>` : koP(q.t, q.k)).join('')}</div>`;
          rowsOf(i, bi, 1, k);
          return `${nt}${bl.sec ? `<h2 class="tr-sec" lang="ko">${esc(bl.sec)}</h2>` : ''}<div class="blk tr tr-ko"${curPg ? ` data-pg="${esc(curPg)}"` : ''}><div class="my">${c.only ? '' : `<p class="tr-l">${T(bl.items.every(q => q.fn) ? 'tr_note' : 'tr_none')}</p>`}</div>${k}</div>`;
        }
        const pgs = bl.my.map(o => o.pg).filter(q => q != null && q !== '').map(q => String(q).replace(/^(\d+)권\s*/, 'Vol. $1 — '));
        let mark = '';
        if (pgs.length && pgs[0] !== lastPg) {   // 원서 쪽 표시는 인쇄 쪽 + PDF 쪽 (지침 2026-12-14)
          const o0 = bl.my.find(o => o.pg != null && o.pg !== ''), pdf = o0 && o0.pdf, none = par.pg_none || /^(p\d+|contents)$/i.test(pgs[0]);
          mark = `<span class="opg">${esc(none && pdf ? `PDF p. ${pdf}` : EN.orig_page.replace('{n}', pgs[0]) + (pdf ? ` (PDF p. ${pdf})` : ''))}</span>`;
        }
        if (pgs.length) { let pi = 0; bl.my.forEach(o => { if (o.k !== 'h' && o.k !== 'sep') pi++; const p = o.pg == null ? '' : String(o.pg); if (p && p !== lastPg) RT.pg.push([p, i, bi, Math.max(0, pi - 1)]); if (p) lastPg = p; }); lastPg = pgs[pgs.length - 1]; curPg = pgs[0]; }
        const pH = o => o.k === 'img' ? `<p class="en-fig"><a href="${esc(o.src)}" target="_blank" rel="noopener"><img src="${esc(o.src)}" alt="${esc(o.t)}" loading="lazy"></a>${br(o.t)}</p>` : o.k === 'h' ? `<h3 class="mh">${br(o.t)}</h3>` : o.k === 'sep' ? '<p class="sep" aria-hidden="true">❋</p>' : o.fn ? `<p class="fn"><span class="fnl">${T('footnote')} ${esc(fnNo(o.no || ''))}</span> ${br(o.t)}</p>` : `<p${o.v || /^(pv|hv|q)$/.test(o.k) ? ' class="en-v"' : ''}>${br(o.t)}</p>`;
        let hi = 0; bl.my.forEach(o => { if (o.k === 'h' && o.t) RT.h.push([i, bi, hi++, noMark(o.t).replace(/\s+/g, ' ').slice(0, 120), '']); });
        const myH = bl.my.filter(o => o.t || o.k === 'sep').map(pH).join('');
        const onlyH = bl.my.length && bl.my.every(o => o.k === 'h');
        const koH = bl.ko.length ? `<div class="ko" lang="ko">${bl.ko.map((t, q) => onlyH ? `<p class="kh3"${kAt(bl.kk[q])}>${br(t)}</p>` : koP(t, bl.kk[q])).join('')}</div>` : '';
        const extra = bl.my.filter(o => o.k === 'sep' || (o.fn && !(bl.fnc && bl.fnc.has(o.oi)))).map(pH).join('');
        const sH = bl.sents ? `<div class="sents">${mark}${bl.sents.map(([m, k, h, , ks]) => h ? `<div class="srow sh"><h3 class="mh">${br(m)}</h3>${k ? `<p class="sk" lang="ko"${kAt(ks)}>${br(k)}</p>` : ''}</div>` : `<div class="srow${m ? '' : ' nomy'}">${m ? `<p class="sm">${br(m)}</p>` : ''}${k ? `<p class="sk" lang="ko"${kAt(ks)}>${br(k)}</p>` : ''}</div>`).join('')}${extra}</div>` : '';
        rowsOf(i, bi, 0, myH); rowsOf(i, bi, 1, koH);
        return `${nt}<div class="blk${bl.ko.length ? '' : ' solo'}${bl.sents ? ' has-s' : ''}"${curPg ? ` data-pg="${esc(curPg)}"` : ''}><div class="my">${mark}${myH}</div>${koH}${sH}</div>`;
      }).join('\n');
      const nav = `<nav class="chnav" aria-label="${T('contents')}">${i > 0 ? `<a href="/my/read/${id}/${i}/" rel="prev">‹ ${T('prev')}</a>` : '<span></span>'}<a href="/my/book/${id}/">${T('contents')}</a>${i < n - 1 ? `<a href="/my/read/${id}/${i + 2}/" rel="next">${T('next')} ›</a>` : `<span class="muted">${T('end_of_book')}</span>`}</nav>`;
      pages[`my/read/${id}/${i + 1}/index.html`] = layout({ title: `${c.en_t} · ${x.title}`, cls: 'reader', lr: { k: `book-${id}`, c: EN.books, t: x.title, ko: b.title, s: c.en_t, p: `${i + 1} / ${n}` }, body: `<div class="rbar"><div class="wrap">
<a class="rb-book" href="/my/book/${id}/">${esc(x.title)}</a>
<span class="rb-tools" id="rdBar" data-id="${id}" data-v="@@DV@@"${AUDIO[id] ? ` data-au="/data/audio/${id}.json"` : ''}><button type="button" data-rp="toc" aria-expanded="false">☰ <span>${T('contents')}</span></button><button type="button" data-rp="find" aria-expanded="false" aria-label="${T('rd_find')}">🔍 <span>${T('search_btn')}</span></button><button type="button" data-rp="set" aria-expanded="false" aria-label="${T('rd_set')}">A<span style="font-size:1.25em">A</span></button><button type="button" class="rb-say" aria-pressed="false" aria-label="${T('rd_say')}">🔊</button><button type="button" class="rb-full" aria-pressed="false" aria-label="${T('rd_full')}">⛶</button>${AUDIO[id] ? `<button type="button" data-rp="au" aria-expanded="false" aria-label="${T('rd_au')}">🎧</button>` : ''}
<span class="vmode" role="group" aria-label="${T('view_mode')}"><button type="button" data-vm="sent" aria-pressed="true">${T('by_sent')}</button><button type="button" data-vm="para" aria-pressed="false">${T('by_para')}</button></span>
<button type="button" id="bmBtn" class="rb-bm" aria-pressed="false" aria-label="${T('bm_lab')}">🔖 <span>${T('bm_do')}</span></button>
<label class="kot"><input type="checkbox" id="showKo" checked> ${T('show_ko')}</label></span>
</div></div>
<article class="wrap chap${c.only ? ' only' : ''}">
<h1 class="ch-t"><span class="chn">${i + 1}</span> ${esc(c.en_t)}${c.ko_t && !c.only ? `<small lang="ko">${esc(c.ko_t.trim())}</small>` : ''}</h1>
${c.only ? '' : `<div class="cols-head" aria-hidden="true"><span>${T('myanmar_original')}</span><span class="kh">${T('korean_translation')}</span></div>`}
${blocks}
${nav}
</article>` });
    });
    if (n) {
      pages[`my/data/${id}.toc.json`] = JSON.stringify(RT); pages[`my/data/${id}.text.json`] = JSON.stringify(RX);
      const dv = md5(pages[`my/data/${id}.toc.json`] + pages[`my/data/${id}.text.json`]), K = {};
      chapters.forEach((c, i) => { const p = `my/read/${id}/${i + 1}/index.html`; pages[p] = pages[p].replace('@@DV@@', dv); if (AUDIO[id]) for (const m of pages[p].matchAll(/ data-k="([^"]*)"/g)) for (const k of m[1].split(' ')) if (!(k in K)) K[k] = i; });
      if (AUDIO[id]) pages[`my/data/${id}.au.json`] = JSON.stringify(K);
    }
  }

  /* ----- 한국어 교재 · 내 서재 · 로그인 · 검색 ----- */
  if (TBK.length) Object.assign(pages, textbookPages({ layout, T, UI, esc, MYD: id0, src: 'content/en-textbook.json' }));
  pages['my/mynotes/index.html'] = layout({ title: EN.my_notes, cls: 'mine', body: `<section class="hero"><div class="wrap"><h1>${T('my_notes')}</h1><p>${T('mn_desc')}</p></div></section>
<div class="wrap sec" id="myNotes" data-empty="${T('mn_empty')}" data-del="${T('mn_del')}" data-mempty="${T('mn_memo_empty')}" data-pg="${T('lec_memo_pg')}">
<div class="mn-tabs" role="tablist">${[['r', 'lr_tab'], ['u', 'mn_uls'], ['b', 'mn_bms']].map(([k, l], i) => `<button type="button" role="tab" data-tab="${k}" aria-selected="${!i}">${T(l)} <span class="mn-n" data-n="${k}"></span></button>`).join('')}</div>
<div id="mnList" role="tabpanel"></div>
<p class="muted small my-sync" data-on="${T('mn_sync_on')}"><span class="my-sync-t">${T('mn_local')} ${T('mn_sync_login')} <a href="/my/account/">${T('mn_login')} →</a></span></p>
</div>` });
  const AU = Object.fromEntries(Object.keys(EN).filter(k => /^(acct_|err_)/.test(k)).concat(['login', 'my_notes']).map(k => [k, EN[k]]));
  pages['my/account/index.html'] = layout({ title: EN.acct_title, cls: 'mine', body: `<section class="hero"><div class="wrap"><h1>${T('acct_title')}</h1><p>${T('acct_desc')}</p></div></section>
<div class="wrap sec my-acct" id="myAcctRoot" data-ui="${esc(JSON.stringify(AU))}"><p class="muted">…</p></div>` });
  const ix = searchIndex(pages, J('content/my-search-en.json'));
  pages['my/data/en.json'] = JSON.stringify(ix.en);
  pages['my/search.json'] = ix.json;
  const cats = [['books', EN.books], ['textbook', EN.ko_textbook]], say = Object.fromEntries(['search_n', 'search_none', 'search_more', 'search_loading', 'search_fail', 'search_all', 'search_pages', 'search_also', 'search_en', 'search_zg'].map(k => [k, EN[k]]));
  pages['my/search/index.html'] = layout({ title: EN.search, cls: 'srch', body: `<section class="hero"><div class="wrap"><h1>${T('search')}</h1><p>${T('search_desc')}</p></div></section>
<div class="wrap srch-wrap" id="mySearch" data-src="/my/search.json?v=${ix.v}" data-cats="${esc(JSON.stringify(cats))}" data-say="${esc(JSON.stringify(say))}">
${srchForm('srch-main')}
<div class="srch-cats" role="group" aria-label="${T('search_cat')}" hidden></div>
<p class="srch-sum muted" aria-live="polite"></p>
<div class="srch-res"></div>
</div>` });

  /* ----- '/my/' → '/en/' ----- */
  const toEn = h => h.replace(/(["'(=]|&quot;)\/my\//g, '$1/en/').replace(/dd-my-/g, 'dd-en-');
  const out = {};
  for (const [p, h] of Object.entries(pages)) {
    let v = toEn(h);
    if (/^my\/(search|account|mynotes)\/index/.test(p)) v = v.replace('</head>', '<meta name="robots" content="noindex">\n</head>');
    const bad = v.replace(/<script[\s\S]*?<\/script>/g, '').match(/[\u1000-\u109f]+/);
    if (bad) throw new Error(`영어 화면에 미얀마 글자가 남음: ${p} — ${bad[0]}`);
    out[p.replace(/^my\//, 'en/')] = v;
  }
  out['assets/en.js'] = js; out['assets/en.css'] = css;
  console.log(`영어 화면: 책 ${open.length}권 열림 · ${shut.length}권 허락 확인 전 · 교재 ${TBK.length}권 · ${Object.keys(out).length}개 파일 · 검색 ${(ix.json.length / 1048576).toFixed(1)}MB`);
  return out;
}
