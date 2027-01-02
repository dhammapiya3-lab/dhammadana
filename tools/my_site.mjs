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
export const { paras, unB } = new Function([line(/^const paras = .*$/m), line(/^const unB = .*$/m), 'return { paras, unB };'].join('\n'))();

// 「경전으로 배우는 한국어」 — 빠알리어 공부 사이트가 배포 때마다 다시 만드는 TXT·index.json 을 빌드 때 받아 미리 그림.
// 화면(my.js)은 열 때 index.json 을 다시 받아 판이 바뀌었으면 TXT 를 받아 다시 그림(원본이 바뀌면 저절로 새 내용).
// 로컬 시험: KM_TXT=<txt 파일> [KM_INDEX=<index.json 파일>] npm run build
const KM_BASE = 'https://palistudy.dhammadana.kr/suttalog/kmbook/';
// 디자인·동작 파일 주소에 내용 판(?v=)을 붙임 — 파일이 바뀌면 브라우저·sw.js 가 예전 것을 쓰지 않게 (2026-12-17, 운영자 화면에 예전 my.css 가 남아 법륜이 크게 보이던 것)
const KMNOTES = () => Object.fromEntries(((JSON.parse(fs.readFileSync(path.join(root, 'content/my-ui.json'), 'utf8')).km_notes || {}).items || []).map(x => [x.ko, x.my]));
const KMN = KMNOTES();
const AV = f => crypto.createHash('md5').update(fs.readFileSync(path.join(root, 'public/assets', f))).digest('hex').slice(0, 8);
const RD2 = ['rd_find', 'rd_find_ph', 'rd_go', 'rd_nopg', 'rd_set', 'rd_lh', 'rd_pg', 'rd_n0', 'rd_n1', 'rd_n2', 'rd_n3', 'rd_say', 'rd_stop', 'rd_cont', 'rd_one', 'rd_sprev', 'rd_snext', 'rd_press', 'rd_full', 'rd_unfull', 'rd_full_t', 'rd_full_m', 'rd_novoice', 'rd_nv_net', 'rd_nv_x', 'rd_nv_edge', 'rd_nv_set', 'rd_nv_how', 'rd_nv_win', 'rd_nv_android', 'rd_nv_ios', 'rd_nv_mac', 'rd_nv_linux', 'rd_au', 'rd_au_note', 'rd_au_h', 'rd_au_m', 'rd_au_fail', 'rd_rate', 'rd_share', 'rd_share_app', 'rd_share_paste', 'rd_mail', 'rd_here', 'rd_au_go', 'rd_pprev', 'rd_pnext', 'rd_au_press', 'rd_from', 'rd_from_au', 'rd_from_tip', 'rd_my', 'rd_from_my', 'rd_my_ai'];
// 책 읽기 화면 밑줄·책갈피 글자 (my.js 가 씀 — 운영자 요청 2026-12-24)
const RDK = ['ul_do', 'ul_note', 'ul_copy', 'ul_copied', 'ul_done', 'ul_h', 'ul_memo', 'ul_save', 'ul_saved', 'ul_del', 'ul_deld', 'ul_close', 'ul_open', 'ul_lost', 'bm_done', 'bm_deld', 'my_notes',
  // 목차 창·책 안 찾기·글자와 간격·한국어 듣기·오디오북·공유 (운영자 요청 2026-12-24)
  'contents', 'font_size', 'smaller', 'bigger', 'search_btn', 'search_n', 'search_none', 'search_more', 'search_loading', 'search_fail', 'search_also', 'orig_page',
  ...RD2];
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
export function koClean(t) {
  let s = String(t || '');
  const toc = /^%% /.test(s);
  s = s.replace(/!\[[^\]]*\]\([^)]*\)/g, '').replace(/\[\^[^\]]*\]:\s?/g, '').replace(/\[\^([^\]]*)\]/g, '\u0002$1\u0003');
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
// 한국어·영어 각주 번호: koClean·enClean 이 \u0002번호\u0003 로 남기고 화면에서 작은 위첨자로, 글만 쓸 때는 noMark 로 뺌 (각주 풀이도 보이게 되어 — 2026-12-23)
export const noMark = s => String(s || '').replace(/\u0002[^\u0003]*\u0003?/g, '');
const brT = s => br(s).replace(/\u0002(?:p\d+-(?=\d+\u0003))?([^\u0003]*)\u0003/g, '<sup class="kn">$1</sup>').replace(/[\u0002\u0003]/g, '');
// 한국어 문단 자리 '쪽 순번:문단 순번' — 오디오북이 지금 듣는 문단을 찾는 데 씀 (운영자 요청 2026-12-25)
// 여러 문단이 이어지거나 문단 일부만 든 줄은 [열쇠, 글자 a, 글자 b] — data-h 'a-b'(그 문단 글자·숫자만 센 자리, content/audio-sents 와 같은 셈)로 듣는 문장을 찾음
const kAt = k => { if (!k || !k.length) return ''; const L = [].concat(k).map(x => Array.isArray(x) ? x : [x]); return ` data-k="${L.map(x => x[0]).join(' ')}"${L.some(x => x.length > 1) ? ` data-h="${L.map(x => x[1] + '-' + x[2]).join(' ')}"` : ''}`; };
export const letN = s => (noMark(koClean(s)).match(/[\p{L}\p{N}]/gu) || []).length;
const brP = (t, k) => ((h, a) => a ? h.replace(/^<(p|table)/, '<$1' + a) : h)(/^\s*\|/.test(t) && t.split('\n').every(l => /^\s*\|/.test(l)) ? `<table class="tr-tb">${t.split('\n').filter(l => !/^\s*\|[\s:|-]+$/.test(l)).map(l => `<tr>${l.trim().replace(/^\||\|$/g, '').split('|').map(x => `<td>${brT(x.trim())}</td>`).join('')}</tr>`).join('')}</table>` : `<p>${brT(t)}</p>`, kAt(k));
// 원서 쪽 이름 '1권 28' → 'အတွဲ ၁ — ၂၈' (미얀마어 화면에 한글 '권'이 보이지 않게)
const pgMy = s => MYD(String(s).replace(/^(\d+)권\s*/, 'အတွဲ $1 — '));
const br = s => esc(s).replace(/\n/g, '<br>');
// 영어 원서 글 — 각주 표시만 빼고 그대로 (a·e 가 있으면 그 자리만)
const enClean = (t, a, e) => String(a == null ? t : String(t).slice(a, e)).replace(/^\[\^[^\]]*\]:\s?/, '').replace(/\[\^([^\]]*)\]/g, '\u0002$1\u0003').replace(/\*\*/g, '').trim();

