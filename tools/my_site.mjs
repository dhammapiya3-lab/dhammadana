// 미얀마어 화면 /my/ (운영자 요청, 2026-12-17 — 미얀마인을 위한 법보시 도서관)
// 첫 화면부터 모두 미얀마어로 된 별도 화면. 지금은 미얀마어 원서 글이 있는 책(content/parallel/<ID>.my.json)을
// 미얀마어 원서 차례대로 읽고, 문단마다 한국어 번역(원서 대조 짝)을 함께 보이게 함.
// 메뉴 글자는 content/my-ui.json (미얀마어 자문 검토 후 my 값만 고치면 됨).
// 글자는 원서·번역 모두 한 자도 바꾸지 않음 — 화면 꾸밈 표시([^n]·**·## 등)만 뺌.
// 페이지: /my/ · /my/book/<ID>/ · /my/read/<ID>/<장 번호>/ · /my/learn/ · /my/learn/<과>/ (「경전으로 배우는 한국어」) · /my/lecture/ · /my/lecture/<과>/ (한국어 강의)
import fs from 'fs';
import path from 'path';
import crypto from 'crypto';
import { talkPages } from './my_talklearn.mjs';
import { lecturePages } from './my_lecture.mjs';
import { templePages } from './my_temples.mjs';
import { textbookPages } from './my_textbook.mjs';
import { searchIndex, SEARCH_CATS } from './my_search.mjs';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const app = fs.readFileSync(path.join(root, 'public/assets/app.js'), 'utf8');
const line = re => { const m = app.match(re); if (!m) throw new Error('app.js 에서 찾지 못함: ' + re); return m[0]; };
const { paras, unB } = new Function([line(/^const paras = .*$/m), line(/^const unB = .*$/m), 'return { paras, unB };'].join('\n'))();

// 「경전으로 배우는 한국어」 — 빠알리어 공부 사이트가 배포 때마다 다시 만드는 TXT·index.json 을 빌드 때 받아 미리 그림.
// 화면(my.js)은 열 때 index.json 을 다시 받아 판이 바뀌었으면 TXT 를 받아 다시 그림(원본이 바뀌면 저절로 새 내용).
// 로컬 시험: KM_TXT=<txt 파일> [KM_INDEX=<index.json 파일>] npm run build
const KM_BASE = 'https://palistudy.dhammadana.kr/suttalog/kmbook/';
// 디자인·동작 파일 주소에 내용 판(?v=)을 붙임 — 파일이 바뀌면 브라우저·sw.js 가 예전 것을 쓰지 않게 (2026-12-17, 운영자 화면에 예전 my.css 가 남아 법륜이 크게 보이던 것)
const KMNOTES = () => Object.fromEntries(((JSON.parse(fs.readFileSync(path.join(root, 'content/my-ui.json'), 'utf8')).km_notes || {}).items || []).map(x => [x.ko, x.my]));
const KMN = KMNOTES();
const AV = f => crypto.createHash('md5').update(fs.readFileSync(path.join(root, 'public/assets', f))).digest('hex').slice(0, 8);
const KMLIB = (() => { const sb = { self: {} }; new Function('self', fs.readFileSync(path.join(root, 'public/assets/kmbook.js'), 'utf8'))(sb.self); return sb.self.KMBOOK; })();
export async function kmFetch() {
  const get = async (env, name, json) => {
    if (process.env[env]) { const t = fs.readFileSync(process.env[env], 'utf8'); return json ? JSON.parse(t) : t; }
    try { const r = await fetch(KM_BASE + name, { signal: AbortSignal.timeout(20000) }); if (!r.ok) return null; return json ? await r.json() : await r.text(); } catch (e) { return null; }
  };
  const [txt, ix] = await Promise.all([get('KM_TXT', 'korean-myanmar-full.txt'), get('KM_INDEX', 'index.json', true)]);
  let data = null;
  try { if (txt) { data = KMLIB.parse(txt); if (!data.lessons.length) data = null; } } catch (e) { data = null; }
  console.log(data ? `경전으로 배우는 한국어: ${data.lessons.length}과 (${data.front.edition} 판)` : '경전으로 배우는 한국어: 교재를 받지 못함 — 화면에서 받아 그림');
  return { data, ix };
}
const kmKey = (KM) => KM && KM.ix ? [KM.ix.edition, ...(KM.ix.books || []).map(b => b.bytes)].join('|') : '';

const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const MYD = s => String(s).replace(/[0-9]/g, d => '၀၁၂၃၄၅၆၇၈၉'[d]);

// 한국어 번역 문단 → 화면 글 (꾸밈 표시만 뺌)
function koClean(t) {
  let s = String(t || '');
  const toc = /^%% /.test(s);
  s = s.replace(/!\[[^\]]*\]\([^)]*\)/g, '').replace(/\[\^[^\]]*\]:\s?/g, '').replace(/\[\^[^\]]*\]/g, '');
  s = s.split('\n').map(l => {
    l = l.replace(/^(?:\^\^|::|>>|\+\+|\|\||%%|#{1,6}) /, '');
    if (toc) l = l.replace(/^-+\s*/, '').replace(/\s+\|\s+[^|]*$/, '');
    return l;
  }).filter(l => l.trim() !== '~').join('\n');
  return unB(s).trim();
}
// 미얀마어 원서 문단 → 화면 글
function myClean(t) {
  const fn = /^\[\^[^\]]*\]:\s?/.test(t);
  return { fn, t: String(t || '').replace(/^\[\^([^\]]*)\]:\s?/, '').replace(/\[\^[^\]]*\]/g, '').trim() };
}
const br = s => esc(s).replace(/\n/g, '<br>');
// 영어 원서 글 — 각주 표시만 빼고 그대로 (a·e 가 있으면 그 자리만)
const enClean = (t, a, e) => String(a == null ? t : String(t).slice(a, e)).replace(/\[\^[^\]]*\]/g, '').replace(/\*\*/g, '').trim();

