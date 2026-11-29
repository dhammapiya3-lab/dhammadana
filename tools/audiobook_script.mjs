// 오디오북용 원고 만들기: content/texts/<ID>.json → tools/out/audiobook/<ID>/
//   node tools/audiobook_script.mjs DL-0015 [--footnotes] [--gloss]
// - 책 본문은 바꾸지 않는다. 소리로 읽을 원고만 따로 만든다.
// - 사이트 '듣기'와 같은 규칙(public/assets/app.js 의 PALI·sayable, 「빨리어 고유명사 음역 규칙」)을 그대로 불러 씀:
//   로마자 빨리어 → 한글 소리(abhiññā → 아빈냐), 한글 바로 뒤 원어 풀이(위빳사나Vipassanā)·한글 뒤 괄호 속 원어 풀이는 한 번만 읽음,
//   한자는 읽지 않음(사성제四聖諦 → 사성제), 각주 번호·쪽 표시·그림은 뺌.
// - 장(목차의 큰 항목)마다 파일 하나: 01_장제목.txt (첫 줄은 장 제목)
// - 바뀐 빨리어 목록(원문 → 소리)을 '빨리어_소리_확인.tsv' 로 남겨 사람이 검토
import fs from 'fs';
import path from 'path';

const [, , ID, ...flags] = process.argv;
if (!ID) { console.error('쓰는 법: node tools/audiobook_script.mjs DL-0015 [--footnotes] [--gloss]'); process.exit(1); }
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const app = fs.readFileSync(path.join(root, 'public/assets/app.js'), 'utf8');
const a = app.indexOf('// 빨리어 로마자 → 한글 소리'), b = app.indexOf('const fnMark');
const unBLine = app.match(/^const unB = .*$/m)[0];
const tocLine = app.match(/^const tocLines = .*$/m)[0];
const block = app.slice(a, b) + '\n' + unBLine + '\n' + tocLine + '\nreturn { PALI, sayable, LEX, langOf, PALI_MARK, citeSay };';
const store = { get: (k, d) => d, set() {} };
const lib = new Function('store', 'window', block)(store, {});
const words = f => new Set(fs.readFileSync(path.join(root, 'public/data', f), 'utf8').split('\n').filter(x => x && x[0] !== '#'));
lib.LEX.pali = words('pali-words.txt'); lib.LEX.en = words('en-words.txt');