// 책 하나의 읽기 자료: 장마다 묶음(미얀마어 문단들 + 한국어 문단들)
// en: 한국어판이 영어 번역본을 옮긴 책의 영어 짝 자료(content/parallel/<ID>.en.json) — 있으면 묶음·문장 줄마다 영어도 붙임 (운영자 요청 2026-12-20, DL-0048·0055).
// 영어 짝은 한국어 문단 열쇠로 이음: 한국어 열쇠가 겹치는 영어 묶음을 처음 나온 미얀마어 묶음에, 문장은 한국어 글자 자리가 겹치는 첫 줄에.
// 인쇄 차례표 — 미얀마어 책마다 꼭 있어야 함(없으면 빌드가 멈춤). tools/parallel/my_order.py 가 만듦 (운영자 지침 2026-12-23)
export function orderOf(id) {
  const f = path.join(root, 'content/my-order', id + '.json');
  if (!fs.existsSync(f)) throw new Error(`${id}: content/my-order/${id}.json 이 없음 — python3 tools/parallel/my_order.py ${id}`);
  return JSON.parse(fs.readFileSync(f, 'utf8'));
}
export function myBook(id, par, text, extra = null, en = null, printed = null, opt = {}) {
  const mClean = opt.clean || myClean;   // 영어 화면(tools/en_site.mjs)은 영어 원서 다듬기를 줌
  const pages = text.pages;
  const ko = key => { const [p, j] = String(key).split(':').map(Number); const pg = pages[p - 1]; if (!pg) return ''; return paras(pg.text)[j] ?? ''; };
  // 종이책 쪽 끝에서 나뉜 문단은 여기(원서 차례 화면, 쪽 표시 없음)서는 한 문단으로 — 텍스트 JSON cont {쪽 순번: 이음 글자} 이 있는 책만 (DL-0086, 2026-12-24)
  const joinCont = ks => ks.reduce((r, k, i) => { const [p, j] = String(k).split(':').map(Number), sep = j === 0 && text.cont ? text.cont[p] : null, t = koClean(ko(k)); if (sep && i && String(ks[i - 1]).split(':')[0] === String(p - 1) && r.length) { r[r.length - 1].t += sep + t; r[r.length - 1].k.push(k); } else r.push({ t, k: [k] }); return r; }, []).filter(x => x.t);
  const top = (text.toc || []).filter(x => !/^\s/.test(x.title)).sort((a, b) => a.page - b.page);
  const chOf = p => { let c = -1; top.forEach((x, i) => { if (x.page <= p) c = i; }); return Math.max(0, c); };
  const gOf = {}; par.groups.forEach((g, gi) => (g.or || []).forEach(o => { if (!(o in gOf)) gOf[o] = gi; }));
  const done = new Set(), blocks = [];
  // 첫 한국어 짝보다 앞에 놓인 원서 문단(머리말 제목 등)은 그 첫 짝의 장으로 — 빈 장이 따로 생기지 않게 (미얀마어 화면만 opt.lead, 운영자 요청 2027-01-02 DL-0005 'အမှာစာ')
  let cur = 0;
  if (opt.lead) for (let i = 0; i < par.orig.length; i++) { const kp = ((par.groups[gOf[i]] || {}).ko || []).map(k => +String(k).split(':')[0]).filter(Boolean); if (kp.length) { cur = chOf(Math.min(...kp)); break; } }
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
  const fixes = {}, xAt = {};
  // 차례(seq) 없이 앞쪽 원서 문단만 따로 앞쪽 장으로 — front_or [[첫 원서 문단, 끝], …] = front 의 장 차례대로 (DL-0086 머리말, 2026-12-24)
  if (extra && !extra.seq && extra.front_or) {
    for (const b of blocks) { const f = extra.front_or.findIndex(([x, y]) => b.my.length && b.my.every(o => o >= x && o <= y)); if (f >= 0) { b.f = f; b.ch = 'f' + f; } }
  } else if (extra) {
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
    (extra.seq || []).forEach((it, n) => {
      if (it.b != null) {
        const b = byFirst.get(it.b); run = null;
        if (!b || used.has(b)) throw new Error(`${id} my-extra: 묶음 ${it.b} 을 찾지 못했거나 두 번 나옴`);
        used.add(b); b.f = it.f; out.push(b); return;
      }
      const o = O.length; O.push({ ...it, fn: it.k === 'fn' }); xAt['x' + n] = o;
      if (!run || run.f !== it.f) { run = { ch: 0, my: [], ko: [], gs: [], f: it.f, extra: true }; out.push(run); }
      run.my.push(o);
    });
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
  // 미얀마어 본문은 인쇄된 순서대로 모두 — 지침 (운영자 결정 2026-12-23): content/my-order/<ID>.json(tools/parallel/my_order.py)의 인쇄 차례로
  // 묶음 안 문단을 늘어놓고, 다른 묶음의 원서 문단이 사이에 인쇄된 묶음은 그 자리에서 나눔. 한국어 문단은 문장 짝이 가장 많은 조각에.
  const rk = {};
  if (printed) {
    printed.order.forEach((k, i) => { rk[typeof k === 'number' ? k : xAt[k]] = i; });
    for (let o = 0; o < O.length; o++) if (rk[o] == null) throw new Error(`${id} my-order: 원서 문단 ${o} 의 인쇄 자리가 없음 — python3 tools/parallel/my_order.py ${id} 를 다시 돌릴 것`);
    const isFn = o => O[o].k === 'fn' || !!O[o].fn || /^\[\^/.test(O[o].t || '');
    const src = blocks.slice(), of = {}; src.forEach(b => b.my.forEach(o => { of[o] = b; }));
    const nb = [], parts = new Map(); let cur = null, wait = [];
    const flush = () => { nb.push(...wait); wait = []; };
    const all = [...new Set(src.flatMap(b => b.my))].sort((a, b) => rk[a] - rk[b]);
    for (const o of all) {
      const b = of[o];
      if (isFn(o)) {   // 각주는 본문 묶음을 끊지 않음 — 본문과 한 묶음이면 그 묶음 끝에, 각주만인 묶음은 지금 묶음 바로 뒤에
        if (b.my.some(x => !isFn(x))) { (b._fn = b._fn || []).push(o); continue; }
        if (!b._done) { b._done = true; b.my.sort((x, y) => rk[x] - rk[y]); if (b.f != null || !cur) { flush(); cur = null; nb.push(b); } else wait.push(b); }
        continue;
      }
      if (!cur || cur.src !== b) { flush(); cur = { ...b, src: b, my: [], ko: [] }; nb.push(cur); if (!parts.has(b)) parts.set(b, []); parts.get(b).push(cur); }
      cur.my.push(o);
    }
    flush();
    for (const [b, ps] of parts) {
      if (b._fn) ps[ps.length - 1].my.push(...b._fn);
      if (ps.length === 1) { ps[0].ko = b.ko; if (b.sub) ps[0].sub = new Set(ps[0].my); continue; }
      const big = ps.reduce((a, x) => x.my.length > a.my.length ? x : a);
      ps.forEach(p => { p.sub = new Set(p.my); p.first = b.first !== false && p === big; p.sib = ps; });
      const owner = k => { const n = new Map(); b.gs.forEach(g => (g.s || []).forEach(x => { if (!(x.ko || []).some(([k2]) => k2 === k)) return; (x.or || []).forEach(([o, a, e]) => { const p = ps.find(q => q.sub.has(o)); if (p) n.set(p, (n.get(p) || 0) + e - a); }); })); let m = null; n.forEach((v, p) => { if (!m || v > n.get(m)) m = p; }); return m || big; };
      (b.ko || []).forEach(k => { const p = owner(k); if (!p.ko.includes(k)) p.ko.push(k); });   // 한국어가 순서를 바꿔 옮긴 곳도 미얀마어 자리에 (운영자 지침 2026-12-23)
    }
    blocks.length = 0; blocks.push(...nb);
    // 한 짝의 원서 문단이 다른 묶음에도 있는 곳: 문장 보기에서 미얀마어가 두 번 나오지 않게 서로 형제로 — 문장 줄은 그 원서 문단이 있는 묶음에만
    // (「법문집으로 배우는 한국어」 해설은 예전 줄 그대로 쓰도록 tb 에 형제로 묶기 전 모습을 둠)
    const home = {}; blocks.forEach(b => b.my.forEach(o => { home[o] = b; }));
    for (const b of blocks.slice()) {
      const far = new Set(); b.gs.forEach(g => (g.s || []).forEach(x => (x.or || []).forEach(([o]) => { const h = home[o]; if (h && h !== b && !(b.sib || []).includes(h)) far.add(h); })));
      if (!far.size) continue;
      const cl = [...new Set([b, ...(b.sib || []), ...[...far].flatMap(h => [h, ...(h.sib || [])])])].sort((x, y) => blocks.indexOf(x) - blocks.indexOf(y));
      const gs = [...new Set(cl.flatMap(x => x.gs))];
      cl.forEach((x, i) => { if (!x.tb && !x.sib) x.tb = { ...x }; x.sib = cl; x.gs = gs; x.sub = new Set(x.my); x.first = i === 0; });
    }
  }
  // 미얀마어와 짝이 없는 한국어·영어도 빼지 않음 — 지침 (운영자 결정 2026-12-23): 앞뒤 짝 있는 문단 사이 자리에 '짝 없음'(tr) 묶음으로,
  // 각주는 그 번호가 있는 문단의 묶음 뒤에, 한국어·영어에만 있는 장(역자 글·판권·부록 등)은 책 끝 장 하나로. 장식(❦·그림)만 있는 줄·'역주' 칸 이름은 뺌.
  const kidx = k => { const [p, j] = String(k).split(':').map(Number); return p * 1000 + j; };
  const isKfn = t => /^\s*\[\^[^\]]*\]:/.test(t), hasText = t => /[\p{L}\p{N}]/u.test(noMark(koClean(t)));
  const tail = [];
  {
    const all = []; pages.forEach((pg, i) => paras(pg.text).forEach((t, j) => all.push({ k: `${i + 1}:${j}`, t, c: chOf(i + 1) })));
    const bk = {}; blocks.forEach(b => (b.ko || []).forEach(k => { if (!(k in bk)) bk[k] = b; }));
    const okCh = new Set(all.filter(x => bk[x.k]).map(x => x.c));
    const un = all.filter(x => !bk[x.k] && okCh.has(x.c)), body = all.filter(x => okCh.has(x.c) && !isKfn(x.t));
    const before = new Map(), afterB = new Map(), put = (m, b, xs) => { if (!m.has(b)) m.set(b, []); m.get(b).push(...xs); };
    const place = {};   // 짝 없는 문단이 놓인 자리 [표, 묶음] — 그 문단의 각주도 같은 자리에
    let i = 0;
    while (i < body.length) {
      if (bk[body[i].k]) { i++; continue; }
      let j = i; while (j < body.length && !bk[body[j].k] && body[j].c === body[i].c) j++;
      const run = body.slice(i, j).filter(x => hasText(x.t) && !/^## 역주\s*$/.test(x.t.trim()));
      const pv = i > 0 && body[i - 1].c === body[i].c ? bk[body[i - 1].k] : null, nx = j < body.length && body[j].c === body[i].c ? bk[body[j].k] : null;
      if (run.length) {
        if (pv && pv === nx) {   // 한 묶음 가운데 — 그 묶음 한국어 칸 그 자리에
          pv.ko.splice(pv.ko.indexOf(body[i - 1].k) + 1, 0, ...run.map(x => x.k)); (pv.kx = pv.kx || []).push(...run.map(x => x.k)); run.forEach(x => { bk[x.k] = pv; });
        } else {
          const h = run.findIndex(x => /^\s*#{1,6} /.test(x.t)), cut = !pv ? 0 : !nx || h < 0 ? run.length : h;
          if (cut) { put(afterB, pv, run.slice(0, cut)); run.slice(0, cut).forEach(x => { place[x.k] = [afterB, pv]; }); }
          if (cut < run.length) { put(before, nx, run.slice(cut)); run.slice(cut).forEach(x => { place[x.k] = [before, nx]; }); }
        }
      }
      i = j;
    }
    // 각주 풀이: 번호가 있는 문단 가운데 풀이에 가장 가까운 앞 문단 자리로
    const refs = {}; body.forEach(x => { for (const m of x.t.matchAll(/\[\^([^\]]+)\]/g)) (refs[m[1]] = refs[m[1]] || []).push(x.k); });
    let lastSpot = null;
    for (const x of un) {
      if (!isKfn(x.t)) continue;
      const n = x.t.match(/\[\^([^\]]*)\]/)[1], r = refs[n] || [], prev = r.filter(k => kidx(k) < kidx(x.k));
      let k = prev[prev.length - 1] || r[0];
      if (!k) { const p = body.filter(y => kidx(y.k) < kidx(x.k) && (bk[y.k] || place[y.k])).pop(); k = p && p.k; }
      const sp = k && (place[k] || (bk[k] && [afterB, bk[k]])); if (sp) put(sp[0], sp[1], [x]); else tail.push(x);
    }
    const mk = (xs, b, side) => ({ ch: b.ch, f: b.f, my: [], ko: xs.map(x => x.k), gs: [], tr: 'ko' });
    const nb = [];
    for (const b of blocks) { if (before.has(b)) nb.push(mk(before.get(b), b)); nb.push(b); if (afterB.has(b)) nb.push(mk(afterB.get(b), b)); }
    blocks.length = 0; blocks.push(...nb);
    const only = all.filter(x => !okCh.has(x.c) && hasText(x.t)), byC = new Map(); only.forEach(x => { if (!byC.has(x.c)) byC.set(x.c, []); byC.get(x.c).push(x); });
    // 영어·미얀마어 화면(opt.koIn) — 지침 (운영자 요청 2026-12-28): 한국어에만 있는 장도 책 끝으로 빼지 않고 한국어 책의 원래 자리에 'Only in the Korean translation' 표시와 함께.
    // 바로 앞 짝 있는 장의 마지막 글 뒤(이어지는 짝 없는 영어 문장은 지나서), 앞에 짝 있는 장이 없으면 첫 짝 앞, 뒤에 없으면(역자 후기·판권 등) 마지막 짝이 있는 장의 끝.
    // 장과 장 사이에 놓이는 긴 글(3,000자 넘게 — 해제·부록·미주)은 그 자리에 따로 한 장으로.
    if (opt.koIn && byC.size && blocks.some(b => (b.ko || []).length)) {
      const at = {}; blocks.forEach(b => (b.ko || []).forEach(k => { if (!(k in at)) at[k] = b; }));
      const own = all.filter(x => at[x.k] && !isKfn(x.t)), wk = blocks.filter(b => (b.ko || []).length), runs = new Map();
      const endOf = b => { let i = blocks.indexOf(b); while (blocks[i + 1] && blocks[i + 1].ch === b.ch) i++; return i + 1; };
      const spot = c => {   // blocks 의 몇째 앞에 놓을지
        const pv = own.filter(x => x.c < c).pop();
        if (!pv) return blocks.indexOf(wk[0]);
        if (!own.some(x => x.c > c)) return endOf(wk[wk.length - 1]);
        const nc = own.find(x => x.c > c).c;
        let i = blocks.indexOf(at[pv.k]) + 1;
        while (blocks[i] && blocks[i].ch === blocks[i - 1].ch && (blocks[i].tr || (O[blocks[i].my[0]].k !== 'h' && !(blocks[i].ko || []).some(k => chOf(+k.split(':')[0]) === nc)))) i++;   // 순서를 바꿔 옮긴 짝(판권 면 등)도 지나감
        return i;
      };
      for (const [c, xs] of byC) { const i = spot(c); if (!runs.has(i)) runs.set(i, []); runs.get(i).push({ xs, sec: ((top[c] || {}).title || '').trim() }); }
      if (tail.length) { const i = endOf(wk[wk.length - 1]); if (!runs.has(i)) runs.set(i, []); runs.get(i).push({ xs: tail.slice() }); }
      const nb2 = [];
      for (let i = 0; i <= blocks.length; i++) {
        const r = runs.get(i);
        if (r) {
          const edge = !blocks[i - 1] || !blocks[i] || blocks[i - 1].ch !== blocks[i].ch, long = r.reduce((n, q) => n + q.xs.reduce((m, x) => m + koClean(x.t).length, 0), 0) > 3000;
          const host = i === blocks.indexOf(wk[0]) ? wk[0] : blocks[i - 1];
          r.forEach(q => nb2.push({ ...mk(q.xs, edge && long ? { ch: 'tko' } : host), sec: q.sec }));
        }
        if (blocks[i]) nb2.push(blocks[i]);
      }
      blocks.length = 0; blocks.push(...nb2); byC.clear(); tail.length = 0;
    }
    for (const [c, xs] of byC) blocks.push({ ch: 'tko', my: [], ko: xs.map(x => x.k), gs: [], tr: 'ko', sec: ((top[c] || {}).title || '').trim() });
    if (tail.length) blocks.push({ ch: 'tko', my: [], ko: tail.map(x => x.k), gs: [], tr: 'ko' });
  }
  const at0 = (o, a) => (printed ? rk[o] : o) * 1e6 + a;
  const fixT = (o, s) => { for (const x of fixes[o] || []) s = s.split(x.from).join(x.to); return s; };
  // 문장마다 대조 (운영자 요청 2026-12-17): 짝 자료의 문장 짝(s)을 줄마다 [미얀마어 조각, 한국어 조각]으로 — 글자는 원서·번역 그대로 자르기만.
  // 묶음 안의 원서·한국어 문단 글자(빈칸 빼고)를 문장 짝이 빠짐없이 덮을 때만 만들고, 아니면 null(그 묶음은 문단 보기 그대로).
  const nsp = t => String(t).replace(/\s+/g, '');
  function sentRows(b, legacy) {
    if (!b.gs.length || b.gs.some(g => !(g.s || []).length)) return null;
    // 원서 문단(sep·각주 빼고)을 인쇄 차례대로 — 문장 짝 조각을 원서 글자 자리로 늘어놓고, 이어지는 같은 짝끼리 한 줄로.
    // 한 문장 짝의 원서 조각 사이에 다른 글이 인쇄된 곳은 줄을 나누고 한국어는 그 짝의 가장 긴 조각 줄에 (운영자 지침 2026-12-23)
    const cov = {}, mark = (k, a, e) => { (cov[k] = cov[k] || []).push([a, e]); };
    const xs = b.gs.flatMap(g => g.s), all = new Set(b.sib ? b.sib.flatMap(p => p.my) : b.my), pcs = [];
    xs.forEach((x, i) => (x.or || []).forEach(([o, a, e]) => { if (!b.sub || b.sub.has(o)) { mark('o' + o, a, e); } pcs.push({ i, o, a, e, at: at0(o, a) }); }));
    const left = (key, t) => { const r = cov[key] || []; let l = ''; for (let i = 0; i < t.length; i++) if (!r.some(([a, e]) => i >= a && i < e)) l += t[i]; return l; };
    // 원서: 구분 줄(sep)·각주는 문장 짝 밖이라 덮지 않아도 됨(문장 보기에서 그 묶음 끝에 그대로 보임) — 그 밖의 문단(제목 포함)은 모두 덮여야 함
    const covered = () => {
      for (const o of b.my) { if (o >= par.orig.length) return false; const t = (par.orig[o] || {}).t || ''; if (par.orig[o].k === 'sep' || /^\[\^/.test(t)) continue; if (nsp(noMark(mClean(left('o' + o, t)).t))) return false; }
      return true;
    };
    if (!covered()) return null;
    b.fnc = new Set(pcs.map(p => p.o));   // 문장 짝에 든 각주 — 문장 보기 끝에 또 보이지 않게
    pcs.sort((p, q) => p.at - q.at || p.i - q.i);
    const runs = [];
    for (const p of pcs) { const r = runs[runs.length - 1], sb = b.sib ? b.sib.findIndex(q => q.sub.has(p.o)) : b.sub ? (b.sub.has(p.o) ? 0 : 1) : 0; if (r && r.i === p.i && r.sb === sb) r.ps.push(p); else runs.push({ i: p.i, sb, ps: [p] }); }
    const len = r => r.ps.reduce((n, p) => n + p.e - p.a, 0), best = {};
    runs.forEach(r => { if (!best[r.i] || len(r) > len(best[r.i])) best[r.i] = r; });
    const me = b.sib ? b.sib.indexOf(b) : 0, rows = [], after = {};
    // 원서 조각이 없는 한국어 줄은 바로 앞 짝의 한국어 줄 뒤에
    let prevI = -1; const head = [];
    xs.forEach((x, i) => { if ((x.or || []).length) { prevI = i; return; } if (prevI < 0) head.push(i); else (after[prevI] = after[prevI] || []).push(i); });
    const koT = i => (xs[i].ko || []).map(([k, a, e]) => koClean(ko(k).slice(a, e))).filter(Boolean).join(' ');
    const koRow = i => { const t = koT(i); if (t) rows.push(['', t, false, null, 0, xs[i].ko || []]); };
    if (b.sib ? b.first : b.sub ? b.first : true) head.forEach(koRow);
    const shown = {};
    for (const r of runs) {
      if (r.sb !== me) continue;
      if (!legacy) r.ps = r.ps.filter(({ o, a, e }) => { const q = shown[o] = shown[o] || []; const d = q.some(([a2, e2]) => a2 <= a && e <= e2); q.push([a, e]); return !d; });
      const my = r.ps.map(({ o, a, e }) => fixT(o, mClean(((par.orig[o] || {}).t || '').slice(a, e)).t)).filter(Boolean).join(' ');
      const own = best[r.i] === r, kt = own ? koT(r.i) : '';
      if (my || kt) rows.push([my, kt, r.ps.length > 0 && r.ps.every(p => (par.orig[p.o] || {}).k === 'h'), 0, 0, own ? xs[r.i].ko || [] : []]);
      if (own) (after[r.i] || []).forEach(koRow);
    }
    if (!b.sub) {
      xs.forEach(x => (x.ko || []).forEach(([k, a, e]) => mark('k' + k, a, e)));
      for (const k of b.ko) if (!(b.kx || []).includes(k) && nsp(koClean(left('k' + k, ko(k))))) return null;
    }
    if (!rows.length) return null;
    for (const k of b.kx || []) {   // 짝 없는 한국어 문단(묶음 가운데) — 앞 한국어 문단의 마지막 줄 뒤에
      const i = b.ko.indexOf(k), pk = b.ko[i - 1]; let at = -1; rows.forEach((r, ri) => { if ((r[5] || []).some(([q]) => q === pk)) at = ri; });
      const row = ['', koClean(ko(k)), false, null, 0, [[k, 0, ko(k).length]]]; if (at < 0) rows.push(row); else rows.splice(at + 1, 0, row);
    }
    return enRows(b, rows);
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
    return out.map(([m, k, h, e], i) => [m, k, h, e.join(' '), (rows[i][5] || []).map(([q, a, z]) => { const a0 = letN(ko(q).slice(0, a)); return [q, a0, a0 + letN(ko(q).slice(a, z))]; })]);
  }
  // 영어 짝 묶음을 미얀마어 묶음에 (한국어 열쇠가 겹치는 첫 묶음)
  if (en) {
    const gk = {}; en.groups.forEach((g, gi) => (g.ko || []).forEach(k => { (gk[k] = gk[k] || []).push(gi); }));
    const used = new Set(), usedO = new Set();
    // 문장 짝이 덮은 영어 글자 자리 (모든 묶음) — 덮지 않은 곳은 문장 보기에서 앞 조각 줄에 붙임
    const cov = {}; en.groups.forEach(g => (g.s || []).forEach(x => (x.or || []).forEach(([o, a, e]) => { (cov[o] = cov[o] || []).push([a, e]); (enSOf[o] = enSOf[o] || []).push([a, e, x.ko || []]); })));
    const gaps = o => { const t = (en.orig[o] || {}).t || '', r = cov[o] || [], out = []; let st = -1; for (let i = 0; i <= t.length; i++) { const c = i < t.length && !r.some(([a, e]) => i >= a && i < e); if (c && st < 0) st = i; if (!c && st >= 0) { if (t.slice(st, i).trim()) out.push([o, st, i]); st = -1; } } return out; };
    for (const b of [...blocks.filter(b => !b.tr), ...blocks.filter(b => b.tr)]) {
      if (b.extra) continue;
      const gis = [...new Set((b.ko || []).flatMap(k => gk[k] || []))].filter(gi => !used.has(gi)).sort((x, y) => x - y);
      gis.forEach(gi => used.add(gi));
      b.eg = gis.map(gi => en.groups[gi]);
      const os = gis.flatMap(gi => en.groups[gi].or || []).filter((o, i, a) => a.indexOf(o) === i && !usedO.has(o) && en.orig[o] && !/^\[\^/.test(en.orig[o].t || '')).sort((x, y) => x - y);
      os.forEach(o => usedO.add(o));
      b.egap = os.flatMap(gaps); b.eos = new Set(os);   // 영어 문단은 한 묶음에만 — 문단 보기·문장 보기 모두 그 묶음에서
      b.en = os
        .map(o => en.orig[o]).map(o => ({ h: o.k === 'h', t: enClean(o.t || '') })).filter(o => o.t);
    }
    // 한국어와도 짝이 없는 영어 문단 — 영어 원서 차례로 바로 앞(제목·첫머리는 바로 뒤) 문단이 있는 묶음 곁에, 책 앞 표지·판권·머리말은 책 끝 장으로
    const eb = {}; blocks.forEach(b => (b.eos ? [...b.eos] : []).forEach(o => { eb[o] = b; }));
    const isEf = o => /^\[\^[^\]]*\]:/.test(en.orig[o].t || ''), N = en.orig.length, eBef = new Map(), eAft = new Map(), eTail = [];
    const firstM = en.orig.findIndex((x, o) => eb[o]), firstP = en.orig.findIndex((x, o) => eb[o] && x.k !== 'toc');
    const eref = {}; en.orig.forEach((x, o) => { if (!isEf(o)) for (const m of (x.t || '').matchAll(/\[\^([^\]]+)\]/g)) (eref[m[1]] = eref[m[1]] || []).push(o); });
    const add = (m, b, o) => { if (!m.has(b)) m.set(b, []); m.get(b).push(o); };
    for (let o = 0; o < N; o++) {
      const x = en.orig[o]; if (eb[o] || x.k === 'sep' || !enClean(x.t || '')) continue;
      if (isEf(o)) { const r = (eref[x.t.match(/\[\^([^\]]*)\]/)[1]] || []).filter(q => eb[q]); const p = r.filter(q => q < o).pop() ?? r[0]; if (p != null) { add(eAft, eb[p], o); continue; } }
      if (o < firstP && (o < firstM || x.k === 'pq')) { eTail.push(o); continue; }
      let p = o - 1; while (p >= 0 && !eb[p]) p--; let q = o + 1; while (q < N && !eb[q]) q++;
      if (q < N && (x.k === 'h' || o < firstP || p < 0 || en.orig[p].k === 'h')) add(eBef, eb[q], o); else if (p >= 0) add(eAft, eb[p], o); else eTail.push(o);
    }
    const mkE = (os, b) => ({ ch: b.ch, f: b.f, my: [], ko: [], gs: [], tr: 'en', eos: new Set(os), en: os.map(o => ({ h: en.orig[o].k === 'h', fn: isEf(o) ? (en.orig[o].t.match(/\[\^([^\]]*)\]/) || [])[1] : '', t: enClean(en.orig[o].t || '') })) });
    const nb = [];
    for (const b of blocks) { if (eBef.has(b)) nb.push(mkE(eBef.get(b), b)); nb.push(b); if (eAft.has(b)) nb.push(mkE(eAft.get(b), b)); }
    if (eTail.length) nb.push(mkE(eTail, { ch: 'ten' }));
    blocks.length = 0; blocks.push(...nb);
  }
  // 번역본이 순서를 바꿔 옮긴 곳 — 미얀마어 자리에 두고 '번역본과 순서가 다릅니다 — N쪽' 메모 (한국어 화면 원서 대조의 순서 메모와 같은 방식, 운영자 지침 2026-12-23)
  // 묶음 차례에서 가장 긴 오름차순 사슬(문단 수로 무게) 밖의 묶음이 순서가 다른 곳
  const offOrder = (bs, val, w) => { const n = bs.length, best = [], from = []; let m = -1; for (let i = 0; i < n; i++) { best[i] = w(bs[i]); from[i] = -1; for (let j = 0; j < i; j++) if (val(bs[j]) < val(bs[i]) && best[j] + w(bs[i]) > best[i]) { best[i] = best[j] + w(bs[i]); from[i] = j; } if (m < 0 || best[i] > best[m]) m = i; } const keep = new Set(); for (let i = m; i >= 0; i = from[i]) keep.add(bs[i]); return bs.filter(b => !keep.has(b)); };
  const isToc = b => b.my.some(o => O[o].k === 'toc') || (b.ko || []).some(k => /^%% /.test(ko(k)));
  const kBody = b => (b.ko || []).filter(k => !isKfn(ko(k)));
  offOrder(blocks.filter(b => !b.tr && !isToc(b) && kBody(b).length), b => Math.min(...kBody(b).map(kidx)), b => kBody(b).length).forEach(b => { b.nk = (pages[Math.floor(Math.min(...kBody(b).map(kidx)) / 1000) - 1] || {}).label || ''; });
  if (en) offOrder(blocks.filter(b => !b.tr && !isToc(b) && b.eos && b.eos.size), b => Math.min(...b.eos), b => b.eos.size).forEach(b => { const o = en.orig[Math.min(...b.eos)]; b.ne = { pg: o.pg, pdf: o.pdf }; });
  // 잇달아 순서가 다른 묶음(부록 경문처럼 통째로 옮겨진 곳, 번역본 차례로는 이어짐)은 첫 묶음에 한 번만 — 'N–M쪽'
  for (const [f, v] of [['nk', b => Math.min(...kBody(b).map(kidx))], ['ne', b => Math.min(...b.eos)]]) {
    let head = null, last = null;
    for (const b of blocks) {
      if (b.tr || (f === 'nk' ? !kBody(b).length : !(b.eos && b.eos.size))) continue;
      if (b[f] == null) { head = null; continue; }
      if (head && v(b) > v(last)) { head[f + '2'] = b[f]; last = b; delete b[f]; } else head = last = b;
    }
  }
  const chapters = [];
  for (const b of blocks) {
    let c = chapters[chapters.length - 1];
    const tch = b.ch === 'tko' || b.ch === 'ten';
    const fr = typeof b.ch === 'string' && !tch ? (extra.front || [])[+b.ch.slice(1)] || {} : null;
    if (!c || c.ch !== b.ch) chapters.push(c = { ch: b.ch, only: tch ? b.ch.slice(1) : '', ko_t: tch ? (b.ch === 'tko' ? '한국어 번역본에만 있는 글' : '영어 번역본에만 있는 글') : fr ? fr.ko_t || '' : (top[b.ch] || {}).title || '', my_t0: fr ? fr.my_t || '' : '', blocks: [] });
    const talk = en || b.extra || b.tr ? null : sentRows(b.tb || b, true), sents = b.extra || b.tr ? null : sentRows(b);
    c.blocks.push({ o: b.my[0], my: b.my.map(o => { const m = mClean(O[o].t); return { ...O[o], ...m, t: fixT(o, m.t), fn: m.fn || !!O[o].fn, oi: o }; }), ...(j => ({ ko: j.map(x => x.t), kk: j.map(x => x.k.length > 1 ? x.k.map(q => [q, 0, letN(ko(q))]) : x.k) }))(joinCont(b.ko)), sents, talk, fnc: b.fnc, en: b.en || [], x: !!b.extra, nk: b.nk, ne: b.ne, nk2: b.nk2, ne2: b.ne2,
      ...(b.tr ? { tr: b.tr, sec: b.sec || '', items: b.ko.map(k => { const r = ko(k), m = r.match(/^\s*\[\^([^\]]*)\]:/); return { k, h: /^\s*#{1,6} /.test(r), fn: m ? m[1] : '', t: koClean(r) }; }).filter(x => x.t) } : {}) });
  }
  for (const c of chapters) {
    // 장 이름 = 그 장 첫 원서 제목 (짝 자료의 제목 먼저 — 넣은 문단(책 제목 줄 등)은 짝 자료 제목이 없을 때만)
    const h = c.blocks.filter(b => !b.x).flatMap(b => b.my).find(o => o.k === 'h' && o.t) || c.blocks.flatMap(b => b.my).find(o => o.k === 'h' && o.t);
    // 짧은 말씀 여럿이 한 장인 책은 첫 말씀 제목이 장 이름이 되지 않게 my-extra 의 ch_my {본문 장 순번(0부터): 미얀마어 장 이름} (DL-0089, 2026-12-27)
    c.my_t = c.only ? '' : c.my_t0 || (extra && extra.ch_my || {})[c.ch] || (h ? h.t.replace(/\s*\n\s*/g, ' ') : '');
    delete c.my_t0;
  }
  return chapters;
}

export function myPages({ OUT, BOOKS, TEXTS, S, formats, KM, DOWNLOADS = {}, MYDL = {}, AUDIO = {}, MYAU = {}, safeName = x => String(x) }) {
  const UI = JSON.parse(fs.readFileSync(path.join(root, 'content/my-ui.json'), 'utf8'));
  const chT = c => c.only ? UI['tr_only_' + c.only].my : (c.my_t || c.ko_t);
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
    const chapters = myBook(b.id, par, TEXTS[b.id], fs.existsSync(xf) ? JSON.parse(fs.readFileSync(xf, 'utf8')) : null, en, orderOf(b.id), { koIn: true, lead: true });
    if (!chapters.length) continue;
    const cover = b.cover && fs.existsSync(path.join(root, 'public', decodeURI(b.cover))) ? encodeURI(decodeURI(b.cover)) : fs.existsSync(path.join(root, 'public/covers', b.id + '.jpg')) ? `/covers/${b.id}.jpg` : '';
    const orig = (b.originals || []).find(o => o.lang === '미얀마어' && o.mode === 'file' && o.url);
    // 올린 원서 파일이 대조한 원서와 다른 책이면(이름이 붙어 있고 제목이 다름) 단추와 파일 이름에 그 책 이름 (DL-0092 — 파일은 무아경 법문 원서, 2027-01-03)
    const origN = orig && String(orig.name || '').trim() !== par.title ? String(orig.name || '').trim() : '';
    list.push({ b, par, chapters, cover, orig, origN, en });
  }

  const WHEEL = '<svg class="brand-mark" width="24" height="24" viewBox="0 0 40 40" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.4"><circle cx="20" cy="20" r="15"/><circle cx="20" cy="20" r="3.2"/><path d="M20 5v30M5 20h30M9.4 9.4l21.2 21.2M30.6 9.4L9.4 30.6"/></g></svg>';
  // 위 메뉴 — 한국어 도서관(build.mjs layout)처럼 이름 줄 + 메뉴 줄, 지금 보는 곳에 밑줄 (운영자 요청 2026-12-17)
  const NAVS = [['home', '/my/', 'home'], ['books', '/my/#books', 'books'], ['talk', '/my/talk/', 'learn_talk'], ['learn', '/my/learn/', 'learn_sutta'], ['lecture', '/my/lecture/', 'ko_lecture'], ['textbook', '/my/textbook/', 'ko_textbook'], ['temples', '/my/temples/', 'temples']];
  const navOf = cls => /tp-page/.test(cls) ? 'temples' : /tb-page/.test(cls) ? 'textbook' : /lec-page/.test(cls) ? 'lecture' : /km/.test(cls) ? 'learn' : /talk/.test(cls) ? 'talk' : /mine/.test(cls) ? '' : cls === 'home' ? 'home' : 'books';
  // lr: '이어서 배우기'(운영자 요청 2026-12-24)에 적을 이 화면의 교재 {k 열쇠, c 갈래, t 교재 이름, ko 한국어 이름, s 이 화면 이름, p 'N / 전체'} · lrb: 목록 화면 — 맨 위에 이어서 배우기 칸을 보일 열쇠(앞부분)
  const layout = ({ title, body, desc = '', cls = '', lr = null, lrb = '' }) => `<!DOCTYPE html>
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
<script>try{var r=document.documentElement,m=localStorage.getItem('dd-mode');m=m?JSON.parse(m):'auto';if(m==='bday')m='day';if(m==='bnight')m='night';if(m!=='auto')r.classList.add('mode-'+m);var z=+JSON.parse(localStorage.getItem('dd-sitefs')||'0');if(z>0)r.classList.add('sfs-'+z)}catch(e){}try{var f=localStorage.getItem('dd-my-fs');if(f)document.documentElement.style.setProperty('--fs',f+'px');['lh','pg'].forEach(function(k){var v=localStorage.getItem('dd-my-'+k);if(v)document.documentElement.style.setProperty('--'+k,v)});if(localStorage.getItem('dd-my-ko')==='0')document.documentElement.classList.add('no-ko');if(localStorage.getItem('dd-my-en')==='0')document.documentElement.classList.add('no-en');if(localStorage.getItem('dd-my-lec')==='stack')document.documentElement.classList.add('lec-stack')}catch(e){}</script>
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
<main id="main" tabindex="-1"${lr ? ` data-lr="${esc(JSON.stringify(lr))}"` : ''}${lrb ? ` data-lrb="${esc(lrb)}"` : ''}${lr || lrb || cls === 'mine' ? ` data-lrt="${esc(JSON.stringify(Object.fromEntries(['lr_go', 'lr_read', 'lr_last', 'lr_sent', 'lr_empty', 'lec_memo_pg', 'mn_del', 'rd_novoice', ...Object.keys(UI).filter(k => k.startsWith('rd_nv_')), ...(cls === 'mine' ? ['mn_ul_empty', 'mn_bm_empty'] : lr && /^book-/.test(lr.k) ? RDK : [])].map(k => [k, UI[k].my]))))}"` : ''}>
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
    ['korean-myanmar-read-no-mn10', 'ed_read_no_mn10', 2, '└─', [9, 12]],   // 대념처경이 맨 끝 13과 (2026-12-29 차례 바꿈)
  ];
  // 과 번호 보기: [처음, 끝] 두 개면 '1~8', 그 밖엔 '9·10·12' — 미얀마 숫자 + 한국어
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
  // '🎧 အသံစာအုပ်'(오디오북) 표시 — 미얀마어 음성 mp3 가 올라간 책(MYAU)만, 책 카드·책 소개 (운영자 요청 2027-01-02)
  const auTag = id => (MYAU[id] || []).length ? `<span class="bk-au"><span aria-hidden="true">🎧</span> ${T('bk_audio')}</span>` : '';
  const card = x => `<li class="bk"><a href="/my/book/${x.b.id}/">${x.cover ? `<img src="${x.cover}" alt="" loading="lazy" width="150" height="212">` : '<span class="nocover"></span>'}<span class="bk-t">${esc(x.par.title)}</span><span class="bk-by">${esc(x.par.by || '')}</span><span class="bk-ko" lang="ko">${esc(x.b.title)}</span>${auTag(x.b.id)}</a></li>`;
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
    pages['my/learn/index.html'] = layout({ title: UI.learn_sutta.my, cls: 'km-page', lrb: 'learn', body: `<section class="hero"><div class="wrap"><h1>${T('learn_sutta')}</h1><p><span lang="ko">경전으로 배우는 한국어</span></p><p>${T('learn_sutta_desc')}</p></div></section>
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
      pages[`my/learn/${no}/index.html`] = layout({ title: L ? `${L.title_my} · ${UI.learn_sutta.my}` : UI.learn_sutta.my, cls: 'km-page reader', lr: { k: 'learn', c: '', t: UI.learn_sutta.my, ko: '경전으로 배우는 한국어', s: L ? L.title_my : '', p: `${MYD(no)} / ${MYD(nos.length)}` }, body: `<div class="rbar"><div class="wrap">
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
    const figF = path.join(root, 'content/my-fig', x.b.id + '.json'), FIGS = fs.existsSync(figF) ? JSON.parse(fs.readFileSync(figF, 'utf8')).figs : [];
    const { b, par, chapters, en } = x, id = b.id, n = chapters.length;
    const toc = `<ol class="toc">${chapters.map((c, i) => `<li><a href="/my/read/${id}/${i + 1}/"><span class="tn">${MYD(i + 1)}</span><span class="tt">${esc(chT(c))}</span>${c.ko_t ? `<span class="tk" lang="ko">${esc(c.ko_t.trim() + (c.only === 'ko' ? (n => n ? ' — ' + n : '')(c.blocks.map(q => q.sec).filter(Boolean).join(' · ')) : ''))}</span>` : ''}</a></li>`).join('')}</ol>`;
    // 미얀마어 화면에서 받는 파일은 미얀마어 이름으로 (운영자 요청 2026-12-20) — downloads.json 의 my 이름, 주소 끝 ?l=my 일 때만 씀
    //   원서: '<원서 제목>.pdf', 한국어 번역본: '<원서 제목>_ကိုရီးယားဘာသာပြန်[_날짜].pdf', 영어 번역본: '<원서 제목>_အင်္ဂလိပ်ဘာသာပြန်.pdf'
    if (formats) formats(b);  // 한국어 번역본 PDF 의 downloads 항목을 먼저 만들어 둠 (이름은 MYDL 에 따로 — build.mjs 가 downloads.json 을 쓸 때 my 로 합침)
    { const D = DOWNLOADS[id] || {}, mt = safeName(par.title), kt = safeName(b.title);
      const sfx = { orig_my: '', orig_my_zip: '', orig_en: '_' + UI.fn_en.my, pdf: '_' + UI.fn_ko.my };
      for (const [k, s] of Object.entries(sfx)) { const d = D[k]; if (!d) continue;
        const rest = k === 'pdf' && d.name.startsWith(kt) ? d.name.slice(kt.length) : '.' + ((/\.(\w+)$/.exec(d.name) || [, 'pdf'])[1]);
        (MYDL[id] = MYDL[id] || {})[k] = (k === 'orig_my' && x.origN ? safeName(x.origN) : mt) + s + rest; } }
    const lmy = u => /^\/download\/DL-\d{4}\/(pdf|orig_my|orig_en)$/.test(u) ? u + '?l=my' : u;
    pages[`my/book/${id}/index.html`] = layout({ title: par.title, desc: `${par.title} — ${par.by || ''}`, lrb: `book-${id}`, body: `<div class="wrap book">
<div class="bk-head">${x.cover ? `<img src="${x.cover}" alt="" width="200" height="283">` : ''}<div>
<h1>${esc(par.title)}</h1>
${auTag(id)}
<dl class="meta"><dt>${T('author')}</dt><dd>${esc(par.by || '')}</dd>
<dt>${T('korean_translation')}</dt><dd lang="ko">『${esc(b.title)}』</dd>
${b.translator ? `<dt>${T('translator')}</dt><dd>${b.translator_my ? `${esc(b.translator_my)} <span class="tk" lang="ko">(${esc(b.translator)})</span>` : `<span lang="ko">${esc(b.translator)}</span>`}</dd>` : ''}
<dt>${T('contents')}</dt><dd>${T('chapter_count', n)}</dd></dl>
<p class="btns"><a class="btn pri" href="/my/read/${id}/1/">${T('read_start')}</a>${x.orig ? `<a class="btn" href="/download/${id}/${(DOWNLOADS[id] || {}).orig_my_zip ? 'orig_my_zip' : 'orig_my'}?l=my">${T('download_orig')}${x.origN && !(DOWNLOADS[id] || {}).orig_my_zip ? ` — ${esc(x.origN)}` : ''}</a>` : ''}${en && (b.originals || []).some(o => o.lang === '영어' && o.mode === 'file' && /\.pdf$/i.test(o.url || '')) ? `<a class="btn" href="/download/${id}/orig_en?l=my">${T('download_en')}</a>` : ''}${(() => { const f = (formats ? formats(b) : []).find(f => f.k === 'PDF'); return f ? `<a class="btn" href="${esc(lmy(f.url))}"${f.ext ? ' target="_blank" rel="noopener"' : ''}>${T('download_ko_pdf')}${f.ext ? ' ↗' : ''}</a>` : ''; })()}<a class="btn" href="/book/${id}/">${T('korean_page')}</a></p>
</div></div>
<h2>${T('contents')}</h2>${toc}
${bkNotes(b, en)}</div>` });

    // 책 읽기 화면의 목차 창·쪽 번호로 가기(<ID>.toc.json)·책 안 찾기(<ID>.text.json) 자료 — my.js 가 누를 때 받음 (운영자 요청 2026-12-24)
    // 문단 묶음 자리 = [장 순번, 그 장 안 .blk 순번] · h [장, 묶음, 묶음 안 몇 번째 제목, 미얀마어, 한국어] · pg [쪽 이름, 장, 묶음, 묶음 안 몇 번째 문단] · 찾기 줄 [장, 묶음, 말(0 미얀마어·1 한국어·2 영어), 글]
    const RT = { ch: chapters.map(c => [chT(c), (c.ko_t || '').trim()]), h: [], pg: [] }, RX = [];
    const rowsOf = (ci, bi, l, h) => h.replace(/<sup class="kn">[^<]*<\/sup>/g, '').replace(/<span class="(?:opg|fnl)">[^<]*<\/span>/g, '').replace(/<p class="tr-l">[^<]*<\/p>/g, '').replace(/<br>/g, ' ').split(/<\/(?:p|h3|td|figcaption)>/).forEach(x => {
      const t = x.replace(/<[^>]+>/g, '').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&amp;/g, '&').replace(/\s+/g, ' ').trim();
      if (t.length > 1) RX.push([ci, bi, l, t]);
    });
    chapters.forEach((c, i) => {
      let lastPg = null, curPg = '';
      const same = (a, b) => String(a || '').replace(/\s+/g, '') === String(b || '').replace(/\s+/g, '');
      const first = c.blocks[0];
      if (first && first.my.length === 1 && first.my[0].k === 'h' && same(first.my[0].t, c.my_t) && (!first.ko.length || (first.ko.length === 1 && same(noMark(first.ko[0]), c.ko_t)))) c.blocks = first.en.length ? [{ tr: 'en', lab: '', items: [], my: [], ko: [], en: first.en, nk: first.nk, ne: first.ne, nk2: first.nk2, ne2: first.ne2 }, ...c.blocks.slice(1)] : c.blocks.slice(1);
      else if (first && first.my.length > 1 && !first.ko.length && !first.sents && first.my[0].k === 'h' && same(first.my[0].t, c.my_t)) c.blocks[0] = { ...first, my: first.my.slice(1) };   // 넣은 앞쪽 장(머리말·차례) 첫 제목 = 장 제목
      const enPg = x => [x.pg, x.pdf ? `(PDF ${x.pdf})` : ''].filter(Boolean).join(' '), rng = (a, z) => z && z !== a ? `${a} – ${z}` : a;
      const nt = bl => (bl.nk != null ? `<p class="ord ko-n">※ ${T('ord_ko').replace('{p}', esc(MYD(rng(bl.nk, bl.nk2))))}</p>` : '') + (bl.ne ? `<p class="ord en-n">※ ${T('ord_en').replace('{p}', esc(rng(enPg(bl.ne), bl.ne2 && enPg(bl.ne2))))}</p>` : '');
      const fnl = (n, l) => `<span class="fnl">${l} ${esc(String(n).replace(/^p\d+-(?=\d+$)/, ''))}</span> `;
      // 원서 그림 (content/my-fig/<ID>.json — 운영자 요청 2026-12-23): 그림은 그 제목 바로 아래, 그림 속 글 표는 그 묶음 바로 뒤에 넓게. est = 추정한 글자
      const figOf = o => FIGS.find(f => f.at === o.oi);
      const figH = (f, t) => `<figure class="mfig"><a href="${f.img}" target="_blank" rel="noopener"><img src="${f.img}" width="${f.w}" height="${f.h}" loading="lazy" alt="${esc(t)}"></a><figcaption>${T('fig_zoom')}</figcaption></figure>`;
      const figC = x => { const o = typeof x === 'string' ? { t: x } : x; return `${o.l ? `${T(o.l)} — ` : ''}${o.est ? `<span class="est">${esc(o.t)}*</span>` : esc(o.t)}`; };
      const figA = x => `${x.cs ? ` colspan="${x.cs}" class="cn"` : ''}${x.rs ? ` rowspan="${x.rs}"` : ''}`;
      const figT = (f, t) => `<section class="mfig-t" aria-label="${T('fig_text')}"><p class="mfig-h">${esc(t)} — ${T('fig_text')}</p><div class="mfig-s" tabindex="0" role="group" aria-label="${T('fig_text')}"><table><thead><tr>${f.head.map(x => `<th scope="col">${figC(x)}${x.est ? `<br><small>(${T('fig_est')})</small>` : ''}</th>`).join('')}</tr></thead><tbody>${f.rows.map(r => `<tr>${r.map(x => `<td${figA(x)}>${figC(x)}</td>`).join('')}</tr>`).join('')}${(f.foot || []).map(r => `<tr>${r.map(x => `<td colspan="${f.head.length}" class="cn">${figC(x)}</td>`).join('')}</tr>`).join('')}</tbody></table></div>${f.est ? `<p class="mfig-n">${T('fig_est_note')}<br><span lang="ko">${esc(UI.fig_est_note.ko)}</span></p>` : ''}</section>`;
      const blocks = c.blocks.map((bl, bi) => {
        if (bl.tr) {   // 미얀마어와 짝이 없는 한국어·영어 (운영자 지침 2026-12-23)
          const onlyFn = (bl.items || []).every(x => x.fn) && bl.en.every(x => x.fn);
          const k = (bl.items || []).length ? `<div class="ko" lang="ko">${bl.items.map(x => x.h ? `<p class="kh3"${kAt(x.k)}>${brT(x.t)}</p>` : x.fn ? `<p class="fn"${kAt(x.k)}>${fnl(x.fn, '각주')}${brT(x.t)}</p>` : brP(x.t, x.k)).join('')}</div>` : '';
          const e = bl.en.length ? `<div class="en" lang="en">${bl.en.map(x => `<p${x.h ? ' class="eh"' : x.fn ? ' class="fn"' : ''}>${x.fn ? fnl(x.fn, 'Note') : ''}${brT(x.t)}</p>`).join('')}</div>` : (en && k ? '<div class="en"></div>' : '');
          rowsOf(i, bi, 1, k); rowsOf(i, bi, 2, e);
          return `${nt(bl)}${bl.sec && !(bl.items[0] && bl.items[0].h && same(noMark(bl.items[0].t), bl.sec)) ? `<h2 class="tr-sec" lang="ko">${esc(bl.sec)}</h2>` : ''}<div class="blk tr tr-${k ? 'ko' : 'en'}${k && bl.en.length ? ' tr-both' : ''}"${curPg ? ` data-pg="${esc(curPg)}"` : ''}><div class="my">${c.only || bl.lab === '' ? '' : `<p class="tr-l">${T(onlyFn ? 'tr_note' : 'tr_none')}</p>`}</div>${k}${e}</div>`;
        }
        const pgs = bl.my.map(o => o.pg).filter(Boolean);
        let mark = '';
        if (pgs.length && pgs[0] !== lastPg) { mark = `<span class="opg">${T('orig_page', '§').replace('§', esc(pgMy(pgs[0])))}</span>`; }
        { let lp = lastPg; bl.my.forEach((o, j) => { if (o.pg && o.pg !== lp) RT.pg.push([lp = o.pg, i, bi, j]); }); }
        if (pgs.length) { lastPg = pgs[pgs.length - 1]; curPg = pgMy(pgs[0]) + (lastPg !== pgs[0] ? '–' + MYD((lastPg.match(/(\d+|\([^)]*\))$/) || [lastPg])[0]) : ''); }
        bl.my.filter(o => o.k === 'h').forEach((o, j) => RT.h.push([i, bi, j, o.t.replace(/\s+/g, ' ').trim(), j ? '' : (k => k.length <= 60 ? k : '')(noMark(bl.ko.length === 1 ? bl.ko[0] : '').replace(/\s+/g, ' ').trim())]));
        const figs = [];
        const myH = bl.my.map(o => {
          if (o.k === 'h') { const f = figOf(o); if (f) figs.push([f, o.t]); return `<h3 class="mh">${br(o.t)}</h3>${f ? figH(f, o.t) : ''}`; }
          if (o.k === 'sep') return `<p class="sep" aria-hidden="true">${esc(o.t)}</p>`;
          const cl = o.fn ? 'fn' : (o.k === 'pv' || o.k === 'v') ? 'pv' : o.k === 'toc' ? 'tl' : o.k === 'pq' ? 'pq' : '';
          return `<p${cl ? ` class="${cl}"` : ''}>${o.fn ? `<span class="fnl">${T('footnote')}</span> ` : ''}${br(o.t)}</p>`;
        }).join('');
        const koH = bl.ko.length ? `<div class="ko" lang="ko">${bl.ko.map((t, j) => brP(t, bl.kk[j])).join('')}</div>` : '';
        const enH = en ? (bl.en.length ? `<div class="en" lang="en">${bl.en.map(o => o.h ? `<p class="eh">${brT(o.t)}</p>` : `<p>${brT(o.t)}</p>`).join('')}</div>` : (bl.ko.length ? '<div class="en"></div>' : '')) : '';
        const extra = bl.my.filter(o => o.k === 'sep' || (o.fn && !(bl.fnc && bl.fnc.has(o.oi)))).map(o => o.k === 'sep' ? `<p class="sep" aria-hidden="true">${esc(o.t)}</p>` : `<p class="fn"><span class="fnl">${T('footnote')}</span> ${br(o.t)}</p>`).join('');
        const sH = bl.sents ? `<div class="sents">${mark}${bl.sents.map(([m, k, h, e, ks]) => { const eh = e ? `<p class="se" lang="en">${brT(e)}</p>` : ''; return h ? `<div class="srow sh"><h3 class="mh">${br(m)}</h3>${figs.filter(x => same(x[1], m)).map(x => figH(...x)).join('')}${k ? `<p class="sk" lang="ko"${kAt(ks)}>${brT(k)}</p>` : ''}${eh}</div>` : `<div class="srow${m ? '' : ' nomy'}">${m ? `<p class="sm">${br(m)}</p>` : ''}${k ? `<p class="sk" lang="ko"${kAt(ks)}>${brT(k)}</p>` : ''}${eh}</div>`; }).join('')}${extra}</div>` : '';
        rowsOf(i, bi, 0, myH); rowsOf(i, bi, 1, koH); rowsOf(i, bi, 2, enH);
        return `${nt(bl)}<div class="blk${bl.ko.length ? '' : ' solo'}${bl.sents ? ' has-s' : ''}"${curPg ? ` data-pg="${esc(curPg)}"` : ''}><div class="my">${mark}${myH}</div>${koH}${enH}${sH}</div>${figs.map(x => figT(...x)).join('')}`;
      }).join('\n');
      const nav = `<nav class="chnav" aria-label="${T('contents')}">${i > 0 ? `<a href="/my/read/${id}/${i}/" rel="prev">‹ ${T('prev')}</a>` : '<span></span>'}<a href="/my/book/${id}/">${T('contents')}</a>${i < n - 1 ? `<a href="/my/read/${id}/${i + 2}/" rel="next">${T('next')} ›</a>` : `<span class="muted">${T('end_of_book')}</span>`}</nav>`;
      const mau = (MYAU[id] || []).find(x => x.n === i + 1); if (mau) pages[`my/data/${id}.mau-${i + 1}.json`] = JSON.stringify(mau.ps);
      pages[`my/read/${id}/${i + 1}/index.html`] = layout({ title: `${chT(c)} · ${par.title}`, cls: 'reader', lr: { k: `book-${id}`, c: UI.books.my, t: par.title, ko: b.title, s: chT(c), p: `${MYD(i + 1)} / ${MYD(chapters.length)}` }, body: `<div class="rbar"><div class="wrap">
<a class="rb-book" href="/my/book/${id}/">${esc(par.title)}</a>
<span class="rb-tools" id="rdBar" data-id="${id}"${AUDIO[id] ? ` data-au="/data/audio/${id}.json"` : ''}${mau ? ` data-mau="${esc(JSON.stringify(MYAU[id].map(x => [x.n, x.url])))}"` : ''}><button type="button" data-rp="toc" aria-expanded="false">☰ <span>${T('contents')}</span></button><button type="button" data-rp="find" aria-expanded="false" aria-label="${T('rd_find')}">🔍 <span>${T('search_btn')}</span></button><button type="button" data-rp="set" aria-expanded="false" aria-label="${T('rd_set')}">က<span style="font-size:1.25em">က</span></button>${mau ? `<button type="button" class="rb-mau" aria-pressed="false" aria-label="${T('rd_my')}">🔊 <span>${T('rd_my_s')}</span></button>` : ''}<button type="button" class="rb-say" aria-pressed="false" aria-label="${T('rd_say')}">🔊${mau ? ' <span lang="ko">한</span>' : ''}</button><button type="button" class="rb-full" aria-pressed="false" aria-label="${T('rd_full')}">⛶</button>${AUDIO[id] ? `<button type="button" data-rp="au" aria-expanded="false" aria-label="${T('rd_au')}">🎧</button>` : ''}
<span class="vmode" role="group" aria-label="${T('view_mode')}"><button type="button" data-vm="para" aria-pressed="true">${T('by_para')}</button><button type="button" data-vm="sent" aria-pressed="false">${T('by_sent')}</button></span>
<button type="button" id="bmBtn" class="rb-bm" aria-pressed="false" aria-label="${T('bm_lab')}">🔖 <span>${T('bm_do')}</span></button>
<label class="kot"><input type="checkbox" id="showKo" checked> ${T('show_ko')}</label>${en ? `<label class="kot"><input type="checkbox" id="showEn" checked> ${T('show_en')}</label>` : ''}</span>
</div></div>
<article class="wrap chap${en && !c.only ? ' has-en' : ''}${c.only ? ' only' : ''}">
<h1 class="ch-t"><span class="chn">${MYD(i + 1)}</span> ${esc(chT(c))}${c.ko_t ? `<small lang="ko">${esc(c.ko_t.trim())}</small>` : ''}</h1>
${c.only ? '' : `<div class="cols-head" aria-hidden="true"><span>${T('myanmar_original')}</span><span class="kh">${T('korean_translation')}</span>${en ? `<span class="eh2">${T('english_version')}</span>` : ''}</div>`}
${blocks}
${nav}
</article>` });
    });
    pages[`my/data/${id}.toc.json`] = JSON.stringify(RT);
    pages[`my/data/${id}.text.json`] = JSON.stringify(RX);
    const dv = crypto.createHash('md5').update(pages[`my/data/${id}.toc.json`] + pages[`my/data/${id}.text.json`]).digest('hex').slice(0, 8);   // 본문이 바뀌면 새로 받게
    if (AUDIO[id]) {   // 오디오북 따라가기: 한국어 문단 → 몇째 장 [문단 열쇠: 장 순번] (my.js 가 다른 장으로 넘어갈 때 씀)
      const K = {}; chapters.forEach((c, i) => { for (const m of pages[`my/read/${id}/${i + 1}/index.html`].matchAll(/ data-k="([^"]*)"/g)) for (const k of m[1].split(' ')) if (!(k in K)) K[k] = i; });
      pages[`my/data/${id}.au.json`] = JSON.stringify(K);
    }
    chapters.forEach((c, i) => { const p = `my/read/${id}/${i + 1}/index.html`; pages[p] = pages[p].replace('id="rdBar"', `id="rdBar" data-v="${dv}"`); });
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
    pages['my/data/en.json'] = JSON.stringify(ix.en);   // 책 안 찾기에서 영어 불교 용어 → 빠알리어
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
