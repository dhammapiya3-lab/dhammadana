// 불교 용어 사전 (운영자 요청, 2026-12-07 — 2026-12-14 운영자 결정: 2,000어가 되면 공개)
// content/terms.json(항목 배열 — 만드는 법·모양은 docs/guides/terms.md) → 빌드가 부름:
//   dist/terms/idx.json  찾기·표시용 가벼운 목록 [항목마다 {i,id,hd,ko,pali,say,kind,orig,forms,fl,prev,pub,n,nb,gl,alt,pv,en,my}]
//   dist/terms/e/<i>.json 항목 하나 전부(설명 카드를 열 때만 받음)
//   dist/terms/txt.json  설명 글 찾기용 [항목 순서대로 '쉬운 설명·낱말 풀이·더 자세히' 글] — 찾기 칸에 글을 넣을 때만 받음 (운영자 요청 2026-12-17)
// 화면은 public/assets/terms.js (처음 쓸 때만 받음). MCP 는 tools/mcp_data.mjs 가 같은 content/terms.json 을 그대로 씀.
import fs from 'node:fs';
import path from 'node:path';
import { paliKo } from '../public/assets/aiprompt.js';
import { readDates, dateOf, kstDay } from './terms_dates.mjs';
// 빠알리 낱말(표제·다른 빠알리 표기·다른 점 칸의 말)마다 음역 규칙(aiprompt.js paliKo)대로 만든 한글 소리 — 찾기에만 씀
// (운영자 요청 2026-12-19 '나라까라고 찾아도 찾을 수 있어야지' — 화면 찾기·MCP 모두)
export function skOf(e) {
  const have = new Set([e.say, e.ko, e.hd, ...(e.forms || []), ...(e.tlf || [])].filter(Boolean).map(x => x.replace(/\s/g, '')));
  const sk = new Set();
  for (const w of [e.pali, ...(e.pv || []), ...Object.keys(e.pvn || {})]) {
    if (!w || !/[a-zāīūṃṁṅñṭḍṇḷ]/i.test(w)) continue;
    let k = ''; try { k = paliKo(w.toLowerCase()); } catch { }
    if (k && /[가-힣]/.test(k) && !have.has(k.replace(/\s/g, ''))) sk.add(k);
  }
  // '찟따'를 책들처럼 '찓따'로 쳐도 찾히게 (운영자 요청 2026-12-26 — 화면에는 안 보이는 찾기 말)
  for (const x of [e.say, e.ko, e.hd, ...(e.forms || []), ...sk]) {
    if (!x || !x.includes('찟따')) continue;
    const y = x.replace(/찟따/g, '찓따');
    if (!have.has(y.replace(/\s/g, ''))) sk.add(y);
  }
  return [...sk];
}
export function termsList(C) {
  const f = C('terms.json'); if (!fs.existsSync(f)) return [];
  const t = JSON.parse(fs.readFileSync(f, 'utf8')); return Array.isArray(t) ? t : t.entries || [];
}
export function writeTermsData({ OUT, C }) {
  const L = termsList(C); if (!L.length) return { n: 0, v: '' };
  const dir = path.join(OUT, 'terms'), ed = path.join(dir, 'e'); fs.mkdirSync(ed, { recursive: true });
  // 글 속 용어 찾기에서 뺄 '뒤 글자' (운영자 요청 2026-12-20 — '바구니'가 '바구'(bhagu)로 잡히던 것): content/terms-notnext.json
  // {표기: [바로 뒤에 오면 용어로 잡지 않을 글, …]} — 손으로 고치는 파일(terms.json 과 달리 덮어쓰지 않음). 찾는 도구 tools/terms_notnext.py.
  const NN = fs.existsSync(C('terms-notnext.json')) ? JSON.parse(fs.readFileSync(C('terms-notnext.json'), 'utf8')) : {};
  // {용어 id: [표기…]} — 겹쳐서 책 속 표기에서 뺀 표기를 찾기에만 넣음 (운영자 요청 2026-12-21, 지침 — docs/guides/terms.md)
  // {용어 id: {n, b}} — 그림책 사이트에도 나오는 용어 (tools/terms_storybooks.py 가 만듦, 운영자 결정 2026-12-21: 카드에 '나옴'만, 횟수는 아직 안 보임)
  const SB = fs.existsSync(C('terms-sb.json')) ? JSON.parse(fs.readFileSync(C('terms-sb.json'), 'utf8')) : {};
  const SO = fs.existsSync(C('terms-searchonly.json')) ? JSON.parse(fs.readFileSync(C('terms-searchonly.json'), 'utf8')) : {};
  const ids = new Set(L.map(e => e.id)); for (const k of Object.keys(SO)) if (!k.startsWith('_') && !ids.has(k)) console.warn(`[용어 사전] terms-searchonly.json: '${k}' 는 없는 용어 id`);
  const own = new Map(); L.forEach((e, i) => { for (const f of [...(e.forms || []), String(e.ko || '').split(' · ')[0]]) if (f && !own.has(f)) own.set(f, i); });
  const nnOf = new Map(); for (const [f, a] of Object.entries(NN)) { if (f.startsWith('_')) continue; const i = own.get(f); if (i == null) { console.warn(`[용어 사전] terms-notnext.json: '${f}' 는 어느 용어의 표기도 아님`); continue; } (nnOf.get(i) || nnOf.set(i, {}).get(i))[f] = a; }
  // 용어마다 설명이 마지막으로 바뀐 날(upd) — content/terms-dates.json, 아직 적히지 않은 고침은 오늘 (운영자 요청 2026-12-26, tools/terms_dates.mjs)
  const DT = readDates(C('terms-dates.json')), today = kstDay(Date.now());
  const idx = L.map((e, i) => {
    const o = { i, id: e.id, hd: e.hd || e.ko, ko: e.ko, pali: e.pali, say: e.say, forms: e.forms || [] };
    if (nnOf.has(i)) o.nn = nnOf.get(i);
    if (Array.isArray(SO[e.id]) && SO[e.id].length) o.sx = SO[e.id];
    for (const k of ['kind', 'orig', 'prev', 'pub', 'n', 'nb', 'gl', 'alt', 'pv', 'tlf']) if (e[k] != null && !(Array.isArray(e[k]) && !e[k].length)) o[k] = e[k];
    if (e.fl && Object.keys(e.fl).length) o.fl = e.fl;
    const sk = skOf(e); if (sk.length) o.sk = sk;
    // 원서 대조 책의 영어·미얀마어 낱말(oeq)을 찾기·목록용으로 모음 (운영자 요청 2026-12-16 — 영어로·미얀마어로 찾기).
    // 영어 칸의 빠알리어(원서에 그대로 쓴 것)는 영어 목록에 넣지 않음 — 영어와 빠알리어가 섞이지 않게.
    if (e.oeq && e.oeq.length) {
      const en = new Map(), my = new Map();
      for (const [, E, M] of e.oeq) {
        for (const x of E || []) if (!x[2]) en.set(x[0], (en.get(x[0]) || 0) + x[1]);
        for (const x of M || []) { const k = x[0], v = my.get(k) || [k, 0, x[2] && x[3] ? x[3] : '']; v[1] += x[1]; my.set(k, v); }
      }
      if (en.size) o.en = [...en].sort((a, b) => b[1] - a[1]);
      if (my.size) o.my = [...my.values()].sort((a, b) => b[1] - a[1]).map(v => v[2] ? v : v.slice(0, 2));
    }
    // 원작 영어 그림책(Dharma Storybooks)의 번역어(sbe) — 영어로 찾기에도 넣음 (운영자 요청 2026-12-21)
    if (e.sbe && e.sbe.length) { const en = new Map(o.en || []); for (const w of e.sbe) if (!en.has(w)) en.set(w, 0); o.en = [...en]; }
    // 미얀마 글자로 적은 빠알리 표기(mp) — 미얀마어로 찾기에 넣음, 횟수 없음 (운영자 요청 2026-12-19)
    if (e.mp && e.mp.length) o.mp = e.mp.map(x => Array.isArray(x) ? x[0] : x);
    fs.writeFileSync(path.join(ed, i + '.json'), JSON.stringify({ ...e, i, upd: dateOf(DT, e, today), ...(SB[e.id] ? { sb: 1 } : {}) }));
    return o;
  });
  const s = JSON.stringify(idx); fs.writeFileSync(path.join(dir, 'idx.json'), s);
  fs.writeFileSync(path.join(dir, 'txt.json'), JSON.stringify(L.map(e => [e.gl, e.easy, e.word, ...(e.more || []).map(m => typeof m === 'string' ? m : '')].filter(Boolean).join('\n'))));
  let h = 0; for (let k = 0; k < s.length; k++) h = (h * 31 + s.charCodeAt(k)) >>> 0;   // 판 표시 — 자료가 바뀌면 기기에 저장된 옛 목록을 버림
  return { n: L.length, v: h.toString(36), idx };
}
