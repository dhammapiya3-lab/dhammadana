// 용어 사전(content/terms.json) 설명 글 속 빠알리 음역 검사
// 쓰는 법: node tools/terms_translit_check.mjs [--all]
//
// 무엇을 찾나: 쉬운 설명(easy)·낱말 풀이(word)·표제어 풀이(gl)·더 자세히(more)·기준 문헌 번역(basis t)에
// 한글로 적은 빠알리 말이 음역 규칙(public/assets/aiprompt.js paliKo — 사이트 AI 번역·듣기와 같은 규칙)과
// 받침·된소리·거센소리만 다른 곳. 예: '니삿기야' → 규칙대로는 '닛삭기야'(nissaggiya).
// 책(content/texts)에 그대로 나오는 표기는 책 표기이므로 건너뜀(--all 이면 함께 보임).
// 결과는 '확인할 곳' — 같은 소리의 우리말 낱말(나타난·말한다 등)도 걸릴 수 있으니 문맥을 보고 정한다.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
import { paliKo } from '../public/assets/aiprompt.js';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const ALL = process.argv.includes('--all');
const raw = JSON.parse(fs.readFileSync(path.join(root, 'content/terms.json'), 'utf8'));
const E = Array.isArray(raw) ? raw : raw.entries;

const LAT = /[a-zA-ZāīūṃṁṅñṭḍṇḷĀĪŪṂṀṄÑṬḌṆḶ]{3,}/g;
const HAN = /[가-힣]+/g;
const CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ';
const LAX = { 'ㄲ': 'ㄱ', 'ㅋ': 'ㄱ', 'ㄸ': 'ㄷ', 'ㅌ': 'ㄷ', 'ㅃ': 'ㅂ', 'ㅍ': 'ㅂ', 'ㅉ': 'ㅈ', 'ㅊ': 'ㅈ', 'ㅆ': 'ㅅ' };
// 받침을 빼고 초성을 예사소리로 — 받침·된소리만 다른 표기는 같은 열쇠가 됨
const skel = s => [...s].map(ch => {
  const c = ch.charCodeAt(0) - 0xAC00;
  if (c < 0 || c >= 11172) return ch;
  const ch0 = CHO[Math.floor(c / 588)];
  return (LAX[ch0] || ch0) + ((c % 588) / 28 | 0);
}).join('|');
const PART = '은 는 이 가 을 를 의 에 와 과 로 으로 도 만 에서 에게 처럼 라고 이라고 란 이란 라는 이라는 입니다 이다 였다 이었다 께서 께 이며 며 나 이나 까지 부터 보다 에는 에도 와의 과의 으로서 로서 로부터 들 들이 들은 들의 들을'
  .split(' ').sort((a, b) => b.length - a.length);

// 1) 빠알리 낱말 → 규칙 음역
const words = new Set();
for (const e of E) {
  for (const s of [e.id, e.pali, e.word, ...(e.basis || []).map(b => b.pi)]) (String(s || '').match(LAT) || []).forEach(w => words.add(w.toLowerCase()));
}
const R = new Map();
for (const w of words) {
  let k = '';
  try { k = paliKo(w) || ''; } catch (e) { continue; }
  for (const t of k.split(/\s+/)) if (t.length >= 3 && /^[가-힣]+$/.test(t)) {
    const sk = skel(t);
    if (!R.has(sk)) R.set(sk, new Set());
    R.get(sk).add(t);
  }
}
// 2) 책에 나오는 한글 낱말
const books = new Set();
for (const f of fs.readdirSync(path.join(root, 'content/texts'))) {
  if (!f.endsWith('.json')) continue;
  const body = JSON.parse(fs.readFileSync(path.join(root, 'content/texts', f), 'utf8')).body || '';
  (body.match(HAN) || []).forEach(w => books.add(w));
}
// 3) 설명 글 훑기
const hits = new Map();
for (const e of E) {
  const parts = [['easy', e.easy], ['word', e.word], ['gl', e.gl], ...(e.more || []).map(m => ['more', m]), ...(e.basis || []).map(b => ['basis', b.t])];
  for (const [f, s] of parts) {
    if (typeof s !== 'string') continue;
    for (const run of s.match(HAN) || []) {
      const cands = new Set([run]);
      for (const p of PART) if (run.endsWith(p) && run.length - p.length >= 3) cands.add(run.slice(0, -p.length));
      for (const sub of cands) {
        if (sub.length < 3) continue;
        const set = R.get(skel(sub));
        if (!set || set.has(sub)) continue;
        if ([...set].some(k => k.slice(0, -1) === sub.slice(0, -1))) continue; // 끝 음절 받침만 다름(-ṃ 등)
        const inBook = books.has(sub);
        if (inBook && !ALL) continue;
        const key = sub + '\t' + [...set].join('/');
        if (!hits.has(key)) hits.set(key, { inBook, at: [] });
        const i = s.indexOf(sub);
        hits.get(key).at.push(`${e.id} ${f}: …${s.slice(Math.max(0, i - 20), i + sub.length + 20)}…`);
      }
    }
  }
}
const rows = [...hits.entries()].sort((a, b) => b[1].at.length - a[1].at.length);
for (const [k, v] of rows) {
  const [sub, rule] = k.split('\t');
  console.log(`${sub} → 규칙 음역 ${rule} · ${v.at.length}곳${v.inBook ? ' (책 표기)' : ''}\n  ${v.at.slice(0, 3).join('\n  ')}`);
}
console.log(`\n확인할 곳 ${rows.length}가지${ALL ? '' : ' (책에 나오는 표기는 뺌 — --all 로 함께 보기)'}`);
