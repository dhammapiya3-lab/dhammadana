// 법보시 도서관 MCP 서버 (운영자 요청, 2026-12-07) — 주소 https://dhammadana.kr/mcp
// AI 도우미(Claude 등)가 도서관 책을 찾고, 장 글을 읽고, 용어 사전·운영자가 확인한 저장 번역을 보게 하는 도구 모음.
// 방식: MCP 'Streamable HTTP' 를 상태 없이(세션 번호 없음) — POST 로 JSON-RPC 를 받아 JSON 으로 답함. 로그인·열쇠 없음.
// 자료: 빌드가 만든 정적 파일 /mcp/books.json · /mcp/text/<ID>.txt · /mcp/terms.json (tools/mcp_data.mjs) + 저장 번역은 PAPER 창고(운영자가 확인한 것만).
// 이 서버는 아무 비밀 값도 쓰지 않고, 방문자 정보·질문을 저장하지 않음.
//
// ── 아직 공개하지 않음 (운영자 결정, 2026-12-07 '실제로 사람들이 사용할 수 있게 하는 건 용어 정리가 완성된 다음에') ──
// Cloudflare Pages 환경 변수 MCP_OPEN 이 '1' 일 때만 dhammadana.kr 에서 열림. 그 전에는 미리보기 주소(<가지>.dhammadana.pages.dev)·로컬에서만 동작.
// 쓰는 법·도구 설명·시험 방법은 docs/guides/mcp.md
import { paliKo, myToRoman, paliStem } from '../public/assets/aiprompt.js';

const NAME = 'dhammadana-library', VERSION = '1.0.0';
const PROTOCOLS = ['2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05'];
const PART = 4000;   // 한 번에 돌려주는 글 길이(글자) — 화면 낭독기로 듣기에 너무 길지 않게, 문단 경계에서 자름
const MARK_RE = /([^]*)/g;   // 로마자 빠알리어 뒤의 한글 소리 표시(빌드가 넣음)