// 책 하나의 읽기 자료: 장마다 묶음(미얀마어 문단들 + 한국어 문단들)
// en: 한국어판이 영어 번역본을 옮긴 책의 영어 짝 자료(content/parallel/<ID>.en.json) — 있으면 묶음·문장 줄마다 영어도 붙임 (운영자 요청 2026-12-20, DL-0048·0055).
// 영어 짝은 한국어 문단 열쇠로 이음: 한국어 열쇠가 겹치는 영어 묶음을 처음 나온 미얀마어 묶음에, 문장은 한국어 글자 자리가 겹치는 첫 줄에.
export function myBook(id, par, text, extra = null, en = null) {
  const pages = text.pages;
  const ko = key => { const [p, j] = String(key).split(':').map(Number); const pg = pages[p - 1]; if (!pg) return ''; return paras(pg.text)[j] ?? ''; };
  const top = (text.toc || []).filter(x => !/^\s/.test(x.title)).sort((a, b) => a.page - b.page);
  const chOf = p => { let c = -1; top.forEach((x, i) => { if (x.page <= p) c = i; }); return Math.max(0, c); };
  const gOf = {}; par.groups.forEach((g, gi) => (g.or || []).forEach(o => { if (!(o in gOf)) gOf[o] = gi; }));
  const done = new Set(), blocks = [];
  let cur = 0;
  for (let i = 0; i < par.orig.length; i++) {
    if (done.has(i)) continue;
    const gi = gOf[i];
    if (gi == null) { done.add(i); blocks.push({ ch: cur, my: [i], ko: [], gs: [] }); continue; }
    const g = par.groups[gi];
    const ors = (g.or || []).filter(o => !done.has(o)).sort((a, b) => a - b); ors.forEach(o => done.add(o));
    const kp = (g.ko || []).map(k => +String(k).split(':')[0]).filter(Boolean);
    if (kp.length) cur = Math.max(cur, chOf(Math.min(...kp)));
    g._b = blocks.length; blocks.push({ ch: cur, my: ors, ko: (g.ko || []).slice(), gs: [g] });
  }
  // 원서 문단을 앞 묶음과 나눠 가진 짝(한 원서 문단에 한국어 짝이 둘 — 쪽이 넘어가며 갈린 것 등)은 그 원서 문단이 있는 묶음에 한국어를 더함
  const bOf = {}; blocks.forEach((b, bi) => b.my.forEach(o => { bOf[o] = bi; }));
  par.groups.forEach(g => { if (g._b != null || !(g.or || []).length || !(g.ko || []).length) return; const bi = bOf[Math.min(...g.or)]; if (bi != null) { blocks[bi].ko.push(...g.ko); blocks[bi].gs.push(g); } });
  par.groups.forEach(g => { delete g._b; });
  // 미얀마어 화면 차례·빠진 원서 문단 (content/my-extra/<ID>.json — tools/parallel/my_extra.py 가 만듦, 운영자 결정 2026-12-19):
  // 짝 자료는 그대로 두고, 화면에서만 ① 짝 자료에 없는 원서 문단(앞쪽·각주·부록 참고 줄 등)을 인쇄 자리에 끼우고
  // ② 짝 자료 끝에 놓여 책 끝에 보이던 차례·각주·제목 묶음을 인쇄 자리로 옮김. f = 앞쪽 장 번호.
  const O = par.orig.slice();
  const fixes = {};
  if (extra) {
    for (const x of extra.fix || []) (fixes[x.o] = fixes[x.o] || []).push(x);
    const sp = new Set(extra.split || []);
    if (sp.size) {   // 여러 권 책의 차례 묶음을 권마다 나눔 — 문장 짝은 그 조각의 원서 문단 것만
      const nb = [];
      for (const b of blocks) {
        if (!b.my.some(o => sp.has(o))) { nb.push(b); continue; }
        let part = null; const parts = [];
        b.my.forEach(o => { if (!part || sp.has(o)) { part = { ch: b.ch, my: [], ko: [], gs: b.gs, sub: new Set() }; parts.push(part); nb.push(part); } part.my.push(o); part.sub.add(o); });
        // 한국어 짝은 원서 문단이 가장 많은 조각에 (문단 보기) — 원서 없는 한국어 문장 줄도 그 조각에 (문장 보기)
        const big = parts.reduce((a, x) => x.my.length > a.my.length ? x : a); big.ko = b.ko; big.first = true;
      }
      blocks.length = 0; blocks.push(...nb);
    }
    const byFirst = new Map(blocks.map(b => [b.my[0], b]));
    const used = new Set(), out = [];
    let run = null;
    for (const it of extra.seq || []) {
      if (it.b != null) {
        const b = byFirst.get(it.b); run = null;
        if (!b || used.has(b)) throw new Error(`${id} my-extra: 묶음 ${it.b} 을 찾지 못했거나 두 번 나옴`);
        used.add(b); b.f = it.f; out.push(b); continue;
      }
      const o = O.length; O.push({ ...it, fn: it.k === 'fn' });
      if (!run || run.f !== it.f) { run = { ch: 0, my: [], ko: [], gs: [], f: it.f, extra: true }; out.push(run); }
      run.my.push(o);
    }
    const left = blocks.filter(b => !used.has(b));
    if (left.length) throw new Error(`${id} my-extra: 차례에 없는 묶음 ${left.length}개 (첫 원서 문단 ${left[0].my[0]}) — python3 tools/parallel/my_extra.py ${id} 를 다시 돌릴 것`);
    // 장 다시 정함 — 앞쪽 장은 f, 본문은 한국어 짝의 쪽으로(앞 장보다 뒤로만)
    // 첫 한국어 짝보다 앞에 놓인 본문 문단(1장 첫머리 제목 등)은 그 첫 짝의 장으로
    const kp0 = out.find(b => b.f == null && (b.ko || []).length);
    let c2 = kp0 ? chOf(Math.min(...kp0.ko.map(k => +String(k).split(':')[0]).filter(Boolean))) : 0;
    for (const b of out) {
      if (b.f != null) { b.ch = 'f' + b.f; continue; }
      const kp = (b.ko || []).map(k => +String(k).split(':')[0]).filter(Boolean);
      if (kp.length) c2 = Math.max(c2, chOf(Math.min(...kp)));
      b.ch = c2;
    }
    blocks.length = 0; blocks.push(...out);
  }
  const fixT = (o, s) => { for (const x of fixes[o] || []) s = s.split(x.from).join(x.to); return s; };
  // 문장마다 대조 (운영자 요청 2026-12-17): 짝 자료의 문장 짝(s)을 줄마다 [미얀마어 조각, 한국어 조각]으로 — 글자는 원서·번역 그대로 자르기만.
  // 묶음 안의 원서·한국어 문단 글자(빈칸 빼고)를 문장 짝이 빠짐없이 덮을 때만 만들고, 아니면 null(그 묶음은 문단 보기 그대로).
  const nsp = t => String(t).replace(/\s+/g, '');
  function sentRows(b) {
    if (!b.gs.length || b.gs.some(g => !(g.s || []).length)) return null;
    const rows = [], cov = {};
    const mark = (k, t, a, e) => { (cov[k] = cov[k] || []).push([a, e]); };
    for (const g of b.gs) for (const x of g.s) {
      // 나눈 조각(sub — 두 권에 걸친 묶음): 그 조각의 원서 문단 짝만, 원서 없는 한국어 줄은 한국어 짝을 가진 조각에
      if (b.sub && ((x.or || []).length ? !(x.or || []).every(([o]) => b.sub.has(o)) : !b.first)) continue;
      const my = (x.or || []).map(([o, a, e]) => { const t = (par.orig[o] || {}).t || ''; mark('o' + o, t, a, e); return fixT(o, myClean(t.slice(a, e)).t); }).filter(Boolean).join(' ');
      const kt = (x.ko || []).map(([k, a, e]) => { const t = ko(k); mark('k' + k, t, a, e); return koClean(t.slice(a, e)); }).filter(Boolean).join(' ');
      const h = (x.or || []).length && (x.or || []).every(([o]) => (par.orig[o] || {}).k === 'h');
      // 원서 자리(문단 번호·글자 위치) — 미얀마어 화면은 원서가 기준이라 원서에 인쇄된 순서대로 늘어놓음 (2026-12-19)
      const at = (x.or || []).length ? Math.min(...x.or.map(([o, a]) => o * 1e6 + a)) : null;
      if (my || kt) rows.push([my, kt, h, at, 0, x.ko || []]);
    }
    if (b.sub) { let prev = -1; rows.forEach((r, i) => { if (r[3] == null) r[3] = prev; else prev = r[3]; r[4] = i; }); rows.sort((x, y) => x[3] - y[3] || x[4] - y[4]); return rows.length ? enRows(b, rows) : null; }
    const left = (key, t) => { const r = cov[key] || []; let l = ''; for (let i = 0; i < t.length; i++) if (!r.some(([a, e]) => i >= a && i < e)) l += t[i]; return l; };
    // 원서: 구분 줄(sep)·각주는 문장 짝 밖이라 덮지 않아도 됨(문장 보기에서 그 묶음 끝에 그대로 보임) — 그 밖의 문단(제목 포함)은 모두 덮여야 함
    for (const o of b.my) { const t = (par.orig[o] || {}).t || ''; if (par.orig[o].k === 'sep' || /^\[\^/.test(t)) continue; if (nsp(myClean(left('o' + o, t)).t)) return null; }
    for (const k of b.ko) { if (nsp(koClean(left('k' + k, ko(k))))) return null; }
    // 짝 자료의 문장 짝은 한국어 번역 순서로 적혀 있음 → 원서 순서로 다시 줄 세움 (원서 조각이 없는 줄은 바로 앞 줄 뒤에 그대로)
    let prev = -1; rows.forEach((r, i) => { if (r[3] == null) r[3] = prev; else prev = r[3]; r[4] = i; });
    rows.sort((x, y) => x[3] - y[3] || x[4] - y[4]);
    return rows.length ? enRows(b, rows) : null;
  }
  // 영어 문장 짝을 줄에 — 한국어 글자 자리(같은 문단·겹치는 범위)가 겹치는 첫 줄, 없으면 바로 앞에 붙인 줄(처음이면 첫 줄)
  const enSeen = new Set(), enSOf = {};
  function enRows(b, rows) {
    const out = rows.map(([m, k, h]) => [m, k, h, []]);
    if (en && b.eg) {
      // 영어 조각을 영어 원서 차례대로: 문장 짝(한국어 자리로 줄을 찾음) + 문장 짝이 덮지 않은 영어 글(바로 앞 조각의 줄에)
      const items = [];
      for (const o of b.eos) for (const [a, e, ko] of enSOf[o] || []) items.push({ at: o * 1e6 + a, o, a, e, ko });
      for (const [o, a, e] of b.egap || []) items.push({ at: o * 1e6 + a, o, a, e, ko: null });
      items.sort((x, y) => x.at - y.at);
      let last = 0;
      for (const it of items) {
        const key = it.o + ':' + it.a + ':' + it.e; if (enSeen.has(key)) continue; enSeen.add(key);   // 두 영어 묶음이 같은 조각을 가진 곳 — 처음 한 번만
        const t = enClean((en.orig[it.o] || {}).t || '', it.a, it.e);
        if (!t) continue;
        let ri = it.ko ? rows.findIndex(r => (r[5] || []).some(([k, a, e]) => it.ko.some(([k2, a2, e2]) => k === k2 && a < e2 && a2 < e))) : -1;
        if (ri < 0) ri = last; else last = ri;
        out[ri][3].push(t);
      }
    }
    return out.map(([m, k, h, e]) => [m, k, h, e.join(' ')]);
  }
  // 영어 짝 묶음을 미얀마어 묶음에 (한국어 열쇠가 겹치는 첫 묶음)
  if (en) {
    const gk = {}; en.groups.forEach((g, gi) => (g.ko || []).forEach(k => { (gk[k] = gk[k] || []).push(gi); }));
    const used = new Set(), usedO = new Set();
    // 문장 짝이 덮은 영어 글자 자리 (모든 묶음) — 덮지 않은 곳은 문장 보기에서 앞 조각 줄에 붙임
    const cov = {}; en.groups.forEach(g => (g.s || []).forEach(x => (x.or || []).forEach(([o, a, e]) => { (cov[o] = cov[o] || []).push([a, e]); (enSOf[o] = enSOf[o] || []).push([a, e, x.ko || []]); })));
    const gaps = o => { const t = (en.orig[o] || {}).t || '', r = cov[o] || [], out = []; let st = -1; for (let i = 0; i <= t.length; i++) { const c = i < t.length && !r.some(([a, e]) => i >= a && i < e); if (c && st < 0) st = i; if (!c && st >= 0) { if (t.slice(st, i).trim()) out.push([o, st, i]); st = -1; } } return out; };
    for (const b of blocks) {
      if (b.extra) continue;
      const gis = [...new Set((b.ko || []).flatMap(k => gk[k] || []))].filter(gi => !used.has(gi)).sort((x, y) => x - y);
      gis.forEach(gi => used.add(gi));
      b.eg = gis.map(gi => en.groups[gi]);
      const os = gis.flatMap(gi => en.groups[gi].or || []).filter((o, i, a) => a.indexOf(o) === i && !usedO.has(o) && en.orig[o] && en.orig[o].k !== 'toc' && !/^\[\^/.test(en.orig[o].t || '')).sort((x, y) => x - y);
      os.forEach(o => usedO.add(o));
      b.egap = os.flatMap(gaps); b.eos = new Set(os);   // 영어 문단은 한 묶음에만 — 문단 보기·문장 보기 모두 그 묶음에서
      b.en = os
        .map(o => en.orig[o]).map(o => ({ h: o.k === 'h', t: enClean(o.t || '') })).filter(o => o.t);
    }
  }
  const chapters = [];
  for (const b of blocks) {
    let c = chapters[chapters.length - 1];
    const fr = typeof b.ch === 'string' ? (extra.front || [])[+b.ch.slice(1)] || {} : null;
    if (!c || c.ch !== b.ch) chapters.push(c = { ch: b.ch, ko_t: fr ? fr.ko_t || '' : (top[b.ch] || {}).title || '', my_t0: fr ? fr.my_t || '' : '', blocks: [] });
    c.blocks.push({ o: b.my[0], my: b.my.map(o => { const m = myClean(O[o].t); return { ...O[o], ...m, t: fixT(o, m.t), fn: m.fn || !!O[o].fn }; }), ko: b.ko.map(k => koClean(ko(k))).filter(Boolean), sents: b.extra ? null : sentRows(b), en: b.en || [], x: !!b.extra });
  }
  for (const c of chapters) {
    // 장 이름 = 그 장 첫 원서 제목 (짝 자료의 제목 먼저 — 넣은 문단(책 제목 줄 등)은 짝 자료 제목이 없을 때만)
    const h = c.blocks.filter(b => !b.x).flatMap(b => b.my).find(o => o.k === 'h' && o.t) || c.blocks.flatMap(b => b.my).find(o => o.k === 'h' && o.t);
    c.my_t = c.my_t0 || (h ? h.t.replace(/\s*\n\s*/g, ' ') : '');
    delete c.my_t0;
  }
  return chapters;
}

export function myPages({ OUT, BOOKS, TEXTS, S, formats, KM, DOWNLOADS = {}, MYDL = {}, safeName = x => String(x) }) {
  const UI = JSON.parse(fs.readFileSync(path.join(root, 'content/my-ui.json'), 'utf8'));
  const T = (k, n) => esc((UI[k] || {}).my || k).replace('{n}', n == null ? '' : MYD(n));
  // 찾기 칸 (운영자 요청 2026-12-20) — 첫 화면·검색 화면
  const srchForm = (cls, q = '') => `<form class="srch-form ${cls}" action="/my/search/" method="get" role="search"><label class="sr" for="${cls}-q">${T('search_ph')}</label><input type="search" id="${cls}-q" name="q" value="${esc(q)}" placeholder="${T('search_ph')}" autocomplete="off" enterkeyhint="search"><button type="submit" class="btn pri">${T('search_btn')}</button></form>`;
  const pages = {};
  const list = [];
  for (const b of BOOKS) {
    const f = path.join(root, 'content/parallel', b.id + '.my.json');
    if (!fs.existsSync(f) || !TEXTS[b.id] || b.hidden) continue;
    const par = JSON.parse(fs.readFileSync(f, 'utf8'));
    const xf = path.join(root, 'content/my-extra', b.id + '.json');
    // 한국어판이 영어 번역본을 옮긴 책(원서의 언어에 미얀마어가 없고 영어 짝 자료가 있음) — 영어도 함께 대조 (운영자 요청 2026-12-20)
    const langs = [].concat(b.original_language || []);
    const ef = path.join(root, 'content/parallel', b.id + '.en.json');
    const en = !langs.includes('미얀마어') && langs.includes('영어') && fs.existsSync(ef) ? JSON.parse(fs.readFileSync(ef, 'utf8')) : null;
    const chapters = myBook(b.id, par, TEXTS[b.id], fs.existsSync(xf) ? JSON.parse(fs.readFileSync(xf, 'utf8')) : null, en);
    if (!chapters.length) continue;
    const cover = b.cover && fs.existsSync(path.join(root, 'public', decodeURI(b.cover))) ? encodeURI(decodeURI(b.cover)) : fs.existsSync(path.join(root, 'public/covers', b.id + '.jpg')) ? `/covers/${b.id}.jpg` : '';
    const orig = (b.originals || []).find(o => o.lang === '미얀마어' && o.mode === 'file' && o.url);
    list.push({ b, par, chapters, cover, orig, en });
  }

  const WHEEL = '<svg class="brand-mark" width="24" height="24" viewBox="0 0 40 40" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.4"><circle cx="20" cy="20" r="15"/><circle cx="20" cy="20" r="3.2"/><path d="M20 5v30M5 20h30M9.4 9.4l21.2 21.2M30.6 9.4L9.4 30.6"/></g></svg>';
  // 위 메뉴 — 한국어 도서관(build.mjs layout)처럼 이름 줄 + 메뉴 줄, 지금 보는 곳에 밑줄 (운영자 요청 2026-12-17)
  const NAVS = [['home', '/my/', 'home'], ['books', '/my/#books', 'books'], ['talk', '/my/talk/', 'learn_talk'], ['learn', '/my/learn/', 'learn_sutta'], ['lecture', '/my/lecture/', 'ko_lecture'], ['textbook', '/my/textbook/', 'ko_textbook'], ['temples', '/my/temples/', 'temples']];
  const navOf = cls => /tp-page/.test(cls) ? 'temples' : /tb-page/.test(cls) ? 'textbook' : /lec-page/.test(cls) ? 'lecture' : /km/.test(cls) ? 'learn' : /talk/.test(cls) ? 'talk' : /mine/.test(cls) ? '' : cls === 'home' ? 'home' : 'books';
  const layout = ({ title, body, desc = '', cls = '' }) => `<!DOCTYPE html>
<html lang="my">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title ? title + ' · ' + UI.site_name.my : UI.site_name.my)}</title>
<meta name="description" content="${esc(desc || UI.tagline.my)}">
<meta property="og:type" content="website">
<meta property="og:title" content="${esc(title || UI.site_name.my)}">
<meta property="og:description" content="${esc(desc || UI.tagline.my)}">
<meta property="og:site_name" content="${esc(UI.site_name.my)}">
<meta property="og:locale" content="my_MM">
<meta property="og:image" content="https://dhammadana.kr/uploads/own-my.jpg">
<meta property="og:image:width" content="800">
<meta property="og:image:height" content="450">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/images/icon.svg" type="image/svg+xml">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans:wght@400;600;700&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/my.css?v=${AV('my.css')}">
<script>try{var r=document.documentElement,m=localStorage.getItem('dd-mode');m=m?JSON.parse(m):'auto';if(m==='bday')m='day';if(m==='bnight')m='night';if(m!=='auto')r.classList.add('mode-'+m);var z=+JSON.parse(localStorage.getItem('dd-sitefs')||'0');if(z>0)r.classList.add('sfs-'+z)}catch(e){}try{var f=localStorage.getItem('dd-my-fs');if(f)document.documentElement.style.setProperty('--fs',f+'px');if(localStorage.getItem('dd-my-ko')==='0')document.documentElement.classList.add('no-ko');if(localStorage.getItem('dd-my-en')==='0')document.documentElement.classList.add('no-en');if(localStorage.getItem('dd-my-lec')==='stack')document.documentElement.classList.add('lec-stack')}catch(e){}</script>
</head>
<body class="${cls}">
<a class="skip" href="#main">${T('skip_main')}</a>
<header class="top"><div class="wrap">
<div class="head-row">
<a class="brand" href="/my/">${WHEEL}<span><span class="brand-name">${T('site_name')}</span><span class="brand-sub">Buddha Dhamma · Dhammadāna Library</span></span></a>
<span class="head-r"><span class="hmenu"><button type="button" class="hbtn" id="myModeBtn" aria-haspopup="true" aria-expanded="false" aria-label="${T('screen_mode')}"><svg class="hico" viewBox="0 0 16 16" width="15" height="15" aria-hidden="true"><circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M8 1.5a6.5 6.5 0 0 1 0 13z" fill="currentColor"/></svg><span class="hl"> ${T('screen_mode')}</span></button><span class="hpop" id="myModePop" role="menu" hidden>${['auto', 'day', 'mono', 'night', 'contrast'].map(m => `<button type="button" role="menuitemradio" aria-checked="false" data-mode="${m}">${T('mode_' + m)}</button>`).join('')}</span></span><span class="hmenu"><button type="button" class="hbtn" id="myFsBtn" aria-haspopup="true" aria-expanded="false" aria-label="${T('site_fs')}"><span aria-hidden="true">က<span style="font-size:1.25em">က</span></span></button><span class="hpop" id="myFsPop" role="menu" hidden>${[0, 1, 2].map(n => `<button type="button" role="menuitemradio" aria-checked="false" data-sfs="${n}" style="font-size:${15 + n * 2}px">${T('fs_' + n)}</button>`).join('')}</span></span><a class="mine-link srch-link" href="/my/search/" aria-label="${T('search')}"><span aria-hidden="true">🔍</span><span class="hl"> ${T('search')}</span></a><a class="mine-link acct-link" id="myAcctLink" href="/my/account/" aria-label="${T('login')}"><span aria-hidden="true">👤</span><span class="hl"> ${T('login')}</span></a><a class="mine-link" href="/my/mynotes/">${T('my_notes')}</a><a class="ko-link" href="/" lang="ko" aria-label="한국어 도서관">한국어</a></span>
</div>
<nav class="main" aria-label="${T('home')}">${NAVS.map(([k, h, l]) => `<a href="${h}"${k === navOf(cls) ? ' class="on" aria-current="page"' : ''}>${T(l)}</a>`).join('')}</nav>
</div></header>
<div class="zg-bar" id="zgBar" role="note" hidden><div class="wrap"><p>ⓘ ${T('zg_bar')} <a href="/my/font/">${T('zg_bar_more')} →</a></p><button type="button" class="zg-x" aria-label="${T('zg_close')}">✕</button></div></div>
<main id="main" tabindex="-1">
${body}
</main>
<footer class="foot"><div class="wrap"><p>${T('footer')}</p><p class="contact"><b>${T('contact_label')}</b> · <span class="nw">${T('contact_admin')}</span> · <span class="nw">${T('contact_email')} <a href="mailto:dhammapiya3@gmail.com">dhammapiya3@gmail.com</a></span> · <span class="nw">${T('contact_phone')} <a href="tel:+821032395401">010-3239-5401</a></span></p><p class="font-help"><a href="/my/font/">ⓘ ${T('font_link')}</a></p><p><a href="/my/">${T('site_name')}</a> · <a href="/" lang="ko">붓다담마 법보시 도서관 (한국어)</a></p></div></footer>
${cls.includes('km') ? `<script src="/assets/kmbook.js?v=${AV('kmbook.js')}" defer></script>\n` : ''}<script src="/assets/my.js?v=${AV('my.js')}" data-zg="/assets/zawgyi.js?v=${AV('zawgyi.js')}" defer></script>
</body>
</html>`;

  // 「경전으로 배우는 한국어」 (palistudy 저장소 scripts/kmbook — 그 사이트가 배포 때마다 다시 만듦).
  // 파일 이름은 늘 같아 원본이 바뀌면 이쪽 링크도 저절로 새 판. 쪽 수·만든 날은 화면에서 index.json 을 받아 채움(my.js).
  const KMU = KM_BASE;
  // DOCX 안내 — 한워드는 미얀마 글자를 깨뜨리니 MS Word·WordCraft 를 쓰라는 줄(운영자 요청 2026-12-19), {wc} 자리에 링크
  const wcLink = s => s.replace('{wc}', '<a href="https://getartcraft.com/apps/wordcraft" rel="noopener">getartcraft.com/apps/wordcraft</a>');
  // 이용 조건 (운영자 요청 2026-12-20) — 「경전으로 배우는 한국어」 자료는 CC BY-NC-SA 4.0
  const kmLic = () => `<p class="small km-lic"><a href="https://creativecommons.org/licenses/by-nc-sa/4.0/" rel="noopener license">CC BY-NC-SA 4.0</a> · ${T('km_license')}<br><span lang="ko">${esc(UI.km_license.ko)} (<a href="https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko" rel="noopener">라이선스 전문</a>)</span></p>`;
  // 한글을 아직 못 읽는 분께 — 『Beginning Korean 1』 0과(한글)·「한국어 강의」 1~5과로 (운영자 요청 2026-12-20, 사이트에만)
  const kmHangul = (short) => `<div class="km-hangul${short ? ' short' : ''}"><p>ⓘ ${T('km_hangul')}${short ? '' : `<br><span lang="ko" class="muted small">${esc(UI.km_hangul.ko)}</span>`}</p><p class="btns"><a class="btn" href="/my/textbook/beginning-korean-1/1/">${T('km_hangul_bk')}</a><a class="btn" href="/my/lecture/1/">${T('km_hangul_lec')}</a></p></div>`;
  // 판 목록 — 포함 관계를 나무 모양으로 (운영자 요청 2026-12-20): 전체 ⊃ 독송문·경전 읽기, 경전 읽기 ⊃ 대념처경 제외(4과).
  // [파일 이름, 이름 키, 들여쓰기, 가지 선, 들어 있는 과 번호] — 파일은 palistudy scripts/kmbook/make_kmbook.py EDITIONS 와 같게
  const KM_EDS = [
    ['korean-myanmar-full', 'ed_full', 0, '', [1, 13]],
    ['korean-myanmar-chant', 'ed_chant', 1, '├─', [1, 8]],
    ['korean-myanmar-read', 'ed_read', 1, '└─', [9, 13]],
    ['korean-myanmar-read-no-mn10', 'ed_read_no_mn10', 2, '└─', [9, 10, 11, 13]],
  ];
  // 과 번호 보기: [처음, 끝] 두 개면 '1~8', 그 밖엔 '9·10·11·13' — 미얀마 숫자 + 한국어
  const kmRange = nos => { const my = nos.length === 2 ? `${MYD(nos[0])}–${MYD(nos[1])}` : nos.map(MYD).join('·'), ko = nos.length === 2 ? `${nos[0]}~${nos[1]}과` : nos.join('·') + '과';
    return `(${T('km_lessons_word')} ${my} · <span lang="ko" class="nw">${ko}</span>)`; };
  // 받기 단추 — 단추에는 PDF·Word·TXT 만(미얀마어 '내려받기'가 붙으면 한 줄에 못 들어감), 낭독기용 이름은 aria-label 로 (운영자 요청 2026-12-20 가안)
  const kmBtns = b => `<span class="km-bs"><a class="btn pri" href="${KMU}${b}.pdf" rel="noopener" aria-label="${T('dl_pdf')}">PDF</a><a class="btn" href="${KMU}${b}.docx" rel="noopener" aria-label="${T('dl_docx')}">Word</a><a class="btn" href="${KMU}${b}.txt" rel="noopener" aria-label="${T('dl_txt')}">TXT</a></span>`;
  // 미얀마어 번역 고르기 (운영자 요청 2026-12-20 — A안): 둘 다·쉬운 번역만·종교성 번역만 → 판 4개와 과마다 받기의 PDF 단추 주소·쪽 수가 한꺼번에 바뀜.
  // palistudy index.json 판에 variants 가 있을 때만 my.js 가 보임(그 전에는 숨김). 과 화면 '이 과 내려받기'도 기억한 번역을 따름. Word·TXT 도 번역별로(2026-12-21 — variants 에 docx·txt 가 있으면 my.js 가 바꿈)
  const kmVar = () => `<div class="km-var" id="kmVar" hidden><div class="km-var-row" role="radiogroup" aria-label="${T('km_var')}"><span class="km-var-l">${T('km_var')} <span lang="ko" class="muted">· ${esc(UI.km_var.ko)}</span></span>${
    [['', 'km_var_both'], ['easy', 'km_var_easy'], ['pitaka', 'km_var_pitaka']].map(([v, k], i) => `<button type="button" role="radio" class="km-vb" data-v="${v}" aria-checked="${i ? 'false' : 'true'}">${T(k)} <span lang="ko">· ${esc(UI[k].ko)}</span></button>`).join('')
  }</div><p class="muted small km-var-n">${T('km_var_note')}<br><span lang="ko">${esc(UI.km_var_note.ko)}</span></p></div>`;
  const kmbook = () => `<div class="learn km" id="dl" data-km="${KMU}" data-pg="${esc(UI.pages_n.my)}" data-ed="${esc(UI.edition_date.my)}">
<h2>${T('downloads')}</h2>
${kmVar()}
<ul class="km-eds km-tree">${KM_EDS.map(([f, k, d, br, nos]) => `<li data-key="${f}" class="km-d${d}"><span class="km-info"><span class="km-t">${br ? `<span class="km-br" aria-hidden="true">${br}</span> ` : ''}${T(k)} <span class="km-rg muted">${kmRange(nos)}</span></span><span class="km-pg muted"></span></span>
${kmBtns(f)}</li>`).join('')}</ul>
<details class="km-ldl-all" id="kmLdlAll" hidden><summary>${T('km_lessons_dl')} <span lang="ko">· ${esc(UI.km_lessons_dl.ko)}</span></summary><ul class="km-eds">${(KM && KM.data ? KM.data.lessons : Array.from({ length: 13 }, (_, i) => ({ no: i + 1, title_my: '', title_ko: '' }))).map(L => `<li data-no="${L.no}"><span class="km-info"><span class="km-t">${MYD(L.no)}. ${esc(L.title_my)} <span lang="ko" class="muted">${esc(L.title_ko)}</span></span><span class="km-pg muted"></span></span>
${kmBtns('korean-myanmar-lesson-' + String(L.no).padStart(2, '0'))}</li>`).join('')}</ul></details>
<p class="muted small">${T('txt_note')}</p>
<p class="small km-docx-note">${wcLink(T('docx_note'))}<br><span lang="ko">${wcLink(esc(UI.docx_note.ko))}</span></p>
<p class="muted small">${T('ai_note')}</p>
${kmLic()}
<p><a href="https://palistudy.dhammadana.kr/suttalog/" rel="noopener">${T('open_app')} ↗</a></p>
</div>`;

  // 첫 화면
  const card = x => `<li class="bk"><a href="/my/book/${x.b.id}/">${x.cover ? `<img src="${x.cover}" alt="" loading="lazy" width="150" height="212">` : '<span class="nocover"></span>'}<span class="bk-t">${esc(x.par.title)}</span><span class="bk-by">${esc(x.par.by || '')}</span><span class="bk-ko" lang="ko">${esc(x.b.title)}</span></a></li>`;
  pages['my/index.html'] = layout({ title: '', cls: 'home', body: `<section class="hero"><div class="wrap"><h1>${T('site_name')}</h1><p>${T('tagline')}</p>${srchForm('hero-srch')}</div></section>
<section class="wrap sec" id="books"><h2>${T('books_head')}</h2><p class="muted">${T('books_note')} · ${T('book_count', list.length)}</p>
<ul class="bk-grid">${list.map(card).join('')}</ul></section>
<section class="wrap sec" id="learn"><h2>${T('learn_head')}</h2>
<div class="learn km-home"><h3><span class="lt">${T('learn_sutta')}</span> <span class="lt-ko" lang="ko">경전으로 배우는 한국어</span></h3><p>${T('learn_sutta_desc')}</p>
<p class="btns"><a class="btn pri" href="/my/learn/">${T('read_online')}</a><a class="btn" href="/my/learn/#dl">${T('downloads')} (PDF · TXT)</a></p></div></section>` });

  // 「경전으로 배우는 한국어」 — /my/learn/ (일러두기·과 목록·내려받기), /my/learn/<과>/
  {
    const D = KM && KM.data, key = kmKey(KM);
    const nos = D ? D.lessons.map(L => L.no) : Array.from({ length: 13 }, (_, i) => i + 1);
    const item = L => `<li><a href="/my/learn/${L.no}/"><span class="tn">${MYD(L.no)}</span><span class="tt">${esc(L.title_my)}</span><span class="tk" lang="ko">${esc(L.title_ko)}</span></a></li>`;
    const listH = D ? D.lessons.map(item).join('') : '';
    const wait = `<p class="km-wait muted">${T('km_loading')}</p>`;
    const attrs = `data-km-base="${KM_BASE}" data-km-key="${esc(key)}" data-fail="${esc(UI.km_fail.my)}"`;
    pages['my/learn/index.html'] = layout({ title: UI.learn_sutta.my, cls: 'km-page', body: `<section class="hero"><div class="wrap"><h1>${T('learn_sutta')}</h1><p><span lang="ko">경전으로 배우는 한국어</span></p><p>${T('learn_sutta_desc')}</p></div></section>
<div class="wrap km-wrap" id="kmRoot" data-km-page="list" ${attrs}>
<p class="muted small">${T('km_auto')} <span class="km-ed">${D && D.front.edition ? `(<span lang="ko">${esc(D.front.edition)} 판</span>)` : ''}</span></p>
${kmHangul()}
<h2>${T('lesson_list')}</h2><ol class="toc km-list" id="kmList">${listH || wait}</ol>
<div id="kmFront" data-tr="${esc(JSON.stringify(KMN))}">${D ? KMLIB.renderFront(D.front, KMN) : ''}</div>
${kmbook()}
</div>` });
    for (const no of nos) {
      const L = D && D.lessons.find(x => x.no === no), i = nos.indexOf(no);
      const nav = `<nav class="chnav" aria-label="${T('lesson_list')}">${i > 0 ? `<a href="/my/learn/${nos[i - 1]}/" rel="prev">‹ ${T('prev_lesson')}</a>` : '<span></span>'}<a href="/my/learn/">${T('lesson_list')}</a>${i < nos.length - 1 ? `<a href="/my/learn/${nos[i + 1]}/" rel="next">${T('next_lesson')} ›</a>` : '<span></span>'}</nav>`;
      pages[`my/learn/${no}/index.html`] = layout({ title: L ? `${L.title_my} · ${UI.learn_sutta.my}` : UI.learn_sutta.my, cls: 'km-page reader', body: `<div class="rbar"><div class="wrap">
<a class="rb-book" href="/my/learn/">${T('learn_sutta')}</a>
<span class="rb-tools"><span class="sr">${T('font_size')}</span><button type="button" data-fs="-1" aria-label="${T('smaller')}">က−</button><button type="button" data-fs="1" aria-label="${T('bigger')}">က+</button></span>
</div></div>
<article class="wrap km-wrap" id="kmRoot" data-km-page="lesson" data-no="${no}" ${attrs}>
${no === nos[0] ? kmHangul(true) : ''}
<div id="kmLesson">${L ? KMLIB.renderLesson(L) : wait}</div>
<div class="km-ldl" id="kmLdl" data-no="${no}" data-pg="${esc(UI.pages_n.my)}" data-veasy="PDF · ${esc(UI.km_var_easy.my)} · ${esc(UI.km_var_easy.ko)}" data-vpitaka="PDF · ${esc(UI.km_var_pitaka.my)} · ${esc(UI.km_var_pitaka.ko)}" hidden><h2>${T('km_lesson_dl')} <span lang="ko" class="muted small">· ${esc(UI.km_lesson_dl.ko)}</span></h2><p class="km-one">${kmBtns('korean-myanmar-lesson-' + String(no).padStart(2, '0'))}<span class="km-pg muted"></span></p><p class="muted small km-vn" hidden></p></div>
${nav}
<p class="small muted km-lic-s"><a href="/my/learn/#dl">CC BY-NC-SA 4.0</a></p>
</article>` });
    }
  }

  // 책 소개의 한국어 번역본 이용 조건 · 영어에서 옮긴 책 안내 (운영자 요청 2026-12-20)
  const LICK = { 'CC BY-NC-ND': ['bk_lic_nd', 'by-nc-nd'], 'CC BY-NC-SA': ['bk_lic_sa', 'by-nc-sa'] };
  // 원서 정보·출처 (운영자 요청 2026-12-20) — 책 JSON parallel_editions(원서 대조 판본)·originals[].sources 에 적힌 것만, 지어 넣지 않음
  const OLANG = { my: ['미얀마어', 'src_my'], en: ['영어', 'src_en'] };
  const bkSrc = (b, en) => {
    const rows = ['my', ...(en ? ['en'] : [])].flatMap(lg => {
      const eds = (b.parallel_editions || []).filter(e => e.lang === lg);
      const osrc = (b.originals || []).filter(o => o.lang === OLANG[lg][0]).flatMap(o => [].concat(o.sources || [], o.source || [])).filter(Boolean);
      if (!eds.length && !osrc.length) return [];
      const urls = [...new Set([...eds.map(e => e.url).filter(Boolean), ...osrc])];
      const site = u => { try { return new URL(u).hostname.replace(/^www\./, ''); } catch (e) { return u; } };
      return [`<dt>${T(OLANG[lg][1])} <span lang="ko" class="muted small">· ${esc(UI[OLANG[lg][1]].ko)}</span></dt><dd>${eds.map(e => `<p><b${lg === 'en' ? ' lang="en"' : ''}>${esc(e.title || '')}</b>${e.by ? ` — <span${lg === 'en' ? ' lang="en"' : ''}>${esc(e.by)}</span>` : ''}${e.edition ? `<br><span class="small">${esc(e.edition)}</span>` : ''}</p>`).join('')}${urls.length ? `<p class="small">${T('src_link')} <span lang="ko" class="muted">(${esc(UI.src_link.ko)})</span>: ${urls.map(u => `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(site(u))} ↗</a>`).join(' · ')}</p>` : ''}</dd>`];
    });
    return rows.length ? `<section class="km-lic bk-src" aria-labelledby="bkSrc"><h2 id="bkSrc">${T('src_h')} <span lang="ko" class="muted small">· ${esc(UI.src_h.ko)}</span></h2><dl class="bk-srcl">${rows.join('')}</dl></section>` : '';
  };
  const bkNotes = (b, en) => {
    let h = bkSrc(b, en);
    if (en) {
      const pe = (b.parallel_editions || []).find(e => e.lang === 'en') || {};
      const et = pe.title || b.original_title || en.title || '';
      const tx = k => esc(UI[k].my).replace('{en}', `<span lang="en">${esc(et)}</span>`), tk = k => esc(UI[k].ko).replace('{en}', esc(et));
      h += `<section class="km-lic bk-note" aria-labelledby="bkVia"><h2 id="bkVia">${T('bk_via_h')} <span lang="ko" class="muted small">· ${esc(UI.bk_via_h.ko)}</span></h2><p>${tx('bk_via_en')}</p><p lang="ko" class="small">${tk('bk_via_en')}</p></section>`;
    }
    const L = LICK[String(b.license || '').trim()];
    if (L) {
      const u = `https://creativecommons.org/licenses/${L[1]}/4.0/`;
      h += `<section class="km-lic bk-lic" aria-labelledby="bkLic"><h2 id="bkLic">${T('bk_lic_h')} <span lang="ko" class="muted small">· ${esc(UI.bk_lic_h.ko)}</span></h2><p><a href="${u}" rel="noopener license">${esc(b.license)} 4.0</a> · ${T(L[0])} ${T('bk_lic_orig')}</p><p lang="ko" class="small">${esc(UI[L[0]].ko)} ${esc(UI.bk_lic_orig.ko)} (<a href="${u}deed.ko" rel="noopener">${esc(UI.bk_lic_full.ko)}</a>)</p></section>`;
    }
    return h;
  };

  // 책 소개 + 장 읽기
  for (const x of list) {
    const { b, par, chapters, en } = x, id = b.id, n = chapters.length;
    const toc = `<ol class="toc">${chapters.map((c, i) => `<li><a href="/my/read/${id}/${i + 1}/"><span class="tn">${MYD(i + 1)}</span><span class="tt">${esc(c.my_t || c.ko_t)}</span>${c.ko_t ? `<span class="tk" lang="ko">${esc(c.ko_t.trim())}</span>` : ''}</a></li>`).join('')}</ol>`;
    // 미얀마어 화면에서 받는 파일은 미얀마어 이름으로 (운영자 요청 2026-12-20) — downloads.json 의 my 이름, 주소 끝 ?l=my 일 때만 씀
    //   원서: '<원서 제목>.pdf', 한국어 번역본: '<원서 제목>_ကိုရီးယားဘာသာပြန်[_날짜].pdf', 영어 번역본: '<원서 제목>_အင်္ဂလိပ်ဘာသာပြန်.pdf'
    if (formats) formats(b);  // 한국어 번역본 PDF 의 downloads 항목을 먼저 만들어 둠 (이름은 MYDL 에 따로 — build.mjs 가 downloads.json 을 쓸 때 my 로 합침)
    { const D = DOWNLOADS[id] || {}, mt = safeName(par.title), kt = safeName(b.title);
      const sfx = { orig_my: '', orig_en: '_' + UI.fn_en.my, pdf: '_' + UI.fn_ko.my };
      for (const [k, s] of Object.entries(sfx)) { const d = D[k]; if (!d) continue;
        const rest = k === 'pdf' && d.name.startsWith(kt) ? d.name.slice(kt.length) : '.' + ((/\.(\w+)$/.exec(d.name) || [, 'pdf'])[1]);
        (MYDL[id] = MYDL[id] || {})[k] = mt + s + rest; } }
    const lmy = u => /^\/download\/DL-\d{4}\/(pdf|orig_my|orig_en)$/.test(u) ? u + '?l=my' : u;
    pages[`my/book/${id}/index.html`] = layout({ title: par.title, desc: `${par.title} — ${par.by || ''}`, body: `<div class="wrap book">
<div class="bk-head">${x.cover ? `<img src="${x.cover}" alt="" width="200" height="283">` : ''}<div>
<h1>${esc(par.title)}</h1>
<dl class="meta"><dt>${T('author')}</dt><dd>${esc(par.by || '')}</dd>
<dt>${T('korean_translation')}</dt><dd lang="ko">『${esc(b.title)}』</dd>
${b.translator ? `<dt>${T('translator')}</dt><dd>${b.translator_my ? `${esc(b.translator_my)} <span class="tk" lang="ko">(${esc(b.translator)})</span>` : `<span lang="ko">${esc(b.translator)}</span>`}</dd>` : ''}
<dt>${T('contents')}</dt><dd>${T('chapter_count', n)}</dd></dl>
<p class="btns"><a class="btn pri" href="/my/read/${id}/1/">${T('read_start')}</a>${x.orig ? `<a class="btn" href="/download/${id}/orig_my?l=my">${T('download_orig')}</a>` : ''}${en && (b.originals || []).some(o => o.lang === '영어' && o.mode === 'file' && /\.pdf$/i.test(o.url || '')) ? `<a class="btn" href="/download/${id}/orig_en?l=my">${T('download_en')}</a>` : ''}${(() => { const f = (formats ? formats(b) : []).find(f => f.k === 'PDF'); return f ? `<a class="btn" href="${esc(lmy(f.url))}"${f.ext ? ' target="_blank" rel="noopener"' : ''}>${T('download_ko_pdf')}${f.ext ? ' ↗' : ''}</a>` : ''; })()}<a class="btn" href="/book/${id}/">${T('korean_page')}</a></p>
</div></div>
<h2>${T('contents')}</h2>${toc}
${bkNotes(b, en)}</div>` });

    chapters.forEach((c, i) => {
      let lastPg = null;
      const same = (a, b) => String(a || '').replace(/\s+/g, '') === String(b || '').replace(/\s+/g, '');
      const first = c.blocks[0];
      if (first && first.my.length === 1 && first.my[0].k === 'h' && same(first.my[0].t, c.my_t) && (!first.ko.length || (first.ko.length === 1 && same(first.ko[0], c.ko_t)))) c.blocks = c.blocks.slice(1);
      else if (first && first.my.length > 1 && !first.ko.length && !first.sents && first.my[0].k === 'h' && same(first.my[0].t, c.my_t)) c.blocks[0] = { ...first, my: first.my.slice(1) };   // 넣은 앞쪽 장(머리말·차례) 첫 제목 = 장 제목
      const blocks = c.blocks.map(bl => {
        const pgs = bl.my.map(o => o.pg).filter(Boolean);
        let mark = '';
        if (pgs.length && pgs[0] !== lastPg) { mark = `<span class="opg">${T('orig_page', '§').replace('§', esc(MYD(pgs[0])))}</span>`; }
        if (pgs.length) lastPg = pgs[pgs.length - 1];
        const myH = bl.my.map(o => {
          if (o.k === 'h') return `<h3 class="mh">${br(o.t)}</h3>`;
          if (o.k === 'sep') return `<p class="sep" aria-hidden="true">${esc(o.t)}</p>`;
          const cl = o.fn ? 'fn' : (o.k === 'pv' || o.k === 'v') ? 'pv' : o.k === 'toc' ? 'tl' : o.k === 'pq' ? 'pq' : '';
          return `<p${cl ? ` class="${cl}"` : ''}>${o.fn ? `<span class="fnl">${T('footnote')}</span> ` : ''}${br(o.t)}</p>`;
        }).join('');
        const koH = bl.ko.length ? `<div class="ko" lang="ko">${bl.ko.map(t => `<p>${br(t)}</p>`).join('')}</div>` : '';
        const enH = en ? (bl.en.length ? `<div class="en" lang="en">${bl.en.map(o => o.h ? `<p class="eh">${br(o.t)}</p>` : `<p>${br(o.t)}</p>`).join('')}</div>` : (bl.ko.length ? '<div class="en"></div>' : '')) : '';
        const extra = bl.my.filter(o => o.k === 'sep' || o.fn).map(o => o.k === 'sep' ? `<p class="sep" aria-hidden="true">${esc(o.t)}</p>` : `<p class="fn"><span class="fnl">${T('footnote')}</span> ${br(o.t)}</p>`).join('');
        const sH = bl.sents ? `<div class="sents">${mark}${bl.sents.map(([m, k, h, e]) => { const eh = e ? `<p class="se" lang="en">${br(e)}</p>` : ''; return h ? `<div class="srow sh"><h3 class="mh">${br(m)}</h3>${k ? `<p class="sk" lang="ko">${br(k)}</p>` : ''}${eh}</div>` : `<div class="srow"><p class="sm">${br(m)}</p>${k ? `<p class="sk" lang="ko">${br(k)}</p>` : ''}${eh}</div>`; }).join('')}${extra}</div>` : '';
        return `<div class="blk${bl.ko.length ? '' : ' solo'}${bl.sents ? ' has-s' : ''}"><div class="my">${mark}${myH}</div>${koH}${enH}${sH}</div>`;
      }).join('\n');
      const nav = `<nav class="chnav" aria-label="${T('contents')}">${i > 0 ? `<a href="/my/read/${id}/${i}/" rel="prev">‹ ${T('prev')}</a>` : '<span></span>'}<a href="/my/book/${id}/">${T('contents')}</a>${i < n - 1 ? `<a href="/my/read/${id}/${i + 2}/" rel="next">${T('next')} ›</a>` : `<span class="muted">${T('end_of_book')}</span>`}</nav>`;
      pages[`my/read/${id}/${i + 1}/index.html`] = layout({ title: `${c.my_t || c.ko_t} · ${par.title}`, cls: 'reader', body: `<div class="rbar"><div class="wrap">
<a class="rb-book" href="/my/book/${id}/">${esc(par.title)}</a>
<span class="rb-tools"><span class="sr">${T('font_size')}</span><button type="button" data-fs="-1" aria-label="${T('smaller')}">က−</button><button type="button" data-fs="1" aria-label="${T('bigger')}">က+</button>
<span class="vmode" role="group" aria-label="${T('view_mode')}"><button type="button" data-vm="para" aria-pressed="true">${T('by_para')}</button><button type="button" data-vm="sent" aria-pressed="false">${T('by_sent')}</button></span>
<label class="kot"><input type="checkbox" id="showKo" checked> ${T('show_ko')}</label>${en ? `<label class="kot"><input type="checkbox" id="showEn" checked> ${T('show_en')}</label>` : ''}</span>
</div></div>
<article class="wrap chap${en ? ' has-en' : ''}">
<h1 class="ch-t"><span class="chn">${MYD(i + 1)}</span> ${esc(c.my_t || c.ko_t)}${c.ko_t ? `<small lang="ko">${esc(c.ko_t.trim())}</small>` : ''}</h1>
<div class="cols-head" aria-hidden="true"><span>${T('myanmar_original')}</span><span class="kh">${T('korean_translation')}</span>${en ? `<span class="eh2">${T('english_version')}</span>` : ''}</div>
${blocks}
${nav}
</article>` });
    });
  }
  // 「법문집으로 배우는 한국어」 — tools/my_talklearn.mjs (운영자 요청 2026-12-17)
  Object.assign(pages, talkPages({ list, layout, T, UI, esc, br, MYD }));
  // 「한국어 강의」 — tools/my_lecture.mjs (한국해운조합 초급 한국어 미얀마어판, 운영자 요청 2026-12-17)
  Object.assign(pages, lecturePages({ layout, T, UI, esc, MYD }));
  // 「한국어 교재」 — tools/my_textbook.mjs (CC 한국어 교재 미얀마어판, 운영자 요청 2026-12-17)
  Object.assign(pages, textbookPages({ layout, T, UI, esc, MYD }));
  // 「한국의 미얀마 사원」 — tools/my_temples.mjs (운영자 요청 2026-12-17)
  Object.assign(pages, templePages({ layout, T, UI, esc, MYD }));
  // 저지(Zawgyi)·유니코드 안내 /my/font/ (운영자 요청 2026-12-21) — 이 기기 확인·바꾸는 법·저지 글 → 유니코드 바꾸기(이 기기 안에서만, public/assets/zawgyi.js)
  {
    const KO = k => `<br><span lang="ko" class="muted small">${esc(UI[k].ko)}</span>`;
    pages['my/font/index.html'] = layout({ title: UI.font_title.my, desc: UI.font_p1.my, cls: 'font-page', body: `<section class="hero"><div class="wrap"><h1>${T('font_title')}</h1><p lang="ko" class="muted small">${esc(UI.font_title.ko)}</p></div></section>
<div class="wrap font-wrap" id="myFont" data-say="${esc(JSON.stringify(['font_check_zg', 'font_check_uni', 'font_check_none', 'font_conv_uni', 'font_copied'].reduce((o, k) => (o[k] = UI[k].my, o), {})))}">
<section class="fbox"><h2>${T('font_check_h')}</h2><p class="font-check" aria-live="polite">${T('font_check_wait')}</p></section>
<section class="fbox"><h2>${T('font_about_h')}</h2><p>${T('font_p1')}${KO('font_p1')}</p><p>${T('font_p2')}${KO('font_p2')}</p>
<ul><li>${T('font_li1')}${KO('font_li1')}</li><li>${T('font_li2')}${KO('font_li2')}</li><li>${T('font_li3')}${KO('font_li3')}</li></ul></section>
<section class="fbox" id="how"><h2>${T('font_how_h')}</h2><ol><li>${T('font_how1')}${KO('font_how1')}</li><li>${T('font_how2')}${KO('font_how2')}</li><li>${T('font_how3')}${KO('font_how3')}</li></ol></section>
<section class="fbox" id="conv"><h2>${T('font_conv_h')}</h2><p>${T('font_conv_p')}${KO('font_conv_p')}</p>
<label class="fl" for="zgIn">${T('font_conv_in')}</label><textarea id="zgIn" class="zg-in" rows="5" spellcheck="false"></textarea>
<p><button type="button" class="btn" id="zgGo">${T('font_conv_btn')} ↓</button> <span class="zg-msg muted small" aria-live="polite"></span></p>
<label class="fl" for="zgOut">${T('font_conv_out')}</label><textarea id="zgOut" class="zg-out" rows="5" readonly></textarea>
<p><button type="button" class="btn" id="zgCopy">${T('font_copy')}</button></p>
<p class="muted small">${T('font_credit')} · <a href="https://github.com/google/myanmar-tools" rel="noopener">github.com/google/myanmar-tools</a></p></section>
</div>` });
  }
  // 검색 — tools/my_search.mjs 가 위에서 만든 페이지 글로 찾기 파일을 만듦 (운영자 요청 2026-12-20)
  {
    let en = {}; try { en = JSON.parse(fs.readFileSync(path.join(root, 'content/my-search-en.json'), 'utf8')); } catch (e) {}
    const ix = searchIndex(pages, en);
    pages['my/search.json'] = ix.json;
    console.log(`미얀마어 검색: ${ix.pages}쪽 · ${ix.lines}줄 · ${(ix.json.length / 1048576).toFixed(1)}MB`);
    const cats = SEARCH_CATS.map(([k, l]) => [k, UI[l].my]);
    const say = ['search_n', 'search_none', 'search_more', 'search_loading', 'search_fail', 'search_all', 'search_pages', 'search_also', 'search_en', 'search_zg'].reduce((o, k) => (o[k] = UI[k].my, o), {});
    pages['my/search/index.html'] = layout({ title: UI.search.my, cls: 'srch', body: `<section class="hero"><div class="wrap"><h1>${T('search')}</h1><p>${T('search_desc')}<br><span lang="ko" class="muted small">${esc(UI.search_desc.ko)}</span></p></div></section>
<div class="wrap srch-wrap" id="mySearch" data-src="/my/search.json?v=${ix.v}" data-cats="${esc(JSON.stringify(cats))}" data-say="${esc(JSON.stringify(say))}">
${srchForm('srch-main')}
<div class="srch-cats" role="group" aria-label="${T('search_cat')}" hidden></div>
<p class="srch-sum muted" aria-live="polite"></p>
<div class="srch-res"></div>
</div>` });
  }
  for (const k of ['my/search/index.html', 'my/account/index.html', 'my/mynotes/index.html']) if (pages[k]) pages[k] = pages[k].replace('</head>', '<meta name="robots" content="noindex">\n</head>');
  return pages;
}