const OPT = { pali: true, gloss: flags.includes('--gloss'), en: true, hanja: false, fn: false, sym: false, paren: true, brack: true, enVoice: false };
const t = JSON.parse(fs.readFileSync(path.join(root, 'content/texts', ID + '.json'), 'utf8'));
// 오디오북에서만 바꿔 읽을 곳(책 본문은 그대로): 텍스트 JSON 의 audio_fix [[찾을 글, 바꿀 글], …] — 영어 이름을 한글 소리로, 읽을 수 없는 일본어 제목 빼기 등 (운영자와 상의해 정함)
const origParts = t.body.split(/^===\s*(.*?)\s*===\s*$/m);  // 고치기(audio_fix) 전 글 — 읽기 화면 문단 번호를 알아내는 데 씀
for (const [a, b] of (t.audio_fix || [])) t.body = t.body.split(a).join(b);
// 표 번호 '표 1a'·'5b-1'·'3a/3b' 의 붙은 영어 글자는 로마자 풀이로 빠져 '표 일'만 남았음 → 영어 글자 이름으로 (DL-0034, 2026-11-21)
// 오디오북에서만 정규식으로 바꿀 곳: 텍스트 JSON 의 audio_re [[정규식, 바꿀 글], …] (gm 깃발) — 기호·출전 약어 빼기 등 (DL-0034, 2026-11-21)
//   그림 소리 글(say)에도 똑같이 씀
const AB = { a: '에이', b: '비', c: '씨', d: '디', e: '이', f: '에프', g: '쥐', h: '에이치' };
const RMN = { I: 'Ⅰ', II: 'Ⅱ', III: 'Ⅲ', IV: 'Ⅳ', V: 'Ⅴ', VI: 'Ⅵ', VII: 'Ⅶ', VIII: 'Ⅷ', IX: 'Ⅸ', X: 'Ⅹ' };
const romanFix = s => s.replace(/^((?:## )?)(VIII|VII|VI|IV|IX|V|III|II|I|X)(\.\s|\s-\s)/gm, (m, h, r) => h + RMN[r] + '. ');  // 장 제목의 로마자 장 번호 'IV.' → 'Ⅳ.' (→ '사장.')
const audioFx = s => { for (const [re, to] of (t.audio_re || [])) s = s.replace(new RegExp(re, 'gm'), to);
  return romanFix(s).replace(/(?<![A-Za-z\u00C0-\u024F\d])(\d{1,2})([a-h])(?:-(\d))?(?![A-Za-z\u00C0-\u024F\d])/g, (m, n, l, k) => n + ' ' + AB[l] + (k ? ' 다시 ' + k : '')); };
t.body = audioFx(t.body);
if (t.say) for (const k in t.say) t.say[k] = audioFx(t.say[k]);
for (const c of (t.toc || [])) if (c.title) c.title = romanFix(c.title);
// 오디오북에서만 통째로 뺄 곳: 텍스트 JSON 의 audio_cut [[시작 글, 끝 글], …] — 시작 글부터 끝 글 앞까지 빼되 쪽 표시(=== N쪽 ===)는 남김
//   예: DL-0018 '빠알리어의 발음과 표기'의 부호 설명(소리로는 뜻이 통하지 않음 — 운영자 결정, 2026-11-18)
for (const [a, b] of (t.audio_cut || [])) {
  const i = t.body.indexOf(a), j = i < 0 ? -1 : t.body.indexOf(b, i + a.length);
  if (i < 0 || j < 0) { console.error('audio_cut 를 찾지 못함: ' + a.slice(0, 30)); process.exit(1); }
  t.body = t.body.slice(0, i) + (t.body.slice(i, j).match(/^=== .+? ===$/gm) || []).map(x => x + '\n').join('') + t.body.slice(j);
}
// 빠알리어 한글 표기의 발음 부호(〬 〭 ᷇ ̫ ͌ ″ ᷾ ᷃ ˑ ˔ ˕, 혼자 쓰인 부호 글자)는 소리가 없으므로 원고에서 뺌 — 글꼴 사전(ph)이 있는 책만 (DL-0018, 2026-11-18)
//   빼야 '붓당〬Buddhaṁ' 처럼 한글 뒤에 붙은 로마자 풀이도 다른 책과 같이 빠짐
if (t.ph) t.body = t.body.replace(/[\u302c\u302d\u1dc7\u032b\u034c\u2033\u1dfe\u1dc3\u02d1\u02d4\u02d5\ue900-\ue907]|\u{f0801}/gu, '');
const parts = t.body.split(/^===\s*(.*?)\s*===\s*$/m); // [앞, 이름1, 글1, 이름2, 글2 …]
const pages = []; for (let i = 1; i < parts.length; i += 2) pages.push({ label: parts[i], text: parts[i + 1] || '' });
const top = (t.toc || []).filter(x => !x.sub && !/^\s/.test(x.title)).sort((x, y) => x.page - y.page);
// 너무 긴 장은 오디오북에서만 여러 파일로 나눔: 텍스트 JSON 의 audio_split [[아랫단계 목차 제목, 쪽 순번], …] — 그 쪽 첫머리에서 시작하는 소제목이어야 함 (DL-0034, 2026-11-21)
//   파일 이름·재생 목록 제목은 '장 제목 (2) 소제목', 첫머리에 읽는 제목은 소제목만
for (const [st, sp] of (t.audio_split || [])) {
  const y = (t.toc || []).find(x => x.sub && x.title === st && x.page === sp);
  if (!y) { console.error('audio_split 를 목차에서 찾지 못함: ' + st); process.exit(1); }
  top.push({ ...y, split: true });
}
top.sort((x, y) => x.page - y.page || (x.split ? 1 : 0) - (y.split ? 1 : 0));
{ let par = null, k = 1; for (const c of top) { if (!c.split) { par = c; k = 1; c.disp = c.title; } else { k++; if (k === 2) par.disp = par.title + ' (1)'; c.disp = par.title + ' (' + k + ') ' + c.title; } } }
const BODY_FLAT = t.body.replace(/[\u3400-\u9FFF\uF900-\uFAFF]+/g, '').replace(/\*\*|°°|==|\[\^[^\]]*\]/g, '').replace(/\s+/g, ' ');  // 쪽 끝에서 갈린 낱말을 붙일지 볼 때 씀
const outDir = path.join(root, 'tools/out/audiobook', ID); fs.mkdirSync(outDir, { recursive: true });
for (const f of fs.readdirSync(outDir)) fs.unlinkSync(path.join(outDir, f));

// 따로 쓰인 한자의 한글 소리 (tools/hanja_sound.py — hanja 꾸러미 사전 + 불교 낱말 바로잡기). 먼저 본문의 한자 낱말을 모두 모아 한 번에 소리를 받음
import { spawnSync } from 'child_process';
const HAN_RUN = /[\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF](?:[\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF\s]*[\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF])?/g;
const HAN = new Set();
const HSAY = (() => {
  const all = [...new Set((t.body.replace(/([가-힣])[\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF]+/g, '$1').match(HAN_RUN) || []).map(w => w.replace(/\s+/g, '')))];
  if (!all.length) return {};
  const r = spawnSync('python3', [path.join(root, 'tools/hanja_sound.py')], { input: JSON.stringify(all), encoding: 'utf8' });
  if (r.status) { console.error('한자 소리를 만들지 못했습니다 (pip install hanja):', r.stderr); process.exit(1); }
  return JSON.parse(r.stdout);
})();
const changes = new Map(); // 원문 낱말 → 소리
const LAT = /[A-Za-zÀ-ÖØ-öø-žḀ-ỿ][A-Za-zÀ-ÖØ-öø-žḀ-ỿ'’-]*/g;
const same = (x, y) => x.replace(/[\s·.,()\[\]]/g, '') === y.replace(/[\s·.,()\[\]]/g, '');
let n = 0;
const END = /([.?!…。]|[.?!][”’"」』)\]]*)$|[”’"」』]$/;
const SPK = new Set();  // 말하는 이 표시(소리 글 + 마침표) — 쪽 끝에 홀로 남으면 다음 쪽 글과 이음
// 소리로 듣기에 맞지 않는 장(약어 표·차례·광고 목록)은 원고에서 뺌 (--all 이면 모두 넣음)
const SKIP = /^(빠알리문헌약어|약어|일러두기|차례|목차|찾아보기|색인|참고문헌|활성스님법문집〈소리문고〉)$/;
const skipped = [];
// 책에 인쇄된 철자 → 읽을 때 쓸 바른 철자 (원고에서만 바꿈)
const SPELL = [['michacārā', 'micchācārā']];

// 한글 문장 안의 로마자 풀이 빼기 (운영자 요청, 2026-11-09)
//  - 한글 바로 뒤나 한글 낱말 + 빈칸 뒤에 덧붙인 원어는 뺌: 법 dhamma이며 → 법이며, 붓당 사라낭 갓차아미 Buddhaṃ … → 뺌
//  - 한글이 섞인 괄호 안의 원어도 뺌: (아나가미 Anāgāmi) → (아나가미), [jīva 영혼] → [영혼]
//  - 한글 풀이 없이 그 자리에 원어만 쓰인 낱말(뒤에 조사가 바로 붙음)은 읽음: 1914년 Sacca-Sangaha라는, 출판사인 Sāsana …의
//  - 한글이 없는 문단(예경문·계율 문구 등)은 그대로 읽되, 주소·연도가 든 영어 서지 문단은 읽지 않음
const LC = 'A-Za-zÀ-ÖØ-öø-žḀ-ỿ';
const RUN = new RegExp(`[${LC}][${LC}'’]*(?:[ \\-.:]*[${LC}][${LC}'’]*)*-?`, 'g');
const PART = /(의|인|은|는|을|를|에|에서|한|된|및|와|과|로|으로|이라는|라는|이란)$/;
function stripGloss(s) {
  s = s.replace(/https?:\/\/\S+|www\.\S+|\S+@\S+\.\S+/g, '');
  if (!/[가-힣]/.test(s)) {                                     // 한글 없는 줄: 빨리어 줄이면 읽고, 영어·서지 줄은 뺌
    if (/\d{3,}|《|Vols?\.|ed\.|Society|Press|Publication/.test(s)) return '';
    const ws = s.match(RUN) || [];
    const en = ws.join(' ').split(/[\s\-]+/).filter(w => /^[A-Za-z]+$/.test(w) && lib.langOf(w) === 'E').length;
    const all = ws.join(' ').split(/[\s\-]+/).filter(w => w).length;
    return all && en * 2 >= all ? '' : s;
  }
  // 줄 첫머리에 두 낱말 이상 이어진 원어(계율 문구 등)는 읽음
  const lead = s.match(new RegExp(`^(?:[${LC}][${LC}'’-]*\\s+){1,}[${LC}][${LC}'’-]*`));
  if (lead) return lead[0] + stripGloss(s.slice(lead[0].length)).replace(/^(?=\S)/, ' ');
  // 한글이 든 괄호 안의 원어 빼기
  s = s.replace(/[(\[〔（［][^()\[\]〔〕（）［］]*[)\]〕）］]/g, m => /[가-힣]/.test(m) ? m.replace(RUN, '').replace(/\s*:\s*/, ' ').replace(/([(\[〔（［])\s+/, '$1').replace(/\s+([)\]〕）］])/, '$1') : m);
  s = s.replace(RUN, (m, i, all) => {
    const before = all.slice(0, i), after = all.slice(i + m.length);
    const glued = /^[가-힣]/.test(after);
    if (/[가-힣]$/.test(before)) return '';                       // 한글에 바로 붙음 → 풀이
    const w = before.match(/([가-힣]+)\s+$/);
    if (w) return glued && PART.test(w[1]) ? m : '';              // 한글 + 빈칸 뒤: 조사로 끝난 낱말 뒤 + 조사 붙음일 때만 읽음
    return glued ? m : '';                                        // 혼자 쓰인 원어: 뒤에 조사가 붙어야 읽음
  });
  return s.replace(/[ \t]{2,}/g, ' ').replace(/ ([,.)\]])/g, '$1').replace(/\(\s*\)|\[\s*\]/g, '').trim();
}
// 음성 엔진(MeloTTS)은 뒤에 단위가 없는 숫자를 한 자씩 읽음(145 → 일사오, 10 → 일영) → 한글 소리로 바꿔 씀 (2026-11-10 검수에서 찾음)
const sino = n => { n = String(+n); if (n === '0') return '영'; const D = '영일이삼사오육칠팔구', U = ['', '십', '백', '천']; let out = '';
  const four = s => { let r = ''; s = s.padStart(4, '0'); for (let i = 0; i < 4; i++) { const d = +s[i]; if (!d) continue; r += (d === 1 && i < 3 ? '' : D[d]) + U[3 - i]; } return r; };
  const parts = []; let x = n; while (x.length) { parts.unshift(x.slice(-4)); x = x.slice(0, -4); }
  const BIG = ['', '만', '억', '조']; parts.forEach((p, i) => { const w = four(p); if (w) out += (w === '일' && parts.length - 1 - i === 1 ? '' : w) + BIG[parts.length - 1 - i]; }); return out; };
// 고유어 수(개·명·마리·살·번째 앞): 1~99 → 한/두/세/네 … 스무 …
const NATIVE = n => { n = +n; if (n < 1 || n > 99) return null; const T = ['', '열', '스물', '서른', '마흔', '쉰', '예순', '일흔', '여든', '아흔'], O = ['', '한', '두', '세', '네', '다섯', '여섯', '일곱', '여덟', '아홉'];
  const t = Math.floor(n / 10), o = n % 10; return (o === 0 && t === 2 ? '스무' : T[t]) + O[o]; };
// 모든 아라비아 숫자를 한글 소리로 (음성 엔진이 숫자를 한 자씩 읽는 일이 많음: 2024 → 이영이사, 30일 → 삼영일). 0으로 시작하는 번호는 한 자씩
// 동그라미 번호(① ➀ ❶ …)는 음성 엔진이 소리 없이 건너뛰므로 숫자로 바꿔 읽음 — 줄 첫머리는 '일. …', 글 가운데는 ', 일, …' (운영자 요청, 2026-11-13 — DL-0016)
const CIRC = c => { const u = c.codePointAt(0); return u >= 0x2460 && u <= 0x2473 ? u - 0x245F : u >= 0x2780 && u <= 0x2789 ? u - 0x277F : u >= 0x2776 && u <= 0x277F ? u - 0x2775 : u >= 0x278A && u <= 0x2793 ? u - 0x2789 : 0; };
const circNum = s => s.replace(/(^|\n)\s*([\u2460-\u2473\u2776-\u2793])\s*/g, (m, a, c) => a + CIRC(c) + '. ').replace(/([.,?!:;]?)[,\s]*([\u2460-\u2473\u2776-\u2793])\s*(?=(.{0,2}))/g, (m, p, c, nx) => (p ? p + ' ' : ', ') + CIRC(c) + (!nx || /^[~,.)\]]|^번|^[의과와이가은는을를도](?![가-힣])/.test(nx) ? '' : ', ')).replace(/,(\s*,)+/g, ',').replace(/^, /, '');   // 글 가운데: 앞뒤로 짧게 쉼 ('…그것은, 일, 태어남, 이, 늙음 …'), 바로 뒤에 '번·의' 등이 붙으면 쉬지 않음
const cite = s => lib.citeSay(s);   // 경전 출처 읽기는 app.js citeSay 를 함께 씀 (사이트 '듣기'와 같게)
const ROMAN = { 'Ⅰ': '일장', 'Ⅱ': '이장', 'Ⅲ': '삼장', 'Ⅳ': '사장', 'Ⅴ': '오장', 'Ⅵ': '육장', 'Ⅶ': '칠장', 'Ⅷ': '팔장', 'Ⅸ': '구장', 'Ⅹ': '십장' };  // 장 번호 로마 숫자 'Ⅲ. 자애경' → '삼장. 자애경' (운영자 요청, 2026-11-21) (DL-0001, 2026-11-21)
// ꡔ ꡕ(U+A854·A855, 옛 한글 파일의 책 이름 괄호)는 음성 엔진이 그 안 글자까지 소리 없이 건너뜀 → 『 』, 천 단위 쉼표 '10,000,000' 은 한 수로, '×' 는 '곱하기' (2026-11-29 DL-0043 검수에서 찾음)
const sayNum = s => circNum(s.replace(/\uA854/g, '『').replace(/\uA855/g, '』').replace(/(\d)\s?×\s?(?=\d)/g, '$1 곱하기 ').replace(/\d{1,3}(?:,\d{3})+(?!\d)/g, m => m.replace(/,/g, '')).replace(/(^|\n)([ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ])(?=[.\s]|$)/g, (m, a, r) => a + ROMAN[r] + '.').replace(/\.\./g, '.')).replace(/(\d)\s?:\s?(?=\d)/g, '$1, ').replace(/\d+(?=(\s?)(개(?!월)|명|마리|살|번째|번|가지)?)/g, (d, sp, unit) => {
  if (d.length > 1 && d[0] === '0') return d.split('').map(c => '영일이삼사오육칠팔구'[+c]).join(' ');
  if (unit && unit !== '번' && NATIVE(d)) return NATIVE(d);
  return sino(d); });
