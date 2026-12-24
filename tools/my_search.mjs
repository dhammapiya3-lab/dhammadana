// 미얀마어 화면 /my/ 검색 (운영자 요청, 2026-12-20 '미얀마어 사이트에도 검색 기능')
// 빌드가 만든 /my/ 페이지 HTML 에서 본문(<main>) 글을 줄마다 뽑아 찾기 파일 /my/search.json 을 만듦 —
// 책(미얀마어 원서·한국어 번역), 법문집으로 배우는 한국어, 경전으로 배우는 한국어, 한국어 강의, 한국어 교재, 한국의 미얀마 사원.
// 페이지를 새로 더해도 저절로 들어감(페이지 주소 첫 폴더로 갈래를 정함). 화면은 public/assets/my.js 「검색」.
import crypto from 'crypto';

// 갈래 — 위 메뉴 차례와 같게 (my-ui.json 글자 열쇠)
export const SEARCH_CATS = [['books', 'books'], ['talk', 'learn_talk'], ['learn', 'learn_sutta'], ['lecture', 'ko_lecture'], ['textbook', 'ko_textbook'], ['temples', 'temples']];
const catOf = p => /^my\/(read|book)\//.test(p) ? 'books' : /^my\/talk\//.test(p) ? 'talk' : /^my\/learn\//.test(p) ? 'learn'
  : /^my\/lecture\//.test(p) ? 'lecture' : /^my\/textbook\//.test(p) ? 'textbook' : /^my\/temples\//.test(p) ? 'temples' : '';

const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', '#39': "'", nbsp: ' ' };
const dec = s => s.replace(/&(amp|lt|gt|quot|#39|nbsp);/g, (m, k) => ENT[k]).replace(/&#(\d+);/g, (m, n) => String.fromCodePoint(+n));
// 여러 번 겹친 같은 태그(<div>…<div>…</div>…</div>)도 통째로 빼기
function dropTag(h, tag, attrRe) {
  const open = new RegExp(`<${tag}\\b[^>]*>`, 'g');
  let out = '', i = 0, m;
  while ((m = open.exec(h))) {
    if (attrRe && !attrRe.test(m[0])) continue;
    let depth = 1, j = open.lastIndex; const re = new RegExp(`<(/?)${tag}\\b[^>]*>`, 'g'); re.lastIndex = j; let t;
    while (depth && (t = re.exec(h))) depth += t[1] ? -1 : 1;
    out += h.slice(i, m.index); i = t ? re.lastIndex : h.length; open.lastIndex = i;
  }
  return out + h.slice(i);
}

export function searchIndex(pages, en = {}) {
  const P = [];
  // 「법문집으로 배우는 한국어」는 같은 낱말·문법 풀이를 문장마다 다시 적으므로(지침), 갈래 안에서 앞 쪽에 이미 나온 같은 줄은 뺌 — 찾기 파일을 작게
  const catSeen = { talk: new Set() };
  const items = Object.entries(pages).sort((a, b) => a[0].localeCompare(b[0], 'en', { numeric: true }));
  for (const [p, html] of items) {
    if (!/index\.html$/.test(p)) continue;
    const cat = catOf(p); if (!cat) continue;
    const mm = html.match(/<main id="main"[^>]*>([\s\S]*)<\/main>/); if (!mm) continue;
    let h = mm[1];
    h = h.replace(/<(script|style|svg|select|button|textarea|iframe|canvas)\b[\s\S]*?<\/\1>/g, '')
      .replace(/<input\b[^>]*>/g, '').replace(/<sup class="kn">[^<]*<\/sup>/g, '');
    h = dropTag(h, 'nav');
    h = dropTag(h, 'div', /class="(?:rbar|cols-head)/);        // 읽기 막대·칸 이름
    h = dropTag(h, 'span', /class="(?:opg|fnl|sr|tn|chn)"|aria-hidden="true"/);   // 원서 쪽 표시·'각주'·숨은 글·번호
    const lines = [], seen = new Set();
    for (let l of dec(h.replace(/<br\s*\/?>/g, '\n').replace(/<\/(p|h[1-6]|li|td|th|dt|dd|div|summary|figcaption|blockquote|tr|section|article|details)>/g, '\n').replace(/<[^>]+>/g, ' ')).split('\n')) {
      l = l.replace(/[ \t\u00a0]+/g, ' ').trim();
      if (l.length < 2 || seen.has(l)) continue;
      seen.add(l); lines.push(l);
    }
    // 같은 쪽에서 더 긴 줄에 그대로 들어 있는 줄은 뺌 (문장마다 줄 = 문단의 일부)
    const cs = catSeen[cat];
    const keep = lines.filter(l => !lines.some(o => o !== l && o.length > l.length && o.includes(l))).filter(l => !cs || l.length < 12 || !cs.has(l));
    if (cs) keep.forEach(l => cs.add(l));
    if (!keep.length) continue;
    const t = ((html.match(/<title>([^<]*)<\/title>/) || [])[1] || '').split(' · ').slice(0, -1).join(' · ');
    P.push([('/' + p).replace(/index\.html$/, ''), dec(t), cat, keep]);
  }
  // 갈래 차례 → 주소 차례(숫자는 숫자로)
  const ci = Object.fromEntries(SEARCH_CATS.map(([k], i) => [k, i]));
  P.sort((a, b) => ci[a[2]] - ci[b[2]] || a[0].localeCompare(b[0], 'en', { numeric: true }));
  // 영어 불교 용어 → 빠알리어 (content/my-search-en.json — 운영자 요청 2026-12-20 '영어나 빠알리어로도 검색')
  const E = {}; for (const [k, v] of Object.entries(en || {})) if (!k.startsWith('_') && Array.isArray(v)) E[k.toLowerCase().trim()] = v;
  const json = JSON.stringify({ p: P, en: E });
  return { json, en: E, v: crypto.createHash('md5').update(json).digest('hex').slice(0, 10), pages: P.length, lines: P.reduce((n, x) => n + x[3].length, 0) };
}
