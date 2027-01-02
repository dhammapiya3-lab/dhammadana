// 테라와다불교 법보시 도서관 — 정적 사이트 만들기
// content/ 의 자료를 읽어 dist/ 에 사이트를 만듭니다. (Cloudflare Pages: 빌드 명령 `npm run build`, 출력 폴더 `dist`)
import fs from 'node:fs';
import path from 'node:path';
import { marked } from 'marked';
// 글 속 그림 크기 정하기 (운영자 요청, 2026-12-13 — 소식 글 영수증 사진이 너무 큼): 그림 설명 끝에 '|작게'·'|중간'·'|크게'·'|300'(px)·'|50%'
// 예: ![영수증|작게](/uploads/1.png). 크기를 정한 그림은 왼쪽에 놓이고 누르면 크게 보기(app.js .pimg). 설명 글에서 크기 말은 빠짐.
const IMG_SZ = { '작게': '260px', '중간': '420px', '크게': '640px', '아주 작게': '160px' };
marked.use({ renderer: { image({ href, title, text }) {
  const e = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const m = String(text || '').match(/^(.*?)\s*\|\s*(작게|중간|크게|아주 작게|\d{2,4}(?:px)?|\d{1,3}%)\s*$/);
  if (!m) return false; // 크기 말이 없으면 예전 그대로
  const w = IMG_SZ[m[2]] || (/%$/.test(m[2]) ? m[2] : parseInt(m[2], 10) + 'px');
  return `<img class="pimg" src="${e(href)}" alt="${e(m[1])}"${title ? ` title="${e(title)}"` : ''} style="width:${w}" loading="lazy" tabindex="0" role="button" aria-label="${e(m[1] || '그림')} — 누르면 크게 보기">`;
} } });

const ROOT = path.dirname(new URL(import.meta.url).pathname);
const C = p => path.join(ROOT, 'content', p);
const OUT = path.join(ROOT, 'dist');
const readJSON = p => JSON.parse(fs.readFileSync(C(p), 'utf8'));
import crypto from 'node:crypto';
const ver = f => crypto.createHash('md5').update(fs.readFileSync(path.join(ROOT, 'public', f))).digest('hex').slice(0, 8);
const V = { css: ver('assets/site.css'), js: ver('assets/app.js') };
// 불교 용어 사전 판 표시 — 화면 모듈(terms.js)과 자료(content/terms.json)가 바뀌면 바뀜 → <body data-tv>, app.js 가 terms.js?v= 로 받음
V.terms = fs.existsSync(C('terms.json')) ? crypto.createHash('md5').update(fs.readFileSync(C('terms.json'))).update(fs.existsSync(C('terms-dates.json')) ? fs.readFileSync(C('terms-dates.json')) : '').update(fs.readFileSync(path.join(ROOT, 'public/assets/terms.js'))).digest('hex').slice(0, 8) : '';

/* ---------- 자료 읽기 ---------- */
function readMd(file) {
  const raw = fs.readFileSync(file, 'utf8');
  const m = raw.match(/^---\n([\s\S]*?)\n---\n?([\s\S]*)$/);
  const meta = {};
  let body = raw;
  if (m) {
    body = m[2];
    for (const line of m[1].split('\n')) {
      const i = line.indexOf(':');
      if (i < 1) continue;
      let v = line.slice(i + 1).trim();
      if (/^".*"$/.test(v) || /^'.*'$/.test(v)) v = v.slice(1, -1);
      meta[line.slice(0, i).trim()] = v;
    }
  }
  return { meta, body, html: marked.parse(body) };
}
const S = readJSON('settings.json');
const TRADS = readJSON('traditions.json').items;
// 파일은 관리자 화면에서 찾기 쉽게 가나다순, 사이트의 스승 순서는 rank(사이트 순서) — 없으면 맨 뒤 (운영자 요청, 2026-11-11)
// 순서: 스님 → 세얄레이(비구니) → 재가자, 같은 무리 안은 순서 번호(rank) (운영자 요청, 2026-11-12·15)
const tGroup = t => t.lay ? 2 : (t.nun || /세얄레이|비구니|빅쿠니/.test(t.name)) ? 1 : 0;
const TEACHERS = readJSON('teachers.json').items.map((t, i) => [t, i]).sort((a, b) => (tGroup(a[0]) - tGroup(b[0])) || ((a[0].rank ?? 1e9) - (b[0].rank ?? 1e9)) || a[1] - b[1]).map(x => x[0]);  // 재가자는 같은 분류 안에서 스님들 다음 (운영자 요청, 2026-11-12)
const TOPICS_RAW = readJSON('topics.json');
const TOPICS = { main: TOPICS_RAW.main.map(x => x.label), groups: [] };
for (const it of TOPICS_RAW.items) { let g = TOPICS.groups.find(x => x.name === it.group); if (!g) TOPICS.groups.push(g = { name: it.group, labels: [] }); g.labels.push(it.label); }
const PROVIDERS = readJSON('providers.json').items;
const PERMS = readJSON('permissions.json').items;
// last: true 인 항목은 늘 그 묶음의 맨 끝에 (예: 영상 사이트)
const LINKS = readJSON('links.json').groups.map(g => ({ ...g, items: [...(g.items || []).filter(x => !x.last), ...(g.items || []).filter(x => x.last)] }));
const PLAYLISTS = readJSON('playlists.json').items;
const VARIANTS = readJSON('variants.json').items.map(v => v.words);
const BOOKS = fs.readdirSync(C('books')).filter(f => f.endsWith('.json'))
  .map(f => JSON.parse(fs.readFileSync(C('books/' + f), 'utf8')))
  .filter(b => !b.hidden || process.env.DD_SHOW_HIDDEN)  // DD_SHOW_HIDDEN=1: 숨긴 책도 (로컬 검사용)
  .sort((a, b) => (b.added || '').localeCompare(a.added || '') || (b.order || 0) - (a.order || 0) || b.id.localeCompare(a.id));
// 글로 읽기 본문 (관리자 화면에서 고치는 글): content/texts/<자료번호>.json
const TEXTS = {};
if (fs.existsSync(C('texts'))) for (const f of fs.readdirSync(C('texts')).filter(f => f.endsWith('.json'))) {
  const t = JSON.parse(fs.readFileSync(C('texts/' + f), 'utf8'));
  if (!t.book || !t.body) continue;
  const pages = []; const re = /^===\s*(.*?)\s*===\s*$/gm; let m, last = null;
  const body = t.body.replace(/\r\n/g, '\n');
  while ((m = re.exec(body))) { if (last) last.text = body.slice(last.start, m.index).trim(); last = { label: m[1].replace(/\s*쪽$/, ''), start: re.lastIndex }; pages.push(last); }
  if (last) last.text = body.slice(last.start).trim();
  if (!pages.length) pages.push({ label: '', text: body.trim() });
  TEXTS[t.book] = { spread: !!t.spread, center_heads: !!t.center_heads, spk_small: !!t.spk_small, pli_small: !!t.pli_small, pron_color: !!t.pron_color, hang: !!t.hang, word_list: !!t.word_list, q_gap: !!t.q_gap, q_cont: t.q_cont || null, cont: t.cont || null, fn_gap: Array.isArray(t.fn_gap) && t.fn_gap.length ? t.fn_gap.map(String) : null, ly: t.ly || null, say: t.say || null, ph: t.ph || null, table_dl: t.table_dl || null, fn_site: t.fn_site || null, p_site: Array.isArray(t.p_site) ? t.p_site : null, edition: t.edition || '', pages: pages.map(p => ({ label: p.label, text: p.text })), toc: (t.toc || []).filter(x => x && x.title && x.page).map(x => ({ title: (x.sub ? '  ' : '') + String(x.title).replace(/\[\^[^\]]*\]/g, '').trimEnd(), page: +x.page, label: (pages[+x.page - 1] || {}).label || '', ...(x.at ? { at: String(x.at) } : {}), ...(x.toc_title ? { list: String(x.toc_title) } : {}), ...(x.bold ? { bold: true } : {}), ...(x.fig ? { fig: true } : {}) })) };
}
// 원서 대조 짝 자료 (운영자 요청, 2026-11-15): content/parallel/<ID>.<말>.json — 읽기 화면 '⇄ 원서 대조'
const PARALLEL = {};
if (fs.existsSync(C('parallel'))) for (const f of fs.readdirSync(C('parallel'))) { const m = f.match(/^(DL-\d{4})\.([a-z]{2,3})\.json$/); if (m) (PARALLEL[m[1]] = PARALLEL[m[1]] || []).push(m[2]); }
for (const k in PARALLEL) PARALLEL[k].sort((a, b) => ['en', 'pi', 'my', 'th'].indexOf(a) - ['en', 'pi', 'my', 'th'].indexOf(b));   // 대조본 단추 차례
const isPin = n => (n.pinned === true || n.pinned === 'true') ? 1 : 0;
const pinTag = n => isPin(n) ? '<span class="pill pin">주요 공지</span> ' : '';
const updTag = n => n.updated && n.updated !== n.date ? ` · 고침 ${esc(n.updated)}` : '';
const NEWS = fs.readdirSync(C('news')).filter(f => f.endsWith('.md')).map(f => {
  const d = readMd(C('news/' + f));
  return { slug: f.replace(/\.md$/, ''), ...d.meta, html: d.html, text: d.body };
}).sort((a, b) => (b.date || '').localeCompare(a.date || ''));
// 소식 제목 — 미얀마 글자면 사이트 미얀마 글꼴·미얀마어로 표시 (운영자 요청, 2026-12-22)
const newsT = n => /[\u1000-\u109f]/.test(n.title || '') ? `<span class="my-t" lang="my">${esc(n.title)}</span>` : esc(n.title);
const PAGES = Object.fromEntries(fs.readdirSync(C('pages')).filter(f => f.endsWith('.md')).map(f => [f.replace(/\.md$/, ''), readMd(C('pages/' + f))]));