top.forEach((c, k) => {
  const from = c.page, to = (top[k + 1] ? top[k + 1].page : pages.length + 1) - 1;
  const paras = [], map = []; let lastHead = false;
  const push = (x, p, s) => { paras.push(x); map.push([p, s]); };
  for (let p = from; p <= to; p++) {
    const txt = (pages[p - 1] || {}).text || '';
    const orig = (origParts[2 * p] || '').split(/\n{2,}/);  // 읽기 화면의 문단 번호 = 빈 줄로 나눈 것 중 비지 않은 것의 순서
    const rIdx = pi => orig.slice(0, pi).filter(x => x.trim()).length;
    let first = true;
    txt.split(/\n{2,}/).forEach((par, pi) => {
      par = par.trim(); if (!par) return;
      if (pi > 0 || !/\S/.test(par)) first = false;
      if (/^!\[/.test(par)) { const src = (par.match(/\]\(([^)\s]+)\)/) || [])[1]; if (t.say && t.say[src]) t.say[src].split('\n').filter(x => x.trim()).forEach(x => push(lib.sayable(x, OPT), p, rIdx(pi))); return; }  // 그림: 소리로 읽을 글(say)이 있으면 그것만
      if (/^\[\^[^\]]+\]:/.test(par)) { if (flags.includes('--footnotes')) push('각주. ' + lib.sayable(par.replace(/^\[\^[^\]]+\]:\s*/, ''), OPT), p, rIdx(pi)); return; }
      if (/^\|/.test(par)) return;                                    // 표
      if (/^\[\[.*\]\]$/.test(par)) return;                           // [[색인]] 같은 자리표
      // 한글과 같은 뜻으로 덧붙인 원어 풀이는 읽지 않음 (운영자 요청, 2026-11-09):
      //   괄호 ( ) [ ] 〔 〕 안에 한글이 없고 빨리어·한자·영어·숫자만 있으면 뺌 → 사성제(四聖諦), 지혜로(abhiññā), 무더기[色蘊]
      //   한글 바로 뒤에 붙은 한자·로마자도 뺌 → 사성제四聖諦, 위빳사나Vipassanā
      //   예경문처럼 빨리어만 따로 쓰였거나, 한글 풀이 없이 빨리어만 쓰인 곳은 한글 소리로 읽음
      // 경전 출처 'DN II 80'·'MN I 37'·'Sn 145'·'SN IV 259, V 56' 은 '디엔 투 팔십'처럼 읽음 — 괄호 속이라 풀이로 빠지던 것 (운영자 요청, 2026-11-13)
      par = cite(par);
      let pre = par, prev;
      do { prev = pre; pre = pre.replace(/\s?[(\[〔（［]([^()\[\]〔〕（）［］가-힣]*)[)\]〕）］]/g, (m, inner) => /[A-Za-zÀ-ÖØ-öø-žḀ-ỿ\u3400-\u9FFF\uF900-\uFAFF]/.test(inner) ? '' : m); } while (pre !== prev);
      pre = pre.replace(/([가-힣])[\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF]+/g, '$1');
      // 한글 뒤에 붙은 한자는 풀이(성문聲聞)라 빼고, 따로 쓰인 한자(《中部》 〈四十大經〉 彌山學人)는 한글 소리로 읽음 (운영자 요청, 2026-11-10)
      // 한글 낱말 바로 뒤 괄호 첫머리의 한자도 풀이 — '색(色, 색깔과 형태)' → '색(색깔과 형태)', '(六境, 여섯 가지 감각대상)'
      pre = pre.replace(/([가-힣)]\s?[(（])\s*[\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF][\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF\s]*(?:[,，·]\s*|(?=[)）]))/g, '$1').replace(/[(（]\s*[)）]/g, '');
      // '세 가지ti 三 귀의처'·'법무애해dhamma paṭisambhidā 法無碍解는' 처럼 한글 + 로마자 풀이 + 빈칸 + 한자도 모두 풀이 — 한자를 빈칸째 뺌 (DL-0018, 2026-11-18)
      pre = pre.replace(/([가-힣][A-Za-zÀ-ÖØ-öø-žḀ-ỿ]+(?:[ -][A-Za-zÀ-ÖØ-öø-žḀ-ỿ]+)*) [\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF]+/g, '$1');
      pre = pre.replace(HAN_RUN, (w, ...a) => { const k = w.replace(/\s+/g, ''), at = a.find(x => typeof x === 'number');
        // 바로 앞 한글 낱말과 소리가 같은 한자는 풀이라 뺌: '(살 殺)'·'무채 無債'·'물거르개수낭 水囊' (DL-0018, 2026-11-18)
        const ctx = (/^[\s(\[]*$/.test(pre.slice(0, at)) ? (paras[paras.length - 1] || '') + ' ' : '') + pre.slice(0, at);  // 쪽이 넘어가며 갈라진 '여의족 / 如意足'은 앞 문단 끝과 비교 (DL-0015, 2026-11-19)
        if (HSAY[k] && new RegExp((HSAY[k].length < 2 ? '(?:^|[^가-힣])' : '') + HSAY[k] + '[\\s(\\[]*$').test(ctx.slice(Math.max(0, ctx.length - HSAY[k].length - 4)))) return '';  // '색[色: …]' 의 [ 도  // 한 글자는 낱말 전체가 같을 때만 ('무상하고 苦이며' 의 苦는 읽음)
        HAN.add(k); return HSAY[k] != null ? HSAY[k] : w; });
      // 책에 잘못 인쇄된 빨리어 철자는 읽을 때만 바른 철자로 (책 본문은 그대로) — 운영자 확인, 2026-11-09
      for (const [bad, good] of SPELL) pre = pre.split(bad).join(good);
      pre = pre.split('\n').filter(l => !(/속표지|판권지/.test(c.title) && !/[가-힣āīūṃṅñṭḍṇḷ]/.test(l))).map(stripGloss).filter(x => x).join('\n');  // 속표지·판권지의 영어 줄은 한글과 같은 내용이라 뺌
      pre = pre.replace(/[＊※]\s*/g, '').replace(/^\*\s+/gm, '').replace(/[‘’“”]/g, '').replace(/(^|\s)\S+\.(?:html?|php|aspx?)\b/g, '$1');  // 따옴표는 소리 내지 않음(조사 앞에 빈칸이 생기지 않게), 줄에 남은 주소 조각 뺌
      if (/판권지/.test(c.title)) pre = pre.split('\n').filter(l => !/주소|전화|팩스|지부|홈페이지|이메일|등록번호|ISBN|값 |^등록[\s/:]|97[89][-─–]?\d{2}/.test(l)).join('\n');  // 등록 번호·ISBN(979-11-…) 줄도 뺌
      // 쪽 번호 목록(부록 '…경(1~17) … 52')은 끝의 수를 '쪽'으로 읽음: '오십이 쪽' (운영자 요청, 2026-11-10)
      //  괄호 속 게송 번호가 앞에 있으면 '일에서 십칠 번 게송, 오십이 쪽' (운영자 요청, 2026-11-10)
      pre = pre.replace(/[ \t]*\((\d+(?:[ \t]*[~∼～-][ \t]*\d+)?)\)[ \t]*…+[ \t]*(\d+(?:[ \t]*,[ \t]*\d+)*)[ \t]*$/gm, ' $1 번 게송, $2 쪽.');
      pre = pre.replace(/[ \t]*…+[ \t]*(\d+(?:[ \t]*,[ \t]*\d+)*)[ \t]*$/gm, ' $1 쪽.');
      // 줄 첫머리의 게송 번호 '(1149) 확고부동하고…'는 번호 뒤에 마침표가 있는 것처럼 잠시 쉬고 읽음: '1149. 확고부동하고' (운영자 요청, 2026-11-10)
      pre = pre.replace(/^\((\d+)\)[ \t]*/gm, '$1. ');
      // 꾸밈 기호(⊙ ☞ • ■ § ❦ ●)는 소리 내지 않음 (❦ 는 잠언 사이 구분 — DL-0005, 2026-11-18) — 음성 엔진이 어차피 건너뛰지만 원고에서도 빼 둠
      pre = pre.replace(/§§([^§]+?)§§[ \t]*/g, (m, x) => { x = x.trim(); if (x) SPK.add(lib.sayable(x, OPT) + '.'); return x ? x + (/[.!?。:：,]$/.test(x) ? ' ' : '. ') : ''; });  // 말하는 이 표시(해설자 1·첫 번째 목소리) 다음에 잠깐 쉼 (운영자 요청, 2026-11-29)
      pre = pre.replace(/[⊙☞•■§❦●]\s*/g, '');  // 판권지는 책 이름·판·사람·펴낸 곳만
      if (!pre.trim()) return;
      const said = lib.sayable(pre, OPT);
      (pre.match(LAT) || []).forEach(w => { const s = lib.PALI(w.replace(/[’'-]/g, '')); if (s && lib.langOf(w) !== 'E') changes.set(w, s); });
      if (!said) return;
      // 쪽이 바뀌며 끊긴 문장은 앞 문단에 이어 붙임 (쪽 첫 문단이고, 앞 문단이 문장 끝맺음 없이 끝났을 때)
      //  쪽 끝에서 낱말 가운데가 갈린 곳('괴로움 / 의 소멸', '중 / 요하다')은 빈칸 없이 — 붙인 꼴이 책 안에 띄어 쓴 꼴보다 많으면 붙임 (DL-0015, 2026-11-19)
      if (first && paras.length && !lastHead && !/^## /.test(par) && (!END.test(paras[paras.length - 1]) || SPK.has(paras[paras.length - 1].trim()))) {  // 말하는 이 표시만 쪽 끝에 있으면 다음 쪽 글과 이음 const a = (paras[paras.length - 1].match(/[가-힣]+$/) || [''])[0], b = (said.match(/^[가-힣]+/) || [''])[0];
        const cnt = w => BODY_FLAT.split(w).length - 1;
        paras[paras.length - 1] += (a && b && cnt(a + b) > cnt(a + ' ' + b) ? '' : ' ') + said; }
      else push(said, p, rIdx(pi));
      lastHead = /^## /.test(par); first = false;
    });
  }
  // 장 첫머리에 장 제목과 같은 글이 또 있으면 한 번만 (사이트 듣기와 같음)
  const title = lib.sayable(c.title, OPT);
  while (paras.length && (same(paras[0], c.title) || same(paras[0], title))) { paras.shift(); map.shift(); }
  // 장 표지처럼 제목이 여러 문단으로 갈라져 있으면('Ⅰ' + '껍데기는 버리고…') 이어 붙여 같을 때 모두 뺌 (DL-0001, 2026-11-21)
  for (let k = Math.min(3, paras.length); k >= 1; k--) { const j = paras.slice(0, k).join(''); const nj = j.replace(/[\s·.,()\[\]]/g, ''), nt = title.replace(/[\s·.,()\[\]]/g, ''); if (same(j, c.title) || same(j, title) || (nj.length >= 4 && nt.startsWith(nj) && /^[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ](\s|$)/.test(paras[0].trim()))) { paras.splice(0, k); map.splice(0, k); break; } }
  if ((SKIP.test(c.title.replace(/\s/g, '')) || (t.audio_skip || []).includes(c.title)) && !flags.includes('--all')) { skipped.push(c.title); return; }
  if (!paras.length && !title) return;
  n++;
  const name = String(n).padStart(2, '0') + '_' + c.disp.replace(/[\u3400-\u9FFF]+/g, '').replace(/\(\s*\)/g, '').replace(/[\\/:*?"<>|]/g, '').slice(0, 40).trim() + '.txt';
  fs.writeFileSync(path.join(outDir, name), [title, ...paras].map(sayNum).join('\n\n') + '\n');
  // 소리 문단 → 읽기 화면 자리 [쪽 순번, 문단 순번] (첫 줄 = 장 제목 → 장 처음, 문단 -1) — 오디오북을 들으며 글 따라가기에 씀
  fs.writeFileSync(path.join(outDir, name.replace(/\.txt$/, '.map.json')), JSON.stringify({ title: c.disp, page: from, to, map: [[from, -1], ...map] }));
});
const tsv = ['원문\t소리', ...[...changes].sort((x, y) => x[0].localeCompare(y[0])).map(([w, s]) => `${w}\t${s}`)].join('\n');
fs.writeFileSync(path.join(outDir, '빨리어_소리_확인.tsv'), tsv + '\n');
if (HAN.size) fs.writeFileSync(path.join(outDir, '한자_소리_확인.tsv'), ['한자\t소리', ...[...HAN].sort().map(w => `${w}\t${HSAY[w] ?? ''}`)].join('\n') + '\n');
if (skipped.length) console.log('  원고에서 뺀 장: ' + skipped.join(', '));
console.log(`${ID}: 장 ${n}개, 빨리어 낱말 ${changes.size}개 → ${path.relative(root, outDir)}`);