const isOpen = (request, env) => {
  // 2026-12-07 공개(운영자 결정). 잠시 닫으려면 Pages 환경 변수 MCP_OPEN=0.
  if (String(env.MCP_OPEN || '') === '0') {
    const h = new URL(request.url).hostname;
    return /^(localhost|127\.0\.0\.1)$/.test(h) || (/\.dhammadana\.pages\.dev$/.test(h) && h !== 'dhammadana.pages.dev');
  }
  return true;
};
const CORS = { 'access-control-allow-origin': '*', 'access-control-allow-methods': 'POST, GET, OPTIONS', 'access-control-allow-headers': 'content-type, accept, mcp-protocol-version, mcp-session-id, authorization', 'access-control-expose-headers': 'mcp-protocol-version' };
const J = (o, status = 200) => new Response(o == null ? null : JSON.stringify(o), { status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', ...CORS } });

// ── 자료 읽기 (한 서버 안에서 잠깐 기억) ──
const MEM = { books: null, at: 0, text: new Map(), terms: undefined, termsAt: 0 };
async function asset(env, request, p) {
  const r = await env.ASSETS.fetch(new Request(new URL(p, request.url)));
  return r.ok ? r : null;
}
async function booksData(env, request) {
  if (MEM.books && Date.now() - MEM.at < 120e3) return MEM.books;
  const r = await asset(env, request, '/mcp/books.json'); if (!r) throw new Error('도서관 자료(/mcp/books.json)를 찾지 못했습니다.');
  MEM.books = await r.json(); MEM.at = Date.now(); return MEM.books;
}
async function bookText(env, request, id) {
  const c = MEM.text.get(id); if (c && Date.now() - c.at < 300e3) return c.ch;
  const r = await asset(env, request, `/mcp/text/${id}.txt`); if (!r) return null;
  const ch = (await r.text()).normalize('NFC').split('\f');   // 몇 책에 a+̄ 처럼 나뉜 글자가 있어 — 부호 없이 찾기가 늘 맞게
  if (MEM.text.size > 6) MEM.text.delete(MEM.text.keys().next().value);
  MEM.text.set(id, { ch, at: Date.now() }); return ch;
}
async function termsData(env, request) {
  if (MEM.terms !== undefined && Date.now() - MEM.termsAt < 300e3) return MEM.terms;
  const r = await asset(env, request, '/mcp/terms.json');
  let t = null; if (r) { try { t = await r.json(); } catch (e) { t = null; } }
  MEM.terms = Array.isArray(t) && t.length ? t : null; MEM.termsAt = Date.now(); return MEM.terms;
}

// ── 글 도우미 ──
const fold = s => String(s || '').replace(MARK_RE, '').normalize('NFD').replace(/[̀-ͯ]/g, '').normalize('NFC').toLowerCase().replace(/\s+/g, ' ').trim();
// 본문 찾기용: 글자 수가 그대로인 접기(발음 기호 있는 로마자 한 글자 → 없는 한 글자, 소문자) — 찾은 자리의 원래 글을 그대로 보여 주려고
const DIA = { 'ā': 'a', 'ī': 'i', 'ū': 'u', 'ṭ': 't', 'ḍ': 'd', 'ṇ': 'n', 'ṅ': 'n', 'ñ': 'n', 'ṃ': 'm', 'ṁ': 'm', 'ḷ': 'l', 'á': 'a', 'à': 'a', 'â': 'a', 'é': 'e', 'è': 'e', 'ê': 'e', 'í': 'i', 'ó': 'o', 'ô': 'o', 'ú': 'u', 'ü': 'u', 'ç': 'c', 'ś': 's', 'ṣ': 's', 'ṛ': 'r', 'ḥ': 'h' };
const fold1 = s => s.toLowerCase().replace(/[āīūṭḍṇṅñṃṁḷáàâéèêíóôúüçśṣṛḥ]/g, c => DIA[c]);
// 미얀마 존칭·호칭 — 사이트 화면 낭독기(app.js BUR)와 같게
const BUR = { sayadaw: '사야도', sayādaw: '사야도', ashin: '아신', daw: '도', bhante: '반떼', sayalay: '사얄레이' };
const soundOn =(t, on) => String(t).replace(MARK_RE, on ? '($1)' : '');
const nb = n => n.toLocaleString('ko-KR');
// 장 글을 문단 경계에서 PART 글자 안팎으로 나눔 (문단 하나가 더 길면 줄·문장에서)
function parts(text) {
  const out = []; let cur = '';
  const push = s => { if (cur && cur.length + s.length + 2 > PART) { out.push(cur); cur = ''; } cur = cur ? cur + '\n\n' + s : s; };
  for (const para of String(text).split(/\n\n+/)) {
    if (para.length <= PART) { push(para); continue; }
    let rest = para;
    while (rest.length > PART) {
      let cut = rest.lastIndexOf('\n', PART); if (cut < PART / 2) cut = Math.max(rest.lastIndexOf('. ', PART), rest.lastIndexOf('다. ', PART)) + 2; if (cut < PART / 2) cut = PART;
      push(rest.slice(0, cut).trim()); out.push(cur); cur = ''; rest = rest.slice(cut).trim();
    }
    if (rest) push(rest);
  }
  if (cur) out.push(cur);
  return out.length ? out : [''];
}
const findBook = (D, q) => {
  const s = String(q || '').trim(); if (!s) return null;
  const id = s.toUpperCase().replace(/^DL-?(\d{1,4})$/, (m, n) => 'DL-' + n.padStart(4, '0'));
  return D.books.find(b => b.id === id) || D.books.find(b => fold(b.title) === fold(s)) || D.books.find(b => fold(b.title).includes(fold(s))) || null;
};
const bookLine = b => `${b.id} 『${b.title}』${b.sub ? ' — ' + b.sub : ''}${b.by ? ', ' + b.by : ''}`;
const fmts = b => [b.read ? (b.nocopy ? '온라인 읽기(글 제공 안 함)' : `온라인 읽기 ${b.chapters.length}장`) : '', b.audio ? (b.audio === 'human' ? '오디오북' : 'TTS 오디오북') : '', b.par ? '원서 대조' : ''].filter(Boolean).join(', ');
const notFound = q => `'${q}' 책을 찾지 못했습니다. search_books 로 먼저 찾아 책 번호(DL-0012 같은)를 써 주세요.`;
const posOf = (id, ch, pt) => `${id}:${ch}:${pt}`;

// ── 도구 ──
const TOOLS = [
  {
    name: 'search_books',
    title: '책 찾기',
    description: '법보시 도서관(dhammadana.kr) 책을 찾습니다. 제목·지은이·스승·수행전통·주제·출판사·소개 글에서 찾고, 아무것도 넣지 않으면 모든 책 목록을 돌려줍니다. 결과의 책 번호(DL-0012 등)를 다른 도구에 씁니다.',
    inputSchema: { type: 'object', properties: {
      query: { type: 'string', description: '찾을 말 (예: 위빳사나, 마하시, 12연기, 법구경). 비우면 모든 책' },
      teacher: { type: 'string', description: '스승 이름으로 거르기 (예: 마하시 사야도, 쉐우민)' },
      tradition: { type: 'string', description: '수행전통으로 거르기 (예: 마하시 전통, 모곡 전통)' },
      limit: { type: 'integer', description: '최대 몇 권 (처음 값 20, 최대 100)' },
      offset: { type: 'integer', description: '몇 번째부터 (목록 넘기기, 처음 값 0)' } } },
    annotations: { readOnlyHint: true, openWorldHint: false }
  },
  {
    name: 'get_book',
    title: '책 정보와 장 목록',
    description: '책 한 권의 정보(지은이·출판·이용 조건·소개)와 장(章) 목록을 돌려줍니다. 장 번호를 read_chapter 에 씁니다.',
    inputSchema: { type: 'object', required: ['book'], properties: { book: { type: 'string', description: '책 번호(DL-0012) 또는 책 제목' } } },
    annotations: { readOnlyHint: true, openWorldHint: false }
  },
  {
    name: 'read_chapter',
    title: '장 글 읽기',
    description: '책의 한 장을 꾸밈 없는 글(쪽 표시 없음 — 사이트의 듣기용 글 파일과 같은 글)로 돌려줍니다. 긴 장은 약 4,000자씩 나눠 part 로 이어 읽습니다. 답 끝의 \'읽던 자리\'를 continue_reading 에 주면 다음 부분을 이어 읽습니다. 책 글자는 바꾸지 않았습니다.',
    inputSchema: { type: 'object', required: ['book'], properties: {
      book: { type: 'string', description: '책 번호(DL-0012) 또는 책 제목' },
      chapter: { type: 'integer', description: '장 번호 (get_book 의 목록, 처음 값 1)' },
      part: { type: 'integer', description: '장 안의 몇째 부분 (처음 값 1)' },
      pali_sound: { type: 'boolean', description: '로마자 빠알리어 뒤에 한글 소리를 붙임 — vipassanā(위빳사나). 화면 낭독기·음성으로 들을 때 켜세요. 처음 값 false' } } },
    annotations: { readOnlyHint: true, openWorldHint: false }
  },
  {
    name: 'continue_reading',
    title: '이어 읽기',
    description: '읽던 자리(read_chapter·continue_reading 답 끝의 \'DL-0012:3:2\' 같은 표시)에서 다음 부분을 읽습니다. 장이 끝나면 다음 장 처음으로 넘어갑니다. 사용자가 다음에 다시 와도 이어 읽을 수 있게 이 표시를 기억해 두세요.',
    inputSchema: { type: 'object', required: ['position'], properties: {
      position: { type: 'string', description: "읽던 자리 표시 '책번호:장:부분' (예: DL-0012:3:2)" },
      again: { type: 'boolean', description: 'true 면 다음 부분이 아니라 그 자리를 다시 읽음' },
      pali_sound: { type: 'boolean', description: '로마자 빠알리어 뒤에 한글 소리를 붙임 (read_chapter 와 같음)' } } },
    annotations: { readOnlyHint: true, openWorldHint: false }
  },
  {
    name: 'search_in_book',
    title: '책 안에서 찾기',
    description: '책 한 권의 본문에서 낱말을 찾아 장·부분과 앞뒤 글을 돌려줍니다. 빠알리어 발음 기호는 무시하고 찾습니다(ā=a). 찾은 곳은 read_chapter 의 chapter·part 로 열어 읽을 수 있습니다.',
    inputSchema: { type: 'object', required: ['book', 'query'], properties: {
      book: { type: 'string', description: '책 번호(DL-0012) 또는 책 제목' },
      query: { type: 'string', description: '찾을 말' },
      limit: { type: 'integer', description: '최대 몇 곳 (처음 값 10, 최대 50)' } } },
    annotations: { readOnlyHint: true, openWorldHint: false }
  },
  {
    name: 'lookup_term',
    title: '불교 용어 찾기',
    description: '도서관 책에 나오는 불교 용어(2,000개 넘음, 계속 늘어남)를 쉬운 한국어로 풀어 줍니다 — 책 속 표기·빠알리 원어·기준 문헌(VRI 6차 결집본 원문과 우리말, 출처 쪽)·여러 뜻과 근거·참고 자료를 나눠서. 한국어·빠알리 로마자(발음 기호 없어도 됨)·한글 소리·예전 표제어로 찾습니다.',
    inputSchema: { type: 'object', required: ['term'], properties: {
      term: { type: 'string', description: '용어 (한국어·빠알리 로마자·한글 소리 모두 — 예: 마음, citta, 찟따)' },
      limit: { type: 'integer', description: '비슷한 항목 최대 몇 개 (처음 값 3)' } } },
    annotations: { readOnlyHint: true, openWorldHint: false }
  },
  {
    name: 'pali_to_hangul',
    title: '빠알리어 한글 소리',
    description: '로마자 빠알리어(또는 미얀마 문자로 적은 빠알리어)를 도서관의 음역 규칙표대로 한글 소리로 바꿉니다 — 사이트 \'듣기\'·화면 낭독기와 같은 규칙. 예: vipassanā → 위빳사나, Gotama → 고따마. AI 가 짐작하지 않고 규칙으로 정합니다.',
    inputSchema: { type: 'object', required: ['text'], properties: {
      text: { type: 'string', description: '바꿀 글 (낱말 하나나 문장)' },
      stem: { type: 'boolean', description: 'true 면 격 끝을 떼어 사전 꼴로 (revato → 레와따). 처음 값 false' } } },
    annotations: { readOnlyHint: true, openWorldHint: false }
  },
  {
    name: 'get_saved_translations',
    title: '저장된 AI 번역 (운영자 확인본)',
    description: '원서 대조 읽기 화면의 AI 번역 가운데 도서관 운영자가 확인한 번역만 책별로 돌려줍니다(원서 문단 차례). 확인하지 않은 번역은 주지 않습니다. 사람이 번역한 책 본문이 아니라 참고용 AI 번역입니다.',
    inputSchema: { type: 'object', required: ['book'], properties: {
      book: { type: 'string', description: '책 번호(DL-0048) 또는 책 제목' },
      limit: { type: 'integer', description: '최대 몇 개 (처음 값 10, 최대 30)' },
      offset: { type: 'integer', description: '몇 번째부터 (처음 값 0)' } } },
    annotations: { readOnlyHint: true, openWorldHint: false }
  }
];

const INSTRUCTIONS = `붓다담마 법보시 도서관(dhammadana.kr)의 테라와다불교 법보시 책을 찾고 읽는 도구입니다.
- 순서: search_books → get_book(장 목록) → read_chapter → continue_reading. 답 끝의 '읽던 자리'(DL-0012:3:2)를 사용자에게 알려 주고 기억해 두면 다음에 이어 읽을 수 있습니다.
- 책 글은 인쇄본 글자 그대로입니다. 요약·설명은 해도 되지만 인용할 때는 글자를 바꾸지 말고 책 제목과 출처 주소를 함께 적으세요. 책마다 이용 조건(대부분 CC BY-NC-ND 4.0 — 비영리, 변경 금지)이 get_book 에 있습니다.
- 화면 낭독기(시각장애인) 사용자에게는: read_chapter 를 pali_sound=true 로 부르고, 받은 글을 표·기호·굵은 글씨 없이 그대로 전하고, '4부분 가운데 2번째'처럼 위치를 말로 알려 주세요.
- 빠알리어 한글 소리가 필요하면 짐작하지 말고 pali_to_hangul 을 쓰세요. 기준 문헌은 빠알리 원전(경전·주석서·복주석서)이고 사전(DPD·PED·DPPN 등)은 참고 자료입니다.`;

async function call(name, a, env, request) {
  const D = await booksData(env, request);
  const lim = (v, d, max) => Math.max(1, Math.min(max, Number.isFinite(+v) && +v > 0 ? Math.floor(+v) : d));
  if (name === 'search_books') {
    const q = fold(a.query), tq = fold(a.teacher), rq = fold(a.tradition);
    const words = q ? q.split(' ').filter(Boolean) : [];
    let list = D.books.map(b => {
      const hay = { title: fold(b.title + ' ' + (b.sub || '')), by: fold(b.by + ' ' + b.teachers.flat().join(' ')), rest: fold([b.trads.join(' '), b.topics.join(' '), b.pub, b.type, b.orig.join(' '), b.desc].join(' ')) };
      if (tq && !hay.by.includes(tq)) return null;
      if (rq && !fold(b.trads.join(' ')).includes(rq)) return null;
      let sc = 0;
      for (const w of words) { const s = (hay.title.includes(w) ? 5 : 0) + (hay.by.includes(w) ? 3 : 0) + (hay.rest.includes(w) ? 1 : 0); if (!s) return null; sc += s; }
      return { b, sc };
    }).filter(Boolean);
    if (words.length) list.sort((x, y) => y.sc - x.sc);
    const n = lim(a.limit, 20, 100), off = Math.max(0, Math.floor(+a.offset || 0)), page = list.slice(off, off + n);
    if (!list.length) return `찾은 책이 없습니다${q ? ` ('${a.query}')` : ''}. 다른 말로 찾거나 search_in_book 으로 책 본문에서 찾아 보세요.`;
    const head = `책 ${nb(list.length)}권 가운데 ${off + 1}번째부터 ${off + page.length}번째까지입니다.`;
    const lines = page.map(({ b }, i) => `${off + i + 1}. ${bookLine(b)}${b.trads.length ? ` (${b.trads.join(', ')})` : ''}\n   ${fmts(b) || '내려받기 파일만 있음'}`);
    const more = off + page.length < list.length ? `\n\n다음 목록은 offset ${off + page.length} 로 부르세요.` : '';
    return `${head}\n\n${lines.join('\n')}${more}`;
  }
  if (name === 'get_book') {
    const b = findBook(D, a.book); if (!b) return notFound(a.book);
    const out = [`${b.id} 『${b.title}』`];
    if (b.sub) out.push(`부제: ${b.sub}`);
    if (b.by) out.push(`지은이·옮긴이: ${b.by}`);
    if (b.trads.length) out.push(`수행전통: ${b.trads.join(', ')}`);
    if (b.pub) out.push(`출판: ${b.pub}`);
    if (b.type) out.push(`책 형식: ${b.type}`);
    if (b.topics.length) out.push(`주제: ${b.topics.join(', ')}`);
    if (b.orig.length) out.push(`원서의 언어: ${b.orig.join(', ')}`);
    if (b.license) out.push(`이용 조건: ${b.license}`);
    out.push(`책 소개 화면: ${b.url}`, `단순 화면(시각장애인용): ${b.simple}`);
    if (b.read) out.push(`온라인으로 읽기: ${b.read}`);
    if (b.desc) out.push('', '소개: ' + b.desc);
    out.push('');
    if (b.nocopy) out.push('이 책은 복사를 막은 책이라 글을 도구로 드리지 않습니다. 사이트에서 읽어 주세요.');
    else if (!b.chapters.length) out.push('이 책은 온라인으로 읽을 글이 아직 없습니다. 책 소개 화면에서 내려받기 파일을 보세요.');
    else {
      out.push(`장 목록 (${nb(b.chapters.length)}장):`);
      b.chapters.forEach((c, i) => { const np = Math.max(1, Math.ceil(c.len / PART)); out.push(`${i + 1}. ${c.t}${c.p ? ` (${c.p}쪽부터)` : ''}${np > 1 ? ` — 약 ${np}부분` : ''}`); });
      out.push('', `읽기: read_chapter 에 book '${b.id}', chapter 번호.`);
    }
    return out.join('\n');
  }
  if (name === 'read_chapter' || name === 'continue_reading') {
    let b, ch, pt;
    if (name === 'continue_reading') {
      const m = String(a.position || '').trim().match(/^(DL-?\d{1,4})\s*[:/ ]\s*(\d+)(?:\s*[:/ ]\s*(\d+))?$/i);
      if (!m) return "읽던 자리 표시를 알아보지 못했습니다. 'DL-0012:3:2'(책번호:장:부분) 모양으로 주세요.";
      b = findBook(D, m[1]); if (!b) return notFound(m[1]);
      ch = +m[2]; pt = +(m[3] || 0);
      if (!a.again) pt += 1; else pt = pt || 1;
    } else {
      b = findBook(D, a.book); if (!b) return notFound(a.book);
      ch = lim(a.chapter, 1, 1e6); pt = lim(a.part, 1, 1e6);
    }
    if (b.nocopy) return `『${b.title}』은 복사를 막은 책이라 글을 도구로 드리지 않습니다. 사이트에서 읽어 주세요: ${b.read}`;
    if (!b.chapters.length) return `『${b.title}』은 온라인으로 읽을 글이 아직 없습니다.`;
    const chs = await bookText(env, request, b.id); if (!chs) return '책 글을 불러오지 못했습니다. 잠시 뒤 다시 해 주세요.';
    if (ch < 1 || ch > chs.length) return `『${b.title}』은 ${chs.length}장까지 있습니다. get_book 으로 장 목록을 보세요.`;
    let ps = parts(chs[ch - 1]);
    if (pt > ps.length) {   // 장 끝 → 다음 장
      if (ch >= chs.length) return `『${b.title}』의 끝입니다. 마지막 장(${ch}장 ${b.chapters[ch - 1].t})까지 모두 읽으셨습니다.`;
      ch += 1; pt = 1; ps = parts(chs[ch - 1]);
    }
    const c = b.chapters[ch - 1], body = soundOn(ps[pt - 1], !!a.pali_sound);
    const where = ps.length > 1 ? `${ps.length}부분 가운데 ${pt}번째` : '한 부분';
    const next = pt < ps.length ? `다음 부분이 있습니다.` : ch < chs.length ? `이 장의 끝입니다. 다음은 ${ch + 1}장 ${b.chapters[ch].t}입니다.` : '책의 끝입니다.';
    return `『${b.title}』 ${ch}장 ${c.t} (${chs.length}장 가운데 ${ch}번째 장, ${where})\n\n${body}\n\n— 읽던 자리: ${posOf(b.id, ch, pt)} · ${next}\n이어 읽기는 continue_reading 에 position '${posOf(b.id, ch, pt)}'. 출처: ${b.url} (${b.license || '이용 조건은 책 소개 화면'})`;
  }
  if (name === 'search_in_book') {
    const b = findBook(D, a.book); if (!b) return notFound(a.book);
    if (b.nocopy || !b.chapters.length) return `『${b.title}』은 도구로 찾을 수 있는 글이 없습니다.`;
    const q = fold(a.query); if (q.length < 1) return '찾을 말을 넣어 주세요.';
    const chs = await bookText(env, request, b.id); if (!chs) return '책 글을 불러오지 못했습니다.';
    const n = lim(a.limit, 10, 50), hits = []; let total = 0;
    const qq = fold1(String(a.query).normalize('NFD').replace(/[\u0300-\u036f]/g, '').normalize('NFC').replace(/\s+/g, ' ').trim());   // 빠알리어는 부호·대소문자 없이도(sikkhapada = sikkhāpada)
    chs.forEach((t, ci) => {   // 서버 계산 시간을 아끼려고: 장마다 몇 곳인지만 세고, 보여 줄 곳이 남았을 때만 부분으로 나눠 앞뒤 글을 뽑음
      const cnt = fold1(t.replace(MARK_RE, '')).split(qq).length - 1; if (!cnt) return;
      if (hits.length >= n) { total += cnt; return; }
      const ps = parts(t);
      ps.forEach((p, pi) => {
        const o = p.replace(MARK_RE, ''), f = fold1(o); let i = f.indexOf(qq);
        while (i >= 0) {
          total++;
          if (hits.length < n) hits.push(`${hits.length + 1}. ${ci + 1}장 ${b.chapters[ci].t}, ${ps.length > 1 ? `${pi + 1}번째 부분` : '한 부분'}: …${o.slice(Math.max(0, i - 60), i + qq.length + 60).replace(/\s+/g, ' ')}…\n   열기: read_chapter book '${b.id}', chapter ${ci + 1}, part ${pi + 1}`);
          i = f.indexOf(qq, i + qq.length);
        }
      });
    });
    if (!total) return `『${b.title}』에서 '${a.query}'을(를) 찾지 못했습니다.`;
    return `『${b.title}』에서 '${a.query}' ${nb(total)}곳을 찾았습니다${total > hits.length ? ` (앞의 ${hits.length}곳만 보입니다)` : ''}.\n\n${hits.join('\n')}`;
  }
  if (name === 'lookup_term') {
    const T = await termsData(env, request);
    if (!T) return '용어 사전은 아직 만드는 중입니다(도서관 책에 나오는 용어를 쉬운 한국어로 푸는 사전). 준비되면 이 도구로 찾을 수 있습니다. 지금은 search_in_book 으로 책 본문에서 그 말이 쓰인 곳을 찾아 보세요.';
    // 찾기는 사이트 용어 사전과 같게: 발음 기호·대소문자·띄어쓰기·줄표·가운뎃점 무시, 옛 표제어(prev)·번호 붙은 표제어(마음1)·원어 글자(ဆရာတော်)로도 (2026-12-15)
    const tf = x => fold(x).replace(/[\s\-·‐–]+/g, '');
    const q = tf(a.term); if (!q) return '찾을 용어를 넣어 주세요.';
    const keys = e => [e.id, e.ko, e.hd, e.pali, e.say, e.orig, ...(e.forms || []), ...(e.prev || []), ...(e.alt || []), ...(e.pv || []), ...(e.tlf || []), ...(e.sx || []), ...(e.sk || []), ...Object.values(e.fl || {})].filter(Boolean).map(tf);
    const exact = T.filter(e => keys(e).includes(q)), part = T.filter(e => !exact.includes(e) && keys(e).some(k => k.includes(q) || (q.length >= 2 && q.includes(k) && k.length >= 2)));
    const byN = (x, y) => (y.n || 0) - (x.n || 0);
    const list = [...exact.sort(byN), ...part.sort(byN)].slice(0, lim(a.limit, 3, 10));
    if (!list.length) return `'${a.term}'은(는) 용어 사전에 없습니다. search_in_book 으로 책 본문에서 찾아 보세요.`;
    const cards = list.map(e => {
      const o = [`${e.hd || e.ko || e.id}${e.gl ? `(${e.gl})` : ''}${e.pali ? ` (${e.pali}${e.say ? ', ' + e.say : ''})` : ''}${e.orig ? ` — ${e.kind || ''} ${e.orig}`.replace(/\s+/g, ' ') : ''}`];
      if (e.n) o.push(`도서관 책에 나온 횟수: ${e.n}번${e.nb ? ` (${e.nb}권)` : ''}`);
      if (e.sb) o.push('그림책 사이트(https://storybooks.dhammadana.kr/)에도 나오는 말 (도서관 책 횟수에는 넣지 않음)');
      if (e.prev && e.prev.length) o.push(`예전 표제어(이 말로도 찾음): ${e.prev.join(', ')}`);
      if (e.tlf && e.tlf.length) o.push(`책 속 음역: ${e.tlf.join(', ')}`);
      if (e.pv && e.pv.length) o.push(`다른 빠알리 표기: ${e.pv.join(', ')}`);
      if (e.pvn) for (const [w, x] of Object.entries(e.pvn)) o.push(`${w}와 다른 점: ${x.note}${(x.basis || []).map(b => `\n  - ${b.t} (${b.src})`).join('')}`);
      if (e.forms && e.forms.length) o.push(`책 속 표기: ${e.forms.join(', ')}`);
      if (e.alt && e.alt.length) o.push(`참고 번역어: ${e.alt.join(', ')}`);
      for (const h of e.homl || []) o.push(`같은 표기 '${h.w}', 다른 원어: ${(h.all || []).map(x => `${h.w}${x.no} = ${x.pali}${x.id === e.id ? ' (이 항목)' : ''}`).join(' / ')}`);
      if (e.easy) o.push(`쉬운 풀이: ${e.easy}`);
      if (e.word) o.push(`낱말 뜻: ${e.word}`);
      if (e.modern) o.push(`원전 근거 없음 — ${/^(후대 (인물|문헌)|테라와다 밖 문헌)$/.test(e.kind || '') ? e.kind : '현대 이름'} (6차 결집본에 나오지 않음).` + ((e.bk || []).length ? ' 도서관 책 속 설명:\n' : '') + (e.bk || []).map(x => `  ${x.t} (${x.src})`).join('\n'));
      if (e.basis && e.basis.length) o.push('기준 문헌 (VRI 6차 결집본 빠알리 원전):\n' + e.basis.map(x => `  ${x.t}${x.pi ? `\n    원문: ${x.pi}` : ''}${x.src ? `\n    출처: ${x.src}` : ''}`).join('\n'));
      if (e.more && e.more.length) o.push('더 자세히 (여러 뜻):\n' + e.more.map((x, i) => { const src = (e.more_src || [])[i], rf = (e.more_ref || [])[i]; return `  ${x}${src && src.length ? `\n    근거: ${[].concat(src).join(', ')}` : ''}${rf ? `\n    참고: ${rf}` : ''}`; }).join('\n'));
      if (e.ref && e.ref.length) o.push('참고 자료 (기준 문헌이 아님):\n' + e.ref.map(x => '  ' + (typeof x === 'string' ? x : x.t || '')).join('\n'));
      if (e.see && e.see.length) o.push(`함께 볼 말: ${e.see.map(x => typeof x === 'string' ? x : x.label || x.id).join(', ')}`);
      o.push(`사이트에서 보기: https://dhammadana.kr/terms/#id=${encodeURIComponent(e.id)}`);
      return o.join('\n');
    });
    return cards.join('\n\n') + '\n\n(이 사전은 번역어를 새로 정하려는 것이 아니라, 도서관 책들이 쓴 번역어를 그대로 싣고 독자가 그 말뜻을 쉽게 이해하도록 돕기 위한 것입니다. 표제어는 도서관 책에 가장 많이 쓰인 표기일 뿐입니다. 이 사전은 빠알리 원전 자료와 미얀마 삼장 사전을 바탕으로 클로드 AI가 정리했습니다. 이용 조건 CC BY-NC-SA 4.0)';
  }
  if (name === 'pali_to_hangul') {
    const src = String(a.text || '').slice(0, 4000); if (!src.trim()) return '바꿀 글을 넣어 주세요.';
    let t = src.normalize('NFC').replace(/[က-႟]+/g, m => myToRoman(m) || m);   // 미얀마 문자 빠알리 → 로마자
    const words = [];
    t = t.replace(/[A-Za-zĀāĪīŪūṬṭḌḍṆṇṄṅÑñṂṃṀṁḶḷ]+/g, w => { if (BUR[w.toLowerCase()]) { words.push(`${w} → ${BUR[w.toLowerCase()]}`); return BUR[w.toLowerCase()]; } const st = a.stem ? paliStem(w) : w, k = paliKo(st); if (k) { words.push(`${w}${st !== w ? ` (사전 꼴 ${st})` : ''} → ${k}`); return k; } return w; });
    return `${t}\n\n낱말마다: ${words.length ? words.join(' · ') : '바꾼 낱말 없음 (빠알리 글자로만 된 낱말만 바꿉니다)'}\n(도서관 음역 규칙표 — 사이트 '듣기'와 같은 규칙. 책 제목·책에 인쇄된 이름은 책 표기를 따릅니다.)`;
  }
  if (name === 'get_saved_translations') {
    const b = findBook(D, a.book); if (!b) return notFound(a.book);
    if (!env.PAPER) return '저장된 번역 창고에 닿지 못했습니다(이 주소에서는 쓸 수 없음).';
    const ixo = await env.PAPER.get(`ai/book/${b.id}.tr.json`); const ix = ixo ? await ixo.json().catch(() => ({})) : {};
    const keys = Object.entries(ix).sort((x, y) => (x[0].split(':')[0] < y[0].split(':')[0] ? -1 : x[0].split(':')[0] > y[0].split(':')[0] ? 1 : 0) || (+x[0].split(':')[1] - +y[0].split(':')[1]));
    const items = [];
    for (const [ox, id] of keys) {   // 확인된 것만 — 하나씩 열어 봄(목록이 크면 앞에서부터 최대 200개만 살핌)
      if (items.length >= 200 || !/^[0-9a-f]{64}$/.test(id)) continue;
      const o = await env.PAPER.get(`ai/cache/${id}.json`); if (!o) continue;
      const c = await o.json().catch(() => null); if (!c || !c.ok || c.off || !c.t) continue;
      const m = String(c.t).match(/###\s*번역\s*\n([\s\S]*?)(?=\n###|$)/);
      items.push({ ox, src: c.src || '', tr: (m ? m[1] : c.t).trim(), lang: c.lang || ox.split(':')[0] });
    }
    if (!items.length) return `『${b.title}』에는 아직 운영자가 확인한 저장 번역이 없습니다. (확인하지 않은 번역은 이 도구로 드리지 않습니다.)`;
    const n = lim(a.limit, 10, 30), off = Math.max(0, Math.floor(+a.offset || 0)), page = items.slice(off, off + n);
    const L = { en: '영어', my: '미얀마어', pi: '빠알리어', th: '태국어' };
    return `『${b.title}』 운영자가 확인한 AI 번역 ${nb(items.length)}개 가운데 ${off + 1}번째부터 ${off + page.length}번째까지 (참고용 AI 번역 — 책의 한국어 본문과 다를 수 있음).\n\n` +
      page.map((x, i) => `${off + i + 1}. ${L[x.lang] || x.lang} 원서 문단 ${x.ox.split(':')[1]}\n원문: ${x.src}\n번역: ${x.tr}`).join('\n\n') +
      (off + page.length < items.length ? `\n\n다음은 offset ${off + page.length}.` : '');
  }
  throw Object.assign(new Error('알 수 없는 도구: ' + name), { code: -32602 });
}

// ── JSON-RPC ──
async function handle(msg, env, request) {
  const { id, method, params } = msg || {};
  const ok = result => ({ jsonrpc: '2.0', id, result }), err = (code, message) => ({ jsonrpc: '2.0', id: id ?? null, error: { code, message } });
  if (!msg || msg.jsonrpc !== '2.0' || typeof method !== 'string') return err(-32600, 'Invalid Request');
  if (id === undefined) return null;   // 알림(notifications/initialized 등)은 답하지 않음
  try {
    if (method === 'initialize') {
      const want = params && params.protocolVersion;
      return ok({ protocolVersion: PROTOCOLS.includes(want) ? want : PROTOCOLS[0], capabilities: { tools: { listChanged: false } }, serverInfo: { name: NAME, title: '붓다담마 법보시 도서관', version: VERSION }, instructions: INSTRUCTIONS });
    }
    if (method === 'ping') return ok({});
    if (method === 'tools/list') return ok({ tools: TOOLS });
    if (method === 'tools/call') {
      const name = params && params.name, args = (params && params.arguments) || {};
      if (!TOOLS.some(t => t.name === name)) return err(-32602, '알 수 없는 도구: ' + name);
      try { return ok({ content: [{ type: 'text', text: await call(name, args, env, request) }] }); }
      catch (e) { return ok({ content: [{ type: 'text', text: '도구 오류: ' + (e && e.message || e) }], isError: true }); }
    }
    if (method === 'resources/list') return ok({ resources: [] });
    if (method === 'prompts/list') return ok({ prompts: [] });
    return err(-32601, 'Method not found: ' + method);
  } catch (e) { return err(-32603, String(e && e.message || e)); }
}

export async function onRequestOptions() { return new Response(null, { status: 204, headers: CORS }); }
export async function onRequestGet({ request, env }) {
  if (!isOpen(request, env)) return J({ error: '준비 중입니다.' }, 404);
  // 서버가 먼저 보내는 알림 흐름(SSE)은 쓰지 않음 — MCP 규격대로 405
  return new Response('이 주소는 MCP(AI 도구) 서버입니다. AI 도우미의 커넥터 설정에 이 주소를 넣어 쓰세요. 안내: https://dhammadana.kr/', { status: 405, headers: { allow: 'POST', 'content-type': 'text/plain; charset=utf-8', ...CORS } });
}
export async function onRequestPost({ request, env }) {
  if (!isOpen(request, env)) return J({ error: '준비 중입니다.' }, 404);
  let body; try { body = await request.json(); } catch (e) { return J({ jsonrpc: '2.0', id: null, error: { code: -32700, message: 'Parse error' } }, 400); }
  if (Array.isArray(body)) {
    if (!body.length) return J({ jsonrpc: '2.0', id: null, error: { code: -32600, message: 'Invalid Request' } }, 400);
    const out = (await Promise.all(body.map(m => handle(m, env, request)))).filter(Boolean);
    return out.length ? J(out) : new Response(null, { status: 202, headers: CORS });
  }
  const r = await handle(body, env, request);
  return r ? J(r) : new Response(null, { status: 202, headers: CORS });
}
export async function onRequestDelete() { return new Response(null, { status: 405, headers: CORS }); }
