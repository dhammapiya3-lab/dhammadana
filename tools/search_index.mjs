// 사이트 전체 검색(/search/)용 본문 찾기 파일 — dist/search/body-N.json (운영자 요청, 2026-12-13 '검색이 느림')
// 전에는 검색할 때 책 본문 파일(texts/*.json, 모두 35MB)을 하나하나 받고, 찾을 때마다 모든 쪽의 글을
// 다시 다듬어(norm) 견주어 휴대폰에서 몇 초씩 걸렸음. 이제 빌드가 한 번에:
//   - 쪽마다 검색 결과에 보일 글(t — app.js plainT, 빈칸 하나로)과, 견줄 글을 만들 때 norm 이 꼭 필요한지(빠알리 부호 등 — 아니면 소문자로만)
//   - 차례 쪽 표시, 사이트 안내(p_site·fn_site), 색인 표 낱말
// 을 만들어 둠. 글 다듬기 규칙은 app.js 의 norm·unB·plainT·paras·siteNoteList 를 그대로 불러 씀 — 따로 고칠 것 없음.
// 행 모양: p = [[쪽 순번, 쪽 이름, t, 표시(1 = 차례 쪽, 2 = norm 필요)]], sn = [[쪽 순번, 쪽 이름, 안내 글]], ix = {n: 색인 쪽 순번, r: [[보일 글, 견줄 글]]}
import fs from 'fs';
import path from 'path';
import crypto from 'crypto';

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const app = fs.readFileSync(path.join(root, 'public/assets/app.js'), 'utf8');
const line = re => { const m = app.match(re); if (!m) throw new Error('app.js 에서 찾지 못함: ' + re); return m[0]; };
const normSrc = line(/^const norm = [^\n]*\n[^\n]*$/m);
const fnSrc = name => { const a = app.indexOf('function ' + name + '('); const b = app.indexOf('\n}\n', a); if (a < 0 || b < 0) throw new Error('app.js 에서 찾지 못함: ' + name); return app.slice(a, b + 2); };
const lib = new Function([normSrc, line(/^const unB = .*$/m), line(/^const plainT = .*$/m), line(/^const paras = .*$/m), fnSrc('siteNoteList'),
  'return { norm, plainT, siteNoteList };'].join('\n'))();
export const { norm, plainT, siteNoteList } = lib;

// app.js runSearch 의 isToc 와 같음
const isToc = t => { const ls = String(t || '').split('\n').map(x => x.trim()).filter(Boolean); return /^(차례|목차|contents)$/i.test(ls[0] || '') || (ls.length > 3 && ls.filter(x => /[|·.\s]\s*\d{1,3}$/.test(x)).length / ls.length > 0.5); };

export function writeSearchIndex({ OUT, books }) {
  const out = [];
  for (const b of books) {
    if (!b.manifest || !/^\/texts\//.test(b.manifest)) continue;
    let m; try { m = JSON.parse(fs.readFileSync(path.join(OUT, b.manifest), 'utf8')); } catch (e) { continue; }
    const pgs = (m.pages || []).map((p, i) => ({ ...p, n: i + 1 }));
    const p = [];
    for (const pg of pgs) { if (!pg.text) continue;
      const t = plainT(pg.text).replace(/\s+/g, ' ').trim(); if (!t) continue;
      const nt = norm(t);
      p.push([pg.n, pg.label || '', t, (nt === t.toLowerCase() ? 0 : 2) | (isToc(pg.text) ? 1 : 0)]); }
    const sn = siteNoteList(pgs, m.p_site, m.fn_site).map(h => [h.n, (pgs[h.n - 1] || {}).label || '', h.s]);
    let ix = null;
    if (m.index && m.index.parts && m.index.parts[0]) {
      const n = (m.pages || []).findIndex(q => /\[\[색인\]\]/.test(q.text || '')) + 1;
      ix = { n, r: m.index.parts[0].rows.map(r => [r.slice(0, 4).filter(Boolean).join(' · ').replace(/\s+/g, ' '), r.slice(0, 4).map(c => norm(c)).join('\u0001')]) };
    }
    out.push({ id: b.id, p, ...(sn.length ? { sn } : {}), ...(ix ? { ix } : {}) });
  }
  // Cloudflare Pages 는 25MB 넘는 파일을 올리지 못함 — 약 8MB 씩 나눠 body-0.json, body-1.json … (화면은 모두 한꺼번에 받음)
  fs.mkdirSync(path.join(OUT, 'search'), { recursive: true });
  const parts = [[]]; let size = 0;
  for (const b of out) { const n = Buffer.byteLength(JSON.stringify(b)); if (size && size + n > 8e6) { parts.push([]); size = 0; } parts[parts.length - 1].push(b); size += n; }
  const h = crypto.createHash('sha1');
  parts.forEach((books, i) => { const j = JSON.stringify({ books }); h.update(j); fs.writeFileSync(path.join(OUT, 'search', `body-${i}.json`), j); });
  return { v: h.digest('hex').slice(0, 10), n: parts.length };
}
