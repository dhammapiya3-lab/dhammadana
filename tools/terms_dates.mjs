// 불교 용어 사전 — 용어마다 '설명이 실제로 바뀐 날' (운영자 요청, 2026-12-26)
// content/terms-dates.json {용어 id: [날짜(한국), 설명 지문]} — **손으로 고치지 않음, terms.json 을 고치는 작업에서도 건드리지 않음.**
//   main 에 content/terms.json 이 올라오면 .github/workflows/terms-dates.yml 이 이 도구를 돌려 바뀐 용어만 날짜를 새로 적음.
//   그 전에 만든 빌드(미리보기 등)에서는 terms_data.mjs 가 지문이 다른 용어의 날짜를 '오늘'로 보임(dateOf).
// 설명으로 치는 것은 아래 DESC 뿐 — 책 속 표기·횟수·권수·원서 낱말·함께 보기·표제어만 바뀐 때는 날짜가 그대로.
// 쓰는 법: node tools/terms_dates.mjs            지금 terms.json 과 견주어 바뀐 용어의 날짜를 적음
//          node tools/terms_dates.mjs --history  git 기록 전체에서 처음부터 다시 만듦(얕은 받기가 아니어야 함)
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
export const DESC = ['pali', 'orig', 'gl', 'easy', 'word', 'basis', 'bk', 'pvn', 'more', 'more_src', 'more_ref', 'ref', 'img'];
const empty = v => v == null || v === '' || (Array.isArray(v) && !v.some(x => !empty(x))) || (typeof v === 'object' && !Array.isArray(v) && !Object.keys(v).length);
// 빈 값·빈칸 차이·열쇠 차례는 무시
const norm = v => typeof v === 'string' ? v.normalize('NFC').replace(/\s+/g, ' ').trim() : Array.isArray(v) ? v.map(norm)
  : v && typeof v === 'object' ? Object.fromEntries(Object.keys(v).sort().filter(k => !empty(v[k])).map(k => [k, norm(v[k])])) : v;
export const descHash = e => crypto.createHash('md5').update(JSON.stringify(DESC.filter(k => !empty(e[k])).map(k => [k, norm(e[k])]))).digest('hex').slice(0, 10);
export const kstDay = d => new Date(new Date(d).getTime() + 9 * 3600e3).toISOString().slice(0, 10);
export const dateOf = (D, e, today) => { const x = D[e.id]; return x && x[1] === descHash(e) ? x[0] : today; };
export const readDates = f => fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : {};
// 앞 기록 D + 새 목록 L → 새 기록. id 만 바뀐 용어(같은 설명)는 앞 날짜를 이어 감
export function step(D, L, day) {
  const now = new Set(L.map(e => e.id)), gone = new Map();
  for (const [id, x] of Object.entries(D)) if (!now.has(id)) gone.set(x[1], x[0]);
  const N = {};
  for (const e of L) { const h = descHash(e), x = D[e.id]; N[e.id] = x && x[1] === h ? x : [!x && gone.get(h) || day, h]; }
  return N;
}
const write = (f, D) => fs.writeFileSync(f, '{\n' + Object.keys(D).sort().map(k => JSON.stringify(k) + ':' + JSON.stringify(D[k])).join(',\n') + '\n}\n');

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url))), T = 'content/terms.json', F = path.join(ROOT, 'content/terms-dates.json');
  const git = (...a) => execFileSync('git', a, { cwd: ROOT, encoding: 'utf8', maxBuffer: 1 << 28 });
  const list = s => { const t = JSON.parse(s); return Array.isArray(t) ? t : t.entries || []; };
  const L = list(fs.readFileSync(path.join(ROOT, T), 'utf8'));
  let D = readDates(F), old = D;
  if (process.argv.includes('--history')) {
    if (git('rev-parse', '--is-shallow-repository').trim() === 'true') throw new Error('git 기록이 얕게 받아져 있습니다 — git fetch --unshallow 먼저');
    D = {};
    for (const l of git('log', '--first-parent', '--reverse', '--format=%H %cI', '--', T).trim().split('\n')) {
      const [h, d] = l.split(' '), before = D; let V; try { V = list(git('show', `${h}:${T}`)); } catch (e) { console.warn('건너뜀', h.slice(0, 8), e.message.slice(0, 80)); continue; }
      D = step(before, V, kstDay(d));
      console.log(h.slice(0, 8), kstDay(d), V.length, '바뀜', V.filter(e => !before[e.id] || before[e.id][1] !== D[e.id][1]).length);
    }
  }
  // 아직 커밋하지 않은 고침이면 오늘, 아니면 terms.json 을 마지막으로 고친 커밋의 날
  const dirty = git('status', '--porcelain', '--', T).trim();
  D = step(D, L, kstDay(dirty ? Date.now() : git('log', '-1', '--format=%cI', '--', T).trim() || Date.now()));
  const ch = L.filter(e => !old[e.id] || old[e.id].join() !== D[e.id].join()).length;
  write(F, D); console.log(`[용어 사전] 설명이 바뀐 날: 용어 ${L.length}개, 새로 적음 ${ch}개`);
}
