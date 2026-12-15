// 불교 용어 사전 (운영자 요청, 2026-12-07 — 2026-12-14 운영자 결정: 2,000어가 되면 공개)
// content/terms.json(항목 배열 — 만드는 법·모양은 docs/guides/terms.md) → 빌드가 부름:
//   dist/terms/idx.json  찾기·표시용 가벼운 목록 [항목마다 {i,id,hd,ko,pali,say,kind,orig,forms,fl,prev,pub,n,nb}]
//   dist/terms/e/<i>.json 항목 하나 전부(설명 카드를 열 때만 받음)
// 화면은 public/assets/terms.js (처음 쓸 때만 받음). MCP 는 tools/mcp_data.mjs 가 같은 content/terms.json 을 그대로 씀.
import fs from 'node:fs';
import path from 'node:path';
export function termsList(C) {
  const f = C('terms.json'); if (!fs.existsSync(f)) return [];
  const t = JSON.parse(fs.readFileSync(f, 'utf8')); return Array.isArray(t) ? t : t.entries || [];
}
export function writeTermsData({ OUT, C }) {
  const L = termsList(C); if (!L.length) return { n: 0, v: '' };
  const dir = path.join(OUT, 'terms'), ed = path.join(dir, 'e'); fs.mkdirSync(ed, { recursive: true });
  const idx = L.map((e, i) => {
    const o = { i, id: e.id, hd: e.hd || e.ko, ko: e.ko, pali: e.pali, say: e.say, forms: e.forms || [] };
    for (const k of ['kind', 'orig', 'prev', 'pub', 'n', 'nb']) if (e[k] != null && !(Array.isArray(e[k]) && !e[k].length)) o[k] = e[k];
    if (e.fl && Object.keys(e.fl).length) o.fl = e.fl;
    fs.writeFileSync(path.join(ed, i + '.json'), JSON.stringify({ ...e, i }));
    return o;
  });
  const s = JSON.stringify(idx); fs.writeFileSync(path.join(dir, 'idx.json'), s);
  let h = 0; for (let k = 0; k < s.length; k++) h = (h * 31 + s.charCodeAt(k)) >>> 0;   // 판 표시 — 자료가 바뀌면 기기에 저장된 옛 목록을 버림
  return { n: L.length, v: h.toString(36), idx };
}
