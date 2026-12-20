// 도서관 MCP 자료 만들기 (운영자 요청, 2026-12-07 — 책 찾기·장 읽기·용어 사전·저장된 번역을 AI 도구로)
// 빌드가 부름 → dist/mcp/books.json, dist/mcp/text/<ID>.txt (장 사이는 '\f' 한 글자 — 서버가 한 번 받아 장으로 나눔), (있으면) dist/mcp/terms.json
// 서버는 functions/mcp.js (주소 /mcp). 쓰는 법·규칙은 docs/guides/mcp.md, 스킬은 skills/dhammadana-library-mcp/.
// 원칙: 책 글자는 바꾸지 않음. 장 글은 단순 화면 '듣기용 글 파일'(쪽 표시 없음, 줄 첫머리 꾸밈 기호 뺌)과 같은 글 — build.mjs bookTxt(b, true).
// 복사를 막은 책(no_copy)은 글을 넣지 않음(글 파일 TXT 와 같은 규칙 txtOk).
import { skOf } from './terms_data.mjs';
import fs from 'node:fs';
import path from 'node:path';
import { paliKo } from '../public/assets/aiprompt.js';

// ── 로마자 빠알리어 → 한글 소리 (app.js latMark 와 같은 가르기 — 화면 낭독기 .ph-say 와 같은 소리) ──
// 글 안에 '소리' 표시로 넣어 두고, 서버가 pali_sound 를 켜면 '(소리)'로, 끄면 지움.
const PALI_MARK = /[āīūṭḍṇṅñṃṁḷĀĪŪṬḌṆṄÑṂṀḶ]/;
const PALI_WORDS = new Set(['dhamma', 'sutta', 'metta', 'vipassana', 'samatha', 'sati', 'nibbana', 'buddha', 'sangha', 'sila', 'samadhi', 'panna', 'kamma', 'dana', 'bhikkhu', 'bhikkhuni', 'sadhu', 'jhana', 'arahant', 'dukkha', 'anicca', 'anatta', 'karuna', 'mudita', 'upekkha', 'brahmavihara', 'abhidhamma', 'vinaya', 'tipitaka', 'nikaya', 'paticcasamuppada', 'satipatthana', 'anapanasati', 'kusala', 'akusala', 'citta', 'cetasika', 'rupa', 'nama', 'khandha', 'bhavana', 'parami', 'puñña', 'punna']);
const LATIN = 'A-Za-zÀ-ÖØ-öø-žḀ-ỿ';
const BUR = { sayadaw: '사야도', sayādaw: '사야도', u: '우', ashin: '아신', daw: '도', bhante: '반떼', sayalay: '사얄레이' };
const LAT_RUN = new RegExp(`[${LATIN}]+(?:[\\s,;:.!?'’‘\\-–—]+[${LATIN}]+)*`, 'g'), LAT_COMP = new RegExp(`[${LATIN}]+(?:-[${LATIN}]+)*`, 'g');
const plainW = w => w.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
const notPali = w => /^[A-Za-z]+$/.test(w) && w.length >= 2 && (/[fqwxz]|sh|ck|[aeiou]{2}/i.test(w) || /[bcdfghjklmnpqrstvwxyz]$/i.test(w));
const looksPali = w => w.length >= 4 && /^[a-z]+$/i.test(w) && !/[fqwxz]/i.test(w) && /(kk|gg|cc|jj|tt|dd|pp|bb|mm|nn|ss|ll)/i.test(w) && /[aeiou]$/i.test(w) && !!paliKo(w);
function makeMarker(LEX) {
  const langOf = w => {
    if (PALI_MARK.test(w)) return 'P';
    const x = plainW(w), p = LEX.pali.has(x) || PALI_WORDS.has(x), e = LEX.en.has(x);
    if (p && !e) return 'P'; if (e && !p) return 'E';
    if (!p && !e) return looksPali(w) ? 'P' : notPali(w) ? 'E' : '?';
    return 'B';
  };
  return t => !/[A-Za-z]/.test(t) ? t : t.replace(LAT_RUN, run => {
    const comps = run.match(LAT_COMP) || [];
    const lab = comps.map(c => { const ls = c.split('-').map(langOf); return ls.includes('P') ? 'P' : ls.includes('E') ? 'E' : ls.includes('B') ? 'B' : '?'; });
    const pc = lab.filter(x => x === 'P').length, ec = lab.filter(x => x === 'E').length;
    const runPali = PALI_MARK.test(run) || pc > ec;
    let k = 0;
    return run.replace(LAT_COMP, comp => {
      const l = lab[k++], lc = comp.toLowerCase();
      if (BUR[lc] && (runPali || pc > 0)) return comp + '' + BUR[lc] + '';
      const pali = l === 'P' || ((l === 'B' || l === '?') && runPali && (l === 'B' || pc > 0));
      if (!pali) return comp;
      const say = comp.split('-').map(w => paliKo(w) || '').join(' ').trim();
      return /[가-힣]/.test(say) ? comp + '' + say + '' : comp;
    });
  });
}