const teacherById = id => TEACHERS.find(t => t.id === id);
// 소개 글 속 스승 이름을 그 스승 페이지 링크로 — 스승 목록에서 link_mentions 가 켜진 분만 (운영자 요청, 2026-12-13: '우 소다나 사야도' → 한국마하시 사야도)
// 이미 링크 안에 있는 글과 그 스승 자기 페이지(self)는 건드리지 않음, 글자는 그대로
const tMention = (html, self) => {
  const L = TEACHERS.filter(t => t.link_mentions && t.id !== self).flatMap(t => [t.name, ...(t.aliases || [])].filter(n => /[가-힣]/.test(n) && n.length > 4).map(n => [esc(n), t.id])).sort((x, y) => y[0].length - x[0].length);
  if (!L.length) return html;
  const re = new RegExp(L.map(x => x[0].replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|'), 'g'), M = new Map(L);
  let inA = 0;
  return String(html).split(/(<[^>]+>)/).map(c => { if (c.startsWith('<')) { if (/^<a[\s>]/i.test(c)) inA++; else if (/^<\/a>/i.test(c)) inA = Math.max(0, inA - 1); return c; } return inA ? c : c.replace(re, m => `<a class="plink" href="/teacher/${M.get(m)}/">${m}</a>`); }).join('');
};
const tradById = id => TRADS.find(t => t.id === id);
const tradOfTeacher = id => tradById(teacherById(id)?.tradition);
const tradIdsOf = x => x ? [x.tradition, ...(x.traditions_also || [])].filter(Boolean) : [];  // 수행전통 여럿 (traditions_also — 운영자 요청 2026-11-17, 예: 묘원 법사 = 마하시·쉐우민)
const tradsOfTeacher = id => tradIdsOf(teacherById(id)).map(tradById).filter(Boolean);
// 책의 수행전통 (운영자 요청, 2026-11-29 — 전의 '넣지 않을 수행전통' trad_hide 를 '넣을 수행전통'으로 바꿈): 책 JSON trad_none 이면 없음, trad_set [전통 아이디…] 을 골랐으면 그 전통만, 비었으면 스승들의 수행전통
const bookTradIds = b => b.trad_none ? [] : (b.trad_set || []).length ? [...new Set(b.trad_set)].filter(tradById) : [...new Set(tIds(b).flatMap(x => tradIdsOf(teacherById(x))))];
// 책 소개 위 길의 수행전통 — '이 책에 넣을 수행전통'을 여럿 고르면 '마하시·쉐우민 전통'처럼 모두 (운영자 요청 2026-12-05)
const tradCrumb = b => {
  // 위 길에는 고른 전통 가운데 스승의 수행전통만, 스승의 차례대로 (운영자 요청 2026-12-05 — 『대념처경 주석서』는 모곡도 골랐지만 위 길은 '마하시·쉐우민 전통')
  let ids = (b.trad_set || []).length && !b.trad_none ? bookTradIds(b) : [bookTradIds(b)[0]];
  const tt = tradIdsOf(teacherById(b.teacher)).filter(x => ids.includes(x));
  if (ids.length > 1 && tt.length) ids = tt;
  const ts = ids.map(tradById).filter(Boolean);
  const all = ts.length > 1 && ts.every(t => / 전통$/.test(t.name));
  return ts.map((t, i) => `<a href="/library/?trad=${t.id}">${esc(all && i < ts.length - 1 ? t.name.replace(/ 전통$/, '') : t.name)}</a>`).join('·');
};
const bookTrad = b => tradById(bookTradIds(b)[0]);  // 책 카드·책 소개 위 길에 보일 전통 하나
// 국가·지역 (도서관 찾아보기의 따로 된 칸, 스승 목록의 country 로 — 운영자 요청, 2026-11-15)
const COUNTRIES = ['한국', '서양', '미얀마', '태국', '스리랑카', '인도'];
const countriesOf = b => [...new Set([...[].concat(b.country || []), ...tIds(b).flatMap(id => [].concat(teacherById(id)?.country || []))])];  // 책에 따로 정한 것(country) + 스승의 것
const tIds = b => [...new Set([b.teacher, ...(b.co_teachers || [])].filter(Boolean))];  // 스승 + 공동 저자 (운영자 요청, 2026-11-12)
const providerById = id => PROVIDERS.find(p => p.id === id);
const permById = id => PERMS.find(p => p.id === id);
// '지금 판'이 여럿 켜져 있으면 목록에서 가장 뒤(가장 나중에 더한 최신판)를 씀 — 내려받기·책 소개 모두 (운영자 요청, 2026-11-25)
const curEd = b => (b.editions || []).filter(e => e.current).pop() || (b.editions || [])[0] || {};
const curLabels = b => (b.editions || []).filter(e => e.current).map(e => e.label);
// 그림 크기(JPEG·PNG·WebP 머리만 읽음) — 가로로 긴 펼친 표지는 책 소개에서도 오른쪽 앞표지만 (운영자 요청, 2026-11-15)
// 그림 크기를 width·height 로 적어 그림이 늦게 받아져도 글이 밀리지 않게 (2026-12-05 — 화면 규칙 검토)
function whAttr(src) { const z = /^\//.test(String(src || '')) ? imgSize(src) : null; return z && z.w && z.h ? ` width="${z.w}" height="${z.h}"` : ''; }
function imgSize(webPath) {
  try {
    const f = path.join('public', decodeURI(String(webPath || '')).replace(/^\//, ''));
    const b = fs.readFileSync(f);
    if (b[0] === 0x89 && b[1] === 0x50) return { w: b.readUInt32BE(16), h: b.readUInt32BE(20) };
    if (b.toString('ascii', 0, 4) === 'RIFF' && b.toString('ascii', 8, 12) === 'WEBP') {
      const t = b.toString('ascii', 12, 16);
      if (t === 'VP8X') return { w: 1 + b.readUIntLE(24, 3), h: 1 + b.readUIntLE(27, 3) };
      if (t === 'VP8 ') return { w: b.readUInt16LE(26) & 0x3fff, h: b.readUInt16LE(28) & 0x3fff };
      if (t === 'VP8L') { const n = b.readUInt32LE(21); return { w: (n & 0x3fff) + 1, h: ((n >> 14) & 0x3fff) + 1 }; }
    }
    if (b[0] === 0xff && b[1] === 0xd8) {
      let i = 2;
      while (i < b.length) {
        if (b[i] !== 0xff) { i++; continue; }
        const m = b[i + 1], len = b.readUInt16BE(i + 2);
        if (m >= 0xc0 && m <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(m)) return { w: b.readUInt16BE(i + 7), h: b.readUInt16BE(i + 5) };
        i += 2 + len;
      }
    }
  } catch (e) {}
  return null;
}
const wideCover = c => { const z = imgSize(c); return z && z.w > z.h * 1.15 ? z : null; };
// 펼친 표지가 아닌데 가로가 넓은(세로보다 0.9배 넘게) 표지는 책 카드에서 가운데가 보이게 (운영자 요청, 2026-11-16 — 『불자수첩』)
const ctrCover = c => { const z = imgSize(c); return z && z.w > z.h * 0.9 && z.w <= z.h * 1.15 ? ' style="object-position:center"' : ''; };
const fileUrl = u => !u ? '' : /^https?:\/\//.test(u) ? u : S.files_base.replace(/\/$/, '') + '/' + u.replace(/^\//, '');
// 법문 영상 링크 (운영자 요청, 2026-11-23 — 책 JSON videos [{name, url}]): '이 책 읽어보기' 칸에 '법문 영상 바로 보기' 단추
const vidsOf = b => (b.videos || []).filter(x => x && /^https?:\/\//.test(String(x.url || '').trim())).map(x => ({ url: String(x.url).trim(), label: (x.name || '').trim() || '법문 영상 바로 보기' }));
// 원서 파일 (운영자 요청, 2026-11-18): 책 JSON originals [{lang, mode: file|link, url, site, source(원서 원본 출처 주소 — 2026-11-19)}] → 책 소개 '원서(미얀마어) 내려받기'
// 원서 원본 출처 주소 (운영자 요청, 2026-11-19 — 여러 개): originals[].sources [주소…] (예전 source 하나도 읽음), 원서 언어가 둘 넘을 때만 언어를 붙임
const origSrcs = b => { const os = (b.originals || []).filter(o => o && o.lang); const many = new Set(os.map(o => o.lang)).size > 1;
  return os.flatMap(o => [...(Array.isArray(o.sources) ? o.sources : []), ...(o.source ? [o.source] : [])].map(u => String(u && u.url || u || '').trim()).filter(u => /^https?:\/\//.test(u)).map(u => ({ url: u, lang: many ? o.lang : '', host: (/^https?:\/\/(?:www\.)?([^/?#]+)/.exec(u) || [, ''])[1] }))); };
const OLC = { 빠알리어: 'pi', 영어: 'en', 미얀마어: 'my', 태국어: 'th', 싱할라어: 'si', 기타: 'etc' };
// 여러 원서 (운영자 요청, 2026-11-30): 같은 언어의 원서 파일이 여럿이면 originals 에 줄마다 하나씩, name(원서 이름 — 예: 『မဟာဒါန』·1995 초판)을 붙여 단추마다 따로 내려받음
//   주소는 언어마다 첫 파일 orig_my, 둘째부터 orig_my_2·orig_my_3 … (예전 주소 그대로 살아 있게)
// 같은 언어의 원서 파일이 둘 넘으면 단추 하나 — zip 하나로 묶어 내려받음 orig_my_zip (운영자 요청, 2026-12-24). 다른 언어끼리는 단추를 따로.
//   zip 은 미리 만들어 두지 않고 functions/download 가 내려받을 때 창고의 파일들을 이어 붙임(ORIG_META: 빌드 때 잰 크기·CRC). 낱개 주소 orig_my·orig_my_2 도 그대로 살아 있음
const origsOf = b => { const L = (b.originals || []).filter(o => o && o.lang && o.mode !== 'none' && String(o.url || '').trim()), seen = {}, zips = {};
  const many = l => L.filter(o => o.lang === l).length > 1, D = L.length ? DOWNLOADS[b.id] = DOWNLOADS[b.id] || {} : {};
  const isFile = o => o.mode !== 'link' && !/^https?:\/\//.test(String(o.url).trim());
  return L.map(o => {
  const u = String(o.url).trim(), nm = String(o.name || '').trim(), lab = `원서(${o.lang})${nm ? ' ' + nm : many(o.lang) ? ' ' + ((seen[o.lang] || 0) + 1) : ''}`;
  const n = seen[o.lang] = (seen[o.lang] || 0) + 1;
  if (!isFile(o)) return { lang: o.lang, name: nm, label: lab, more: '', url: fileUrl(u), ext: o.mode === 'link', site: o.site || '' };
  const kind = 'orig_' + (OLC[o.lang] || 'etc') + (n > 1 ? '_' + n : ''), x = (/\.(\w+)$/.exec(u) || [, 'pdf'])[1].toLowerCase(), key = u.replace(/^\//, '');
  D[kind] = { key, name: safeName(`${b.title}_원서_${o.lang}${nm ? '_' + nm : n > 1 ? '_' + n : ''}`) + '.' + x };
  const G = L.filter(q => q.lang === o.lang && isFile(q));
  if (G.length < 2) return { lang: o.lang, name: nm, label: lab, more: '', url: `/download/${b.id}/${kind}`, ext: false, site: '' };
  // 묶음: 파일마다 zip 안 이름 = 원서 이름(없으면 '원서_미얀마어_2'), 같은 이름이면 번호
  const zk = 'orig_' + (OLC[o.lang] || 'etc') + '_zip', first = !zips[zk], Z = zips[zk] = zips[zk] || [];
  let zn = safeName(nm || `원서_${o.lang}_${n}`), k = 1; while (Z.some(q => q.name === zn + (k > 1 ? `_${k}` : '') + '.' + x)) k++;
  Z.push({ key, name: zn + (k > 1 ? `_${k}` : '') + '.' + x, ...(ORIG_META[key] || {}) });
  D[zk] = { zip: Z, name: safeName(`${b.title}_원서_${o.lang}`) + '.zip' };
  return first ? { lang: o.lang, name: '', label: `원서(${o.lang})`, more: ` (ZIP · ${G.length}개)`, names: G.map(q => String(q.name || '').trim()).filter(Boolean).join(', '), url: `/download/${b.id}/${zk}`, ext: false, site: '' } : null;
}).filter(Boolean); };
// 점자 파일 (운영자 요청, 2026-11-19): 책 JSON braille [{format, mode: file|link, url, site, org, sponsor, year, collection, made, updated, note}] → 일반·단순 화면 '점자 파일 내려받기'
const brlOf = b => { const L = (b.braille || []).filter(o => o && o.mode !== 'none' && String(o.url || '').trim()); return L.map(o => {
  const u = String(o.url).trim(), x = (/\.(\w+)$/.exec(u) || [, 'brf'])[1].toLowerCase(), F = String(o.format || x).toUpperCase();
  // zip 으로 묶은 점자 파일은 실제 파일 형식(inner, 예: BBF)과 파일 수(files)를 보임 (운영자 요청, 2026-11-20 — 'ZIP' 이 아니라 BBF·BRF 같은 실제 형식)
  const IN = String(o.inner || '').trim().toUpperCase(), FD = IN || F, FI = IN ? `${IN}${+o.files > 1 ? ` ${+o.files}개 파일` : ''} (zip 으로 묶음)` : F;
  const label = L.length > 1 ? `점자 파일(${FD}) 내려받기` : '점자 파일 내려받기';
  const info = [['파일 형식', FI], ['제작 기관', o.org], ['제작 후원 기관', o.sponsor], ['제작 연도', o.year], ['수집 경로', o.collection], ['파일 만든 날짜', o.made], ['파일 수정한 날짜', o.updated], ['알림', o.note]].map(([k, v]) => [k, String(v || '').trim()]).filter(([, v]) => v);
  if (o.mode === 'link' || /^https?:\/\//.test(u)) return { F, label, info, url: fileUrl(u), ext: o.mode === 'link', site: o.site || '' };
  const kind = 'braille_' + (x.replace(/[^a-z]/g, '').slice(0, 5) || 'brf');
  (DOWNLOADS[b.id] = DOWNLOADS[b.id] || {})[kind] = { key: u.replace(/^\//, ''), name: safeName(`${b.title}_점자`) + (L.length > 1 && x !== F.toLowerCase() ? '_' + F : '') + '.' + x };
  return { F, label, info, url: `/download/${b.id}/${kind}`, ext: false, site: '' };
}); };
const brlInfoHtml = x => x.info.filter(([k]) => k !== '알림').map(([k, v]) => `${k} ${esc(v)}`).join(' · ') + (x.info.find(([k]) => k === '알림') ? `<br>${esc(x.info.find(([k]) => k === '알림')[1]).replace(/\n/g, '<br>')}` : '');
// 화면용 PDF 더(pdf_more)의 단추 이름: 이름에 'PDF'가 없으면 뒤에 붙임 — '확대본' → '확대본 PDF'
const pdfMoreLab = (x, i) => { const n = String((x || {}).name || '').trim(); return !n ? `PDF ${i + 2}` : /pdf/i.test(n) ? n : n + ' PDF'; };
function formats(b) {
  const e = curEd(b), f = [];
  const ok = x => x && x.mode && x.mode !== 'none' && x.url;
  const both = ok(e.pdf) && ok(e.pdf_print);
  // '지금 판'이 여럿이면 가장 뒤 판을 쓰되, 그 판에 없는 파일은 다른 지금 판의 파일로 (운영자 요청, 2026-12-06 — DL-0055 1판 PDF + 개정판)
  const src = kind => ok(e[kind]) ? e : (b.editions || []).filter(x => x.current && ok(x[kind])).pop() || e;
  const add = (kind, k, name) => {
    const se = src(kind), x = se[kind]; if (!ok(x)) return;
    if (x.mode === 'link') { f.push({ k, name, ext: true, url: fileUrl(x.url), site: x.site || '제공처 사이트' }); return; }
    if (/^https?:/.test(x.url)) { f.push({ k, name, ext: false, url: x.url }); return; }
    (DOWNLOADS[b.id] = DOWNLOADS[b.id] || {})[kind] = { key: x.url.replace(/^\//, ''), name: dlName(b, se, kind) };
    f.push({ k, name, ext: false, url: `/download/${b.id}/${kind}` });
  };
  add('pdf', 'PDF', both ? 'PDF (화면용)' : 'PDF');
  // 화면용 PDF 여러 개 — 판의 pdf_more [{name, mode, url, site, created}] 마다 '확대본 PDF 내려받기'처럼 단추 하나 (운영자 요청, 2026-12-20 — 고요한소리 『초전법륜경』 독송본·확대본)
  { const mo = (e.pdf_more || []).some(ok) ? e : (b.editions || []).filter(x => x.current && (x.pdf_more || []).some(ok)).pop() || e;
    (mo.pdf_more || []).forEach((x, i) => {
      if (!ok(x)) return; const kind = 'pdf_more_' + (i + 1), name = pdfMoreLab(x, i);
      if (x.mode === 'link') { f.push({ k: 'PDF', name, ext: true, url: fileUrl(x.url), site: x.site || '제공처 사이트' }); return; }
      if (/^https?:/.test(x.url)) { f.push({ k: 'PDF', name, ext: false, url: x.url }); return; }
      (DOWNLOADS[b.id] = DOWNLOADS[b.id] || {})[kind] = { key: x.url.replace(/^\//, ''), name: dlName(b, mo, kind) };
      f.push({ k: 'PDF', name, ext: false, url: `/download/${b.id}/${kind}` });
    }); }
  add('pdf_print', 'PDF', ok(e.pdf_cover) ? 'PDF (인쇄용 본문)' : 'PDF (인쇄용)');
  add('pdf_cover', 'PDF', 'PDF (인쇄용 표지)');
  add('epub', 'EPUB', 'EPUB');
  add('hwp', 'HWP', 'HWP (한글 파일)');
  if (e.reader) f.push({ k: '온라인 읽기', name: '온라인 읽기' });
  return f;
}
// 판 표시: '개정판 발행 2024년 7월 20일' (발행일 글에 판 이름이 이미 있으면 그대로)
const edText = e => { const l = (e.label || '').trim(), p = (e.published || e.published_ebook || '').trim(); if (!p) return l; if (!l || p.includes(l)) return p; return `${l} 발행 ${p}`; };
// 펴낸 이력: 판마다 종이책 발행일과 전자책 발행일을 모두, 날짜 순서대로
const ymdKey = t => { const m = String(t || '').match(/(\d{4})\D+(\d{1,2})\D+(\d{1,2})/); return m ? m[1] + m[2].padStart(2, '0') + m[3].padStart(2, '0') : ''; };
function edHistory(b) {
  const out = [];
  for (const e of b.editions || []) {
    // 판 이름에 '종이책'·'전자책'이 이미 있으면 빼고 씀 — '종이책 초판 종이책 발행' 처럼 두 번 나오지 않게 (운영자 요청, 2026-11-28)
    const l = (e.label || '').replace(/\s*(종이책|전자책)\s*/g, ' ').trim(), p = (e.published || '').trim(), pe = (e.published_ebook || '').trim();
    if (p) out.push({ k: ymdKey(p), t: p.includes('종이책') ? p : l && p.includes(l) ? p.replace(l, `${l} 종이책`) : `${l ? l + ' ' : ''}종이책 발행 ${p}` });
    if (pe) out.push({ k: ymdKey(pe), t: pe.includes('전자책') ? pe : `${l ? l + ' ' : ''}전자책 발행 ${pe}` });
    if (!p && !pe && l) out.push({ k: '', t: l });
  }
  return out.sort((a, b) => (a.k || '99999999').localeCompare(b.k || '99999999')).map(x => x.t);
}
// 목차: 한 줄에 하나. 단계는 번호 모양으로 알아봄 — Ⅰ.·제1장·제1부(큰 단계) > 1.·<부록>(중간) > 1)·(1)(작은 단계).
// 번호가 없는 줄은 큰 단계가 나온 뒤면 중간 단계로. 앞에 공백 2칸 또는 '-' 를 붙이면 바로 위보다 한 단계 아래.
// 줄 끝 쪽수(' 15', '... 15', '| 15')는 오른쪽에
// □ 안 번호('□5 대념처경') → 네모 테두리 번호 (운영자 요청, 2026-11-16 — app.js boxNum 과 같음)
const boxNum = h => h.replace(/□\s*(\d{1,3})\s*/g, '<span class="boxnum">$1</span>');
function contentsHtml(t) {
  const BIG = /^(제\s*\d+\s*[장부편권]|[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ]+\.|[IVX]+\.\s)/, MID = /^(\d+\.\s|<부록>|\[부록\]|부록\s)/, SMALL = /^(\d+\)\s|\(\d+\)\s|[①-⑳])/;
  let seenBig = false, last = 0;
  const rows = t.split('\n').map(l => l.replace(/\s+$/, '')).filter(l => l.trim()).map(l => {
    const sub = /^(\s{2,}|\t|-\s)/.test(l); let x = l.replace(/^[\s\-]+/, '');
    let pg = ''; const m = x.match(/^(.*?\S)(?:\s*[.·…]{2,}\s*|\s*\|\s*|\s+)(\d{1,4})$/); if (m) { x = m[1]; pg = m[2]; }
    // **…** 로 감싼 줄은 굵게, 큰 단계 (묶음 제목 — 예: DL-0038 '【 테라와다 불교사 교재】', 운영자 요청 2026-11-20)
    const bold = /^\*\*(.+)\*\*$/.test(x); if (bold) x = x.slice(2, -2).trim();
    let lv = bold || BIG.test(x) ? 0 : MID.test(x) ? 1 : SMALL.test(x) ? 2 : sub ? Math.min(last + 1, 2) : seenBig ? 1 : 0;
    if (bold || BIG.test(x)) seenBig = true;  // 표시 없는 첫 줄들(• 역자 서문 · • 프라 아짠 문…)은 같은 단계로 (운영자 요청, 2026-11-21 DL-0040)
    if (!sub && !SMALL.test(x)) last = lv;
    return { lv, x, pg, bold };
  });
  const min = Math.min(...rows.map(r => r.lv));
  return `<ol class="toc static">${rows.map(r => `<li class="lv${r.lv - min}"><span>${r.bold ? `<b>${boxNum(esc(r.x))}</b>` : boxNum(esc(r.x))}</span>${r.pg ? `<span>${esc(r.pg)}</span>` : ''}</li>`).join('')}</ol>`;
}

// 관리 화면에서 적는 소개 글(책 소개·저자/옮긴이 소개·스승/단체 소개)은 엔터 한 번도 줄 바꿈으로 (운영자 요청, 2026-12-20)
const mdBr = x => marked.parse(String(x), { breaks: true });
// 책 페이지 아래쪽: 책 소개 · 저자 소개 · 옮긴이 소개 · 목차
function bookSections(b, e, t) {
  const has = x => x && String(x).trim();
  const secs = [];
  if (has(b.description)) secs.push({ id: 'intro', name: '책 소개', html: `<div class="desc lead-first">${mdBr(b.description)}</div>` });
  const person = text => `<div class="person-card"><div class="desc">${mdBr(text)}</div></div>`;  // 책 소개의 저자·옮긴이 소개 안 이름은 링크하지 않음 (운영자 요청, 2026-12-13)
  if (has(b.author_intro)) secs.push({ id: 'author', name: '저자 소개', html: person(b.author_intro) });
  if (has(b.translator_intro)) secs.push({ id: 'translator', name: b.translator_intro_title || '옮긴이 소개', html: person(b.translator_intro) });
  if (e.reader) secs.push({ id: 'toc', name: '목차', html: `<div id="tocMount" data-manifest="${esc(readerManifest(b))}" data-book="${b.id}"></div>` });
  else if (has(b.contents)) secs.push({ id: 'toc', name: '목차', html: contentsHtml(b.contents) });
  if (!secs.length) return '';
  return `${secs.length > 1 ? `<nav class="sec-nav" aria-label="책 정보 바로 가기">${secs.map(x => `<a href="#sec-${x.id}">${x.name}</a>`).join('')}</nav>` : ''}${secs.map(x => `<section class="bsec" id="sec-${x.id}"><h2 class="bsec-h">${wheel('bsec-w')}<span>${x.name}</span></h2>${x.html}</section>`).join('')}`;
}
// 발행일 칸: 앞의 '초판 발행' 같은 판 이름은 빼고 날짜만
const pubDate = x => { let p = (x.published || '').trim(); const l = (x.label || '').trim(); if (l && p.startsWith(l)) p = p.slice(l.length).trim(); return p.replace(/^발행\s*/, '').trim(); };
const edHasFile = x => ['pdf', 'pdf_print', 'pdf_cover', 'epub', 'hwp'].some(k => x[k] && x[k].mode && x[k].mode !== 'none' && x[k].url) || (x.pdf_more || []).some(y => y && y.mode && y.mode !== 'none' && y.url) || !!x.reader;
const uniqK = f => [...new Map(f.map(x => [x.k, x])).values()];
// 오디오북 정보 (관리자 화면 '오디오북 정보': 낭독자·제작기관·제작년도·원본 출처) (운영자 요청, 2026-11-11)
const abInfo = b => { const a = b.audiobook || {}; const t = x => String(x || '').trim(); return { narrator: t(a.narrator), producer: t(a.producer), made: t(a.made), source: t(a.source), note: t(a.source_note) }; };
const abInfoHtml = b => { const a = abInfo(b); const parts = [a.narrator && `낭독 ${esc(a.narrator)}`, a.producer && `제작 ${esc(a.producer)}`, a.made && `제작년도 ${esc(a.made)}`].filter(Boolean); const src = [a.source && `<a href="${esc(a.source)}" target="_blank" rel="noopener">원본 출처 ↗</a>`, a.note && esc(a.note)].filter(Boolean); return parts.concat(src).join(' · '); };
// 내려받을 때 파일 이름: 책제목_날짜.pdf (날짜 = 그 파일의 '이 파일 만든 날', 없으면 발행일)
function ymd(t) {
  const m = String(t || '').match(/(\d{4})\s*[.\-/년]\s*(\d{1,2})(?:\s*[.\-/월]\s*(\d{1,2}))?/);
  if (!m) { const y = String(t || '').match(/(\d{4})/); return y ? y[1] : ''; }
  return m[1] + '-' + m[2].padStart(2, '0') + (m[3] ? '-' + m[3].padStart(2, '0') : '');
}
// 원본 출처가 어느 파일의 것인지 (비우거나 '모든 파일'이면 표시 안 함)
// 라이선스 이름 → 설명 페이지(한국어) 링크. '저작권자 허락'처럼 맞는 페이지가 없으면 글자만
// 글 속의 링크 주소(https://…, www.…, 도메인/…)를 누를 수 있는 링크로
const linkify = t => esc(t).replace(/\b((?:https?:\/\/|www\.)[^\s<>"'()（）\u3131-\u318e\uac00-\ud7a3]+|(?<![@\w.-])[a-z0-9-]+(?:\.[a-z0-9-]+)*\.(?:kr|com|net|org|io|me|co)(?![@\w])(?:\/[^\s<>"'()（）\u3131-\u318e\uac00-\ud7a3]*)?)/gi, m => {
  const tail = (m.match(/[.,);:!?]+$/) || [''])[0], u = m.slice(0, m.length - tail.length);
  const href = /^https?:\/\//i.test(u) ? u : 'https://' + u;
  return `<a href="${href}" target="_blank" rel="noopener">${u}</a>${tail}`;
});
const LIC_URL = {
  'CC BY-NC-ND': 'https://creativecommons.org/licenses/by-nc-nd/4.0/deed.ko',
  'CC BY-NC-SA': 'https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ko',
  'CC BY-NC': 'https://creativecommons.org/licenses/by-nc/4.0/deed.ko',
  'CC BY-ND': 'https://creativecommons.org/licenses/by-nd/4.0/deed.ko',
  'CC BY-SA': 'https://creativecommons.org/licenses/by-sa/4.0/deed.ko',
  'CC BY': 'https://creativecommons.org/licenses/by/4.0/deed.ko',
  'CC0': 'https://creativecommons.org/publicdomain/zero/1.0/deed.ko',
  '자유 이용(퍼블릭 도메인)': 'https://creativecommons.org/publicdomain/mark/1.0/deed.ko'
};
// 라이선스 쉬운 설명 (단순 화면 '라이선스' 항목, 운영자 요청 2026-11-18)
const LIC_INFO = {
  'CC BY-NC-ND': ['저작자표시-비영리-변경금지', ['출처(지은이·옮긴이·펴낸 곳)를 밝히면 누구나 자유롭게 복사하고 나눌 수 있습니다.', '판매 등 영리 목적으로는 쓸 수 없습니다.', '내용을 고치거나 덧붙여 배포할 수 없습니다.']],
  'CC BY-NC-SA': ['저작자표시-비영리-동일조건변경허락', ['출처(지은이·옮긴이·펴낸 곳)를 밝히면 누구나 자유롭게 복사하고 나눌 수 있습니다.', '판매 등 영리 목적으로는 쓸 수 없습니다.', '내용을 고치거나 덧붙여 새로 만들 수 있지만, 그렇게 만든 것도 같은 조건(CC BY-NC-SA)으로 나누어야 합니다.']],
  'CC BY-NC': ['저작자표시-비영리', ['출처를 밝히면 누구나 자유롭게 복사하고 나눌 수 있고, 고쳐 쓸 수도 있습니다.', '판매 등 영리 목적으로는 쓸 수 없습니다.']],
  'CC BY-ND': ['저작자표시-변경금지', ['출처를 밝히면 누구나 자유롭게 복사하고 나눌 수 있습니다.', '내용을 고치거나 덧붙여 배포할 수 없습니다.']],
  'CC BY-SA': ['저작자표시-동일조건변경허락', ['출처를 밝히면 누구나 자유롭게 복사하고 나누고 고쳐 쓸 수 있습니다.', '고쳐서 나눌 때는 같은 조건(CC BY-SA)으로 나누어야 합니다.']],
  'CC BY': ['저작자표시', ['출처를 밝히면 누구나 자유롭게 복사하고 나누고 고쳐 쓸 수 있습니다.']],
  'CC0': ['퍼블릭 도메인 기증', ['조건 없이 누구나 자유롭게 쓸 수 있습니다.']],
  '자유 이용(퍼블릭 도메인)': ['퍼블릭 도메인', ['조건 없이 누구나 자유롭게 쓸 수 있습니다.']],
  '저작권자 허락': ['', ['저작권자의 허락을 받아 법보시로 올린 책입니다.', '다른 곳에 복사하거나 배포하려면 저작권자의 허락이 필요합니다.']]
};
const licHtml = l => LIC_URL[String(l || '').trim()] ? `<a href="${LIC_URL[String(l).trim()]}" target="_blank" rel="noopener license">${esc(l)} ↗</a>` : esc(l || '—');
const SRC_FILE = { pdf: 'PDF(화면용)', pdf_print: 'PDF(인쇄용)', pdf_cover: 'PDF(인쇄용 표지)', epub: 'EPUB', hwp: 'HWP(한글 파일)' };
const safeName = s => String(s).replace(/[\\/:*?"<>|\u0000-\u001f]+/g, ' ').replace(/\s+/g, ' ').trim();
const DOWNLOADS = {};
function dlName(b, e, kind) {
  const print = kind === 'pdf_print' || kind === 'pdf_cover';
  const more = /^pdf_more_(\d+)$/.exec(kind);
  if (more) {  // 화면용 PDF 더: '책제목_확대본_날짜.pdf'
    const x = (e.pdf_more || [])[+more[1] - 1] || {}, nm = String(x.name || '').trim().replace(/\s*pdf$/i, '').trim();
    const d = ymd(x.created) || ymd(e.file_created);
    return safeName(`${b.title}${nm ? '_' + nm : '_' + more[1]}${d ? '_' + d : ''}`) + '.pdf';
  }
  const ext = kind === 'epub' ? 'epub' : kind === 'hwp' ? ((/\.(hwpx?)$/i.exec((e.hwp || {}).url || '') || [, 'hwp'])[1].toLowerCase()) : 'pdf';
  const tag = { pdf_print: e.pdf_cover && e.pdf_cover.url ? '_인쇄용_본문' : '_인쇄용', pdf_cover: '_인쇄용_표지' }[kind] || '';
  // '파일 만든 날'을 넣은 파일만 이름 끝에 날짜를 붙이고, 비워 둔 파일은 날짜 없이 (운영자 요청, 2026-11-09)
  const d = ymd((e[kind] || {}).created) || ymd(print ? e.file_created_print : e.file_created);
  return safeName(`${b.title}${tag}${d ? '_' + d : ''}`) + '.' + ext;
}
const hasText = b => { const e = curEd(b), t = TEXTS[b.id]; return !!(t && (!t.edition || t.edition === e.label || curLabels(b).includes(t.edition))); };
// 법보시 도서관에 보일 책: 온라인 읽기나 내려받을 파일이 하나라도 있는 책 (없는 책은 我無말들 출판사 쪽에만)
const LIB_OK = b => hasText(b) || formats(b).length > 0;
// 점자 파일만 등록한 책(온라인 읽기·PDF 등 없이 점자 파일만)은 단순 화면 목록에만 보임 — 단순 화면을 만드는 동안만 LIB_SIMPLE 을 켬 (운영자 요청, 2026-11-20)
let LIB_SIMPLE = false;
const brlOnly = b => !LIB_OK(b) && (b.braille || []).some(o => o && o.mode !== 'none' && String(o.url || '').trim());
const LIB = () => BOOKS.filter(b => LIB_OK(b) || (LIB_SIMPLE && brlOnly(b)));
// 글 파일(TXT) — 점자정보단말기(한소네 등)·데이지 플레이어·화면 낭독기용, 본문 글에서 저절로 만듦 (운영자 요청, 2026-11-18)
// 꾸밈 표시(** °° @@ == §§ {{ }})는 빼고 글자는 그대로, 장 제목 '■', 쪽 표시 '[N쪽]', 각주 '[각주 N]', 그림은 설명만, 구분선·장식 그림은 뺌
const TXT_DECO = /^(구분 ?장식|구분선|장식|꾸밈|무늬|법륜|사자상 그림|보리수 잎 그림)$/;
const txtSafe = s => String(s || '').replace(/[\\/:*?"<>|\u0000-\u001f]/g, ' ').replace(/\s+/g, ' ').trim().slice(0, 80).replace(/[.\s]+$/, '') || '책';
const txtName = (b, nopg) => `${txtSafe(b.title)}${nopg ? '_듣기용' : ''}.txt`;  // nopg: 쪽 표시를 뺀 듣기용 판 (운영자 요청, 2026-12-07 — 단순 화면)
const txtOk = b => hasText(b) && !b.no_copy;
// 듣기용 글 파일: 줄 첫머리 꾸밈 기호(☸ ❦ ◈ ▣ ♠ ❖ ⊙ ☞ 📖 ■ □ • ● 등 — 유니코드 '기타 기호'와 글머리 점)는 화면 낭독기가 '진리의 수레바퀴'·'black diamond minus white X'처럼 읽어서 뺌. 글자·숫자·괄호·따옴표·※·＊·줄표·≪ 는 그대로 (운영자 요청, 2026-12-07)
const TXT_DECO_RE = /^(\s*)(?:(?:[\p{So}\u2022\u2219\u25E6\u2023\u2043\u2230\u2299\uFE0F\u200D]|\p{Extended_Pictographic})+\s*)+/u;
const txtUndeco = l => { const m = l.match(TXT_DECO_RE); if (!m) return l; const r = l.slice(m[0].length); return r ? m[1] + r : '―'; };  // 기호만 있던 구분 줄(❦·◈◈◈◈◈·♠ ♠ ♠)은 가로줄 ― 하나로 (운영자 결정, 2026-12-07)
// 짝을 이룬 꾸밈 표시만 뺌 — 읽기 화면 boldMark 와 같은 규칙(문단 단위), 인쇄된 '***선원'·'불기 **년'·'§§16~18' 같은 글자는 그대로 (2026-11-18 검수)
const txtPairs = s => String(s).replace(/__(?=[^_\s])([\s\S]*?[^_\s])__/g, '$1').replace(/\*\*(?!\s|\*\*)([\s\S]*?[^\s*])\*\*/g, '$1').replace(/==(?=\S)([\s\S]*?\S)==/g, '$1').replace(/\{\{([\s\S]*?)\}\}/g, '$1').replace(/@@([\s\S]*?)@@/g, '$1').replace(/°°([\s\S]*?)°°/g, '$1').replace(/§§([\s\S]*?)§§/g, '$1');
function txtInline(s) {
  const t = txtPairs(String(s));
  return t.replace(/\[\^([^\]]+)\]/g, '[각주 $1]').replace(/ㆍ/g, '·');
}
// 그림 자리: '[그림: 그림]'·'[그림: 사진]'처럼 겹치지 않게 (2026-11-18 다시 검수)
const txtFig = a => /^(그림|사진)$/.test(a) ? `[${a}]` : a === '표' ? '[표 그림]' : /(그림|사진|표|지도|가계도|서명|마크)$/.test(a) ? `[${a}]` : `[그림: ${a}]`;
// 문단에 붙이는 사이트 안내 (텍스트 JSON p_site [{at: 문단 첫머리, text, link: {book, at: 그 책 문단 첫머리, label}}]) — 링크는 그 책의 쪽 순번·문단으로 (운영자 요청, 2026-11-22)
function pSiteOf(id) {
  const t = TEXTS[id]; if (!t || !t.p_site) return null;
  const paraSplit = x => String(x || '').split(/\n\s*\n/).map(q => q.trim().split('\n').map(l => l.trim()).join('\n')).filter(Boolean);
  return t.p_site.map(x => {
    const o = { at: String(x.at || ''), text: String(x.text || ''), ...(x.line ? { line: true } : {}), ...(x.par ? { par: true } : {}) };  // par: 원서 대조를 켰을 때만 보임 (2026-12-20)  // line: 문단 전체 뒤가 아니라 at 으로 시작하는 줄 바로 아래 (2026-11-22)
    const L = x.link;
    if (L && L.book && L.at) {
      const tt = TEXTS[L.book]; let hit = null;
      if (tt) tt.pages.forEach((pg, i) => paraSplit(pg.text).forEach((q, k) => { if (!hit && q.replace(/\*\*|°°|==/g, '').startsWith(L.at)) hit = { n: i + 1, k }; }));
      if (!hit) throw new Error(`p_site 링크 문단을 찾지 못함: ${id} → ${L.book} '${L.at}'`);
      o.label = String(L.label || '연결된 문단 보기'); o.book = L.book;
      o.href = `/read/${L.book}/${hit.n}?s=${hit.k}`;  // 끝에 / 를 붙이면 _redirects(/read/:id/:page)에 맞지 않아 404 (2026-11-22) o.shref = `/simple/book/${L.book}/read/?p=${hit.n}&s=${hit.k}`;
    }
    return o;
  });
}
function bookTxt(b, nopg, cuts) {  // cuts(배열)를 주면 장이 시작하는 줄 자리를 모으고 줄 배열을 그대로 돌려줌 — 도서관 MCP 의 장 글(tools/mcp_data.mjs)
  const t = TEXTS[b.id], e = curEd(b), say = t.say || {}, ix = indexOf(b.id);
  const chaps = t.toc.filter(x => !/^\s/.test(x.title));
  const out = [b.title];
  if (b.subtitle) out.push(b.subtitle);
  for (const x of [b.byline, b.translator]) if (x) out.push(String(x));
  const pub = [e.publisher_print || e.publisher_ebook, e.label, e.date || e.year].filter(Boolean).join(', '); if (pub) out.push(pub);
  if (b.license) out.push('이용 조건: ' + b.license);
  out.push(`출처: 붓다담마 법보시 도서관 ${(S.site_url || 'https://dhammadana.kr').replace(/\/$/, '')}/book/${b.id}/`);
  if (nopg) out.push('이 파일은 화면 낭독기로 듣기 편하도록 쪽 표시를 뺀 판입니다. 쪽 번호가 필요하면 쪽수가 있는 글 파일을 받으세요.');
  out.push('');
  if (chaps.length > 1) { out.push('차례'); chaps.forEach(c => out.push(`${nopg ? '' : '- '}${c.title.trim()}${c.label && !nopg ? ` (${c.label}쪽)` : ''}`)); out.push(''); }
  const norm = x => txtInline(x).replace(/^(##|\^\^|::|>>|\+\+|\|\||%%)\s*/, '').replace(/[\s.,·:()\[\]「」『』'"‘’“”]/g, '');
  t.pages.forEach((pg, pi) => {
    const n = pi + 1, starts = chaps.filter(c => c.page === n);
    let paras = pg.text ? pg.text.split(/\n\s*\n/) : [];
    const head = starts.find(c => !c.at), mids = starts.filter(c => c.at);
    if (head) { if (cuts) cuts.push({ i: out.length, title: head.title.trim(), page: n }); out.push('', '', (nopg ? '' : '■ ') + head.title.trim(), ''); }
    if (pg.label && !nopg) out.push(`[${pg.label}쪽]`);
    let firstHead = head ? norm(head.title) : null, seen = 0;
    for (let q of paras) {
      q = q.trim(); if (!q) continue; const raw0 = q; q = txtPairs(q);
      const mid = mids.find(c => norm(q).startsWith(norm(c.at)));
      if (mid) { if (cuts) cuts.push({ i: out.length, title: mid.title.trim(), page: n }); out.push('', '', (nopg ? '' : '■ ') + mid.title.trim(), ''); firstHead = norm(mid.title); seen = 0; }
      seen++;
      if (firstHead && seen <= 3 && norm(q) === firstHead) continue;  // 장 제목과 같은 첫머리 제목은 한 번만
      if (/^\[\[색인\]\]$/.test(q)) {
        if (ix) for (const part of ix.parts) { out.push('', `${part.part || ''} ${part.title || ''}`.trim(), ''); for (const r of part.rows || []) out.push(r.map((c, i) => i === r.length - 1 && typeof c === 'number' ? c + '쪽' : c).filter(c => c !== '' && c != null).join(' / ')); }
        continue;
      }
      const lines = [];
      for (let l of q.split('\n')) {
        l = l.replace(/\s+$/, '');
        const im = l.match(/^!\[([^\]]*)\]\(([^)]+)\)$/);
        if (im) { const alt = im[1].replace(/^#/, '').trim(); if (say[im[2]]) lines.push('[그림 내용] ' + txtInline(say[im[2]]).replace(/\n+/g, ' / ')); else if (alt && !TXT_DECO.test(alt)) lines.push(txtFig(txtInline(alt))); continue; }
        if (/^\s*~\s*$/.test(l)) { lines.push(''); continue; }
        if (/^\s*\|?\s*:?-{3,}/.test(l) && /\|/.test(l)) continue;  // 표 구분 줄
        if (/^\s*\|/.test(l)) { lines.push(l.replace(/^\s*\||\|\s*$/g, '').split('|').map(c => txtInline(c.trim())).filter(Boolean).join(' / ')); continue; }
        if (/^%%\s?/.test(l) || (lines.length && /^%%/.test(q))) {  // 차례 줄: '-' 단계는 들여쓰기, ' | 18' 은 쪽 번호
          l = l.replace(/^%%\s?/, ''); const d = (l.match(/^-+/) || [''])[0].length; l = l.replace(/^-+\s*/, '');
          l = l.replace(/\s+\|\s+([^|]+)$/, nopg ? '' : ', $1쪽'); lines.push('  '.repeat(d) + txtInline(l)); continue;
        }
        l = l.replace(/^\[\^([^\]]+)\]:\s*/, '[각주 $1] ').replace(/^(##|\^\^|::|>>|\+\+|\|\|)\s*/, '').replace(/^\|\s+(?=[^|]*$)/, '');  // '>> | 숫자는 게송 번호임'처럼 구분 막대로 시작하는 한 줄 (2026-11-18 다시 검수)
        lines.push(txtInline(l));
      }
      for (const ps of pSiteOf(b.id) || []) if (!ps.par && ps.line && raw0.startsWith(ps.at) && lines.length > 1) lines.splice(1, 0, `[사이트 안내] ${ps.text}${ps.href ? ` (${ps.label}: ${SITE_URL}${ps.href})` : ''}`);  // 첫 줄 바로 아래 (2026-11-22)
      out.push(lines.join('\n').trim(), '');
      for (const ps of pSiteOf(b.id) || []) if (!ps.par && raw0.startsWith(ps.at) && !ps.line) out.push(`[사이트 안내] ${ps.text}${ps.href ? ` (${ps.label}: ${SITE_URL}${ps.href})` : ''}`, '');  // 문단에 붙인 사이트 안내 (2026-11-22)
      for (const [fn, note] of Object.entries(t.fn_site || {})) if (raw0.includes(`[^${fn}]`) && !raw0.includes(`[^${fn}]:`)) out.push(`[각주 ${fn} — 사이트 안내] ${note}`, '');  // 인쇄본에 풀이가 없는 각주 (2026-11-19)
    }
  });
  if (cuts) return out;
  let all = out.join('\n');
  if (nopg) all = all.split('\n').map(txtUndeco).join('\n');  // 듣기용: 줄 첫머리 꾸밈 기호를 뺌 (운영자 요청, 2026-12-07)
  return '﻿' + all.replace(/\n{4,}/g, '\n\n\n').replace(/\n/g, '\r\n');
}

const readerManifest = b => { const e = curEd(b); if (hasText(b)) return `/texts/${b.id}.json`; return e.reader ? fileUrl(`reader/${b.id}/${encodeURIComponent(e.label || 'ed')}/manifest.json`) : ''; };

// 창고(R2)에서 지워진 파일은 단추를 숨김: 사이트를 만들 때 파일이 실제로 있는지 확인
// (인터넷이 안 되는 곳에서 만들 때는 확인을 건너뛰고 그대로 둠)
const HEADS = {};  // 앱 연동 목록(api/v1)에 파일 크기·ETag 를 넣으려고 기억해 둠
async function exists(url) {
  try {
    const ac = new AbortController(); const to = setTimeout(() => ac.abort(), 10000);
    const r = await fetch(url, { method: 'HEAD', signal: ac.signal }); clearTimeout(to);
    if (r.ok) HEADS[url] = { size: +r.headers.get('content-length') || null, etag: (r.headers.get('etag') || '').replace(/^W\//, '').replace(/"/g, '') || null, modified: r.headers.get('last-modified') ? new Date(r.headers.get('last-modified')).toISOString() : null };
    return r.status === 404 ? false : true;
  } catch (e) { return true; }
}
{
  const jobs = [];
  for (const b of BOOKS) for (const e of (b.editions || [])) {
    if (!e.current) continue;
    for (const k of ['pdf', 'pdf_print', 'pdf_cover', 'epub', 'hwp']) {
      const x = e[k];
      if (x && x.mode === 'file' && x.url && !/^https?:/.test(x.url)) jobs.push(exists(fileUrl(x.url)).then(ok => { if (!ok) { console.warn(`[파일 없음] ${b.id} ${k}: ${x.url} → 단추 숨김`); x.mode = 'none'; } }));
    }
    for (const x of e.pdf_more || []) if (x && x.mode === 'file' && x.url && !/^https?:/.test(x.url)) jobs.push(exists(fileUrl(x.url)).then(ok => { if (!ok) { console.warn(`[파일 없음] ${b.id} PDF ${x.name || ''}: ${x.url} → 단추 숨김`); x.mode = 'none'; } }));
    if (TEXTS[b.id] && (!TEXTS[b.id].edition || TEXTS[b.id].edition === e.label)) { e.reader = true; continue; }
    if (e.reader) jobs.push(exists(fileUrl(`reader/${b.id}/${encodeURIComponent(e.label || 'ed')}/manifest.json`)).then(ok => { if (!ok) { console.warn(`[파일 없음] ${b.id} 온라인 읽기 → 숨김`); e.reader = false; } }));
  }
  await Promise.all(jobs);
}
// 같은 언어의 원서가 여럿인 책만 (운영자 요청, 2026-12-24 — zip 하나로 내려받기): 파일을 한 번 읽어 크기·ETag·CRC32 를 재 둠
//   → 내려받을 때 서버가 셈하지 않고 바로 이어 보냄. 못 읽으면 비워 두고 서버가 보내면서 잼. 창고에 없는 파일은 뺌
const ORIG_META = {};
{
  const table = () => { const T = new Int32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; T[n] = c; } return T; };
  const zlib = await import('node:zlib'); let T;
  const crc = zlib.crc32 || ((d, v = 0) => { T = T || table(); let c = ~v; for (let i = 0; i < d.length; i++) c = T[(c ^ d[i]) & 255] ^ (c >>> 8); return ~c >>> 0; });
  for (const b of BOOKS) {
    const L = (b.originals || []).filter(o => o && o.lang && o.mode !== 'none' && o.mode !== 'link' && String(o.url || '').trim() && !/^https?:/.test(String(o.url).trim()));
    for (const o of L.filter(o => L.filter(q => q.lang === o.lang).length > 1)) {
      const key = String(o.url).trim().replace(/^\//, '');
      try {
        const res = await fetch(encodeURI(fileUrl(key)), { signal: AbortSignal.timeout(180000) });
        if (res.status === 404) { console.warn(`[파일 없음] ${b.id} 원서: ${key} → 단추 숨김`); o.mode = 'none'; continue; }
        if (!res.ok) throw new Error('HTTP ' + res.status);
        let v = 0, size = 0; for await (const c of res.body) { v = crc(c, v); size += c.length; }
        ORIG_META[key] = { size, crc: v >>> 0, etag: (res.headers.get('etag') || '').replace(/^W\//, '').replace(/"/g, '') };
      } catch (e) { console.warn(`[원서 묶음] ${b.id} ${key} 를 읽지 못함(${e.message}) → 내려받을 때 서버가 셈`); }
    }
  }
}
// 오디오북 (운영자 요청, 2026-11-10): content/audiobooks/<ID>.json — 소리 파일이 파일 저장소에 모두 있을 때만 읽기 화면에 🎧 단추
const AUDIO = {};
if (fs.existsSync(C('audiobooks'))) {
  const jobs = [];
  for (const f of fs.readdirSync(C('audiobooks')).filter(f => /^DL-\d{4}\.json$/.test(f))) {
    const a = JSON.parse(fs.readFileSync(C('audiobooks/' + f), 'utf8'));
    if (!a.book || !(a.chapters || []).length) continue;
    jobs.push(Promise.all(a.chapters.map(async c => {
      if (process.env.DD_AUDIO_OK) return true;  // 로컬 검사용: 저장소 확인 없이 단추 켬
      try { const ac = new AbortController(); const to = setTimeout(() => ac.abort(), 10000); const r = await fetch(fileUrl(c.file), { method: 'HEAD', signal: ac.signal }); clearTimeout(to); return r.ok; } catch (e) { return false; }
    })).then(oks => { if (oks.every(Boolean)) AUDIO[a.book] = a; else console.warn(`[오디오북 파일 없음] ${a.book}: ${oks.filter(x => !x).length}개 장의 소리 파일이 저장소에 없음 → 🎧 단추 숨김`); }));
  }
  await Promise.all(jobs);
}

/* ---------- 도구 ---------- */
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const sayDate = d => String(d || '').replace(/(\d{4})-(\d{1,2})-(\d{1,2})/g, (m, y, mo, da) => `${y}년 ${+mo}월 ${+da}일`);
const slugT = s => encodeURIComponent(s);
// 주 메뉴. 맨 끝 '그림책'은 그림책 사이트(storybooks.dhammadana.kr), '빠알리어 공부'는 palistudy.dhammadana.kr 로 감 (운영자 요청, 2026-11-24·2026-12-07)
const NAV = [['/about/', '소개', 'about'], ['/press/', '我無말들 출판사', 'press'], ['/library/', '법보시 도서관', 'library'], ['/dhammatalk/', '법문 바로 듣기', 'dhammatalk'], ['/links/', '추천·협력 사이트', 'links'], ['/news/', '소식', 'news'], ['/terms/', '용어 사전', 'terms'], ['https://storybooks.dhammadana.kr/', '그림책', 'storybooks'], ['https://palistudy.dhammadana.kr/', '빠알리어 공부', 'palistudy']];
const wheel = cls => `<svg class="${cls}" viewBox="0 0 40 40" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="1.4"><circle cx="20" cy="20" r="15"/><circle cx="20" cy="20" r="3.2"/><path d="M20 5v30M5 20h30M9.4 9.4l21.2 21.2M30.6 9.4L9.4 30.6"/></g></svg>`;

// 검색엔진용 책 정보 (schema.org Book). 책 JSON 에 있는 것만 씀 — 없는 정보는 넣지 않음
const SITE_URL = S.site_url.replace(/\/$/, '');
function bookLd(b, e, t) {
  const o = { '@context': 'https://schema.org', '@type': 'Book', name: b.title, url: `${SITE_URL}/book/${b.id}/`, inLanguage: 'ko' };
  if (b.subtitle) o.alternativeHeadline = b.subtitle;
  if (b.original_title) o.alternateName = b.original_title;
  if (b.cover) o.image = encodeURI(SITE_URL + b.cover);
  if (b.description) o.description = String(b.description).replace(/\s+/g, ' ').slice(0, 500);
  const who = t ? t.name : String(b.byline || '').replace(/\s*(엮음|지음|저|편저|설법|법문|씀)$/, '');
  if (who) o.author = { '@type': 'Person', name: who };
  if (b.translator) o.translator = { '@type': 'Person', name: String(b.translator).replace(/\s*(옮김|번역|역)$/, '') };
  if (e) {
    const pub = e.publisher_print || e.publisher_ebook;
    if (pub) o.publisher = { '@type': 'Organization', name: pub };
    if (e.isbn || e.isbn_ebook) o.isbn = e.isbn || e.isbn_ebook;
    if (e.page_count) o.numberOfPages = +e.page_count || undefined;
    const d = ymd(e.published || e.published_ebook); if (d) o.datePublished = d;
    if (e.label) o.bookEdition = e.label;
  }
  const topics = [...(b.main || []), ...(b.topics || [])]; if (topics.length) o.keywords = topics.join(', ');
  if (b.book_type) o.genre = b.book_type;
  o.isAccessibleForFree = true;
  return o;
}

function layout({ title, nav = '', page = '', body, desc = '', image = '', ld = null, simple = '' }) {  // simple: 이 화면에 맞는 단순 화면 주소 — 단순 모드를 고른 기기는 그리로 (운영자 요청, 2026-11-18)
  const t = title ? `${title} · ${S.site_name}` : `${S.site_name} · 테라와다불교 도서관`;  // 첫 화면 제목에 '테라와다불교' (검색용, 운영자 요청 2026-11-10 — 2026-12-06 운영자 결정: 짧게 바꾸지 않고 이대로 둠)
  const P = S.publisher;
  return `<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(t)}</title>
${ld ? `<script type="application/ld+json">${JSON.stringify(ld).replace(/</g, '\\u003c')}</script>\n` : ''}<meta name="naver-site-verification" content="227f6f00a39d09eabb4c1c916b1a7dcf371a12df">
<meta name="google-site-verification" content="BMBhirIv12i354WOEbnZHgLYmliYQ_wdhRAl8oX8wdc">
<meta name="description" content="${esc(desc || '부처님과 근본불교·테라와다불교 스승들의 가르침을 담은 서적을 무료로 찾고, 내려받고, 온라인으로 읽고 듣는 곳')}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="${esc(S.site_name)}">
<meta property="og:title" content="${esc(t)}">
<meta property="og:description" content="${esc(desc || '부처님과 근본불교·테라와다불교 스승들의 가르침을 담은 서적을 무료로 찾고, 내려받고, 온라인으로 읽고 듣는 곳')}">
<meta property="og:image" content="${esc(S.site_url.replace(/\/$/, '') + (image || '/images/og.jpg?v=2'))}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/images/icon.svg" type="image/svg+xml">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="apple-touch-icon" href="/images/apple-touch-icon.png">
<meta name="theme-color" content="#F7F1E5">
<meta name="apple-mobile-web-app-title" content="법보시 도서관">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Serif:ital,wght@0,400;0,600;1,400&family=Noto+Serif+KR:wght@400;600;700&family=Noto+Sans:wght@400;500&family=Noto+Sans+KR:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v=${V.css}">
<!-- 사이트 안 링크에 마우스를 올리거나 누르기 시작하면 다음 화면을 미리 받아 둠 (지원하는 브라우저만, 운영자 알림 2026-12-07) -->
<script type="speculationrules">{"prefetch":[{"source":"document","where":{"and":[{"href_matches":"/*"},{"not":{"href_matches":["/admin/*","/api/*","/download/*","/account/*","/archive/*","/study/*","/members/*","/simple/*"]}},{"not":{"selector_matches":"[download],[target],[data-ui]"}}]},"eagerness":"moderate"}]}</script>
<script>try{var u=new URLSearchParams(location.search).get('ui');if(u==='normal'||u==='simple')localStorage.setItem('dd-ui',JSON.stringify(u));else if(${simple ? `JSON.parse(localStorage.getItem('dd-ui')||'""')==='simple'&&!(function(){try{var r=new URL(document.referrer);return r.origin===location.origin&&!/^\\/(simple|read)\\//.test(r.pathname)}catch(e){return false}})()` : 'false'})location.replace(${JSON.stringify(simple)})}catch(e){}</script>
<script>try{var m=localStorage.getItem('dd-mode');m=m?JSON.parse(m):'auto';if(m!=='auto')document.documentElement.classList.add('mode-'+m);if(m==='bday')document.documentElement.classList.add('mode-day');if(m==='bnight')document.documentElement.classList.add('mode-night');var f=JSON.parse(localStorage.getItem('dd-sitefs')||'0');if(f>0)document.documentElement.classList.add('sfs-'+f)}catch(e){}</script>
</head>
<body data-page="${page}" data-simple="${esc(simple || '/simple/')}"${V.terms ? ` data-tv="${V.terms}" data-kk="${esc(S.kakao_js_key || '')}"` : ''}>
<a class="skip" href="#app">본문으로 건너뛰기</a>
<header class="site"><a class="skip" href="${esc(simple || '/simple/')}?ui=simple" data-ui="simple" id="uiSimple">시각장애인용 단순 모드로 보기</a><div class="wrap">
  <div class="head-row">
    <a class="brand" href="/" aria-label="${esc(S.site_name)} 첫 화면">${wheel('brand-mark')}<span><span class="brand-name">${esc(S.site_name)}</span><span class="brand-sub">${esc(S.site_sub).replace(/( · .*)$/, '<span class="sub-url">$1</span>')}</span></span></a>
    <div class="head-tools">
      <span class="ui-tog" role="group" aria-label="화면 방식"><a href="${esc(simple || '/simple/')}?ui=simple" data-ui="simple" aria-label="단순 모드 (시각장애인용)">단순</a><span class="on" aria-current="true">일반</span></span>
      <a class="icon-btn" href="/mynotes/">내 서재</a>
      <a class="icon-btn" href="/account/" id="acctBtn">로그인</a>
      <a class="icon-btn" href="/search/"><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>검색</a>
      <div class="mode-menu"><button class="icon-btn" id="modeBtn" aria-haspopup="true" aria-expanded="false">화면 모드</button>
        <div class="mode-pop" id="modePop" role="menu"><button data-mode="auto">기기 설정 따르기</button><button data-mode="day">기본 (상아빛)</button><button data-mode="mono">흑백</button><button data-mode="night">밤 모드</button><button data-mode="contrast">고대비 (검정 바탕·노란 글씨)</button><button data-mode="bday">큰글씨 낮 (노안·저시력)</button><button data-mode="bnight">큰글씨 밤 (노안·저시력)</button></div></div>
      <div class="mode-menu"><button class="icon-btn" id="fsBtn" aria-haspopup="true" aria-expanded="false" aria-label="글자 크기">가<span style="font-size:1.25em">가</span></button>
        <div class="mode-pop" id="fsPop" role="menu"><button data-sfs="0">글자 보통</button><button data-sfs="1" style="font-size:16px">글자 크게</button><button data-sfs="2" style="font-size:18px">글자 아주 크게</button></div></div>
    </div>
    <div class="mode-menu lang-menu"><button class="icon-btn" id="langBtn" type="button" aria-haspopup="true" aria-expanded="false" aria-controls="langPop" aria-label="Language 언어 선택"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c5 5 5 13 0 18M12 3c-5 5-5 13 0 18"/></svg><span class="lang-l">Language</span><span aria-hidden="true">▾</span></button>
      <div class="mode-pop" id="langPop"><span class="on" aria-current="true">한국어 <span aria-hidden="true">✓</span></span><a href="/en/" lang="en" hreflang="en">English</a><a href="/my/" lang="my" hreflang="my">မြန်မာ<span class="sr" lang="ko"> (미얀마어 도서관)</span></a></div></div>
  </div>
  <nav class="main" aria-label="주 메뉴">${NAV.map(([h, l, k]) => `<a href="${h}" data-nav="${k}"${k === nav ? ' class="on" aria-current="page"' : ''}>${l}${/^https?:/.test(h) ? '<span class="ext" aria-hidden="true"> ↗</span><span class="sr"> (다른 사이트)</span>' : ''}</a>`).join('')}</nav>
</div></header>
<main id="app" data-page="${page}" data-nav="${nav}" data-title="${esc(t)}">
${body}
</main>
<footer class="site"><div class="wrap foot">
  <img class="logo-img" src="/images/logo.png" alt="我無말들" width="218" height="84">
  <div>
    <p>${esc(P.name)} · 발행인 ${esc(P.publisher_person)} · 전화 ${esc(P.phone)} · 출판등록 ${esc(P.registration)} · 이메일 ${esc(P.email)}</p>
    <p>${esc(S.footer_license)}</p>
    ${S.footer_site_license ? `<p>${esc(S.footer_site_license)} <a href="/about/#reuse">자세히</a> · <a href="https://github.com/dhammapiya3-lab/dhammadana" rel="noopener">소스 코드 ↗</a></p>` : ''}
    <p class="sadhu">${esc(S.footer_sadhu)}</p>
  </div>
</div></footer>
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<div class="player" id="player" role="region" aria-label="법문 재생기"><div class="in">
  <div class="ctr"><button id="pPrev" aria-label="이전 법문">⏮</button><button class="main" id="pPlay" aria-label="재생">▶</button><button id="pNext" aria-label="다음 법문">⏭</button></div>
  <div class="mid"><div class="pt" id="pTitle">—</div><div class="bar"><span id="pCur">0:00</span><label for="pSeek" class="sr">재생 위치</label><input type="range" id="pSeek" min="0" max="100" value="0" step="0.1"><span id="pDur">0:00</span></div></div>
  <div class="opt"><label for="pRate">빠르기</label><select id="pRate"><option value="0.8">0.8배</option><option value="1" selected>1배</option><option value="1.25">1.25배</option><option value="1.5">1.5배</option><option value="1.8">1.8배</option><option value="2">2배</option><option value="2.5">2.5배</option></select>
    <label class="inline"><input type="checkbox" id="pAuto" checked>연속 재생</label><button class="tbtn" id="pLock" aria-pressed="false" title="잠그면 실수로 멈추지 않습니다">🔓 잠금</button><button class="tbtn" id="pHide" aria-label="재생기 닫기">✕</button></div>
</div><audio id="pAudio" preload="metadata"></audio></div>
<script src="/assets/app.js?v=${V.js}" defer></script>
</body>
</html>
`;
}

/* ---------- 조각 ---------- */
// 출판사: 지금 판의 종이책·전자책 출판사 (띄어쓰기만 다른 이름은 하나로 묶음)
const pubKey = n => String(n || '').replace(/\s+/g, '');
function pubsOf(b) {
  const e = curEd(b) || {}, out = [];
  // '지금 판'이 여럿이면 가장 뒤 판에 없는 종이책·전자책 출판사는 다른 지금 판에서 (운영자 요청, 2026-12-06 — DL-0055 행복한 숲 1판 + 我無말들 개정판)
  const cur = (b.editions || []).filter(x => x.current), pick = k => e[k] || (cur.filter(x => x[k]).pop() || {})[k];
  for (const [n, kind] of [[pick('publisher_print'), '종이책'], [pick('publisher_ebook'), '전자책']]) {
    const name = String(n || '').trim(); if (!name) continue;
    const o = out.find(x => pubKey(x.name) === pubKey(name));
    // 위쪽 'OO 출간' 줄·책 카드에만 짧게 보일 이름 (판의 publisher_print_show, 운영자 요청 2026-11-16 — 자료 기록에는 원래 이름 그대로)
    const show = kind === '종이책' ? String(e.publisher_print_show || '').trim() : '';
    if (o) { o.kinds.push(kind); if (show) o.show = show; } else out.push({ name, key: pubKey(name), kinds: [kind], ...(show ? { show } : {}) });
  }
  return out;
}
// 모아 보기용: 출판사 + '○○ 출간' 표시를 켠 자료 제공처(provider_chip, 예: 아리야승원)
function pubsAll(b) {
  const out = pubsOf(b), prov = b.provider_chip ? providerById(b.provider) : null;
  if (prov && !out.some(x => x.key === pubKey(prov.name))) out.push({ name: prov.name, key: pubKey(prov.name), kinds: ['만듦'] });
  for (const q of alsoChips(b)) if (!out.some(x => x.key === pubKey(q.name))) out.push({ name: q.name, key: pubKey(q.name), kinds: ['만듦'] });
  return out;
}
// 출판사가 펴낸 책에 함께 붙일 '○○ 출간' 표시 — providers.json 의 pub_also (예: 붓다의 길따라 선원 → (사)한국테라와다불교, 운영자 요청 2026-11-20)
function alsoChips(b) {
  const out = [];
  for (const x of pubsOf(b)) for (const id of [].concat(provOfPub(x.key)?.pub_also || [])) { const q = providerById(id); if (q && !out.includes(q)) out.push(q); }
  return out;
}
// 출판사·단체 페이지(/publisher/<아이디>/): 책의 출판사 이름을 자료 제공처 목록(providers.json)의 이름·다른 이름과 맞춰 찾음 (운영자 요청, 2026-11-11)
const provOfPub = key => PROVIDERS.find(p => [p.name, ...(p.aliases || [])].some(n => pubKey(n) === key || pubKey(n).replace(/출판사$/, '') === key));
const pubHref = key => { const p = provOfPub(key); return p ? (p.id === 'amumaldeul' ? '/press/' : `/publisher/${p.id}/`) : `/library/?pub=${encodeURIComponent(key)}`; };
const pubLine = b => { const ps = pubsOf(b); if (!ps.length) return '';
  if (ps.length === 1) return `${ps[0].show || ps[0].name} 출간`;
  return ps.map(x => x.kinds.includes('종이책') ? `${x.show || x.name} 출간` : `전자책 ${x.show || x.name}`).join(' · '); };

// 스승 페이지 책 목록 제목: 경전·예불집만 있으면(예불집은 운영자 요청 2026-11-15: 알로까담미까 스님이 엮은 책) 'OO 스님이 엮은 책', 번역서만 있으면 'OO의 가르침을 옮긴 책', 우리말로 쓴 책이 있으면 'OO의 가르침을 담은 책'
const josaIGa = w => { const c = String(w).trim().slice(-1).charCodeAt(0); return c >= 0xAC00 && c <= 0xD7A3 && (c - 0xAC00) % 28 ? '이' : '가'; };
function teacherBooksHead(t, list) {
  if (t.books_head && String(t.books_head).trim()) return `${String(t.books_head).trim()} ${list.length}권`;  // 스승마다 따로 정한 제목 (운영자 요청, 2026-11-22: 아잔 만 스님의 가르침을 담은 책)
  const nm = t.lay && !/(님|스님|사야도|박사|교수|법사)$/.test(t.name) ? t.name + ' 님' : t.name;  // '엮은 책'에서 재가자는 '님'을 붙임 (운영자 요청, 2026-11-12: 오원탁 님이 엮은 책)
  if (list.length && list.every(x => x.book_type === '경전' || x.book_type === '예불집' || (x.teacher === t.id && /(엮음|편저|편역|편집)\s*$/.test(String(x.byline || ''))))) return `${nm}${josaIGa(nm)} 엮은 책 ${list.length}권`;
  const trans = list.length > 0 && list.every(x => String(x.translator || '').trim() || langsOf(x).some(l => l !== '한국어'));
  return `${t.name}의 가르침을 ${trans ? '옮긴' : '담은'} 책 ${list.length}권`;
}

// 지은이·옮긴이: 책 정보의 지은이(byline)·옮긴이(translator) 글에서 이름을 골라, 같은 사람의 책을 모아 볼 수 있게 함
// - 스승과 같은 이름(스승 목록의 이름·다른 이름)은 그 스승으로, 책의 스승이 있으면 지은이 줄은 그 스승으로 묶음
// - '정원 김재성'과 '김재성'처럼 앞에 법명 등이 붙은 이름은 뒤의 이름과 같은 사람으로 묶음
// 역할 말이 '해설·감수'처럼 여럿 붙어도 모두 뗌 (운영자 요청, 2026-12-20 — '활성스님 해설·감수'가 '활성스님 해설·'로 남아 스승 페이지로 가지 않던 것)
const PROLE = /(?:\s*[·ㆍ∙,]?\s*(?:지음|옮김|엮음|편역|영역|편저|편집|통역|번역|공역|역주|편주해|주해|해설|감수|설법|법문|강설|씀|저|역|편))+$/;
const pnorm = n => String(n || '').replace(/\s+/g, '');
const T_KEYS = new Map(); for (const t of TEACHERS) for (const n of [t.name, ...(t.aliases || [])]) if (n) T_KEYS.set(pnorm(n), t.id);
function peopleRaw(b) {
  const out = [];
  for (const [fld, text] of [['by', b.byline], ['tr', b.translator]]) {
    for (const part of String(text || '').split(/[,，|;；]|\s{2,}|\s+[∙·․•]\s+/)) {   // ' ∙ '·' • '(2026-12-23, DL-0086) 로 나눈 두 지은이도 따로 링크 (운영자 요청, 2026-11-28: 『쉐우민의 스승들』)
      // 이름 뒤 괄호 속 역할('빅쿠 상가락키따 (게송 한글번역)')은 이름에서 뺌 — ';' 로 나뉜 여러 사람도 따로 링크 (운영자 요청, 2026-11-16)
      const name = part.trim().replace(/\s*\([^()]*\)$/, '').replace(PROLE, '').trim(); if (!name) continue;
      out.push({ fld, name });
    }
  }
  return out;
}
const PEOPLE = (() => {
  const raw = []; for (const b of BOOKS) for (const x of peopleRaw(b)) raw.push({ ...x, b });
  const keyOf = x => { const n = pnorm(x.name);
    if (T_KEYS.has(n)) return 't-' + T_KEYS.get(n);
    if (x.fld === 'by' && x.b.teacher) return 't-' + x.b.teacher;
    return 'p-' + n; };
  for (const x of raw) x.key = keyOf(x);
  // 뒤의 이름이 같은 사람으로 묶기 (정원김재성 → 김재성)
  const pk = [...new Set(raw.filter(x => x.key.startsWith('p-')).map(x => x.key.slice(2)))];
  const alias = {}; for (const a of pk) { const m = pk.filter(b => b !== a && b.length >= 3 && a.endsWith(b)).sort((x, y) => x.length - y.length)[0]; if (m) alias['p-' + a] = 'p-' + m; }
  for (const x of raw) if (alias[x.key]) x.key = alias[x.key];
  const by = new Map();
  for (const x of raw) { const o = by.get(x.key) || { key: x.key, names: {}, books: new Set() }; o.names[x.name] = (o.names[x.name] || 0) + 1; o.books.add(x.b.id); by.set(x.key, o); }
  for (const o of by.values()) { const t = o.key.startsWith('t-') ? teacherById(o.key.slice(2)) : null; o.name = t ? t.name : Object.keys(o.names).sort((a, b) => a.length - b.length)[0]; }
  return { raw, by };
})();
const peopleOf = b => [...new Set(PEOPLE.raw.filter(x => x.b === b).map(x => x.key))];
let _ord; const LIB_ORD = () => _ord || (_ord = new Map(libOrder().map((b, i) => [b.id, i])));
// 도서관 목록 '최근 등록순': 같은 저자끼리 모으지 않고 등록 순서 그대로 (운영자 요청, 2026-11-20 — 2026-11-15 의 '같은 저자 모아 보기'를 되돌림)
// 저자 가나다순에 쓸 저자 이름: 첫 스승 이름, 없으면 첫 지은이 이름, 없으면 책에 적힌 지은이 (운영자 요청, 2026-11-15)
const authorName = b => tIds(b)[0] ? (teacherById(tIds(b)[0])?.name || '') : (peopleOf(b)[0] ? (PEOPLE.by.get(peopleOf(b)[0])?.name || peopleOf(b)[0]) : (b.byline || ''));
function libOrder() {
  return LIB();   // BOOKS 는 이미 등록 날짜(added) 최근 순
}
// 책 소개의 지은이 줄: 이름마다 그 사람의 책 모아 보기 링크 (글자는 그대로)
// 스승 목록에 있는 분은 스승 소개 페이지로 (운영자 요청, 2026-11-12)
// 지은이 이름이 자료 제공처·협력 단체 이름과 같으면 그 단체 페이지로 ('(사)'·'사단법인'·띄어쓰기 무시 — 운영자 요청, 2026-11-14: 한국테라와다불교 → (사)한국테라와다불교)
const orgKey = n => String(n || '').replace(/\(사\)|사단법인|\s/g, '');
const provOfPerson = name => PROVIDERS.find(p => [p.name, ...(p.aliases || [])].some(n => orgKey(n) === orgKey(name)));
function peopleLinks(b, text, fld) {
  let h = esc(text || '');
  const xs = PEOPLE.raw.filter(x => x.b === b && x.fld === fld).sort((a, c) => c.name.length - a.name.length);
  for (const x of xs) { const e = esc(x.name); const i = h.indexOf(e); if (i < 0) continue;
    const pv = provOfPerson(x.name);
    const a = `<a class="plink" href="${x.key.startsWith('t-') && teacherById(x.key.slice(2)) ? `/teacher/${x.key.slice(2)}/` : pv ? (pv.id === 'amumaldeul' ? '/press/' : `/publisher/${pv.id}/`) : `/library/?person=${encodeURIComponent(x.key)}`}">${e}</a>`; h = h.slice(0, i) + a + h.slice(i + e.length); }
  return h;
}

// 오디오북이 있는 책(사람 녹음·기계 음성 모두): 책 카드 형식 줄과 도서관 찾아보기 '형식'에 '오디오북' (운영자 요청, 2026-11-11 — 2026-11-24 기계 음성도)
// 점자 파일이 있는 책은 '점자'도 (운영자 요청, 2026-11-24), 원서 대조 짝 자료가 있는 책은 '원서 대조'도 (운영자 요청, 2026-11-29)
const fmtsCard = b => { const u = uniqK(formats(b)); const e = curEd(b); const a = e && e.reader && AUDIO[b.id] ? [...u, { k: '오디오북' }] : u; const c = brlOf(b).length ? [...a, { k: '점자' }] : a; return PARALLEL[b.id] && curEd(b)?.reader ? [...c, { k: '원서 대조' }] : c; };
// 원서의 언어는 여러 개 고를 수 있음 (운영자 요청, 2026-11-15) — 예전 글자 하나도 그대로 읽음
// 원서 대조에 쓴 원서 판본 (운영자 요청, 2026-11-15): 책 JSON parallel_editions [{lang,title,by,edition,url,note}] — 짝 자료(content/parallel)가 있는 말만
// 원서 대조 기본 대조본 = 책의 '원서의 언어' 가운데 짝 자료가 있는 것 (없으면 첫째) — 여러 원서 함께 대조 (운영자 요청, 2026-11-28)
const PAR_CODE = { '영어': 'en', '미얀마어': 'my', '빠알리어': 'pi', '태국어': 'th', '싱할라어': 'si' };
function parDef(b) { const have = PARALLEL[b.id] || [], d = langsOf(b).map(l => PAR_CODE[l]).filter(c => have.includes(c)); return d.length ? d : have.slice(0, 1); }
function parEds(b) { return (b.parallel_editions || []).filter(x => x && (PARALLEL[b.id] || []).includes(x.lang || 'en')); }
function langsOf(b) { const v = b.original_language; return (Array.isArray(v) ? v : v ? [v] : []).map(x => String(x).trim()).filter(Boolean); }
// 책 카드 목록은 화면 낭독기가 '목록, 항목 N개'로 등록 순서대로 하나씩 읽게 ul/li 로 (운영자 요청, 2026-11-17 — 칸으로 나란히 놓인 카드를 건너뛰던 문제)
const cardList = (books, cls = '', attrs = '') => `<ul class="grid${cls ? ' ' + cls : ''}" role="list"${attrs}>${books.map(b => `<li class="book-li">${coverCard(b)}</li>`).join('')}</ul>`;
function coverCard(b) {
  const f = formats(b), fc = fmtsCard(b);
  const tr = bookTrad(b);
  const al = [!f.length ? '준비 중' : '', b.title, (b.byline || '') + (b.translator ? ' | ' + b.translator : ''), pubLine(b), fc.map(x => x.k + (x.ext ? ' ↗' : '')).join(' ')].filter(Boolean).join(' ');  // 보이는 글과 같은 순서·글자(음성 조작에도 맞게)  // 화면 낭독기가 카드 하나를 한 번에 읽게 (2026-11-17)
  return `<a class="book" href="/book/${b.id}/" aria-label="${esc(al)}" data-book="${b.id}" data-trad="${esc(bookTradIds(b).join('|'))}" data-teacher="${esc(tIds(b).join('|'))}" data-region="${esc(countriesOf(b).join('|'))}" data-topics="${esc((b.topics || []).join('|'))}" data-main="${esc((b.main || []).join('|'))}" data-fmts="${esc(fc.map(x => x.k).join('|'))}" data-lang="${esc(langsOf(b).join('|'))}" data-btype="${esc(b.book_type || '')}" data-pub="${esc(pubsAll(b).map(x => x.key).join('|'))}" data-person="${esc(peopleOf(b).join('|'))}" data-title="${esc(b.title)}" data-added="${esc(b.added || '')}" data-ord="${LIB_ORD().get(b.id) ?? ''}" data-author="${esc(authorName(b))}">
  <div class="cover">${!f.length ? '<span class="soon">준비 중</span>' : ''}${b.cover ? `<img class="cover-img" src="${esc(b.cover)}" alt="${esc(b.title)} 표지" loading="lazy"${ctrCover(b.cover)}>` : `<div class="cover-ph">${esc(b.title)}</div>`}</div>
  <div class="t">${esc(b.title)}</div> <div class="a">${esc(b.byline)}${b.translator ? ' | ' + esc(b.translator) : ''}</div>${pubLine(b) ? ` <div class="a publ">${esc(pubLine(b))}</div>` : ''}
  ${f.length ? ` <div class="fmt">${fc.map(x => `<span>${x.k}${x.ext ? ' ↗' : ''}</span>`).join(' ')}</div>` : ''}</a>`;
}
const countTopic = t => LIB().filter(b => (b.topics || []).includes(t)).length;
const countMain = t => LIB().filter(b => (b.main || []).includes(t)).length;
const countTeacher = id => LIB().filter(b => tIds(b).includes(id)).length;
const countTrad = id => LIB().filter(b => bookTradIds(b).includes(id)).length;

/* ---------- 페이지 ---------- */
const pages = {};
const put = (p, html) => { pages[p] = html; };

// 추천 코스 (운영자 요청, 2026-12-06): content/courses.json — 코스마다 읽는 차례대로 책 묶음(ids 여럿이면 1·2·3권처럼 한 줄), hidden 코스는 만들지 않음
const COURSES_RAW = fs.existsSync(C('courses.json')) ? readJSON('courses.json') : { courses: [] };
const COURSES = (COURSES_RAW.courses || []).filter(c => !c.hidden).map(c => ({ ...c,
  items: (c.books || []).map(it => ({ ...it, bs: (it.ids || []).map(id => BOOKS.find(b => b.id === id)).filter(b => b && LIB_OK(b)) })).filter(it => it.bs.length) }))
  .filter(c => c.items.length);
// 단계 코스(group 없음)와 주제별 코스(group: 'topic') — 첫 화면 카드·'다음 코스'는 단계 코스만 (운영자 요청, 2026-12-06)
const LEVELC = COURSES.filter(c => c.group !== 'topic'), TOPICC = COURSES.filter(c => c.group === 'topic');
const courseItemTitle = it => it.label || it.bs[0].title;
// 첫 화면 주제별 코스 카드 (운영자 요청, 2026-12-08): 단계별 코스 칸 아래 — 컴퓨터 4개·휴대폰 2개씩, 많으면 돌아가며 보임(app.js initTopicRot)
const topicCards = () => TOPICC.map(c => `<li><a class="course-card" href="/courses/#${esc(c.id)}" aria-label="${esc(`주제별 코스, ${c.name}, ${c.who}, ${c.items.length}권`)}"><span class="cc-name">${esc(c.short || c.name)}</span><span class="cc-who">${esc(c.who)} · ${c.items.length}권</span></a></li>`).join('');
const courseCards = () => LEVELC.map((c, i) => `<li><a class="course-card" href="/courses/#${esc(c.id)}" aria-label="${esc(`${i + 1}단계, ${c.name}, ${c.who}, ${c.items.length}권`)}"><span class="cc-step">${i + 1}단계</span><span class="cc-name">${esc(c.short || c.name)}</span><span class="cc-who">${esc(c.who)} · ${c.items.length}권</span></a></li>`).join('');

// 첫 화면
function updatesList() {
  const rows = [];
  for (const b of LIB()) for (const e of b.editions || []) {
    const fcd = e => ['pdf', 'epub', 'hwp', 'pdf_print', 'pdf_cover'].map(k => (e[k] || {}).created).find(Boolean) || e.file_created || e.file_created_print;
    if (e.changes && !e.hide_update && (fcd(e) || e.published)) rows.push({ d: fcd(e) || e.published, b, c: `${e.label} · ${e.changes}` });
  }
  for (const b of LIB()) if (!b.hide_update) rows.push({ d: b.added || '', b, c: '등록' });
  return rows.sort((a, b) => b.d.localeCompare(a.d)).slice(0, 8);
}
// 첫 화면 '새로 올라온 그림책' 칸 (운영자 요청, 2026-11-24): 그림책 사이트가 만드는 new.json(테라와다 불교 묶음의 책만, 새 책이 앞)을
// 빌드 때 받아서 그림. 못 받으면 칸을 비워 두고, 화면에서 app.js(initSbNew)가 다시 받아 채움 — 그림책 사이트에 새 책이 나오면 도서관을 다시 빌드하지 않아도 보임
const SB_URL = 'https://storybooks.dhammadana.kr', SB_JSON = process.env.SB_JSON || SB_URL + '/new.json';  // SB_JSON: 로컬 시험용
const SB_DATA = await (async () => { try { const ac = new AbortController(); const to = setTimeout(() => ac.abort(), 10000); const r = await fetch(SB_JSON, { signal: ac.signal }); clearTimeout(to); return r.ok ? await r.json() : {}; } catch (e) { console.warn('[그림책] new.json 을 받지 못함 — 화면에서 다시 받음'); return {}; } })();
const SB_NEW = SB_DATA.books || [];
const sbCards = list => list.slice(0, 6).map(b => `<li><a class="sbn-card" href="${esc(b.url)}"><span class="sbn-cover"><img src="${esc(b.cover)}" alt="" loading="lazy" width="800" height="450"></span><span class="sbn-t">${esc(b.title)}</span><span class="sbn-m">${b.ready}편 · ${esc(b.date.slice(5).replace('-', '.'))} 공개</span></a></li>`).join('');
put('index.html', layout({ simple: '/simple/', ld: { '@context': 'https://schema.org', '@type': 'WebSite', name: S.site_name, alternateName: ['테라와다불교 법보시 도서관', 'Dhammadāna Library'], description: '테라와다불교·근본불교 법보시 서적 무료 도서관', url: SITE_URL + '/', inLanguage: 'ko', potentialAction: { '@type': 'SearchAction', target: SITE_URL + '/search/?q={search_term_string}', 'query-input': 'required name=search_term_string' } },
  page: 'home', body: `<h1 class="sr">${esc(S.site_name)}</h1><section class="verse wrap">${wheel('wheel')}
  <div class="pali-line">${esc(S.verse_pali)}</div><div class="ko-line">${esc(S.verse_ko)}</div><div class="cite">${esc(S.verse_cite)}</div>
  <form class="hero-search" action="/search/" role="search"><label for="hq" class="sr">자료 검색</label>
    <input id="hq" name="q" placeholder="제목, 스승, 옮긴이, 주제어, 본문으로 찾기" autocomplete="off"><button class="btn" type="submit">찾기</button></form>
  <div class="hint">예: <a href="/search/?q=위빳사나">위빳사나</a> · <a href="/search/?q=난다말라비왐사">난다말라비왐사</a> · <a href="/search/?q=metta">metta</a> · <a href="/search/?q=업과 윤회">업과 윤회</a></div>
</section>
<section class="section wrap two">
  <div><div class="section-head"><h2>최근 업데이트</h2><a class="more" href="/library/">도서관 →</a></div>
    <ul class="upd" role="list">${updatesList().slice(0, 6).map(u => `<li><a class="upd-item" href="/book/${u.b.id}/" aria-label="${esc(u.b.title + ', ' + sayDate(u.d) + ' ' + u.c)}"><span class="upd-cover">${u.b.cover ? `<img src="${esc(u.b.cover)}" alt="" loading="lazy"${ctrCover(u.b.cover)}>` : ''}</span> <span class="upd-t">${esc(u.b.title)}</span> <span class="upd-m">${esc(u.d)} · ${esc(u.c)}</span></a></li>`).join('')}</ul></div>
  <div><div class="section-head"><h2>주제로 둘러보기</h2><a class="more" href="/library/">모든 주제 →</a></div>
    <div class="chips">${TOPICS.groups.flatMap(g => g.labels).filter(t => countTopic(t) > 0).sort((a, b) => countTopic(b) - countTopic(a)).slice(0, 19).map(t => `<a class="chip" href="/library/?topic=${slugT(t)}">${esc(t)}<span class="n">${countTopic(t)}</span></a>`).join('')}</div></div>
</section>
${LEVELC.length ? `<section class="section wrap courses-home"><div class="section-head"><h2><span class="h-main">어디서부터 읽을까요?</span><span class="h-sub"> — 추천 코스</span></h2><a class="more" href="/courses/">코스 모두 보기 →</a></div>
  <ul class="course-grid" role="list">${courseCards()}</ul></section>` : ''}
${TOPICC.length ? `<section class="section wrap courses-home topic-home" id="topicRot" aria-roledescription="돌아가며 보이는 목록" aria-labelledby="topicRotH"><div class="section-head"><h2 id="topicRotH"><span class="h-main">관심 주제로 골라 읽기</span><span class="h-sub"> — 주제별 코스</span></h2><a class="more" href="/courses/#topics">주제별 코스 모두 보기 →</a></div>
  <ul class="course-grid tr-list" role="list">${topicCards()}</ul>
  <div class="tr-ctl" hidden><button type="button" class="tr-btn tr-prev" aria-label="앞 주제별 코스 보기">‹</button><span class="tr-pg" aria-live="polite"></span><button type="button" class="tr-btn tr-next" aria-label="다음 주제별 코스 보기">›</button><button type="button" class="tr-btn tr-pause" aria-pressed="false" aria-label="저절로 넘기기 멈춤">❚❚</button></div></section>` : ''}
<section class="section wrap sb-new" id="sbNew" data-src="${SB_URL}/new.json"${SB_NEW.length ? '' : ' hidden'}><div class="section-head"><h2>새로 올라온 그림책</h2><a class="more" href="${SB_URL}/">그림책 사이트 →</a></div>
  <p class="small muted sbn-note">테라와다 불교 전통의 이야기를 그림으로 보는 한국어 그림책입니다.</p>
  <ul class="sbn-grid" role="list">${sbCards(SB_NEW)}</ul></section>
<section class="section wrap two">
  <div><div class="section-head"><h2>我無말들 출판사</h2><a class="more" href="/press/">출판사 코너 →</a></div>
    ${cardList(BOOKS.filter(b => b.press && !brlOnly(b)).slice(0, 3), 'three')}</div>
  <div><div class="section-head"><h2>소식</h2><a class="more" href="/news/">전체 소식 →</a></div>
    <ul class="news-list">${NEWS.slice(0, 5).map(n => `<li><div class="dd"><span class="pill ${n.category === 'press' ? 'robe' : ''}">${n.category === 'press' ? '我無말들' : '도서관'}</span> ${esc(n.date || '')}${updTag(n)}</div><a class="tt" href="/news/${n.slug}/">${newsT(n)}</a></li>`).join('') || '<li class="muted">아직 소식이 없습니다.</li>'}</ul></div>
</section>`
}));

// 소개
const about = PAGES.about;
put('about/index.html', layout({ simple: '/simple/about/', title: '소개', nav: 'about', page: 'about', body: `<div class="wrap"><article class="prose"><h1>${esc(about.meta.title)}</h1>${about.meta.homage ? `<p class="homage">${esc(about.meta.homage)}</p>` : ''}${about.html}</article></div>` }));

// 출판사
function pressShell(tab, inner) {
  return `<div class="wrap press"><aside>
  <nav class="press-nav" aria-label="我無말들 출판사 메뉴"><div class="pn-title">我無말들 출판사</div>${[['/press/', '출판도서', 'all'], ['/press/request/', '종이책 보시 신청', 'request'], ['/press/about/', '출판사 소개', 'about'], ['/press/notice/', '공지사항', 'notice'], ['/press/support/', '후원계좌', 'support']].map(([h, l, k]) => `<a href="${h}"${tab === k ? ' class="on" aria-current="page"' : ''}>${l}</a>`).join('')}</nav>
  </aside><section>${inner}</section></div>`;
}
const P = S.publisher;
// 종이책 상태 (출판도서 페이지): request 보시 신청 / soldout 품절 / ebook 전자책 Only
const PAPER = { request: '종이책 보시 신청', soldout: '종이책 품절', ebook: '전자책 Only' };
function paperBadge(b) {
  const k = b.paper; if (!PAPER[k]) return '';
  if (k === 'request' && /^https?:\/\//.test(String(b.paper_url || '').trim())) return `<a class="paper paper-request" href="${esc(String(b.paper_url).trim())}" target="_blank" rel="noopener" aria-label="『${esc(b.title)}』 종이책 보시 신청 (새 창)">📖 ${PAPER[k]} <span aria-hidden="true">↗</span></a>`;
  if (k === 'request') {
    if (S.paper_request_url) { const u = S.paper_request_url.replace(/\{(title|id)\}/g, (m, x) => encodeURIComponent(x === 'title' ? b.title : b.id));
      return `<a class="paper paper-request" href="${esc(u)}" target="_blank" rel="noopener" aria-label="『${esc(b.title)}』 종이책 보시 신청 (새 창)">📖 ${PAPER[k]} <span aria-hidden="true">↗</span></a>`; }
    return `<a class="paper paper-request" href="/press/request/?book=${b.id}#write" aria-label="『${esc(b.title)}』 종이책 보시 신청">📖 ${PAPER[k]}</a>`;
  }
  return `<span class="paper paper-${k}">${k === 'request' ? '📖 ' : ''}${PAPER[k]}</span>`;
}
put('press/index.html', layout({ title: '我無말들 출판사', nav: 'press', page: 'press', body: pressShell('all', `<ul class="grid press-grid" role="list">${BOOKS.filter(b => b.press && !brlOnly(b)).map(b => `<li class="pbook">${coverCard(b)}${paperBadge(b)}</li>`).join('')}</ul>`) }));
// 종이책 보시 신청 게시판 (비밀글): 동작은 /assets/paper.js, 저장은 functions/api/paper.js
const PAPER_BOOKS = BOOKS.filter(b => b.press && b.paper === 'request' && !/^https?:\/\//.test(String(b.paper_url || '').trim())).map(b => ({ id: b.id, title: b.title }));
put('paper-books.json', JSON.stringify(PAPER_BOOKS));
put('press/request/index.html', layout({ title: '종이책 보시 신청', nav: 'press', page: 'press', body: pressShell('request', `<div class="pq">
  <h1 class="h-page">종이책 보시 신청</h1>
  <p class="muted">我無말들에서 펴낸 책의 종이책을 법보시(무료)로 보내 드립니다. 신청 글은 모두 <b>비밀글</b>이라, 받는 분 이름·연락처·주소는 신청하신 분과 출판사만 볼 수 있습니다.</p>
  <p class="pq-books small">지금 신청할 수 있는 책: ${PAPER_BOOKS.map(b => `『${esc(b.title)}』`).join(', ') || '없음'}</p>
  <ul class="pq-notes">
    <li>재고가 없는 경우 인쇄 후 보내드려야 해서 발송이 늦어질 수 있습니다. 양해 부탁드립니다.</li>
    <li>아래 네이버 블로그 글에 비밀 댓글로 '이름, 주소, 연락처, 원하는 책 권수'를 기재해 신청하셔도 됩니다.<br><a href="https://blog.naver.com/k3a3n3g3/222720005809" target="_blank" rel="noopener">https://blog.naver.com/k3a3n3g3/222720005809 ↗</a></li>
    ${(() => { const tj = BOOKS.find(b => b.teacher === 'tejaniya' && /^https?:\/\//.test(String(b.paper_url || '').trim())); return tj ? `<li>우 떼자니야 사야도 법문집은 아래 링크 글을 참고하여 신청하시기 바랍니다.<br><a href="${esc(tj.paper_url.trim())}" target="_blank" rel="noopener">${esc(tj.paper_url.trim())} ↗</a></li>` : ''; })()}
    <li>냐눗따라 스님의 『위빠사나 수행의 목적과 방법』은 아래 링크 글을 참고하여 신청하시기 바랍니다.<br><a href="https://cafe.naver.com/shweoomin/1259" target="_blank" rel="noopener">https://cafe.naver.com/shweoomin/1259 ↗</a></li>
  </ul>
  <div id="pqRoot" data-books='${esc(JSON.stringify(PAPER_BOOKS))}'><p class="muted">불러오는 중…</p></div>
  <noscript><p>이 게시판은 자바스크립트를 켜야 쓸 수 있습니다.</p></noscript>
</div><script src="/assets/paper.js?v=${ver('assets/paper.js')}" defer></script>`) }));
put('press/about/index.html', layout({ title: '출판사 소개', nav: 'press', page: 'press', body: pressShell('about', `<div class="prose" style="padding-top:0"><h1 class="h-page">${esc(PAGES['press-about'].meta.title)}</h1>${PAGES['press-about'].html}
  <table class="info-tbl"><tr><td>출판사</td><td>${esc(P.name)}</td></tr><tr><td>발행인</td><td>${esc(P.publisher_person)}</td></tr><tr><td>전화</td><td>${esc(P.phone)}</td></tr><tr><td>이메일</td><td>${esc(P.email)}</td></tr><tr><td>출판등록</td><td>${esc(P.registration)}</td></tr>
  <tr><td>라이선스</td><td>CC BY-NC-ND (저작자표시-비영리-변경금지)<br><span class="small muted">출처를 밝히면 누구나 자유롭게 복사하고 나눌 수 있습니다. 다만 판매 등 영리 목적으로 쓰거나 내용을 고쳐 배포할 수는 없습니다.</span> <a class="small" href="https://creativecommons.org/licenses/by-nc-nd/4.0/deed.ko" target="_blank" rel="noopener">자세히 ↗</a></td></tr></table></div>`) }));
const pn = NEWS.filter(n => n.category === 'press').sort((a, b) => isPin(b) - isPin(a));  // 주요 공지는 출판사 공지사항에서만 맨 위
put('press/notice/index.html', layout({ title: '공지사항', nav: 'press', page: 'press', body: pressShell('notice', `<h1 class="h-page">공지사항</h1><ul class="news-list">${pn.map(n => `<li${isPin(n) ? ' class="pinned"' : ''}><div class="dd">${pinTag(n)}${esc(n.date || '')}${updTag(n)}</div><a class="tt" href="/news/${n.slug}/">${newsT(n)}</a></li>`).join('') || '<li class="muted">아직 공지가 없습니다.</li>'}</ul>`) }));
const sp = PAGES['press-support'];
put('press/support/index.html', layout({ title: '후원계좌', nav: 'press', page: 'press', body: pressShell('support', `<div class="prose" style="padding-top:0"><h1 class="h-page">${esc(sp.meta.title)}</h1>
  ${sp.body.trim().split('\n').filter(Boolean).map((l, i) => `<p style="margin:${i === 0 ? '0 0 .2em' : '0 0 1em'}">${esc(l)}</p>`).join('')}
  <table class="info-tbl"><tr><td>은행</td><td>${esc(sp.meta.bank)}</td></tr><tr><td>계좌번호</td><td>${esc(sp.meta.account)}</td></tr><tr><td>예금주</td><td>${esc(sp.meta.holder)}</td></tr></table>
  <ul style="list-style:disc;padding-left:1.2em;margin:1.8em 0 0"><li>법보시 출판 전용 계좌입니다.</li><li>개인 계좌이기 때문에 기부금영수증 발행은 어렵습니다.</li><li>새로 인쇄할 때마다 인쇄 지출 내역과 후원 내역을 함께 올립니다.</li><li>원하는 분은 카카오뱅크 모임 계좌에 초대해드립니다. 입출금 내역을 실시간으로 확인하실 수 있습니다.</li><li>후원 문의: 담마삐야 <a href="tel:01032395401">010-3239-5401</a></li></ul></div>`) }));

// 도서관
// 출판사 이름은 제공처의 filter_name(찾아보기에 따로 보일 이름)이 있으면 그것으로 (운영자 요청, 2026-11-15)
const PUBS = (all = false) => { const m = new Map(); for (const b of LIB()) for (const p of pubsAll(b)) { const o = m.get(p.key) || { key: p.key, names: {}, n: 0 }; o.names[p.name] = (o.names[p.name] || 0) + 1; o.n++; m.set(p.key, o); }
  return [...m.values()].filter(o => { const p = provOfPub(o.key); return all || !(p && p.coop === false); })  // all: 단순 화면 '출판사·단체별로 보기'는 협력 단체가 아니어도 모두 (운영자 요청, 2026-12-11)
     // 협력 단체가 아닌 출판사(불교시대사 등)는 찾아보기에 안 넣음 (운영자 요청, 2026-11-12)
    .map(o => ({ key: o.key, name: provOfPub(o.key)?.filter_name || Object.entries(o.names).sort((a, b) => b[1] - a[1])[0][0], n: o.n })).sort((a, b) => b.n - a.n || a.name.localeCompare(b.name, 'ko')); };
const BTYPES = ['경전', '예불집', '법문집', '해설서', '잠언집', '수행기', '일대기', '사전'];
const LANGS = ['빠알리어', '영어', '미얀마어', '태국어', '싱할라어', '한국어', '기타'].filter(l => LIB().some(b => langsOf(b).includes(l)));
function libraryBody() {
  const chk = (set, val, label, n, extra = '') => `<label class="${n === 0 ? 'zero' : ''}"><input type="checkbox" data-f="${set}" value="${esc(val)}">${label}${extra}<span class="n">${n}</span></label>`;
  let g = '', trad = '';
  for (const t of TRADS) {
    const n = countTrad(t.id);
    if (t.region !== g) { g = t.region; trad += `<div class="group-name trad-region" data-region="${esc(g)}">${esc(g)}</div>`; }
    const ts = TEACHERS.filter(x => tradIdsOf(x).includes(t.id) || (t.representatives || []).includes(x.id)).map(x => x.id);  // 스승 목록(teachers.json) 순서
    trad += `<div class="trad-block${n === 0 ? ' empty' : ''}" data-trad-block="${t.id}">${chk('trad', t.id, esc(t.name), n)}
      <div class="sub" hidden>${ts.map(id => chk('teacher', id, esc(teacherById(id).name), countTeacher(id), (t.representatives || []).includes(id) ? '<span class="rep">대표</span>' : '')).join('')}</div></div>`;
  }
  const topics = TOPICS.groups.map((gr, i) => `<details class="fgroup"${gr.labels.some(l => countTopic(l)) ? ' open' : ''}><summary class="group-name">${esc(gr.name)} <span class="n">${gr.labels.reduce((a, l) => a + countTopic(l), 0)}</span></summary>` + gr.labels.map(l => chk('topic', l, esc(l), countTopic(l))).join('') + '</details>').join('');
  // 분류마다 접고 펼 수 있게(휴대폰에서만 — 컴퓨터는 늘 펼침, app.js initLibrary) (운영자 요청, 2026-11-24)
  const sec = (id, title, inner, shut) => `<details class="fsec${shut ? ' fold' : ''}" data-sec="${id}"${shut ? '' : ' open'}><summary class="fsec-h"><h3>${title}</h3></summary>${inner}</details>`;
  return `<div class="wrap lib"><details class="filter-toggle" open><summary>찾아보기</summary><div class="filters">
    ${sec('main', '주요 자료', TOPICS.main.map(m => chk('main', m, esc(m), countMain(m))).join(''))}
    ${sec('trad', '수행전통 · 스승 · 저자', `${trad}
    <label class="small muted" style="margin-top:6px"><input type="checkbox" id="showEmpty">준비 중인 전통도 보기</label>`)}
    ${sec('region', '국가 · 지역', COUNTRIES.map(c => chk('region', c, esc(c), LIB().filter(b => countriesOf(b).includes(c)).length)).join(''))}
    ${sec('topic', '주제', topics)}
    ${sec('person', '지은이·옮긴이', [...PEOPLE.by.values()].map(o => ({ ...o, n: LIB().filter(b => peopleOf(b).includes(o.key)).length })).filter(o => o.n).sort((a, c) => c.n - a.n || a.name.localeCompare(c.name, 'ko')).map(o => chk('person', o.key, esc(o.name), o.n)).join(''), true)}
    ${sec('pub', '협력 단체', PUBS().map(x => chk('pub', x.key, esc(x.name), LIB().filter(b => pubsAll(b).some(p => p.key === x.key)).length)).join(''))}
    ${sec('btype', '책 형식', BTYPES.map(k => chk('btype', k, esc(k), LIB().filter(b => b.book_type === k).length)).join(''))}
    ${LANGS.length ? sec('lang', '원서의 언어', LANGS.map(l => chk('lang', l, esc(l), LIB().filter(b => langsOf(b).includes(l)).length)).join('')) : ''}
    ${sec('fmt', '형식', ['PDF', 'EPUB', 'HWP', '온라인 읽기', '오디오북', '점자', '원서 대조'].map(f => [f, LIB().filter(b => fmtsCard(b).some(x => x.k === f)).length]).filter(([f, n]) => n).map(([f, n]) => chk('fmt', f, f, n)).join(''))}
  </div></details>
  <section><div class="toolbar"><div><h1 class="h-page">법보시 도서관</h1><div class="muted small">자료 <span id="libCount">${LIB().length}</span>권</div></div>
    <label class="small">정렬 <select id="sort"><option value="new">최근 등록순</option><option value="title">제목 가나다순</option><option value="author">저자 가나다순</option></select></label></div>
    <div class="active-filters" id="activeFilters"></div>
    ${cardList(libOrder(), '', ' id="libGrid"')}
    <p class="muted" id="libEmpty" hidden>조건에 맞는 자료가 아직 없습니다. 찾아보기를 줄여 보세요.</p>
  </section></div>`;
}
put('library/index.html', layout({ title: '법보시 도서관', nav: 'library', page: 'library', simple: '/simple/recent/', body: libraryBody() }));

// 추천 코스 화면 (운영자 요청, 2026-12-06) — 읽은 책 ✓·진행 막대는 app.js initCourses 가 이 기기 읽은 책 기록(hist)으로 채움
if (COURSES.length) put('courses/index.html', layout({ title: '추천 코스', nav: 'library', page: 'courses', simple: '/simple/courses/', desc: COURSES_RAW.intro || '',
  body: `<div class="wrap prose courses-page"><h1>추천 코스</h1>${COURSES_RAW.intro ? `<p class="muted">${esc(COURSES_RAW.intro)}</p>` : ''}
  <nav class="course-jump" aria-label="코스 바로 가기">${LEVELC.map((c, i) => `<a href="#${esc(c.id)}">${i + 1}. ${esc(c.short || c.name)}</a>`).join('')}${TOPICC.length ? `<a class="cj-topic" href="#topics">주제별 코스</a>` : ''}</nav>
  ${[...LEVELC, ...TOPICC].map((c, i) => `${c === TOPICC[0] ? `<h2 class="topic-h" id="topics">주제별 코스</h2><p class="muted">관심 있는 주제에 따라 골라 읽는 코스입니다.</p>` : ''}<section class="course${c.group === 'topic' ? ' topic' : ''}" id="${esc(c.id)}" data-course="${esc(c.id)}" aria-labelledby="ch-${esc(c.id)}">
    ${c.group === 'topic' ? `<h3 id="ch-${esc(c.id)}">${esc(c.name)}</h3>` : `<h2 id="ch-${esc(c.id)}"><span class="cc-step">${i + 1}단계</span> ${esc(c.name)}</h2>`}
    <p class="muted course-sub">${esc(c.who)} · ${c.items.length}권<span class="course-prog" aria-live="polite"></span></p>
    <div class="course-bar" aria-hidden="true"><span></span></div>
    <ol class="course-list">${c.items.map((it, k) => `<li class="course-item" data-ids="${esc(it.bs.map(b => b.id).join('|'))}">
      <span class="ci-mark" aria-hidden="true"></span>
      <a class="ci-cover" href="/book/${it.bs[0].id}/" tabindex="-1" aria-hidden="true">${it.bs[0].cover ? `<img src="${esc(it.bs[0].cover)}" alt="" loading="lazy"${ctrCover(it.bs[0].cover)}>` : ''}</a>
      <div class="ci-body"><div class="ci-t">${k + 1}. ${it.bs.length > 1 ? `『${esc(courseItemTitle(it))}』 — ${it.bs.map((b, j) => `<a href="/book/${b.id}/">${esc((it.parts || [])[j] || `${j + 1}권`)}</a>`).join(' · ')}` : `<a href="/book/${it.bs[0].id}/">『${esc(it.bs[0].title)}』</a>`}<span class="ci-st"></span></div>
        <div class="ci-by small muted">${esc(it.bs[0].byline || '')}${it.bs[0].translator ? ' | ' + esc(it.bs[0].translator) : ''}</div>
        ${it.why ? `<div class="ci-why">${esc(it.why)}</div>` : ''}</div></li>`).join('')}</ol>
    ${c.group !== 'topic' && LEVELC[i + 1] ? `<p class="course-next"><a href="#${esc(LEVELC[i + 1].id)}">다 읽으면 → ${esc(LEVELC[i + 1].name)}</a></p>` : ''}
  </section>`).join('')}</div>` }));

// 책 상세
for (const b of BOOKS) {
  const e = curEd(b), f = formats(b), t = teacherById(b.teacher), tr = bookTrad(b);
  const prov = providerById(b.provider);
  // '○○의 다른 책' — 스승, 공동 스승(co_teachers) 차례로 한 칸씩 (운영자 요청, 2026-12-26·27)
  const sameBy = tIds(b).map(id => ({ t: teacherById(id), l: LIB().filter(x => x !== b && tIds(x).includes(id)) })).filter(x => x.t && x.l.length)
    .reduce((r, x) => { const d = r.find(y => y.l.length === x.l.length && y.l.every((z, k) => z === x.l[k])); if (d) d.n += '·' + x.t.name; else r.push({ n: x.t.name, l: x.l }); return r; }, []);  // 책이 똑같으면 이름을 나란히 한 칸으로
  const perms = (e.permissions || []).map(permById).filter(Boolean);
  const permLabel = e.permission_status === 'pending' ? '대기 중' : e.permission_status === 'public' ? '공개 배포됨' : e.permission_status === 'confirmed' || perms.length ? '허락 확인됨' : '';
  const pubEds = (b.editions || []);
  const hasPrint = pubEds.some(x => x.isbn || x.publisher_print), hasEbook = pubEds.some(x => x.isbn_ebook || x.publisher_ebook || x.published_ebook);
  const statusCell = x => x.current ? '<span class="pill">최신판</span>' : !edHasFile(x) ? '—' : x.public ? '이전 판 공개' : '보관';
  const edTable = (title, rows, cols) => { const use = cols.filter(c => c.always || rows.some(c.get)); return `<h4 class="ed-h">${title}</h4><div class="tbl-wrap"><table class="tbl"><thead><tr>${use.map(c => `<th>${c.h}</th>`).join('')}</tr></thead><tbody>${rows.map(x => `<tr>${use.map(c => `<td>${c.html ? c.get(x) || '—' : esc(c.get(x) || '—')}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`; };
  const ebookEds = pubEds.filter(x => x.isbn_ebook || x.publisher_ebook || x.published_ebook);
  // 종이책 표: 전자책만 낸 판(종이책 발행일·쪽수·ISBN 없이 출판사 줄용 종이책 출판사만 있는 판)은 빼기 (운영자 요청, 2026-11-12)
  const printEds = pubEds.filter(x => x.isbn || x.page_count || pubDate(x) || !(x.isbn_ebook || x.publisher_ebook || x.published_ebook));
  const edTables = (hasEbook ? edTable('종이책', printEds, [
      { h: '판', get: x => x.label, always: 1 }, { h: '발행일', get: x => pubDate(x), always: 1 }, { h: '쪽수', get: x => x.page_count ? x.page_count + '쪽' : '' , always: 1 },
      { h: '출판사', get: x => x.publisher_print }, { h: 'ISBN', get: x => x.isbn }])
    + edTable('전자책', ebookEds, [
      { h: '판', get: x => x.label, always: 1 }, { h: '발행일', get: x => x.published_ebook, always: 1 },
      { h: '출판사', get: x => x.publisher_ebook }, { h: 'ISBN', get: x => x.isbn_ebook }])
    + edTable('이 사이트의 파일', pubEds, [{ h: '판', get: x => x.label, always: 1 }, { h: '공개', get: statusCell, always: 1, html: 1 }])
    : edTable('판', pubEds, [
      { h: '판', get: x => x.label, always: 1 }, { h: '발행일', get: x => pubDate(x), always: 1 }, { h: '쪽수', get: x => x.page_count ? x.page_count + '쪽' : '', always: 1 },
      { h: '출판사', get: x => x.publisher_print }, { h: 'ISBN', get: x => x.isbn }, { h: '공개', get: statusCell, always: 1, html: 1 }]).replace('<h4 class="ed-h">판</h4>', ''));
  const pl = PLAYLISTS.find(p => p.teacher && p.teacher === b.teacher);
  const extF = [...f.filter(x => x.ext), ...origsOf(b).filter(x => x.ext && x.site), ...brlOf(b).filter(x => x.ext && x.site)];
  put(`book/${b.id}/index.html`, layout({
    simple: `/simple/book/${b.id}/`, title: b.title, nav: 'library', page: 'book', image: b.cover || '', ld: bookLd(b, e, t), desc: `${b.title} — ${b.byline}${b.translator ? ', ' + b.translator : ''}`, body: `<div class="wrap detail">
  <div><div class="cover-box${wideCover(b.cover) ? ' wide' : ''}"${wideCover(b.cover) ? ` style="aspect-ratio:${Math.round(wideCover(b.cover).w / 2)}/${wideCover(b.cover).h}"` : ''}>${b.cover ? `<img class="cover-img" src="${esc(b.cover)}" alt="${esc(b.title)} 표지"${whAttr(b.cover)}>` : `<div class="cover-ph big">${esc(b.title)}</div>`}</div></div>
  <div class="d-body"><div class="d-head"><div class="crumb"><a href="/library/">법보시 도서관</a>${['예불집', '사전'].includes(b.book_type) ? ` › <a href="/library/?btype=${encodeURIComponent(b.book_type)}">${esc(b.book_type === '예불집' ? '예불 독송집' : b.book_type)}</a>` : b.book_type === '경전' && (b.main || [])[0] ? ` › <a href="/library/?main=${encodeURIComponent(b.main[0])}">${esc(b.main[0])}</a>` : tr ? ` › ${tradCrumb(b)}${t ? ` › <a href="/teacher/${t.id}/">${esc(t.name)}</a>` : ''}` : t ? ` › <a href="/teacher/${t.id}/">${esc(t.name)}</a>` : ''}</div>
    ${b.series ? `<div class="small muted">${esc(b.series)}</div>` : ''}
    <h1>${esc(b.title)}</h1>${b.subtitle ? `<div class="orig" style="font-style:normal">${esc(b.subtitle)}</div>` : ''}${b.original_title || langsOf(b).length ? `<div class="orig">${/[\u1000-\u109f]/.test(b.original_title || '') ? `<span class="my-t" lang="my">${esc(b.original_title)}</span>` : esc(b.original_title || '')}${langsOf(b).length ? `<span class="lang-tag${b.original_title ? '' : ' solo'}">${esc(langsOf(b).join('·'))} 원서</span>` : ''}</div>` : ''}
    <div class="people">${peopleLinks(b, b.byline, 'by')}${b.translator ? ' | ' + peopleLinks(b, b.translator, 'tr') : ''}</div>
    ${pubsOf(b).length ? `<div class="people publ">${pubsOf(b).map(x => `<a href="${pubHref(x.key)}">${esc(x.show || x.name)}</a>${pubsOf(b).length > 1 ? (x.kinds.includes('종이책') ? ' 출간' : ' 전자책' + ((curEd(b) || {}).ebook_note ? `(${esc(curEd(b).ebook_note)})` : '')) : ' 출간'}`).join(' · ')}</div>` : ''}
    ${pl ? `<div style="margin:2px 0 8px"><a class="small" href="/dhammatalk/?pl=${pl.id}">▶ ${esc(t.name)}의 법문 바로 듣기</a></div>` : ''}
    </div><aside class="d-side"><div class="get-box"><div class="gb-title">이 책 읽어보기</div><div class="actions">${e.reader ? `<a class="btn" href="/read/${b.id}/">온라인으로 읽기</a>` : ''}${e.reader && AUDIO[b.id] ? (AUDIO[b.id].human ? `<a class="btn" href="/read/${b.id}/?audio=1" title="화면을 끄거나 다른 앱을 써도 계속 들립니다">🎧 오디오북으로 듣기</a>` : `<a class="btn" href="/read/${b.id}/?audio=1" title="기계 음성(TTS)으로 만든 오디오북입니다. 화면을 끄거나 다른 앱을 써도 계속 들립니다" aria-label="TTS 오디오북으로 듣기 (기계 음성)">🎧 TTS 오디오북으로 듣기</a>`) : ''}
      ${f.filter(x => x.k !== '온라인 읽기').map(x => x.ext ? `<a class="btn ghost" href="${esc(x.url)}" target="_blank" rel="noopener">${x.name} 내려받기 ↗</a>` : `<a class="btn ghost" href="${esc(x.url)}" download>${x.name} 내려받기</a>`).join('')}
      ${origsOf(b).map(x => x.ext ? `<a class="btn ghost" href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.label)} 내려받기 ↗</a>` : `<a class="btn ghost" href="${esc(x.url)}"${x.names ? ` title="${esc(x.names)}"` : ''} download>${esc(x.label)} 내려받기${esc(x.more)}</a>`).join('')}
      ${brlOf(b).map(x => `<a class="btn ghost" href="${esc(x.url)}"${x.ext ? ' target="_blank" rel="noopener"' : ' download'}>${esc(x.label)}${x.ext ? ' ↗' : ''}</a>`).join('')}
      ${(b.stores || []).filter(x => x && /^https?:\/\//.test(String(x.url || '').trim())).map(x => `<a class="btn ghost" href="${esc(String(x.url).trim())}" target="_blank" rel="noopener">${esc((x.name || '').trim() ? x.name.trim() + ' 바로가기' : '인터넷 서점 바로가기')} ↗</a>`).join('')}
      ${vidsOf(b).map(x => `<a class="btn ghost" href="${esc(x.url)}" target="_blank" rel="noopener">${esc(x.label)} ↗</a>`).join('')}
      ${!f.length && !brlOf(b).length ? `<div class="soon-box">파일을 준비하고 있습니다.<br><span class="small">소식에서 올라오는 대로 알려 드립니다.</span></div>` : ''}</div>
    ${extF.length ? `<div class="small muted" style="margin-bottom:4px">↗ 표시된 파일은 ${esc(extF[0].site)}로 넘어가서 내려받습니다.</div>` : ''}
    <dl class="gb-kv"><dt>판</dt><dd>${((b.editions || []).filter(x => x.current && !x.hidden).length > 1 ? b.editions.filter(x => x.current && !x.hidden) : [e]).map(x => esc((x.label_display || '').trim() || (x.label || '').trim() || '—')).join('<br>')}</dd>${e.page_count ? `<dt>쪽수</dt><dd>${esc(e.page_count)}쪽</dd>` : ''}${edHistory(b).length ? `<dt>펴낸 이력</dt><dd>${edHistory(b).map(esc).join('<br>')}</dd>` : ''}<dt>라이선스</dt><dd>${licHtml(b.license)}</dd><dt>자료번호</dt><dd>${b.id}</dd></dl></div></aside><div class="d-rest">
    <div class="labels">${b.book_type ? `<a class="t" href="/library/?btype=${encodeURIComponent(b.book_type)}">${esc(b.book_type)}</a>` : ''}${(b.main || []).map(m => `<a class="t" href="/library/?main=${slugT(m)}">${esc(m)}</a>`).join('')}${(b.topics || []).map(x => `<a class="t" href="/library/?topic=${slugT(x)}">${esc(x)}</a>`).join('')}${((b.trad_set || []).length && !b.trad_none ? bookTradIds(b).map(tradById) : tr ? [tr] : []).map(t => `<a href="/library/?trad=${t.id}">${esc(t.name)}</a>`).join('')}${b.press && !(b.provider_chip && prov) ? `<a href="/press/">我無말들 출간</a>` : ''}${b.provider_chip && prov ? `<a href="${pubHref(pubKey(prov.name))}">${esc(prov.name)} 출간</a>` : ''}${alsoChips(b).filter(q => !(b.provider_chip && prov && q.id === prov.id)).map(q => `<a href="${pubHref(pubKey(q.name))}">${esc(q.name)} 출간</a>`).join('')}${(b.partner_chips || []).map(providerById).filter(Boolean).map(p => `<a href="/publisher/${p.id}/">${esc(p.name)}</a>`).join('')}</div>
    ${bookSections(b, e, t)}
    <details class="record"><summary>자료 기록 (출처 · 판 · 라이선스)</summary><div class="record-body">
      <dl class="kv"><dt>자료번호</dt><dd>${b.id}</dd>
      <dt>저자·스승</dt><dd>${t ? `<a href="/teacher/${t.id}/">${esc(t.name)}</a>${t.roman ? ` <span class="muted small">(${esc(t.roman)})</span>` : ''}` : esc(b.byline)}</dd>
      ${b.translator ? `<dt>번역·편자</dt><dd>${esc(b.translator)}</dd>` : ''}
      ${b.book_type ? `<dt>책 형식</dt><dd>${esc(b.book_type)}</dd>` : ''}
      ${langsOf(b).length ? `<dt>원서의 언어</dt><dd>${esc(langsOf(b).join(', '))}</dd>` : ''}
      ${b.original_source || origSrcs(b).length ? `<dt>원서 정보</dt><dd>${esc(b.original_source || '')}${origSrcs(b).map((x, k) => `${b.original_source || k ? ' · ' : ''}<a href="${esc(x.url)}" target="_blank" rel="noopener">원서${x.lang ? `(${esc(x.lang)})` : ''} 원본 출처 ↗</a> <span class="muted small">${esc(x.host)}</span>`).join('')}</dd>` : ''}
      ${parEds(b).length ? `<dt>원서 대조 판본</dt><dd>${parEds(b).map(x => `${x.title ? `<i>${esc(x.title)}</i>` : ''}${x.by ? ' · ' + esc(x.by) : ''}${x.edition ? ` <span class="muted small">(${esc(x.edition)})</span>` : ''}${x.url ? ` · <a href="${esc(x.url)}" target="_blank" rel="noopener">원본 출처 ↗</a>` : ''}`).join('<br>')}</dd>` : ''}
      <dt>자료 제공</dt><dd>${prov ? esc(prov.name) + (prov.urls || []).map(u => ` <a href="${esc(String(u).replace(/^.*\|\s*(?=https?:)/, ''))}" target="_blank" rel="noopener">↗</a>`).join('') : '—'}</dd>
      <dt>원본 출처</dt><dd>${(e.sources || []).length ? e.sources.map(s => `${SRC_FILE[s.file] ? `<span class="muted small">${SRC_FILE[s.file]}:</span> ` : ''}<a href="${esc(s.url)}" target="_blank" rel="noopener">원본 출처 ↗</a>${s.checked ? ` <span class="muted small">(${esc(s.checked)} 확인)</span>` : ''}${s.archive ? ` · <a href="${esc(s.archive)}" target="_blank" rel="noopener">보관본</a>` : ''}`).join('<br>') : '—'}</dd>
      ${brlOf(b).length ? `<dt>점자 파일</dt><dd><span class="muted small">${brlOf(b).map(brlInfoHtml).join('<br>')}</span></dd>` : ''}
      ${AUDIO[b.id] && abInfoHtml(b) ? `<dt>오디오북</dt><dd>${abInfoHtml(b)}</dd>` : ''}
      <dt>수집 경로</dt><dd>${esc(e.collection || '—')}${e.collected ? ` <span class="muted small">(${esc(e.collected)})</span>` : ''}</dd>
      <dt>게시 허락</dt><dd>${permLabel || e.permission_note || e.permission_image ? `${permLabel}${perms.filter(p => p.image && p.image_public).map(p => ` · <button class="link-btn" data-permit="${esc(p.image)}" data-title="${esc(b.title)}">허락서 보기</button>`).join('')}${e.permission_image ? `${permLabel ? ' · ' : ''}<button class="link-btn" data-permit="${esc(e.permission_image)}" data-title="${esc(b.title)}">허락서 보기</button>` : ''}${e.permission_note ? `<blockquote class="perm-note">${esc(e.permission_note).replace(/\n/g, '<br>')}</blockquote>` : ''}` : '—'}</dd>
      <dt>라이선스</dt><dd>${licHtml(b.license)}</dd>
      ${String(e.notice || '').trim() ? `<dt>알림</dt><dd>${linkify(e.notice.trim()).replace(/\n/g, '<br>')}</dd>` : ''}
      </dl>
      ${edTables}
      <p class="small muted" style="margin-top:10px">새 판이 올라오면 이전 판은 보관되고, 최신판만 내려받기와 온라인 읽기에 나옵니다.</p>
    </div></details>
    ${sameBy.map(x => `<h2 class="h-sub">${esc(x.n)}의 다른 책</h2>${cardList(x.l)}`).join('')}
  </div></div></div>`
  }));
  if (e.reader) put(`read/${b.id}/index.html`, layout({
    title: `${b.title} 읽기`, nav: 'library', page: 'reader', body: `<div id="readerRoot" data-manifest="${esc(readerManifest(b))}" data-book="${b.id}" data-title="${esc(b.title)}" data-byline="${esc(b.byline)}" data-teacher="${esc(t?.name || '')}" data-cover="${esc(b.cover ? (S.site_url || '').replace(/\/$/, '') + b.cover : '')}" data-kakao="${esc(S.kakao_js_key || '')}"${b.no_copy ? ' data-nocopy="1"' : ''}${fs.existsSync(C(`parallel/${b.id}.spread.json`)) ? ' data-sp="1"' : ''}${AUDIO[b.id] ? ` data-audio="/data/audio/${b.id}.json"` : ''}${PARALLEL[b.id] ? ` data-par="${PARALLEL[b.id].join(',')}" data-par-def="${parDef(b).join(',')}"` : ''}${parEds(b).length ? ` data-par-ed="${esc(JSON.stringify(parEds(b)))}"` : ''}>
    <div class="wrap prose"><p class="muted">읽기 화면을 불러오는 중입니다…</p><p><a href="/book/${b.id}/">← 책 정보로 돌아가기</a></p></div></div>`
  }));
}

// 스승
for (const t of TEACHERS) {
  const tr = tradById(t.tradition), trAll = tradIdsOf(t).map(tradById).filter(Boolean), list = LIB().filter(b => tIds(b).includes(t.id)), trans = LIB().filter(b => b.translator && b.translator.includes(t.name.replace(/ (스님|사야도)$/, '')) && !tIds(b).includes(t.id));
  const pl = PLAYLISTS.find(p => p.teacher === t.id);
  put(`teacher/${t.id}/index.html`, layout({
    simple: countTeacher(t.id) ? `/simple/teacher/${t.id}/` : '/simple/teachers/', title: t.name, nav: 'library', page: 'teacher', body: `<div class="wrap"><div class="teacher-head"><div class="portrait" aria-hidden="true">${t.photo ? `<img src="${esc(t.photo)}" alt=""${whAttr(t.photo)} loading="lazy">` : esc(t.name[0])}</div>
    <div>${trAll.length ? `<div class="small muted">${trAll.map(tr => `<a href="/library/?trad=${tr.id}">${esc(tr.region)} · ${esc(tr.name)}</a>${(tr.representatives || []).includes(t.id) ? ' · 대표 스승' : ''}`).join(' · ')}</div>` : ''}
    <h1 class="h-page">${esc(t.name)}</h1>${t.roman ? `<div class="pali muted">${esc(t.roman)}</div>` : ''}
    ${t.bio ? `<div class="desc small">${tMention(mdBr(t.bio), t.id)}</div>` : ''}
    ${(t.urls || []).filter(Boolean).length ? `<p style="margin:8px 0 0">${t.urls.filter(Boolean).map(x => { const m = String(x).match(/^(.*?)\s*\|\s*(https?:\/\/\S+)$/); return m ? [m[2], m[1]] : [x, '']; }).map(([u, nm]) => `<a class="btn sm ghost pub-site" href="${esc(u)}" target="_blank" rel="noopener">${nm ? esc(nm) + (/cafe\.(naver|daum)\.net/.test(u) ? ' · ' + esc(u.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '')) : '') : /youtube\.com|youtu\.be/.test(u) ? '▶ 유튜브 채널' : /cafe\.naver\.com/.test(u) ? '네이버 카페 · ' + esc(u.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '')) : /cafe\.daum\.net/.test(u) ? '다음 카페 · ' + esc(u.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '')) : esc(u.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, ''))} ↗</a>`).join(' ')}</p>` : ''}
    ${pl ? `<p style="margin:8px 0 0"><a class="btn sm ghost" href="/dhammatalk/?pl=${pl.id}">▶ ${esc(t.name)}의 법문 듣기</a></p>` : ''}</div></div>
    ${list.length || !trans.length ? `<div class="section-head" style="margin-top:20px"><h2>${esc(teacherBooksHead(t, list))}</h2></div>
    ${list.length ? `${cardList(list)}` : '<p class="muted">아직 등록된 책이 없습니다.</p>'}` : ''}
    ${trans.length ? `<div class="section-head" style="margin-top:${list.length ? 30 : 20}px"><h2>옮긴 책 ${trans.length}권</h2></div>${cardList(trans)}` : ''}
    <div class="section-head" style="margin-top:36px"><h2>같은 전통의 스승</h2></div>
    <div class="chips">${TEACHERS.filter(x => x.id !== t.id && tradIdsOf(x).some(r => tradIdsOf(t).includes(r))).map(x => `<a class="chip" href="/teacher/${x.id}/">${esc(x.name)}<span class="n">${countTeacher(x.id)}</span></a>`).join('')}</div></div>`
  }));
}

// 출판사·단체 페이지: 스승 페이지처럼 소개 + 그곳에서 낸 책 (운영자 요청, 2026-11-11)
{
  const PUBS = new Map();
  for (const b of LIB()) for (const x of pubsAll(b)) { const p = provOfPub(x.key); if (!p || p.id === 'amumaldeul') continue; if (!PUBS.has(p.id)) PUBS.set(p.id, { p, books: [] }); const o = PUBS.get(p.id); if (!o.books.includes(b)) o.books.push(b); }
  // 지은이 줄의 이름이 협력 단체면('향천선원 엮음') 그 단체 페이지도 만들어 지은이 링크가 갈 곳이 있게 (운영자 요청, 2026-11-16)
  for (const b of LIB()) for (const x of peopleRaw(b)) { const p = provOfPerson(x.name); if (!p || p.id === 'amumaldeul') continue; if (!PUBS.has(p.id)) PUBS.set(p.id, { p, books: [] }); const o = PUBS.get(p.id); if (!o.books.includes(b)) o.books.push(b); }
  // 책의 '관련 단체' 꼬리표(partner_chips)로 붙인 협력 단체도 페이지를 만들고, 그 책만 있으면 '관련 책'으로 (운영자 요청, 2026-11-16)
  for (const b of LIB()) for (const id of (b.partner_chips || [])) { const p = providerById(id); if (!p || p.id === 'amumaldeul') continue; if (!PUBS.has(p.id)) PUBS.set(p.id, { p, books: [], rel: true }); const o = PUBS.get(p.id); if (!o.books.includes(b)) o.books.push(b); }
  for (const { p, books, rel } of PUBS.values()) put(`publisher/${p.id}/index.html`, layout({
    title: p.name, nav: 'library', page: 'teacher', desc: `${p.name}${rel ? ' 관련 책' : '에서 펴낸 책'} ${books.length}권 — 붓다담마 법보시 도서관`, body: `<div class="wrap"><div class="teacher-head">${p.logo ? `<div class="pub-logo${p.logo_small ? ' sm' : ''}"><img src="${esc(p.logo)}" alt="${esc(p.name)} 로고"${whAttr(p.logo)}></div>` : `<div class="portrait" aria-hidden="true">${p.image ? `<img src="${esc(p.image)}" alt=""${whAttr(p.image)}>` : esc(p.name.replace(/^\(.*?\)/, '')[0])}</div>`}
    <div><div class="small muted"><a href="/library/">법보시 도서관</a> · ${p.coop === false ? '출판사' : '협력 단체'}</div>
    <h1 class="h-page">${esc(p.name)}</h1>
    ${p.bio ? `<div class="desc small">${tMention(mdBr(p.bio))}</div>` : '<p class="small muted">소개 글은 준비 중입니다.</p>'}
    ${(p.urls || []).length ? `<p style="margin:8px 0 0">${p.urls.map((x, i) => { const m = String(x).match(/^(.*?)\s*\|\s*(https?:\/\/\S+)$/); const u = m ? m[2] : x, nm = m ? m[1] : ''; return `<a class="btn sm ghost pub-site" href="${esc(u)}" target="_blank" rel="noopener">${/youtube\.com|youtu\.be/.test(u) ? '▶ ' + (nm ? esc(nm) + ' ' : '') + '유튜브 채널' : nm ? esc(nm) : esc((!i && p.note) || u.replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, ''))} ↗</a>`; }).join(' ')}</p>` : ''}</div></div>
    <div class="section-head" style="margin-top:20px"><h2>${esc(p.name)}${rel ? ' 관련 책' : '에서 펴낸 책'} ${books.length}권</h2></div>
    ${cardList(books)}
    <div class="section-head" style="margin-top:36px"><h2>다른 출판사·단체</h2></div>
    <div class="chips"><a class="chip" href="/press/">我無말들<span class="n">${LIB().filter(b => pubsAll(b).some(x => provOfPub(x.key)?.id === 'amumaldeul')).length}</span></a>${[...PUBS.values()].filter(o => o.p.id !== p.id).map(o => `<a class="chip" href="/publisher/${o.p.id}/">${esc(o.p.name)}<span class="n">${o.books.length}</span></a>`).join('')}</div></div>`
  }));
}

// 검색
put('search/index.html', layout({
  title: '검색', page: 'search', body: `<div class="wrap"><h1 class="sr">검색</h1><form class="search-top" id="sForm" role="search" action="/search/">
  <label for="sq" class="sr">검색어</label><input id="sq" name="q" placeholder="제목, 스승, 옮긴이, 출판사, 주제어, 본문" autocomplete="off">
  <label for="scope" class="sr">검색 범위</label><select id="scope" name="scope"><option value="all">전체</option><option value="title">제목</option><option value="author">스승·저자</option><option value="tr">옮긴이·편자</option><option value="pub">출판사</option><option value="body">본문</option><option value="terms">용어 사전</option></select>
  <button class="btn" type="submit">찾기</button></form>
  <div id="sResult"><p class="muted">찾을 말을 넣어 보세요. 예: <a href="/search/?q=위빳사나">위빳사나</a>, <a href="/search/?q=마음챙김">마음챙김</a>, <a href="/search/?q=난다말라비왐사">난다말라비왐사</a>, <a href="/search/?q=쉐우민">쉐우민</a></p></div></div>`
}));

// 불교 용어 사전 (운영자 요청 2026-12-07, 공개 2026-12-14 결정 '2000개가 되면 일단 사이트에 공개') — 화면은 public/assets/terms.js, 자료는 tools/terms_data.mjs
{ const TL = (await import('./tools/terms_data.mjs')).termsList(C);
  if (TL.length) {
    const nForms = TL.reduce((a, e) => a + (e.forms || []).length, 0);
    const stat = [...TL].map((e, i) => ({ i, hd: e.hd || e.ko, pali: e.pali })).sort((a, b) => a.hd.localeCompare(b.hd, 'ko'));
    put('terms/index.html', layout({
      title: '불교 용어 사전', nav: 'terms', page: 'terms', simple: '/simple/terms/', desc: `법보시 도서관 책에 나오는 불교 용어 ${TL.length.toLocaleString('ko-KR')}개를 쉬운 말로 풀고, 빠알리 원어와 6차 결집본 원전 근거를 함께 보여 드립니다.`,
      body: `<link rel="preload" as="script" href="/assets/terms.js?v=${V.terms}"><link rel="preload" as="fetch" crossorigin href="/terms/idx.json?v=${V.terms}">
<div class="wrap terms-page"><h1>불교 용어 사전</h1>
  <p class="lead">법보시 도서관 책에 실제로 나오는 불교 용어를 쉬운 말로 풀었습니다. 같은 원어를 책마다 다르게 옮긴 말(예: 육입처 · 여섯 감각 장소)은 한 곳에 모았고, 빠알리 원어와 6차 결집본 원전의 근거 문장을 함께 실었습니다.</p>
  <div class="t-aim"><p>이 사전은 번역어를 새로 정하거나 어느 번역어가 옳다고 가리려는 것이 아닙니다. 법보시 도서관에 올라온 책들이 쓴 번역어를 <b>그대로</b> 싣고, 책을 읽는 분이 그 말뜻을 쉽게 이해하도록 돕기 위해 만들었습니다.</p><p>그래서 ‘책 속 표기’에는 도서관 책에 실제로 쓰인 표기만 싣습니다. 표제어는 도서관 책에 가장 많이 쓰인 표기를 골랐을 뿐이며, 다른 번역어보다 낫다는 뜻이 아닙니다. 책이 늘어 쓰임이 바뀌면 표제어도 바뀔 수 있고, 예전 표제어로도 찾을 수 있습니다.</p></div>
  <p class="muted small">지금 용어 ${TL.length.toLocaleString('ko-KR')}개 · 책 속 표기 ${nForms.toLocaleString('ko-KR')}개 — 계속 늘어납니다. 책을 읽다가 글을 고르면 ‘📚 용어 설명 보기’로도 볼 수 있습니다. 이 사전은 빠알리 원전 자료와 미얀마 삼장 사전을 바탕으로 클로드 AI가 정리했습니다.</p>
  <div class="t-find"><label for="tq">용어 찾기 (한국어·빠알리어·영어·미얀마어 — 발음 기호는 없어도 됨)</label><input id="tq" type="search" autocomplete="off" placeholder="예: 마음챙김, 위빳사나, sati, sikkhapada">
  <div class="t-modes" role="group" aria-label="목록 보기"><button type="button" id="tbk" aria-pressed="true">번역어로</button><button type="button" id="tbp" aria-pressed="false">빠알리어로</button><button type="button" id="tbe" aria-pressed="false">영어로</button><button type="button" id="tbm" aria-pressed="false">미얀마어로</button></div>
  <div class="t-modes" role="group" aria-label="늘어놓는 차례"><button type="button" id="tsa" aria-pressed="true">가나다순</button><button type="button" id="tsf" aria-pressed="false">자주 나오는 순</button></div></div>
  <div class="t-abc" id="tAbc" role="group" aria-label="첫 글자로 찾기"></div>
  <p id="tCnt" class="muted small" role="status" aria-live="polite"></p>
  <ul id="tList" class="t-list">${stat.map(x => `<li><a href="#t${x.i}" data-ti="${x.i}"><b>${esc(x.hd)}</b><span>${esc(x.pali)}</span></a></li>`).join('')}</ul>
  <nav class="pager" id="tPg" aria-label="목록 쪽 넘기기"></nav>
  <section id="tDesc" class="t-descbox" aria-live="polite" hidden></section>
  <p class="muted small">용어를 누르면 화면 아래에서 설명 창이 올라옵니다.</p>
  <p class="muted small" style="margin-top:28px">기준 문헌은 VRI 6차 결집본 빠알리 원전(경·율·논, 주석서·복주석서)입니다. 참고 자료(사전 등)는 기준 문헌과 따로 적었습니다. 이용 조건 CC BY-NC-SA 4.0.</p></div>`
    }));
  }
}

// 법문 바로 듣기 (팟캐스트 RSS는 빌드 때 가져옴)
async function fetchRss(url) {
  try {
    const ac = new AbortController(); const to = setTimeout(() => ac.abort(), 15000);
    const r = await fetch(url, { signal: ac.signal, headers: { 'user-agent': 'dhammadana-library-build' } }); clearTimeout(to);
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const xml = await r.text();
    const un = s => (s || '').replace(/^<!\[CDATA\[|\]\]>$/g, '').replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '"').replace(/&#39;/g, "'").trim();
    const items = [...xml.matchAll(/<item[\s>][\s\S]*?<\/item>/g)].map(m => {
      const it = m[0]; const g = tag => un((it.match(new RegExp(`<${tag}[^>]*>([\\s\\S]*?)<\\/${tag}>`)) || [])[1]);
      const enc = (it.match(/<enclosure[^>]*url="([^"]+)"/) || [])[1];
      return { title: g('title'), date: g('pubDate'), duration: g('itunes:duration'), audio: enc ? un(enc) : '' };
    }).filter(x => x.audio);
    return items;
  } catch (err) { console.warn('[RSS] 가져오기 실패:', url, err.message); return null; }
}
const fmtDate = d => { const t = Date.parse(d); return isNaN(t) ? '' : new Date(t).toISOString().slice(0, 10); };
// 팟빵 채널 번호로 가져오기 (팟빵 앱이 쓰는 공개 목록 주소. 팟빵이 바꾸면 고쳐야 함)
// 팟빵: 팟빵 앱이 쓰는 공개 목록 주소 (offset 은 '몇 번째 묶음'). 팟빵이 바꾸면 고쳐야 함
const PB = 'https://app-api6.podbbang.com';
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function getJSON(url, tries = 3) {
  for (let k = 1; ; k++) {
    const ac = new AbortController(); const to = setTimeout(() => ac.abort(), 20000);
    try {
      const r = await fetch(url, { signal: ac.signal, headers: { accept: 'application/json', 'user-agent': 'Mozilla/5.0 (dhammadana-library-build)' } });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      await sleep(150); return await r.json();
    } catch (err) {
      console.warn(`[팟빵] ${k}번째 시도 실패: ${url.replace(PB, '')} — ${err.message}${err.cause ? ' / ' + (err.cause.code || err.cause.message) : ''}`);
      if (k >= tries) throw err; await sleep(1500 * k);
    } finally { clearTimeout(to); }
  }
}
const pbEp = e => ({ id: e.id, title: e.title, date: (e.publishedAt || '').slice(0, 10), t: e.publishedAt || '', duration: e.media?.durationText || '', audio: e.media?.url || '' });
async function pbAll(path) {
  const out = [];
  for (let page = 0, total = Infinity; out.length < total && page < 60; page++) {
    const j = await getJSON(`${PB}${path}${path.includes('?') ? '&' : '?'}offset=${page}&limit=50`);
    const d = j.data || []; if (j.summary?.totalCount != null) total = j.summary.totalCount;
    out.push(...d.map(pbEp)); if (!d.length) break;
  }
  return out.filter(x => x.audio);
}
async function fetchPodbbang(id) {
  try {
    const all = await pbAll(`/channels/${encodeURIComponent(id)}/episodes?sort=desc`);
    const subs = [{ id: 'all', name: '전체 법문', list: all }];
    try {
      const pls = (await getJSON(`${PB}/channels/${encodeURIComponent(id)}/playlists`)).data || [];
      for (const pl of pls) {
        try {
          const l = await pbAll(`/channels/${encodeURIComponent(id)}/playlists/${pl.id}/episodes`);
          l.sort((x, y) => x.t.localeCompare(y.t)); // 재생목록은 1강부터
          if (l.length) subs.push({ id: String(pl.id), name: pl.name, list: l });
        } catch (err) { console.warn('[팟빵] 재생목록 실패:', pl.name, err.message); }
      }
    } catch (err) { console.warn('[팟빵] 재생목록 목록 실패:', err.message); }
    return subs;
  } catch (err) { console.warn('[팟빵] 가져오기 실패:', id, err.message); return null; }
}
for (const p of PLAYLISTS) {
  let subs = null;
  if (p.podbbang) subs = await fetchPodbbang(p.podbbang);
  else if (p.rss) { const l = await fetchRss(p.rss); if (l && l.length) subs = [{ id: 'all', name: '전체 법문', list: l.map(e => ({ ...e, date: fmtDate(e.date) || e.date })) }]; }
  p.fetched = !!(subs && subs[0].list.length);
  if (!p.fetched) subs = [{ id: 'all', name: '전체 법문', list: (p.episodes || []).map(e => ({ title: e.title, date: e.date || '', duration: e.duration || '', audio: e.audio })) }];
  if (p.order === 'asc' && subs[0].id === 'all') { subs[0].list = [...subs[0].list].reverse().sort((x, y) => (x.t || x.date || '').localeCompare(y.t || y.date || '')); subs[0].asc = true; } // 처음 올린 것부터 (playlists.json order: asc)
  p.subs = subs; p.list = subs[0].list;
  // '최근 올린 순' 전체 법문 목록의 법문이 재생목록(1강부터)에도 있으면 그 재생목록 화면 — 이어 듣기·다음 법문이 거꾸로 가지 않게 (2026-11-24 이용자 의견: 40강 다음에 39강)
  p.alt = new Map(); subs.forEach((x, i) => { if (i && x.id !== 'all') x.list.forEach(e => { if (e.audio && !p.alt.has(e.audio)) p.alt.set(e.audio, `/simple/talks/${p.id}/${i + 1}/`); }); });
}
// 강의자료 (운영자 요청, 2026-11-23): playlists.json 항목의 materials [{ep, title, name, url}] — 강의(법문)마다 내려받을 파일.
// ep = 팟빵 법문 번호(없으면 음성 주소로 만든 열쇠). 파일은 관리자 화면 /admin/upload/ '📄 법문 강의자료 올리기'로 R2 talk/<재생목록>/<ep>/ 에.
const epKey = e => e.id != null && e.id !== '' ? String(e.id) : 'h' + crypto.createHash('md5').update(String(e.audio || e.title || '')).digest('hex').slice(0, 10);
const matsOf = (p, e) => (p.materials || []).filter(m => m && m.url && String(m.ep) === epKey(e));
const matExt = m => (String(m.url).split('?')[0].split('.').pop() || '').toUpperCase();
// 시리즈(재생목록) 전체 자료 (운영자 요청, 2026-11-25 — 예: '초기불교 교학과 수행' 시리즈 전체의 자료 하나): materials 의 ep 가 's-<재생목록 번호>'(전체 법문은 's-all'), 파일은 R2 talk/<선원>/s-<번호>/
const serMats = (p, s) => (p.materials || []).filter(m => m && m.url && String(m.ep) === 's-' + s.id);
// 강의자료 내려받기(예전 이름 '강의자료 모아 보기', 2026-11-28 바꿈): 시리즈 전체 자료 + 강의마다의 자료(강의 차례대로)
const allMats = (p, s) => [...serMats(p, s).map(m => ({ m, n: 0, t: '' })), ...s.list.flatMap((e, j) => matsOf(p, e).map(m => ({ m, n: j + 1, t: e.title })))];
// '전체 법문'(s.id 'all')에는 강의자료 내려받기 상자를 두지 않음 — 재생목록(아비담마 등)을 누르면 그 재생목록 것만 보임. 재생목록이 따로 없는 채널은 그대로 (운영자 요청, 2026-12-05)
const matAllHtml = (p, s) => { const L = allMats(p, s); if (!L.length) return '';
  return `<details class="mat-all"><summary>📄 강의자료 내려받기 <span class="muted small">(${L.length}개)</span></summary><ul>${L.map(({ m, n, t }) => `<li><a href="${esc(fileUrl(m.url))}" download target="_blank" rel="noopener"><span class="mk">${n ? esc(t) : '시리즈 전체'}</span> <span class="mt">${esc(m.name)}</span><span class="sr"> 내려받기</span></a></li>`).join('')}</ul></details>`; };
// 강의자료 단추는 늘 '📄 강의자료' 하나 — 누르면 파일 이름 목록이 펼쳐지고 이름을 누르면 내려받음 (운영자 요청, 2026-11-28)
const matHtml = (p, e) => { const L = matsOf(p, e); if (!L.length) return ''; return ` <details class="ep-mat"><summary>📄 강의자료<span class="sr"> — ${esc(e.title)}, 파일 ${L.length}개</span></summary><ul class="ep-mat-l">${L.map(m => `<li><a href="${esc(fileUrl(m.url))}" download target="_blank" rel="noopener">${esc(m.name)}<span class="sr"> 내려받기</span></a></li>`).join('')}</ul></details>`; };
// 협력단체·유튜브 채널 (운영자 요청, 2026-11-24): '법문 바로 듣기' 팟빵 채널 목록 아래 '협력단체·유튜브 채널' 제목 + '가나다순' 단추 — 누르면 아래로 채널 목록이 펼쳐짐(새 창으로 유튜브).
// 채널은 providers.json 협력 단체(partner) 주소 가운데 유튜브 주소 — 관리자 화면 '자료 제공처·협력 단체'의 주소 칸에 넣으면 저절로 들어감.
const YT_CH = PROVIDERS.filter(p => p.partner).flatMap(p => (p.urls || []).filter(u => /youtube\.com|youtu\.be/i.test(u)).map(u => ({ p, url: u.trim(), handle: (u.match(/youtube\.com\/(@[^/?#]+)/i) || [])[1] || '' })))
  // 협력 단체 목록에 없는 채널은 playlists.json 의 youtube [{name, url}] (관리자 화면 '법문 재생목록' — 운영자 요청 2026-11-24, 예: 마음문지기)
  .concat((readJSON('playlists.json').youtube || []).filter(y => y && y.name && y.url).map(y => ({ p: { name: y.name }, url: y.url.trim(), handle: (y.url.match(/youtube\.com\/(@[^/?#]+)/i) || [])[1] || '' })))
  .sort((x, y) => x.p.name.localeCompare(y.p.name, 'ko'));
const ytBox = () => YT_CH.length ? `<div class="pl-yt"><div class="pl-group" id="ytHead">협력단체·법보시 유튜브 채널</div><details class="yt-sort"><summary aria-describedby="ytHead">가나다순 <span class="muted small">(${YT_CH.length}개 채널)</span></summary><ul class="yt-list">${YT_CH.map(c => `<li><a href="${esc(c.url)}" target="_blank" rel="noopener"><span class="yt-ic" aria-hidden="true">▶</span><span class="yt-nm">${esc(c.p.name)}${c.handle ? ` <span class="muted small">${esc(decodeURIComponent(c.handle))}</span>` : ''}</span><span class="sr">, 유튜브 채널, 새 창</span><span aria-hidden="true">↗</span></a></li>`).join('')}</ul></details></div>` : '';
function talksBody() {
  let g = '';
  const row = (p, s, e, i) => `<div class="ep" role="listitem" tabindex="0" data-ep="${i}" data-epl="${p.id}:${s.id}" data-sp="${s.id === 'all' && !s.asc && p.alt.get(e.audio) || `/simple/talks/${p.id}/${p.subs.indexOf(s) + 1}/`}" data-audio="${esc(e.audio)}" data-title="${esc(e.title)}" data-plname="${esc(p.name + (s.id === 'all' ? '' : ' · ' + s.name))}"${i >= 50 ? ' hidden data-later' : ''}><span class="no">${i + 1}</span><span><span class="et">${esc(e.title)}</span><br><span class="em">${esc(e.date)}</span>${matHtml(p, e)}</span><span class="ed">${esc(e.duration)}</span></div>`;
  return `<div class="wrap"><div class="prose" style="padding-bottom:0"><h1>법문 바로 듣기</h1><p class="muted">재생목록에서 법문을 골라 바로 들을 수 있습니다. 다른 메뉴로 옮겨 가도 아래 재생기는 계속 재생됩니다.</p></div>
  <div class="talks"><div class="pl-side"><nav class="pl-list" aria-label="법문 모음">${PLAYLISTS.map(x => (x.group !== g ? `<div class="pl-group">${esc(g = x.group)}</div>` : '') + `<button class="pl" data-pl="${x.id}" style="--pl-c:${['#9C5A2E', '#6B7F4E', '#4F6B8A', '#8A5A7A', '#A0812F', '#5E7F7A'][PLAYLISTS.indexOf(x) % 6]}"><span class="n">${esc(x.name)}</span><span class="s">${x.list.length}개${x.subs.length > 1 ? ` · 재생목록 ${x.subs.length - 1}개` : ''} · ${esc(x.source || '')}</span></button>`).join('')}</nav>${ytBox()}</div>
  <section>${PLAYLISTS.map(p => `<div class="pl-panel" data-panel="${p.id}" hidden>
    <div class="section-head"><h2>${esc(p.name)}</h2><div class="head-btns">${p.download ? `<a class="btn sm ghost" href="${esc(p.download)}" target="_blank" rel="noopener">mp3 다운받기 ↗</a>` : ''}${p.podbbang ? `<a class="btn sm ghost" href="https://www.podbbang.com/channels/${encodeURIComponent(p.podbbang)}" target="_blank" rel="noopener">팟빵 채널로 가기 ↗</a>` : p.link ? `<a class="btn sm ghost" href="${esc(p.link)}" target="_blank" rel="noopener">채널로 가기 ↗</a>` : ''}</div></div>
    ${p.teacher ? `<div class="small" style="margin-bottom:8px"><a href="/teacher/${p.teacher}/">${esc(teacherById(p.teacher)?.name || '')}의 책 보기 →</a></div>` : ''}
    ${!p.list.length ? `<p class="muted">법문 목록을 불러오지 못했습니다. 잠시 뒤 다시 확인해 주세요.</p>` : ''}
    ${p.subs.length > 1 ? `<div class="chips sub-chips" role="tablist" aria-label="재생목록">${p.subs.map(s => `<button class="chip" role="tab" data-sub="${p.id}:${s.id}">${esc(s.name)}<span class="n">${s.list.length}</span></button>`).join('')}</div>` : ''}
    ${p.subs.map(s => `<div class="sub-panel" data-subpanel="${p.id}:${s.id}" hidden>
      <div class="sub-head"><b>${esc(s.name)}</b> <span class="muted small">${s.list.length}개${s.id === 'all' ? (s.asc ? ' · 1강부터' : ' · 최근 올린 순') : ' · 1강부터'}</span>${s.list.length ? ` <button class="btn sm" data-playall="${p.id}:${s.id}">▶ 처음부터 모두 듣기</button>` : ''}</div>
      ${s.id === 'all' && p.subs.length > 1 ? '' : matAllHtml(p, s)}
      <div role="list">${s.list.map((e, i) => row(p, s, e, i)).join('')}</div>
      ${s.list.length > 50 ? `<div class="more-wrap"><button class="btn sm ghost" data-more>더 보기</button></div>` : ''}
    </div>`).join('')}
  </div>`).join('')}</section></div></div>`;
}
put('dhammatalk/index.html', layout({ title: '법문 바로 듣기', nav: 'dhammatalk', page: 'talks', body: talksBody() }));

// 추천·협력
const partners = PROVIDERS.filter(p => p.partner && !p.links_hide);  // links_hide: 추천·협력 사이트에는 안 보임(법문 바로 듣기 유튜브 채널은 그대로) — 자애통찰명상원 (운영자 요청, 2026-11-24)
// 네이버 카페: 카페 대표 이미지를 빌드할 때 자동으로 가져옴 (관리자 화면의 '대표 이미지 주소'가 있으면 그것을 씀)
async function cafeImage(url) {
  const m = String(url || '').match(/cafe\.naver\.com\/([A-Za-z0-9_-]+)/); if (!m) return '';
  const id = m[1], UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36';
  const tries = [`https://cafe.naver.com/${id}`, `https://m.cafe.naver.com/${id}`, `https://apis.naver.com/cafe-web/cafe2/CafeGateInfo.json?cluburl=${id}`];
  for (const u of tries) {
    try {
      const ac = new AbortController(), to = setTimeout(() => ac.abort(), 8000);
      const r = await fetch(u, { signal: ac.signal, headers: { 'user-agent': UA, 'accept-language': 'ko' } }); clearTimeout(to);
      if (!r.ok) continue;
      const t = await r.text();
      const og = t.match(/<meta[^>]+property=["']og:image["'][^>]+content=["']([^"']+)["']/i) || t.match(/<meta[^>]+content=["']([^"']+)["'][^>]+property=["']og:image["']/i);
      let img = og && og[1];
      if (!img || /og_cafe|cafe_og|static\/common/i.test(img)) { const k = t.match(/"(?:cafeIconImageUrl|cafeIconUrl|iconImageUrl|cafeImageUrl|mobileCafeImageUrl)"\s*:\s*"([^"]+)"/); if (k) img = k[1]; }
      if (img) { img = img.replace(/\\u002F/g, '/').replace(/\\\//g, '/').replace(/&amp;/g, '&'); if (img.startsWith('//')) img = 'https:' + img; console.log(`[카페 이미지] ${id}: ${img}`); return img; }
    } catch (e) {}
  }
  console.log(`[카페 이미지] ${id}: 찾지 못함`);
  return '';
}
for (const p of partners) p._img = p.image || await cafeImage((p.urls || [])[0]);
const linkGroups = [{ name: '협력 단체', desc: '도서관과 함께 법보시 자료를 나누는 단체입니다.', items: partners.map(p => ({ name: p.name, url: (p.urls || [])[0] || '#', note: p.note || '', img: p._img || '', yt: '' })) }, ...LINKS];  // 협력 단체 카드에는 유튜브 채널 단추를 두지 않음 — 유튜브는 '법문 바로 듣기'에서 (운영자 요청, 2026-11-24)
// 추천·협력 사이트 맨 위 '함께 운영하는 사이트' (운영자 요청, 2026-11-24 — 다른 사이트도 더할 것이라 간략하게): content/links.json 의 own 목록
const OWN = (readJSON('links.json').own || []).map(o => o.sb ? { ...o, img: o.img || SB_NEW[0]?.cover || '', stat: SB_DATA.total ? `그림책 ${SB_DATA.total.books}권 · 이야기 ${SB_DATA.total.stories}편` : '' } : o);
put('links/index.html', layout({
  title: '추천·협력 사이트', nav: 'links', page: 'links', body: `<div class="wrap"><div class="prose" style="padding-bottom:4px"><h1>추천·협력 사이트</h1><p class="muted">함께 법을 나누는 곳들을 종류별로 모았습니다.</p></div>
  ${OWN.length ? `<section style="margin-top:30px" aria-labelledby="ownH"><div class="section-head" style="margin-bottom:12px"><h2 id="ownH">함께 운영하는 사이트</h2></div>
   <div class="own-grid">${OWN.map(o => `<a class="own-card" href="${esc(o.url)}">${o.img ? `<img class="own-img" src="${esc(o.img)}" alt="" loading="lazy" width="160" height="90">` : ''}<span class="own-txt"><b>${esc(o.name)} →</b><span class="small muted">${esc(o.note || '')}</span>${o.stat ? `<span class="small own-n">${esc(o.stat)}</span>` : ''}</span></a>`).join('')}</div></section>` : ''}
  ${linkGroups.filter(g => g.items.length).map(g => `<section style="margin-top:30px"><div class="section-head" style="margin-bottom:12px"><h2>${esc(g.name)}</h2><span class="small muted">${g.items.length}곳</span></div>
   <p class="small muted" style="margin:-4px 0 14px">${esc(g.desc || '')}</p>
   ${(() => { const langs = [...new Set(g.items.map(l => l.lang || ''))]; const grid = list => `<div class="link-grid">${list.map(l => `${l.yt ? '<div class="lc-wrap">' : ''}<a class="link-card${l.yt ? ' has-yt' : ''}${l.img ? ' has-img' : ''}" href="${esc(l.url)}" target="_blank" rel="noopener">${l.img ? `<img class="lc-ico lc-img" src="${esc(l.img)}" alt="" width="56" height="56" loading="lazy" referrerpolicy="no-referrer" onerror="this.onerror=null;this.closest('.link-card').classList.remove('has-img');this.className='lc-ico';this.width=28;this.height=28;this.src='https://www.google.com/s2/favicons?sz=64&domain=${encodeURIComponent((l.url.match(/\/\/([^/]+)/) || [])[1] || '')}'">` : `<img class="lc-ico" src="https://www.google.com/s2/favicons?sz=64&domain=${encodeURIComponent((l.url.match(/\/\/([^/]+)/) || [])[1] || '')}" alt="" width="28" height="28" loading="lazy" onerror="this.style.visibility='hidden'">`}<b class="lc-name">${esc(l.name)} ↗</b><span class="small muted">${esc(l.note || '')}</span></a>${l.yt ? `<a class="lc-yt" href="${esc(l.yt)}" target="_blank" rel="noopener"><span aria-hidden="true">▶ </span>유튜브 채널 ↗<span class="sr"> (${esc(l.name)}, 새 창)</span></a></div>` : ''}`).join('')}</div>`; const row = lg => `<div class="lang-row">${lg ? `<h3 class="lang-h">${esc(lg)}</h3>` : ''}${grid(g.items.filter(l => (l.lang || '') === lg))}</div>`;
     // 영어·미얀마어 말고 다른 나라 말(일본어·인도네시아어 등) 사이트는 한 줄에 나란히 (운영자 요청, 2026-11-10)
     const minor = lg => /어$/.test(lg) && !['영어', '미얀마어'].includes(lg);
     if (langs.length <= 1) return grid(g.items);
     const out = []; for (let i = 0; i < langs.length; i++) { if (minor(langs[i])) { const run = []; while (i < langs.length && minor(langs[i])) run.push(langs[i++]); i--; out.push(run.length > 1 ? `<div class="lang-row lang-multi">${run.map(row).join('')}</div>` : row(run[0])); } else out.push(row(langs[i])); }
     return out.join(''); })()}</section>`).join('')}</div>`
}));

// 소식
function newsList(cat) {
  const l = NEWS.filter(n => !cat || n.category === cat);
  return `<div class="wrap"><div class="prose" style="padding-bottom:0"><h1>소식</h1></div>
  <div class="tabs">${[['/news/', '전체', ''], ['/news/press/', '我無말들 소식', 'press'], ['/news/library/', '도서관 소식', 'library']].map(([h, lb, k]) => `<a href="${h}" class="${(cat || '') === k ? 'on' : ''}">${lb}</a>`).join('')}</div>
  <ul class="news-list" style="max-width:760px">${l.map(n => `<li><div class="dd"><span class="pill ${n.category === 'press' ? 'robe' : ''}">${n.category === 'press' ? '我無말들' : '도서관'}</span> ${esc(n.date || '')}${updTag(n)}</div><a class="tt" href="/news/${n.slug}/">${newsT(n)}</a></li>`).join('') || '<li class="muted">아직 소식이 없습니다.</li>'}</ul>
  ${l.length < 6 ? `<div class="more-box"><div class="section-head"><h2>최근 올라온 책</h2><a class="more" href="/library/">도서관 →</a></div>${cardList(LIB().slice(0, 5))}</div>` : ''}</div>`;
}
put('news/index.html', layout({ simple: '/simple/news/', title: '소식', nav: 'news', page: 'news', body: newsList('') }));
put('news/press/index.html', layout({ title: '我無말들 소식', nav: 'news', page: 'news', body: newsList('press') }));
put('news/library/index.html', layout({ title: '도서관 소식', nav: 'news', page: 'news', body: newsList('library') }));
for (const n of NEWS) {
  const b = n.book ? BOOKS.find(x => x.id === n.book) : null;
  put(`news/${n.slug}/index.html`, layout({ simple: `/simple/news/${n.slug}/`,
    title: n.title, nav: 'news', page: 'news', body: `<div class="wrap"><article class="prose"><div class="small muted news-meta"><a href="/news/">소식</a> · ${n.category === 'press' ? '我無말들' : '도서관'} · ${esc(n.date || '')}${updTag(n)}</div><h1>${newsT(n)}</h1>${n.html}
    ${n.source ? `<p><a href="${esc(n.source)}" target="_blank" rel="noopener">원문 보기 ↗</a></p>` : ''}
    ${b ? `<div class="grid" style="max-width:220px;margin-top:20px">${coverCard(b)}</div>` : ''}</article></div>`
  }));
}

// 회원: 로그인·가입·비밀번호 찾기 (화면은 app.js 의 initAccount)
put('account/index.html', layout({ title: '로그인 · 회원', page: 'account', body: `<div class="wrap prose acct"><h1>로그인 · 회원</h1>
  <p class="muted">로그인하지 않아도 도서관은 모두 그대로 쓸 수 있습니다. 로그인하면 <b>읽던 곳·책갈피·밑줄·내 서재</b>가 휴대폰과 컴퓨터 등 여러 기기에서 이어집니다.</p>
  <div id="acctRoot"><p class="muted">불러오는 중…</p></div>
  <p class="small muted" style="margin-top:28px">저장하는 것: 아이디, 되돌릴 수 없게 바꾼 비밀번호·복구 코드, 넣은 분만 이메일(아이디·비밀번호 찾기 메일에만 씀), 독서 기록. 이름·전화번호·IP 주소는 저장하지 않습니다. 탈퇴하면 모두 지워집니다.</p></div>` }));
// 내 서재
put('mynotes/index.html', layout({ title: '내 서재', page: 'mynotes', body: `<div class="wrap"><div class="prose" style="padding-bottom:0"><h1>내 서재</h1><p class="muted">밑줄과 책갈피를 책별로 모아 봅니다. 회원가입을 하지 않으면 이 기기의 브라우저에만 저장됩니다.</p></div><div id="courseProg" hidden></div><div id="notesRoot"></div><div id="installBox"></div></div>` }));

// 인터넷이 없을 때
// 학습 자료실: 빈 틀만 만들고, 내용(파일 목록)은 로그인한 뒤 /study/api/list 에서 받아 옵니다. 자료는 공개 저장소에 두지 않습니다.
// 분류 틀(출판사·책 형식·주제)만 공개 쪽에 두고, 자료마다의 제목·소개 등은 비공개 창고(MEMBERS)의 _catalog.json 에 둡니다.
const STUDY_CFG = { publishers: readJSON('study.json').publishers, book_types: readJSON('study.json').book_types, topics: TOPICS.groups };
const studyCfgJson = JSON.stringify(STUDY_CFG);
put('study/index.html', layout({ title: '학습 자료실', page: 'members', body: `<div id="membersRoot" class="wrap"><p class="muted">불러오는 중…</p></div><script type="application/json" id="studyCfg">${studyCfgJson.replace(/</g, '\\u003c')}</script>` }));
put('offline.html', layout({ title: '인터넷 연결 없음', page: 'offline', body: `<div class="wrap prose"><h1>인터넷에 연결되어 있지 않습니다</h1><p>이 페이지는 아직 이 기기에 저장되지 않았습니다. 인터넷이 될 때 한 번 열어 둔 책과 페이지는 인터넷 없이도 읽을 수 있습니다.</p><p><a href="/mynotes/">내 서재에서 읽던 책 보기 →</a></p></div>` }));
// 404
put('404.html', layout({ title: '페이지를 찾을 수 없습니다', page: 'notfound', body: `<div class="wrap prose"><h1>페이지를 찾을 수 없습니다</h1><p>주소가 바뀌었거나 없는 페이지입니다. <a href="/library/">도서관</a>이나 <a href="/search/">검색</a>에서 찾아보세요.</p></div>` }));

/* ---------- 단순 화면 (시각장애인용, 운영자 요청 2026-11-18) ----------
   센스월드 '내 콘텐츠'처럼 폴더·책을 한 줄씩 고르는 목록. 지금 화면과 같은 자료로 빌드할 때 저절로 만듦(따로 관리할 것 없음).
   목록은 처음엔 보통 링크 목록(ul)이고, app.js initSimple 이 ↑↓ 로 고르는 목록(listbox)으로 바꿈. 검색엔진에는 올리지 않음(noindex). */
function simpleLayout({ title, path = [], up = '', normal = '/', body, status = '', page = 'simple' }) {
  const crumbs = [['홈', '/simple/'], ...path];
  return `<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>${esc(title)} · 단순 화면 · ${esc(S.site_name)}</title>
<link rel="icon" href="/images/icon.svg" type="image/svg+xml">
<link rel="manifest" href="/manifest.webmanifest">
<meta name="theme-color" content="#1f3b8a">
<link rel="stylesheet" href="/assets/site.css?v=${V.css}">
<script>try{if(new URLSearchParams(location.search).get('ui')==='simple')localStorage.setItem('dd-ui',JSON.stringify('simple'));var m=localStorage.getItem('dd-mode');m=m?JSON.parse(m):'auto';if(m!=='auto')document.documentElement.classList.add('mode-'+m);if(m==='bday')document.documentElement.classList.add('mode-day');if(m==='bnight')document.documentElement.classList.add('mode-night');var z=JSON.parse(localStorage.getItem('dd-sfz')||'0');if(!z){var f=+JSON.parse(localStorage.getItem('dd-sitefs')||'0');z=f==2?130:f==1?115:100}if(z!=100)document.documentElement.style.setProperty('--sz',z/100)}catch(e){}</script>
</head>
<body data-page="${page}" class="simple-ui"${V.terms ? ` data-tv="${V.terms}"` : ''}>
<div class="s-bar" role="banner">
  <span class="ui-tog s-tog" role="group" aria-label="화면 방식"><span class="on" aria-current="true">단순</span><a href="${esc(normal)}${normal.includes('?') ? '&' : '?'}ui=normal" data-ui="normal" aria-label="일반 모드로 보기">일반</a></span>
  ${up ? `<button type="button" class="s-btn" id="sBack" aria-label="뒤로 (이전 화면)">◀ 뒤로</button>` : `<a class="s-btn" href="/simple/account/" id="sAcctTop" aria-label="로그인 · 회원가입">👤 로그인</a>`}${/* 첫 화면(위 목록이 없는 화면)에는 '◀ 뒤로'를 두지 않음 — 운영자 요청 2026-11-18; 브라우저 뒤로 가기는 그대로 */''}
  ${up ? `<a class="s-btn" href="/simple/" id="sHome" aria-label="홈으로 (첫 화면)">🏠 홈으로</a><a href="${esc(up)}" id="sUp" hidden>위로</a>` : ''}${/* 위쪽 줄 '▲ 위로'를 '🏠 홈으로'로 (운영자 요청, 2026-11-19) — 한 단계 위는 목록 맨 위 '▲ 위로' 줄·Backspace 로, #sUp 은 그 주소를 담은 숨은 링크 */''}
  <nav class="s-path" aria-label="지금 위치">${crumbs.map(([n, h], i) => i === crumbs.length - 1 && i ? `<span aria-current="page">${esc(n)}</span>` : `<a href="${esc(h)}">${esc(n)}</a>`).join('<span aria-hidden="true"> › </span>')}</nav>
  <span class="s-zoom" role="group" aria-label="글자 크기"><button type="button" class="s-btn" data-sz="-1"><span aria-hidden="true">가−</span><span class="sr">글자</span><span class="s-zl"> 작게</span><span class="sr s-zp"></span></button><button type="button" class="s-btn" data-sz="1"><span aria-hidden="true">가+</span><span class="sr">글자</span><span class="s-zl"> 크게</span><span class="sr s-zp"></span></button></span>${/* 글자 크게·작게 (운영자 요청, 2026-11-21 — 국립장애인도서관처럼): 본문(.s-main)만 키움, 파란 줄·재생기는 그대로. Tab 순서는 맨 뒤, 화면에서는 '단순|일반' 왼쪽. 일반 화면 '가가'(dd-sitefs)는 단순 화면에 쓰지 않고 처음 값만 거기서 가져옴 */''}
</div>
<main id="app" class="s-main">
<h1 class="s-h1" tabindex="-1">${esc(title)}</h1>
${body}
</main>
${status ? `<footer class="s-stat"><span>/${esc(crumbs.slice(1).map(c => c[0]).join('/') || '홈')}</span><span>${esc(status)}</span></footer>` : ''}
<div class="toast" id="toast" role="status" aria-live="polite"></div>
<script src="/assets/app.js?v=${V.js}"></script>
</body>
</html>`;
}
// 목록 한 줄: cols = 보이는 칸 글(첫 칸이 이름). 칸 사이에 화면에는 안 보이는 쉼표를 넣어 낭독기가 끊어 읽게
// 날짜는 낭독기가 '2026 11 15' 로 읽지 않게 '2026년 11월 15일' 로 들려줌 (운영자 요청, 2026-11-18 — 화면 글은 그대로)
// 휴대폰에서는 '26/11/17' 처럼 짧게 (운영자 요청, 2026-11-18)
const shortDate = c => { const m = String(c).match(/(\d{4})-(\d{1,2})-(\d{1,2})/); return m ? `${m[1].slice(2)}/${m[2].padStart(2, '0')}/${m[3].padStart(2, '0')}` : c; };
const sDateHtml = c => /\d{4}-\d{1,2}-\d{1,2}/.test(c) ? `<span aria-hidden="true" class="d-long">${esc(c)}</span><span aria-hidden="true" class="d-short">${esc(shortDate(c))}</span><span class="sr">${esc(sayDate(c))}</span>` : sSep(esc(c));
// 칸 글의 ' | '·' · ' 는 화면에는 그대로, 화면 낭독기에는 쉼표로 — '세로 막대'·'가운뎃점'을 읽지 않게 (2026-11-19 검수)
const sSep = h => h.replace(/ ([|·]) /g, ' <span aria-hidden="true">$1</span><span class="sr">,</span> ').replace(/(\d쪽)~(?=\d)/g, '$1<span aria-hidden="true">~</span><span class="sr">부터 </span>');  // '1쪽~6쪽' 은 '1쪽부터 6쪽' (물결표를 읽지 않게)
const sCols = cols => cols.map((c, i) => `${i && c ? '<span class="sr">, </span>' : ''}<span class="s-c s-c${i + 1}">${c && c.h != null ? c.h : sDateHtml(c || '')}</span>`).join('');  // {h: html} 이면 그대로 (용어 사전 빠알리어 칸 — 2026-12-15)
const S_COLS = { 2: 'minmax(0,2fr) minmax(0,3fr)', 3: 'minmax(0,3fr) 190px minmax(0,2fr)' };
const sList = (label, head, rows, cols = S_COLS[head.length]) => `<div class="s-tbl"${cols ? ` style="--cols:${cols}"` : ''}><div class="s-head" aria-hidden="true">${head.map((h, i) => `<span class="s-c s-c${i + 1}">${esc(h)}</span>`).join('')}</div>
<ul class="s-list" data-label="${esc(label)}">${rows.map(r => `<li class="s-row${r.kind ? ' k-' + r.kind : ''}"${r.data ? Object.entries(r.data).map(([k, v]) => ` data-${k}="${esc(v)}"`).join('') : ''}><a href="${esc(r.href)}"${r.dl ? ' download' : ''}${r.ext ? ' target="_blank" rel="noopener"' : ''}><span class="s-ic" aria-hidden="true">${r.ic || '📁'}</span>${sCols(r.cols)}</a></li>`).join('')}</ul></div>`;
const sBy = b => [b.byline, b.translator].filter(Boolean).join(' | ');
const sFmt = b => { const k = fmtsCard(b).map(x => x.k).filter(x => x !== '원서 대조');   // 단순 화면에는 '원서 대조' 빼기 (운영자 요청, 2026-11-29)
 return [...k.filter(x => x === '온라인 읽기'), ...k.filter(x => x !== '온라인 읽기')].join(' · ') || '준비 중'; };
const sBookRows = books => books.map(b => ({ href: `/simple/book/${b.id}/`, ic: '📕', kind: 'book', cols: [b.title, sBy(b), b.added ? b.added + ' 등록' : '', sFmt(b)] }));
const S_HEAD_BOOK = ['이름', '지은이 · 옮긴이', '등록일', '형식'];
const sByAdded = list => [...list].sort((a, b) => String(b.added || '').localeCompare(String(a.added || '')));
function sBooksPage(file, { title, path, up, normal, books }) {
  put(file, simpleLayout({ title, path, up, normal, status: `책 ${books.length}`, body: books.length ? sList(`${title}, 책 ${books.length}권`, S_HEAD_BOOK, sBookRows(sByAdded(books))) : '<p>아직 책이 없습니다.</p>' }));
}
function sFolderPage(file, { title, path, up, normal, rows, what = '폴더' }) {
  put(file, simpleLayout({ title, path, up, normal, status: `${what} ${rows.length}`, body: sList(`${title}, ${rows.length}개`, ['이름', '유형', '내용'], rows) }));
}
{
  LIB_SIMPLE = true;  // 이 묶음(단순 화면) 안에서만 점자 파일만 있는 책도 목록에
  const lib = LIB();
  const STERMS = V.terms ? (await import('./tools/terms_data.mjs')).termsList(C).map((e, i) => ({ ...e, i, hd: e.hd || e.ko })) : [];  // 불교 용어 사전 (2026-12-15)
  // 스승·전통·출판사·주제 묶음
  const tList = TEACHERS.filter(t => countTeacher(t.id));
  const trList = TRADS.filter(t => countTrad(t.id));
  const pList = PUBS(true);  // 단순 화면은 협력 단체가 아닌 출판사도 모두 (운영자 요청, 2026-12-11)
  const topList = [...new Set(lib.flatMap(b => b.topics || []))].map(l => ({ l, n: lib.filter(b => (b.topics || []).includes(l)).length })).sort((a, b) => b.n - a.n || a.l.localeCompare(b.l, 'ko'));
  const audio = lib.filter(b => AUDIO[b.id] && curEd(b).reader);
  const brl = lib.filter(b => brlOf(b).length);  // 점자 파일이 있는 책 (운영자 요청, 2026-11-20)
  const mList = TOPICS.main.filter(m => countMain(m));  // 주요 자료(니까야 경전·부처님의 생애 …) — 도서관 찾아보기와 같은 묶음 (운영자 요청, 2026-11-18)
  const F = (title, href, cnt, ic = '📁', kind = 'folder', type = '폴더') => ({ href, ic, kind, cols: [title, type, cnt] });
  sFolderPage('simple/index.html', { title: '단순 화면 첫 화면', normal: '/', rows: [
    // 가장 자주 쓰는 '내 서재'·'찾기'를 맨 위에 (운영자 요청, 2026-11-18)
    F('내 서재 (이어 읽기·그림책 이어 읽기·TTS 이어 듣기·음성 녹음 이어 듣기·책갈피·용어 책갈피)', '/simple/mine/', '이 기기에 저장된 기록'),
    F('책 제목으로 찾기', '/simple/find/', '제목·지은이로 찾기', '🔍', 'find', '찾기'),
    F('최근 올라온 책', '/simple/recent/', `${lib.length}권`),
    ...(COURSES.length ? [F('추천 코스', '/simple/courses/', `코스 ${COURSES.length}개`, '📚')] : []),  // 운영자 요청, 2026-12-06
    ...(mList.length ? [F('주요 자료', '/simple/main/', `${mList.length}가지`)] : []),
    F('저자별로 보기', '/simple/teachers/', `${tList.length}분`),
    F('수행전통별로 보기', '/simple/trads/', `${trList.length}곳`),
    F('출판사·단체별로 보기', '/simple/pubs/', `${pList.length}곳`),
    F('주제별로 보기', '/simple/topics/', `${topList.length}가지`),
    ...(audio.length ? [F('오디오북이 있는 책', '/simple/audio/', `${audio.length}권`)] : []),
    ...(brl.length ? [F('점자 파일이 있는 책', '/simple/braille/', `${brl.length}권`)] : []),
    F('그림책 이야기', '/simple/storybooks/', '그림책을 글로 읽기·듣기', '🖼'),  // 운영자 요청, 2026-12-24 (시험: 새로 그린 자따까)
    F('법문 바로 듣기', '/simple/talks/', `선원 ${PLAYLISTS.length}곳`, '🎙'),
    ...(STERMS.length ? [F('불교 용어 사전', '/simple/terms/', `용어 ${STERMS.length.toLocaleString('ko-KR')}개`, '📖')] : []),  // '빠알리어 공부' 바로 위 (운영자 요청, 2026-12-15)
    F('빠알리어 공부 (다른 사이트로 이동)', 'https://palistudy.dhammadana.kr/simple/?ui=simple', '빠알리 프라이머, 경전으로 배우기, 빠알리어 점자 배우기', '🌐', 'site', '사이트'),  // palistudy 단순 화면으로 (운영자 요청, 2026-12-13)
    F('소식', '/simple/news/', `글 ${NEWS.length}개`),
    F('로그인 · 회원가입', '/simple/account/', '다른 기기에서도 이어 읽기·듣기', '👤', 'acct', '회원'),  // 로그인했으면 app.js sAcctRow 가 '내 계정: 아이디'로 (운영자 요청, 2026-11-18 — 2026-11-19 맨 아래 소개 위로 내림, 위쪽 파란 줄에도 단추)
    F('법보시 도서관 소개', '/simple/about/', '도서관 소개·저작권 일러두기', 'ℹ️', 'about', '안내'),
    F('일반 화면으로', '/?ui=normal', '지금 사이트 화면', '↩', 'normal', '이동'),
  ] });
  if (COURSES.length) {  // 추천 코스 (운영자 요청, 2026-12-06): 코스 폴더 → 읽는 차례대로 책 줄
    sFolderPage('simple/courses/index.html', { title: '추천 코스', path: [['추천 코스', '/simple/courses/']], up: '/simple/', normal: '/courses/', what: '코스',
      rows: [...LEVELC, ...TOPICC].map((c, i) => F(c.group === 'topic' ? `주제별 · ${c.name}` : `${i + 1}단계 ${c.name}`, `/simple/courses/${c.id}/`, `${c.who} · ${c.items.length}권`, '📚')) });
    COURSES.forEach(c => {
      const rows = c.items.flatMap((it, k) => it.bs.map((b, j) => ({ href: `/simple/book/${b.id}/`, ic: '📕', kind: 'book', cols: [it.bs.length > 1 ? `${b.title}` : b.title, sBy(b), `${k + 1}번째${it.bs.length > 1 ? ` (${(it.parts || [])[j] || `${j + 1}권`})` : ''}${it.why ? ' · ' + it.why : ''}`, sFmt(b)] })));
      put(`simple/courses/${c.id}/index.html`, simpleLayout({ title: c.name, path: [['추천 코스', '/simple/courses/'], [c.name, '']], up: '/simple/courses/', normal: `/courses/#${c.id}`, status: `책 ${rows.length}`,
        body: sList(`${c.name}, 읽는 차례대로 책 ${rows.length}권`, ['이름', '지은이 · 옮긴이', '차례 · 설명', '형식'], rows) }));
    });
  }
  sBooksPage('simple/recent/index.html', { title: '최근 올라온 책', path: [['최근 올라온 책', '/simple/recent/']], up: '/simple/', normal: '/library/', books: lib });
  if (mList.length) {
    sFolderPage('simple/main/index.html', { title: '주요 자료', path: [['주요 자료', '/simple/main/']], up: '/simple/', normal: '/library/', what: '묶음',
      rows: mList.map((m, i) => F(m, `/simple/main/${i + 1}/`, `책 ${countMain(m)}권`, '📚')) });
    mList.forEach((m, i) => sBooksPage(`simple/main/${i + 1}/index.html`, { title: m, path: [['주요 자료', '/simple/main/'], [m, '']], up: '/simple/main/', normal: `/library/?main=${slugT(m)}`, books: lib.filter(b => (b.main || []).includes(m)) }));
  }
  sFolderPage('simple/teachers/index.html', { title: '저자별로 보기', path: [['저자별로 보기', '/simple/teachers/']], up: '/simple/', normal: '/library/', what: '저자',
    rows: tList.map(t => F(t.name, `/simple/teacher/${t.id}/`, `책 ${countTeacher(t.id)}권`, t.lay ? '👤' : '🙏')) });
  for (const t of tList) sBooksPage(`simple/teacher/${t.id}/index.html`, { title: t.name, path: [['저자별로 보기', '/simple/teachers/'], [t.name, '']], up: '/simple/teachers/', normal: `/teacher/${t.id}/`, books: lib.filter(b => tIds(b).includes(t.id)) });
  sFolderPage('simple/trads/index.html', { title: '수행전통별로 보기', path: [['수행전통별로 보기', '/simple/trads/']], up: '/simple/', normal: '/library/', what: '전통',
    rows: trList.map(t => F(`${t.region} ${t.name}`, `/simple/trad/${t.id}/`, `책 ${countTrad(t.id)}권`)) });
  for (const t of trList) sBooksPage(`simple/trad/${t.id}/index.html`, { title: `${t.region} ${t.name}`, path: [['수행전통별로 보기', '/simple/trads/'], [t.name, '']], up: '/simple/trads/', normal: `/library/?trad=${t.id}`, books: lib.filter(b => bookTradIds(b).includes(t.id)) });
  sFolderPage('simple/pubs/index.html', { title: '출판사·단체별로 보기', path: [['출판사·단체별로 보기', '/simple/pubs/']], up: '/simple/', normal: '/library/', what: '출판사·단체',
    rows: pList.map((p, i) => F(p.name, `/simple/pub/${i + 1}/`, `책 ${p.n}권`, '🏛')) });
  pList.forEach((p, i) => sBooksPage(`simple/pub/${i + 1}/index.html`, { title: p.name, path: [['출판사·단체별로 보기', '/simple/pubs/'], [p.name, '']], up: '/simple/pubs/', normal: pubHref(p.key), books: lib.filter(b => pubsAll(b).some(x => x.key === p.key)) }));
  sFolderPage('simple/topics/index.html', { title: '주제별로 보기', path: [['주제별로 보기', '/simple/topics/']], up: '/simple/', normal: '/library/', what: '주제',
    rows: topList.map((x, i) => F(x.l, `/simple/topic/${i + 1}/`, `책 ${x.n}권`, '🏷')) });
  topList.forEach((x, i) => sBooksPage(`simple/topic/${i + 1}/index.html`, { title: x.l, path: [['주제별로 보기', '/simple/topics/'], [x.l, '']], up: '/simple/topics/', normal: `/library/?topic=${encodeURIComponent(x.l)}`, books: lib.filter(b => (b.topics || []).includes(x.l)) }));
  // 법문 바로 듣기: 선원 → 재생목록 → 법문 줄(Enter 로 그 자리에서 재생) (운영자 요청, 2026-11-18)
  sFolderPage('simple/talks/index.html', { title: '법문 바로 듣기', path: [['법문 바로 듣기', '/simple/talks/']], up: '/simple/', normal: '/dhammatalk/', what: '선원',
    rows: [F('이어 듣기', '/simple/talks/resume/', '듣던 법문', '🎧', 'resume')].concat(PLAYLISTS.map(p => F(p.name, `/simple/talks/${p.id}/`, p.list.length ? `법문 ${p.list.length}개${p.subs.length > 1 ? ` · 재생목록 ${p.subs.length - 1}개` : ''}` : '목록을 불러오지 못함', '🎙'))) });
  // 이어 듣기: 이 기기에서 듣던 법문(최근 순) — 목록은 app.js 가 기기 기록으로 그림 (운영자 요청, 2026-11-18)
  put('simple/talks/resume/index.html', simpleLayout({ title: '이어 듣기', path: [['법문 바로 듣기', '/simple/talks/'], ['이어 듣기', '']], up: '/simple/talks/', normal: '/dhammatalk/', page: 'simple-talk',
    body: '<div id="sPlayerSlot"></div><div id="sResume"><p>이 기기에 저장된 기록을 불러오는 중입니다…</p></div>' }));
  for (const p of PLAYLISTS) {
    const P1 = [['법문 바로 듣기', '/simple/talks/'], [p.name, `/simple/talks/${p.id}/`]];
    sFolderPage(`simple/talks/${p.id}/index.html`, { title: p.name, path: P1, up: '/simple/talks/', normal: `/dhammatalk/?pl=${p.id}`, what: '재생목록',
      rows: p.subs.map((x, i) => F(x.name, `/simple/talks/${p.id}/${i + 1}/`, `${x.list.length}개${x.id === 'all' ? (x.asc ? ' · 1강부터' : ' · 최근 올린 순') : ' · 1강부터'}`, '🎧')) });
    p.subs.forEach((x, i) => {
      const nm = p.name + (x.id === 'all' ? '' : ' · ' + x.name);
      const rows = x.list.map((e, j) => ({ href: e.audio, ic: '▶', kind: 'ep', data: { t: e.title, pl: nm, n: j + 1, ...(x.id === 'all' && !x.asc && p.alt.get(e.audio) ? { alt: p.alt.get(e.audio) } : {}) }, cols: [e.title, e.date || '', e.duration || ''] }));
      // 강의자료는 목록에 늘어놓지 않고 맨 위 '📁 강의자료' 폴더 하나로 — 누르면 시리즈 전체 자료·강의마다의 자료 (운영자 요청, 2026-11-28)
      const AM = x.id === 'all' && p.subs.length > 1 ? [] : allMats(p, x);  // '전체 법문'에는 강의자료 묶음을 두지 않고 재생목록마다 (운영자 요청, 2026-12-05)
      if (AM.length) {
        rows.unshift({ href: `/simple/talks/${p.id}/${i + 1}/mats/`, ic: '📁', kind: 'folder', cols: ['강의자료', '폴더', `파일 ${AM.length}개`] });
        sFolderPage(`simple/talks/${p.id}/${i + 1}/mats/index.html`, { title: `${nm} 강의자료`, path: [...P1, [x.name, `/simple/talks/${p.id}/${i + 1}/`], ['강의자료', '']], up: `/simple/talks/${p.id}/${i + 1}/`, normal: `/dhammatalk/?pl=${p.id}`, what: '강의자료',
          rows: AM.map(({ m, n, t }) => ({ href: fileUrl(m.url), ic: '📄', kind: 'mat', dl: true, ext: true, cols: [`${n ? '' : '시리즈 전체 · '}${m.name}`, n ? '강의자료' : '시리즈 전체 자료', `${matExt(m)} 내려받기`] })) });
      }
      put(`simple/talks/${p.id}/${i + 1}/index.html`, simpleLayout({ title: nm, path: [...P1, [x.name, '']], up: `/simple/talks/${p.id}/`, normal: `/dhammatalk/?pl=${p.id}`, page: 'simple-talk', status: `법문 ${x.list.length}`,
        body: `<div id="sPlayerSlot"></div>
` + (rows.length ? sList(`${nm}, 법문 ${x.list.length}개`, ['제목', '올린 날', '길이'], rows) : '<p>법문 목록을 불러오지 못했습니다. 잠시 뒤 다시 확인해 주세요.</p>') }));
    });
  }
  if (audio.length) sBooksPage('simple/audio/index.html', { title: '오디오북이 있는 책', path: [['오디오북이 있는 책', '/simple/audio/']], up: '/simple/', normal: '/library/', books: audio });
  if (brl.length) sBooksPage('simple/braille/index.html', { title: '점자 파일이 있는 책', path: [['점자 파일이 있는 책', '/simple/braille/']], up: '/simple/', normal: '/library/', books: brl });
  // 책 하나 = 폴더
  for (const b of lib) {
    const e = curEd(b), f = formats(b).filter(x => x.url), P = [['최근 올라온 책', '/simple/recent/'], [b.title, '']];
    const rows = [];
    if (hasText(b)) rows.push({ href: `/simple/book/${b.id}/read/`, ic: '📖', kind: 'read', cols: ['온라인으로 읽기', '장 목록에서 장을 골라 글로 읽기'] });
    if (hasText(b)) rows.push({ href: `/simple/book/${b.id}/read/?listen=1`, ic: '🔊', kind: 'listen', cols: ['듣기 (TTS)', 'TTS로 듣던 곳(없으면 읽던 곳, 처음이면 첫 장)을 열고 ‘▶ 듣기’ 단추로 — Enter 를 누르면 기기 목소리가 읽어 줌'] });
    if (hasText(b) && AUDIO[b.id]) rows.push({ href: `/simple/book/${b.id}/read/?audio=1`, ic: '🎧', kind: 'audio', cols: [AUDIO[b.id].human ? '오디오북 (사람이 읽은 녹음)' : '오디오북 (기계 음성 녹음)', '듣던 장(처음이면 첫 장)을 열고 ‘🎧 오디오북’ 단추로 — 맨 위 재생기에서 재생, 듣는 문단을 따라감'] });
    for (const x of brlOf(b)) rows.push({ href: x.url, ic: '⠿', kind: 'file', dl: !x.ext, ext: x.ext, cols: [x.label + (x.ext ? ' (다른 사이트에서)' : ''), x.info.map(([k, v]) => `${k}: ${v}`).join(', ').replace(/\n/g, ' ')] });
    if (txtOk(b)) rows.push({ href: `/txt/${b.id}/${encodeURIComponent(txtName(b, true))}`, ic: '📃', kind: 'file', dl: true, cols: ['글 파일(TXT) 내려받기 — 쪽수 없음, 듣기용', '쪽 표시를 뺀 본문 글 — 화면 낭독기로 들을 때 쪽 번호가 끼어들지 않음'] });  // 운영자 요청, 2026-12-07
    if (txtOk(b)) rows.push({ href: `/txt/${b.id}/${encodeURIComponent(txtName(b))}`, ic: '📃', kind: 'file', dl: true, cols: ['글 파일(TXT) 내려받기 — 쪽수 있음', '본문 글만 담은 파일, 쪽마다 [N쪽] 표시가 있음 — 점자정보단말기·데이지 플레이어·메모장에서 읽기, 쪽 번호를 찾을 때'] });
    for (const x of f) rows.push({ href: x.url, ic: x.k === 'PDF' ? '📄' : x.k === 'EPUB' ? '📘' : '📝', kind: 'file', dl: !x.ext, ext: x.ext, cols: [`${x.name} ${x.ext ? '(다른 사이트에서)' : '내려받기'}`, x.ext ? x.site : '파일'] });
    for (const x of origsOf(b)) rows.push({ href: x.url, ic: '🌐', kind: 'file', dl: !x.ext, ext: x.ext, cols: [`${x.label} ${x.ext ? '(다른 사이트에서)' : '내려받기' + x.more}`, x.ext ? (x.site || '다른 사이트') : '번역의 바탕이 된 원서 파일' + (x.names ? ' — ' + x.names : '')] });  // 원서 파일 — 일반 화면처럼 PDF·EPUB·HWP 다음 (2026-11-19 검수: 단순 화면에 빠져 있던 것)
    for (const x of vidsOf(b)) rows.push({ href: x.url, ic: '🎬', kind: 'file', ext: true, cols: [x.label + ' (다른 사이트에서)', (() => { try { return new URL(x.url).hostname.replace(/^www\./, ''); } catch (e) { return ''; } })()] });  // 법문 영상 (2026-11-23)
    rows.push({ href: `/simple/book/${b.id}/about/`, ic: 'ℹ️', kind: 'about', cols: ['책 소개', '지은이·옮긴이·펴낸 곳·소개 글·차례'] });
    rows.push({ href: `/simple/book/${b.id}/license/`, ic: '⚖️', kind: 'license', cols: ['라이선스', b.license ? `이용 조건: ${b.license}` : '이용 조건'] });
    rows.push({ href: `/book/${b.id}/?ui=normal`, ic: '↩', kind: 'normal', cols: ['일반 화면에서 이 책 보기', '표지 그림이 있는 책 소개 화면'] });
    put(`simple/book/${b.id}/index.html`, simpleLayout({ title: b.title, path: P, up: '/simple/recent/', normal: `/book/${b.id}/`, status: sBy(b),
      body: `<p class="s-sub">${esc([sBy(b), pubLine(b), edText(e)].filter(Boolean).join(' · '))}</p>${sList(`${b.title}, ${rows.length}개`, ['이름', '내용'], rows)}` }));
    const cl = (Array.isArray(b.contents) ? b.contents.map(c => typeof c === 'string' ? c : c.title || '') : String(b.contents || '').split('\n')).map(x => x.trim().replace(/^\*\*(.+)\*\*$/, '$1').trim()).filter(Boolean);
    const toc = cl.length ? `<h2>차례</h2><ul class="s-toc">${cl.map(c => `<li>${boxNum(esc(c))}</li>`).join('')}</ul>` : '';
    put(`simple/book/${b.id}/about/index.html`, simpleLayout({ title: `${b.title} – 책 소개`, path: [...P.slice(0, 1), [b.title, `/simple/book/${b.id}/`], ['책 소개', '']], up: `/simple/book/${b.id}/`, normal: `/book/${b.id}/`, page: 'simple-text',
      body: `<div class="s-prose"><dl class="s-dl">${[['제목', b.title + (b.subtitle ? ' – ' + b.subtitle : '')], ['지은이', b.byline], ['옮긴이', b.translator], ['펴낸 곳', pubLine(b)], ['판', edText(e)], ['원서', b.original_title]].filter(x => x[1]).map(([k, v]) => `<dt>${k}</dt><dd>${esc(v)}</dd>`).join('')}</dl>
      ${brlOf(b).map(x => `<h2>점자 파일${brlOf(b).length > 1 ? ` (${esc(x.F)})` : ''}</h2><dl class="s-dl">${x.info.map(([k, v]) => `<dt>${k}</dt><dd>${esc(v).replace(/\n/g, '<br>')}</dd>`).join('')}</dl><p><a class="s-link" href="${esc(x.url)}"${x.ext ? ' target="_blank" rel="noopener"' : ' download'}>${esc(x.label)}${x.ext ? ' (다른 사이트, 새 창)' : ''}</a></p>`).join('')}
      ${b.description ? `<h2>책 소개</h2>${mdBr(b.description)}` : '<p>책 소개는 준비 중입니다.</p>'}${b.author_intro ? `<h2>지은이 소개</h2>${mdBr(b.author_intro)}` : ''}${b.translator_intro ? `<h2>${esc(b.translator_intro_title || '옮긴이 소개')}</h2>${mdBr(b.translator_intro)}` : ''}${toc}
      <p><a class="s-link" href="/simple/book/${b.id}/">◀ ${esc(b.title)} 목록으로 돌아가기</a></p></div>` }));
    { // 라이선스 (운영자 요청, 2026-11-18)
      const L = String(b.license || '').trim(), LI = LIC_INFO[L], perms = (e.permissions || []).map(permById).filter(Boolean);
      const pl = e.permission_status === 'pending' ? '허락을 기다리는 중' : e.permission_status === 'public' ? '공개 배포된 자료' : e.permission_status === 'confirmed' || perms.length ? '허락 확인됨' : '';
      put(`simple/book/${b.id}/license/index.html`, simpleLayout({ title: `${b.title} – 라이선스`, path: [...P.slice(0, 1), [b.title, `/simple/book/${b.id}/`], ['라이선스', '']], up: `/simple/book/${b.id}/`, normal: `/book/${b.id}/`, page: 'simple-text',
        body: `<div class="s-prose"><p>${L === '저작권자 허락' ? '이 책은 법보시 도서입니다. 이용 조건(라이선스)은 다음과 같습니다.' : '이 책은 법보시 도서입니다. 다음의 이용 조건(라이선스)을 준수하는 한에서 복사, 배포가 가능합니다.'}</p>
      ${L ? `<h2>${esc(L)}${LI && LI[0] ? ` (${esc(LI[0])})` : ''}</h2>${LI ? `<ul>${LI[1].map(x => `<li>${esc(x)}</li>`).join('')}</ul>` : ''}${LIC_URL[L] ? `<p><a class="s-link" href="${LIC_URL[L]}" target="_blank" rel="noopener license">크리에이티브 커먼즈 ${esc(LI ? LI[0] : L)} 라이선스 자세히 보기 (새 창)</a></p>` : ''}` : '<p>이용 조건은 준비 중입니다.</p>'}
      ${pl || e.permission_note ? `<h2>게시 허락</h2>${pl ? `<p>${esc(pl)}</p>` : ''}${e.permission_note ? `<p>${esc(e.permission_note).replace(/\n/g, '<br>')}</p>` : ''}` : ''}
      <p><a class="s-link" href="/simple/book/${b.id}/">◀ ${esc(b.title)} 목록으로 돌아가기</a></p></div>` }));
    }
    if (hasText(b)) put(`simple/book/${b.id}/read/index.html`, simpleLayout({ title: `${b.title} – 장 목록`, path: [...P.slice(0, 1), [b.title, `/simple/book/${b.id}/`], ['온라인으로 읽기', '']], up: `/simple/book/${b.id}/`, normal: `/read/${b.id}/`, page: 'simple-read',
      body: `<div id="sRead" data-book="${b.id}" data-title="${esc(b.title)}" data-by="${esc(sBy(b))}" data-manifest="${esc(readerManifest(b))}"${AUDIO[b.id] ? ` data-audio="/data/audio/${b.id}.json"` : ''}><p>장 목록을 불러오는 중입니다…</p></div>` }));
  }
  // 소식 (운영자 요청, 2026-11-18): 글 목록 → 글 화면(그림 설명은 화면 낭독기가 읽음)
  const nCat = n => n.category === 'press' ? '我無말들' : '도서관';
  put('simple/news/index.html', simpleLayout({ title: '소식', path: [['소식', '']], up: '/simple/', normal: '/news/', status: `글 ${NEWS.length}`,
    body: sList(`소식, 글 ${NEWS.length}개`, ['제목', '구분', '날짜'], NEWS.map(n => ({ href: `/simple/news/${n.slug}/`, ic: '📰', kind: 'news', cols: [n.title, nCat(n), n.date || ''] })), 'minmax(0,3fr) 110px 130px') }));
  for (const n of NEWS) put(`simple/news/${n.slug}/index.html`, simpleLayout({ title: n.title, path: [['소식', '/simple/news/'], [n.title, '']], up: '/simple/news/', normal: `/news/${n.slug}/`, page: 'simple-text',
    body: `<p class="s-sub">${esc(nCat(n))} · ${esc(n.date || '')}</p><div class="s-prose prose">${n.html}</div><p><a class="s-link" href="/simple/news/">◀ 소식 목록으로 돌아가기</a></p>` }));
  // 도서관 소개 (운영자 요청, 2026-11-18)
  { const ab = PAGES.about; put('simple/about/index.html', simpleLayout({ title: ab.meta.title || '도서관 소개', path: [['도서관 소개', '']], up: '/simple/', normal: '/about/', page: 'simple-text',
    body: `<div class="s-prose prose">${ab.meta.homage ? `<p class="homage">${esc(ab.meta.homage)}</p>` : ''}${ab.html}</div><p><a class="s-link" href="/simple/">◀ 첫 화면으로 돌아가기</a></p>` })); }
  // 로그인·회원 가입 (운영자 요청, 2026-11-18): 일반 화면 /account/ 와 같은 서버·같은 화면(app.js initAccount)을 단순 화면 틀에
  // 그림책 이야기 (운영자 요청, 2026-12-24): 분류 → 책 → 이야기 → 읽기 방식(글만 / 그림 해설과 함께 / 그림으로 보기) → 글 화면.
  // 껍데기만 만들고 목록·글은 app.js initSimpleSb 가 그림책 사이트의 simple.json·t/·scene/ 에서 받아 그림 — 새 이야기가 올라가면 도서관을 다시 빌드하지 않아도 나옴
  for (const [f, v, t] of [['', 'cats', '그림책 이야기'], ['cat/', 'cat', '그림책 분류'], ['book/', 'book', '그림책'], ['story/', 'story', '그림책 이야기'], ['read/', 'read', '그림책 이야기 읽기']])
    put(`simple/storybooks/${f}index.html`, simpleLayout({ title: t, path: f ? [['그림책 이야기', '/simple/storybooks/'], [t, '']] : [['그림책 이야기', '']], up: f ? '/simple/storybooks/' : '/simple/', normal: SB_URL + '/', page: 'simple-sb', status: ' ',
      body: `<div id="sSb" data-v="${v}" data-src="${esc(SB_JSON.replace(/\/new\.json$/, ''))}" data-site="${SB_URL}"><p>불러오는 중입니다…</p></div>` }));
  put('simple/account/index.html', simpleLayout({ title: '로그인 · 회원가입', path: [['로그인 · 회원가입', '']], up: '/simple/', normal: '/account/', page: 'simple-acct', body: '<p>아이디로 로그인하면 이 기기의 이어 읽기·TTS 이어 듣기·음성 녹음 이어 듣기·책갈피가 저장되고, 다른 기기에서 같은 아이디로 로그인하면 이어집니다. 가입에는 아이디와 비밀번호만 있으면 됩니다.</p><div id="acctRoot" class="s-acct" data-base="/simple/account/"></div>' }));
  put('simple/mine/index.html', simpleLayout({ title: '내 서재', path: [['내 서재', '']], up: '/simple/', normal: '/mynotes/', page: 'simple-mine', body: '<div id="sMine"><p>이 기기에 저장된 기록을 불러오는 중입니다…</p></div>' }));
  // 내 서재 폴더 (운영자 요청, 2026-11-18, 그림책은 2026-12-24): 이어 읽기·그림책 이어 읽기·이어 듣기·책갈피 — 목록은 app.js 가 기기 기록으로 그림
  for (const [f, t, u = f] of [['read', '이어 읽기'], ['sb', '그림책 이어 읽기', 'storybooks'], ['tts', 'TTS 이어 듣기'], ['listen', '음성 녹음 이어 듣기'], ['bm', '책갈피']]) put(`simple/mine/${u}/index.html`, simpleLayout({ title: t, path: [['내 서재', '/simple/mine/'], [t, '']], up: '/simple/mine/', normal: '/mynotes/', page: 'simple-mine', body: `<div id="sMine" data-f="${f}"><p>이 기기에 저장된 기록을 불러오는 중입니다…</p></div>` }));
  const findData = JSON.stringify(sByAdded(lib).map(b => [b.id, b.title, sBy(b), b.added || '', sFmt(b), [b.subtitle, b.original_title, ...(b.topics || [])].filter(Boolean).join(' ')])).replace(/</g, '\\u003c');
  put('simple/find/index.html', simpleLayout({ title: '책 제목으로 찾기', path: [['책 제목으로 찾기', '']], up: '/simple/', normal: '/search/', page: 'simple-find',
    body: `<div class="s-find"><label for="sQ">찾을 말 (책 제목·지은이·옮긴이)</label><input id="sQ" type="search" autocomplete="off"><p id="sFindMsg" class="s-sub" role="status" aria-live="polite"></p></div><div id="sFindList"></div><script type="application/json" id="sFindData">${findData}</script>` }));
  /* 불교 용어 사전 (운영자 요청, 2026-12-15 — 첫 화면 '빠알리어 공부' 위): 찾기 · 번역어 첫 글자로 보기 · 자주 나오는 용어 · 내 용어 책갈피 · 안내.
     용어 설명은 팝업 창이 아니라 새 화면(/simple/terms/one/?i=번호 — app.js initSimpleTerm 이 /terms/e/<번호>.json 을 받아 그림).
     목록은 100개씩 쪽으로 나누고 끝 줄 '▶ 다음 쪽'. 빠알리어 칸은 화면에 로마자, 낭독기에는 한글 소리(say). */
  if (STERMS.length) {
    const TU = '/simple/terms/', TP = [['불교 용어 사전', TU]], PER = 100, nf = n => Number(n).toLocaleString('ko-KR');
    const tPali = e => ({ h: `<span lang="pi" aria-hidden="true">${esc(e.pali)}</span>${e.say ? `<span aria-hidden="true"> (${esc(e.say)})</span>` : ''}<span class="sr">빠알리어 ${esc(e.say || e.pali)}</span>` });
    const tCnt = e => e.n ? `책 ${nf(e.nb || 0)}권 · ${nf(e.n)}번` : '';
    const tRow = e => ({ href: `${TU}one/?i=${e.i}&id=${encodeURIComponent(e.id)}`, ic: '📗', kind: 'term', cols: [e.hd, tPali(e), tCnt(e)] });
    const T_HEAD = ['용어', '빠알리어', '도서관 책에 나온 곳'];
    // 쪽 나눈 목록: 끝 줄 '▶ 다음 쪽', 둘째 쪽부터는 첫 줄 '◀ 앞 쪽'
    const tPages = (base, title, path, up, normal, list, what) => {
      const np = Math.max(1, Math.ceil(list.length / PER));
      for (let p = 1; p <= np; p++) {
        const sl = list.slice((p - 1) * PER, p * PER), a = (p - 1) * PER + 1, b = a + sl.length - 1;
        const rows = [...(p > 1 ? [{ href: `${base}${p - 1}/`, ic: '◀', kind: 'pg', cols: [`앞 쪽 · ${a - PER}~${a - 1}번째 용어`] }] : []), ...sl.map(tRow),
          ...(p < np ? [{ href: `${base}${p + 1}/`, ic: '▶', kind: 'pg', cols: [`다음 쪽 · ${b + 1}~${Math.min(b + PER, list.length)}번째 용어`] }] : [])];
        const tt = np > 1 ? `${title} (${p} / ${np}쪽)` : title;
        put(`${base.slice(1)}${p}/index.html`, simpleLayout({ title: tt, path: [...path, [np > 1 ? `${p}쪽` : title, '']], up, normal, status: `${what} ${nf(list.length)}개 가운데 ${a}~${b}`,
          body: sList(`${tt}, ${what} ${nf(list.length)}개 가운데 ${a}번째부터 ${b}번째`, T_HEAD, rows) }));
      }
    };
    put('simple/terms/index.html', simpleLayout({ title: '불교 용어 사전', path: TP, up: '/simple/', normal: '/terms/', status: `용어 ${nf(STERMS.length)}`,
      body: sList(`불교 용어 사전, 용어 ${nf(STERMS.length)}개`, ['이름', '유형', '내용'], [
        F('용어 찾기', `${TU}find/`, '한글이나 빠알리어로 찾기 — 부호는 없어도 됩니다', '🔍', 'find', '찾기'),
        F('번역어 첫 글자로 보기', `${TU}abc/`, 'ㄱ부터 ㅎ까지'),
        F('자주 나오는 용어', `${TU}freq/1/`, '도서관 책에 많이 나온 차례'),
        F('내 용어 책갈피', `${TU}bm/`, '책갈피한 용어', '⭐'),
        F('용어 사전 안내', `${TU}about/`, '어떤 사전인지 · 만든 뜻 · 출처', 'ℹ️', 'about', '안내'),
      ]) }));
    // 첫 글자: 표제어 첫 소리(된소리는 예사소리와 함께), 한글이 아니면 '그 밖'
    const CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ', BASE = { 'ㄲ': 'ㄱ', 'ㄸ': 'ㄷ', 'ㅃ': 'ㅂ', 'ㅆ': 'ㅅ', 'ㅉ': 'ㅈ' };
    const cho = t => { const c = String(t || '').trim().charCodeAt(0); if (c >= 0xAC00 && c <= 0xD7A3) { const j = CHO[Math.floor((c - 0xAC00) / 588)]; return BASE[j] || j; } return '그 밖'; };
    const byKo = [...STERMS].sort((a, b) => a.hd.localeCompare(b.hd, 'ko'));
    const LET = ['ㄱ', 'ㄴ', 'ㄷ', 'ㄹ', 'ㅁ', 'ㅂ', 'ㅅ', 'ㅇ', 'ㅈ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ', '그 밖'].map((l, k) => ({ l, k: k + 1, list: byKo.filter(e => cho(e.hd) === l) })).filter(x => x.list.length);
    put('simple/terms/abc/index.html', simpleLayout({ title: '번역어 첫 글자로 보기', path: [...TP, ['번역어 첫 글자로 보기', '']], up: TU, normal: '/terms/', status: `첫 글자 ${LET.length}`,
      body: sList(`번역어 첫 글자로 보기, ${LET.length}가지`, ['이름', '유형', '내용'], LET.map(x => F(x.l === '그 밖' ? '그 밖 (한글이 아닌 글자로 시작)' : `${x.l}${'ㄱㄷㅂㅅㅈ'.includes(x.l) ? ` (${{ 'ㄱ': 'ㄲ', 'ㄷ': 'ㄸ', 'ㅂ': 'ㅃ', 'ㅅ': 'ㅆ', 'ㅈ': 'ㅉ' }[x.l]} 포함)` : ''}`, `${TU}abc/${x.k}/1/`, `용어 ${nf(x.list.length)}개`))) }));
    for (const x of LET) tPages(`/simple/terms/abc/${x.k}/`, `첫 글자 ${x.l}`, [...TP, ['번역어 첫 글자로 보기', `${TU}abc/`]], `${TU}abc/`, '/terms/', x.list, '용어');
    const byN = [...STERMS].sort((a, b) => (b.n || 0) - (a.n || 0) || a.hd.localeCompare(b.hd, 'ko'));
    tPages('/simple/terms/freq/', '자주 나오는 용어', TP, TU, '/terms/', byN, '용어');
    put('simple/terms/find/index.html', simpleLayout({ title: '용어 찾기', path: [...TP, ['용어 찾기', '']], up: TU, normal: '/terms/', page: 'simple-tfind',
      body: `<div class="s-find"><label for="sQ">찾을 용어 (한글이나 빠알리어 — ā·ṃ 같은 부호, 띄어쓰기, 줄표는 없어도 됩니다)</label><input id="sQ" type="search" autocomplete="off"><p id="sFindMsg" class="s-sub" role="status" aria-live="polite"></p></div><div id="sFindList"></div>` }));
    put('simple/terms/one/index.html', simpleLayout({ title: '용어 설명', path: [...TP, ['용어 설명', '']], up: TU, normal: '/terms/', page: 'simple-term',
      body: `<div id="sTerm" class="s-term s-prose"><p>용어 설명을 불러오는 중입니다…</p></div>` }));
    put('simple/terms/bm/index.html', simpleLayout({ title: '내 용어 책갈피', path: [...TP, ['내 용어 책갈피', '']], up: TU, normal: '/mynotes/', page: 'simple-tbm',
      body: `<div id="sTbm"><p>이 기기에 저장된 용어 책갈피를 불러오는 중입니다…</p></div>` }));
    put('simple/terms/about/index.html', simpleLayout({ title: '용어 사전 안내', path: [...TP, ['용어 사전 안내', '']], up: TU, normal: '/terms/', page: 'simple-text',
      body: `<div class="s-prose"><p>법보시 도서관 책에 실제로 나오는 불교 용어 ${nf(STERMS.length)}개를 쉬운 말로 풀었습니다. 같은 원어를 책마다 다르게 옮긴 말은 한 곳에 모았고, 빠알리 원어와 6차 결집본 원전의 근거 문장을 함께 실었습니다.</p>
<p>이 사전은 번역어를 새로 정하거나 어느 번역어가 옳다고 가리려는 것이 아닙니다. 도서관에 올라온 책들이 쓴 번역어를 그대로 싣고, 책을 읽는 분이 그 말뜻을 쉽게 이해하도록 돕기 위해 만들었습니다. 표제어는 도서관 책에 가장 많이 쓰인 표기를 골랐을 뿐이며, 다른 번역어보다 낫다는 뜻이 아닙니다. 예전 표제어로도 찾을 수 있습니다.</p>
<p>기준 문헌은 VRI 6차 결집본 빠알리 원전(경·율·논, 주석서·복주석서)입니다. 사전 같은 참고 자료는 기준 문헌과 따로 적었습니다.</p>
<p>이 사전은 빠알리 원전 자료와 미얀마 삼장 사전을 바탕으로 클로드 AI가 정리했습니다. 이용 조건은 CC BY-NC-SA 4.0입니다.</p>
<p>용어 설명 화면의 ‘☆ 책갈피’를 누르면 ‘내 용어 책갈피’에 모입니다. 로그인하면 다른 기기에서도 이어집니다.</p></div><p><a class="s-link" href="/simple/terms/">◀ 용어 사전으로 돌아가기</a></p>` }));
  }
  LIB_SIMPLE = false;
}

/* ---------- 쓰기 ---------- */
// 미얀마어 화면 /my/ (운영자 요청, 2026-12-17) — tools/my_site.mjs
const MYDL = {};  // 미얀마어 화면에서 받는 파일 이름 {책: {orig_my|orig_en|pdf: 이름}} — downloads.json 의 my
// 미얀마어 듣기 (운영자 요청 2027-01-02, Azure Nilar): content/my-audio/<ID>.json — 올린 장(up)이고 파일 저장소에 있는 장만
const MYAU = {};
if (fs.existsSync(C('my-audio'))) for (const f of fs.readdirSync(C('my-audio')).filter(f => /^DL-\d{4}\.json$/.test(f))) {
  const a = JSON.parse(fs.readFileSync(C('my-audio/' + f), 'utf8')), ps = JSON.parse(fs.readFileSync(C('my-audio/' + a.book + '.ps.json'), 'utf8'));
  const ch = (await Promise.all(a.ch.map(async c => {
    const nn = String(c.f || c.n).padStart(2, '0'), u = fileUrl(`audio-my/${a.book}/${nn}.mp3`), v = (a.up || {})[c.n];
    if (process.env.DD_MYAU) return { ...c, url: process.env.DD_MYAU + `/${a.book}/${nn}.mp3`, ps: ps[c.n] };   // 로컬 시험: 소리 폴더 주소
    if (!v) return null;
    try { const ac = new AbortController(), to = setTimeout(() => ac.abort(), 10000), r = await fetch(`${u}?v=${c.size}-${v}`, { method: 'HEAD', signal: ac.signal }); clearTimeout(to); if (r.ok) return { ...c, url: `${u}?v=${c.size}-${v}`, ps: ps[c.n] }; } catch (e) {}
    console.warn(`[미얀마어 듣기] ${a.book} ${nn}.mp3 가 파일 저장소에 없음 → 그 장은 단추 숨김`); return null;
  }))).filter(Boolean);
  if (ch.length) MYAU[a.book] = ch;
}
{ const { myPages, kmFetch } = await import('./tools/my_site.mjs'); const KM = await kmFetch(); for (const [p, h] of Object.entries(myPages({ OUT, BOOKS, TEXTS, S, formats, KM, DOWNLOADS, MYDL, AUDIO, MYAU, safeName }))) put(p, h); }
// 영어 화면 /en/ (운영자 요청, 2026-12-27) — tools/en_site.mjs, 지침 docs/guides/en-site.md
{ const { enPages } = await import('./tools/en_site.mjs'); for (const [p, h] of Object.entries(enPages({ OUT, BOOKS, TEXTS, formats, DOWNLOADS, AUDIO }))) put(p, h); }
fs.rmSync(OUT, { recursive: true, force: true });
fs.cpSync(path.join(ROOT, 'public'), OUT, { recursive: true });
// 대표 주소(canonical): 같은 화면이 여러 주소(?pub=… 같은 찾아보기 주소, 끝의 / 유무, pages.dev 주소 등)로 열려도
// 구글이 '사용자가 선택한 표준이 없는 중복 페이지'로 보지 않게, 쪽마다 https://dhammadana.kr/<경로>/ 를 대표로 알려 줌 (운영자 요청, 2026-11-16 — Search Console 알림)
for (const p of Object.keys(pages)) {
  if (!/(^|\/)index\.html$/.test(p) || /name="robots" content="[^"]*noindex/.test(pages[p]) || /rel="canonical"/.test(pages[p])) continue;
  const u = encodeURI('https://dhammadana.kr/' + p.replace(/index\.html$/, ''));
  pages[p] = pages[p].replace('</head>', `<link rel="canonical" href="${u}">\n</head>`);
}
for (const [p, html] of Object.entries(pages)) {
  const f = path.join(OUT, p); fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, html);
}
// 검색엔진용: sitemap.xml·robots.txt (관리자·회원·학습 자료실·내 서재·검색 결과 화면은 빼고, noindex 페이지도 뺌)
{
  const SITE = 'https://dhammadana.kr';
  const skip = /^(admin|account|mynotes|study|search|read|offline|404|simple)(\/|\.|$)/;
  const urls = Object.entries(pages).filter(([p, html]) => /(^|\/)index\.html$/.test(p) && !skip.test(p) && !/name="robots" content="[^"]*noindex/.test(html))
    .map(([p]) => SITE + '/' + p.replace(/index\.html$/, '')).sort();
  const xe = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  fs.writeFileSync(path.join(OUT, 'sitemap.xml'), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.map(u => `  <url><loc>${xe(encodeURI(u))}</loc></url>`).join('\n')}\n</urlset>\n`);
  // 미얀마어 화면만 따로 모은 사이트맵 — Search Console 에서 미얀마어 쪽이 얼마나 등록됐는지 따로 보려고 (운영자 요청 2026-12-21)
  const myUrls = urls.filter(u => u.startsWith(SITE + '/my/'));
  fs.writeFileSync(path.join(OUT, 'sitemap-my.xml'), `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${myUrls.map(u => `  <url><loc>${xe(encodeURI(u))}</loc></url>`).join('\n')}\n</urlset>\n`);
  fs.writeFileSync(path.join(OUT, 'robots.txt'), `User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /api/\nDisallow: /account/\nDisallow: /mynotes/\nDisallow: /study/\nDisallow: /archive/\nDisallow: /download/\nDisallow: /search/\nDisallow: /my/search/\nDisallow: /my/account/\nDisallow: /my/mynotes/\nDisallow: /en/search/\nDisallow: /en/account/\nDisallow: /en/mynotes/\nDisallow: /mcp\nDisallow: /mcp/\n\nSitemap: ${SITE}/sitemap.xml\nSitemap: ${SITE}/sitemap-my.xml\n`);
}
// 검색·내 서재·읽기에 쓰는 자료
const site = {
  files_base: S.files_base,
  variants: VARIANTS,
  books: LIB().map(b => {
    const t = teacherById(b.teacher), tr = bookTrad(b);
    return { id: b.id, title: b.title, subtitle: b.subtitle || '', orig: b.original_title || '', lang: langsOf(b).join(', '), cover: b.cover || '', byline: b.byline, tr: b.translator || '', pub: [...new Set(pubsAll(b).flatMap(x => { const p = provOfPub(x.key); return [x.name, x.show, ...(p ? [p.name, p.filter_name, ...(p.aliases || [])] : [])]; }).filter(Boolean).map(String).flatMap(n => /我無/.test(n) ? [n, n.replace(/我無/g, '아무')] : [n]))], pubShow: pubsAll(b).map(x => x.name), teacher: t ? t.name : '', teacherRoman: t ? t.roman : '', teacherAliases: t ? t.aliases : [], tradition: tr ? tr.name : '', topics: b.topics || [], main: b.main || [], isbn: (b.editions || []).flatMap(x => [x.isbn, x.isbn_ebook]).filter(Boolean), manifest: readerManifest(b), desc: (b.description || '').slice(0, 300) };
  }),
  aliases: [...TEACHERS.map(t => [t.name, ...(t.aliases || []), t.roman].filter(Boolean)), ...TRADS.map(t => [t.name])]
};
fs.mkdirSync(path.join(OUT, 'data'), { recursive: true });
fs.writeFileSync(path.join(OUT, 'data/site.json'), JSON.stringify(site));
fs.writeFileSync(path.join(OUT, 'data/study-config.json'), studyCfgJson);  // 관리자 화면(학습 자료실 관리)에서 씀
for (const [id, m] of Object.entries(MYDL)) for (const [k, n] of Object.entries(m)) if (DOWNLOADS[id] && DOWNLOADS[id][k]) DOWNLOADS[id][k].my = n;
fs.writeFileSync(path.join(OUT, 'data/downloads.json'), JSON.stringify(DOWNLOADS));
fs.mkdirSync(path.join(OUT, 'texts'), { recursive: true });
if (fs.existsSync(C('parallel'))) { fs.mkdirSync(path.join(OUT, 'parallel'), { recursive: true }); for (const f of fs.readdirSync(C('parallel')).filter(f => /\.json$/.test(f))) fs.copyFileSync(C('parallel/' + f), path.join(OUT, 'parallel', f)); }
// 원서의 그림·도표 (2026-12-23): content/my-fig/<ID>.json → dist/parallel/<ID>.my.json 의 figs
if (fs.existsSync(C('my-fig'))) for (const f of fs.readdirSync(C('my-fig')).filter(f => /\.json$/.test(f))) { const q = path.join(OUT, 'parallel', f.replace('.json', '.my.json')); if (!fs.existsSync(q)) continue; const P = JSON.parse(fs.readFileSync(q, 'utf8')); P.figs = readJSON('my-fig/' + f).figs; fs.writeFileSync(q, JSON.stringify(P)); }
// 운영자 화면 /admin/ai/ 책 고르기 목록 — 책마다 원서 말별 '번역할 문단 수'(밤 미리 번역 tools/ai_pretranslate.mjs 와 같은 기준) (운영자 요청, 2026-12-08)
{ const AB = {}, cl = t => String(t || '').replace(/\[\^[^\]]*\]/g, '').replace(/\*\*|__/g, '').trim();
  for (const id of Object.keys(PARALLEL)) for (const l of PARALLEL[id]) {
    let P; try { P = JSON.parse(fs.readFileSync(C(`parallel/${id}.${l}.json`), 'utf8')); } catch (e) { continue; }
    const n = (P.orig || []).filter(o => ['p', 'v', 'pv'].includes(o.k || 'p') && (cl(o.t).match(/[\p{L}\p{M}]/gu) || []).length >= 20 && cl(o.t).length <= 3000).length;
    let t = id; try { t = JSON.parse(fs.readFileSync(C(`books/${id}.json`), 'utf8')).title || id; } catch (e) {}
    (AB[id] = AB[id] || { t, l: {} }).l[l] = n;
  }
  // 한국어 번역서의 서술 말투 — 합쇼체(~습니다) 문장 비율 %, 따옴표·괄호·각주는 빼고 셈 (책마다 말투의 처음 값, aiprompt.js BOOK_STYLE 은 75% 넘는 책)
  for (const id of Object.keys(AB)) { let b = ''; try { b = JSON.parse(fs.readFileSync(C(`texts/${id}.json`), 'utf8')).body || ''; } catch (e) {}
    b = b.replace(/^\[\^[^\]]+\]:.*$/gm, '').replace(/“[^”]*”|‘[^’]*’|"[^"\n]*"|\([^)]*\)/g, ' '); let p = 0, q = 0;
    for (const w of b.match(/[가-힣]+(?=[.!?…]|\s*$)/gm) || []) { if (/(니다|니까|세요|시오|에요|예요|해요|지요|죠)$/.test(w)) p++; else if (/(다|라|냐|가|자|지|네)$/.test(w)) q++; }
    AB[id].pp = p + q ? Math.round(p / (p + q) * 100) : null; }
  fs.writeFileSync(path.join(OUT, 'data/ai-books.json'), JSON.stringify(AB)); }
const ORIG_V = {};   // 원서 찾기 파일의 판 표시(?v=) — 아래에서 site.json 에 넣음
// 사이트 전체 검색용 원서 글 — 글자 종류마다 한 파일(로마자 = 영어·빠알리어, 미얀마 글자, 태국 글자), 짝 정보는 빼고 원서 글·쪽·번역 자리만 (운영자 요청, 2026-12-05)
{ const SG = { lat: [], my: [], th: [] };
  const appSrc = fs.readFileSync(path.join('public', 'assets', 'app.js'), 'utf8'), px = /\nconst PAR_ALL = [^\n]*\nfunction parX\(D\) \{[\s\S]*?\n\}\n/.exec(appSrc);
  if (!px) throw new Error('app.js 의 parX 를 찾지 못했습니다 (짝 없는 원서 글 자리)');
  const parX = new Function(px[0] + 'return parX;')();   // 한국어 짝이 없는 원서 글도 전체 검색에 (2026-12-23)
  for (const id of Object.keys(PARALLEL)) for (const l of PARALLEL[id]) {
    const g = l === 'my' ? 'my' : l === 'th' ? 'th' : 'lat';
    let P; try { P = JSON.parse(fs.readFileSync(C(`parallel/${id}.${l}.json`), 'utf8')); } catch (e) { continue; }
    const own = {}; for (const gr of P.groups || []) { if (gr.toc || !(gr.ko || []).length) continue; for (const i of gr.or || []) if (!(i in own)) own[i] = gr.ko[0]; }
    const xat = parX(P).at; for (const i in xat) if (!(i in own)) own[i] = P.groups[xat[i]].ko[0];
    const o = []; (P.orig || []).forEach((x, i) => { if (!(i in own) || !x.t || x.k === 'fn') return; const [n, k] = own[i].split(':').map(Number); o.push([i, x.pg == null || P.pg_none ? '' : x.pg, x.pdf == null ? (P.pg_none && x.pg != null ? x.pg : '') : x.pdf, x.t, n, k]); });   // 쪽 번호가 인쇄되지 않은 원서(pg_none)는 쪽 이름을 비우고 PDF 쪽만 (2026-12-14)
    if (o.length) SG[g].push({ id, l, o });
  }
  fs.mkdirSync(path.join(OUT, 'search'), { recursive: true });
  for (const g in SG) { const j = JSON.stringify({ books: SG[g] }); fs.writeFileSync(path.join(OUT, 'search', `orig-${g}.json`), j); ORIG_V[g] = crypto.createHash('sha1').update(j).digest('hex').slice(0, 10); } }
// 색인처럼 표로 된 자료: content/indexes/<자료번호>.json (본문의 [[색인]] 자리에 찾기·순서 바꾸기가 되는 표로 보임)
const indexOf = id => { const f = C('indexes/' + id + '.json'); return fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : null; };
// 관리자 화면 '법문 강의자료 올리기'가 강의를 고를 때 쓰는 목록 (2026-11-23)
fs.writeFileSync(path.join(OUT, 'data/courses.json'), JSON.stringify(COURSES.map(c => ({ id: c.id, name: c.name, short: c.short || c.name, items: c.items.map(it => ({ t: courseItemTitle(it), ids: it.bs.map(b => b.id) })) }))));  // 내 서재·추천 코스 화면의 진행 (2026-12-06)
fs.writeFileSync(path.join(OUT, 'data/talk-eps.json'), JSON.stringify(PLAYLISTS.map(p => ({ id: p.id, name: p.name, subs: p.subs.map(x => ({ id: x.id, name: x.name, ...(x.id !== 'all' || x.asc ? { asc: 1 } : {}), eps: [{ k: 's-' + x.id, t: `(시리즈 전체 자료) ${x.name}`, d: '', ser: 1 }, ...x.list.map(e => ({ k: epKey(e), t: e.title, d: e.date || '' }))] })) }))));
fs.mkdirSync(path.join(OUT, 'data/audio'), { recursive: true });
// 오디오북 문장마다 시작 시각 (content/audio-sents/<ID>.json — tools/audiobook_sents.py, 운영자 요청 2026-12-25): 소리 파일 크기·본문 글자 수가 그때와 같은 곳만 ss 로 넣음. 다르면 문단 표시만 하고 알림
const sentsOf = (id, c) => {
  const f = C(`audio-sents/${id}.json`); if (!fs.existsSync(f)) return {}; const x = (JSON.parse(fs.readFileSync(f, 'utf8')).ch || {})[c.n];
  if (!x || x.size !== c.size) { console.warn(`[오디오북 문장 시각] ${id} ${c.n}장: 소리 파일이 바뀜 → 문단만 표시 (tools/audiobook_sents.py 를 다시 돌릴 것)`); return {}; }
  const n = k => { const [p, s] = k.split(':'), t = String(((TEXTS[id].pages || [])[p - 1] || {}).text || '').split(/\n\s*\n/).filter(v => v.trim())[s] || ''; return (t.replace(/!\[[^\]]*\]\([^)]*\)/g, '').replace(/\[\^[^\]]*\]/g, '').match(/[\p{L}\p{N}]/gu) || []).length; };
  const bad = new Set(Object.keys(x.len).filter(k => n(k) !== x.len[k])); if (bad.size) console.warn(`[오디오북 문장 시각] ${id} ${c.n}장: 본문이 바뀐 문단 ${bad.size}개는 문단만 표시`);
  return { ss: x.s.filter(r => { for (let i = 1; i < r.length; i += 4) if (bad.has(r[i] + ':' + r[i + 1])) return false; return true; }) };
};
for (const [id, a] of Object.entries(AUDIO)) fs.writeFileSync(path.join(OUT, 'data/audio', id + '.json'), JSON.stringify({ book: id, voice: a.voice || '', chapters: a.chapters.map(c => ({ ...c, ...sentsOf(id, c), url: fileUrl(c.file) + '?v=' + (c.size || '') + (a.up && a.up[c.n] ? '-' + a.up[c.n] : '') }))  /* 같은 이름으로 새 파일을 올려도 옛 파일을 저장해 둔 기기·저장소가 새 파일을 받게 */ }));
for (const [id, t] of Object.entries(TEXTS)) { const ix = indexOf(id); fs.writeFileSync(path.join(OUT, 'texts', id + '.json'), JSON.stringify({ book: id, edition: t.edition, pages: t.pages, toc: t.toc, ...(t.say ? { say: t.say } : {}), ...(t.ph ? { ph: t.ph } : {}), ...(t.table_dl ? { table_dl: t.table_dl } : {}), ...(t.fn_site ? { fn_site: t.fn_site } : {}), ...(t.p_site ? { p_site: pSiteOf(id) } : {}), ...(t.spread ? { spread: true } : {}), ...(t.center_heads ? { center_heads: true } : {}), ...(t.spk_small ? { spk_small: true } : {}), ...(t.pli_small ? { pli_small: true } : {}), ...(t.pron_color ? { pron_color: true } : {}), ...(t.hang ? { hang: true } : {}), ...(t.word_list ? { word_list: true } : {}), ...(t.q_gap ? { q_gap: true } : {}), ...(t.fn_gap ? { fn_gap: t.fn_gap } : {}), ...(t.q_cont ? { q_cont: t.q_cont } : {}), ...(t.ly ? { ly: t.ly } : {}), ...(ix ? { index: { colnames: ix.colnames, parts: ix.parts } } : {}) })); }
// 사이트 전체 검색용 본문 찾기 파일 search/body-N.json (2026-12-13 '검색이 느림' — tools/search_index.mjs) + 찾기 파일 판 표시를 site.json 에
{ const { writeSearchIndex } = await import('./tools/search_index.mjs');
  site.searchV = writeSearchIndex({ OUT, books: site.books }); site.origV = ORIG_V;
  fs.writeFileSync(path.join(OUT, 'data/site.json'), JSON.stringify(site)); }
for (const b of LIB().filter(txtOk)) { const d = path.join(OUT, 'txt', b.id); fs.mkdirSync(d, { recursive: true }); fs.writeFileSync(path.join(d, txtName(b)), bookTxt(b)); fs.writeFileSync(path.join(d, txtName(b, true)), bookTxt(b, true)); }
// 앱 연동 목록 (운영자 요청, 2026-11-17): /api/v1/catalog.json — 규격은 public/api/v1/README.md
// 불교 용어 사전 자료 dist/terms/idx.json + e/<i>.json (tools/terms_data.mjs)
await import('./tools/terms_data.mjs').then(m => { const r = m.writeTermsData({ OUT, C }); if (r.n) console.log(`[용어 사전] ${r.n}개`); });
await import('./tools/mcp_data.mjs').then(m => m.writeMcpData({ OUT, S, BOOKS, TEXTS, PARALLEL, AUDIO, curEd, hasText, txtOk, bookTxt, txtUndeco, teacherById, tradById, bookTradIds, tIds, langsOf, C }));
await import('./tools/app_catalog.mjs').then(m => m.writeCatalog({ OUT, C, S, BOOKS, TEXTS, PARALLEL, AUDIO, HEADS, LICENSES: LIC_URL, fileUrl, curEd, hasText, formats, teacherById, PAGES, dlName, langsOf }));
// 관리자 화면이 예전 설정(config.yml)을 기억하지 않도록 바뀔 때마다 주소 끝에 표시를 붙입니다.
{ const ai = path.join(OUT, 'admin', 'index.html'); if (fs.existsSync(ai)) fs.writeFileSync(ai, fs.readFileSync(ai, 'utf8').replace('/admin/config.yml"', `/admin/config.yml?v=${ver('admin/config.yml')}"`)); }
fs.writeFileSync(path.join(OUT, '_redirects'), `/my/read/DL-0005/4/ /my/read/DL-0005/3/ 302\n/my/read/DL-0005/4 /my/read/DL-0005/3/ 302\n/read/:id/:page /read/:id/ 200\n`);
console.log(`[팟빵·RSS] ${PLAYLISTS.map(p => p.name + ' ' + p.list.length + '개, 재생목록 ' + (p.subs.length - 1) + '개').join(' / ')}`);
console.log(`만든 페이지 ${Object.keys(pages).length}개, 책 ${BOOKS.length}권, 법문 모음 ${PLAYLISTS.length}개`);