const plain = s => String(s || '').replace(/!\[[^\]]*\]\([^)]*\)/g, '').replace(/\[([^\]]+)\]\([^)]*\)/g, '$1').replace(/<[^>]+>/g, '').replace(/[*_#>`]+/g, '').replace(/\s+/g, ' ').trim();

export function writeMcpData({ OUT, S, BOOKS, TEXTS, PARALLEL, AUDIO, curEd, hasText, txtOk, bookTxt, txtUndeco, teacherById, tradById, bookTradIds, tIds, langsOf, C }) {
  const SITE = (S.site_url || 'https://dhammadana.kr').replace(/\/$/, '');
  const dir = path.join(OUT, 'mcp'); fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(path.join(dir, 'text'), { recursive: true });
  const words = f => new Set(fs.readFileSync(path.join(OUT, '..', 'public/data', f), 'utf8').split('\n').filter(x => x && x[0] !== '#'));
  const mark = makeMarker({ pali: words('pali-words.txt'), en: words('en-words.txt') });
  const books = [];
  let nCh = 0, nBytes = 0;
  for (const b of BOOKS) {
    const e = curEd(b), canRead = hasText(b) && txtOk(b);
    const chapters = [];
    if (canRead) {
      const cuts = [], lines = bookTxt(b, true, cuts);
      const segs = [];
      cuts.forEach((c, i) => {
        const seg = lines.slice(c.i, i + 1 < cuts.length ? cuts[i + 1].i : lines.length).map(txtUndeco).join('\n').replace(/\n{3,}/g, '\n\n').trim();
        const body = mark(seg);
        segs.push(body);
        chapters.push({ t: c.title, p: (TEXTS[b.id].pages[c.page - 1] || {}).label || '', len: seg.length });
        nCh++; nBytes += Buffer.byteLength(body);
      });
      fs.writeFileSync(path.join(dir, 'text', b.id + '.txt'), segs.join('\f'));
    }
    const ab = AUDIO[b.id];
    books.push({
      id: b.id, title: b.title, ...(b.subtitle ? { sub: b.subtitle } : {}),
      by: [b.byline, b.translator].filter(Boolean).join(', '),
      teachers: tIds(b).map(teacherById).filter(Boolean).map(t => [t.name, ...(t.aliases || []), t.roman || ''].filter(Boolean)),
      trads: bookTradIds(b).map(tradById).filter(Boolean).map(t => t.name),
      pub: [e.publisher_print || e.publisher_ebook, e.label, e.date || e.year].filter(Boolean).join(', '),
      type: b.book_type || '', topics: b.topics || [], orig: langsOf(b),
      desc: plain(b.description).slice(0, 600), license: b.license || '',
      url: `${SITE}/book/${b.id}/`, simple: `${SITE}/simple/book/${b.id}/`,
      ...(hasText(b) ? { read: `${SITE}/read/${b.id}/` } : {}),
      ...(canRead ? {} : hasText(b) ? { nocopy: true } : {}),
      ...(ab ? { audio: ab.human ? 'human' : 'tts' } : {}),
      ...((PARALLEL[b.id] || []).length ? { par: PARALLEL[b.id] } : {}),
      added: b.added || '', chapters
    });
  }
  fs.writeFileSync(path.join(dir, 'books.json'), JSON.stringify({ v: 1, built: new Date().toISOString(), site: SITE, books }));
  // 용어 사전 — 다른 작업에서 만드는 중(2026-12-07). content/terms.json(항목 배열, 모양은 docs/guides/mcp.md)이 생기면 저절로 들어감.
  let nTerms = 0;
  const SB = fs.existsSync(C('terms-sb.json')) ? JSON.parse(fs.readFileSync(C('terms-sb.json'), 'utf8')) : {};
  const tf = C('terms.json');
  const SO = fs.existsSync(C('terms-searchonly.json')) ? JSON.parse(fs.readFileSync(C('terms-searchonly.json'), 'utf8')) : {};   // 찾기에만 쓰는 표기 (2026-12-21)
  if (fs.existsSync(tf)) { const t = JSON.parse(fs.readFileSync(tf, 'utf8')); const list = Array.isArray(t) ? t : t.entries || []; nTerms = list.length; fs.writeFileSync(path.join(dir, 'terms.json'), JSON.stringify(list.map(e => { const sk = skOf(e), sx = SO[e.id]; return { ...e, ...(sk.length ? { sk } : {}), ...(Array.isArray(sx) && sx.length ? { sx } : {}), ...(SB[e.id] ? { sb: 1 } : {}) }; }))); }
  console.log(`도서관 MCP 자료: 책 ${books.length}권, 장 글 ${nCh}개 (${(nBytes / 1048576).toFixed(1)}MB), 용어 ${nTerms ? nTerms + '개' : '아직 없음'} → /mcp/`);
}
