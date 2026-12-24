// 미얀마어 화면 「법문집으로 배우는 한국어」 (/my/talk/) — 운영자 요청 2026-12-17
// 법문집(원서 대조가 있는 미얀마어 책)의 잠언(문단) 하나마다: 미얀마어 원문 · 한국어 번역 → 문장마다 대조 →
// 문장마다 한국어 + 미얀마어 닛사야(대역) → 단어장(한국어 낱말 - 미얀마어 낱말) → 한국어 문법 해설.
// 원문·번역 글자는 원서 대조 짝 자료(content/parallel/<ID>.my.json)의 문장 짝 그대로(my_site.mjs sentRows).
// 닛사야·단어장·문법은 content/my-talklearn/<ID>.json (Claude 가 만든 초안 — 사람 검토 전, 화면에 그렇게 알림).
// 각 잠언 자료의 ko_check(첫 한국어 문장)가 지금 본문과 다르면(본문을 고침) 그 잠언의 해설은 보이지 않고 '준비 중'.
// MY_DUMP=1 npm run build → tools/out/my-talklearn/<ID>.units.json (해설을 만들 잠언 목록)
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
// 책마다: 잠언이 아닌 앞부분 장(머리말 등)은 한국어 장 이름으로 뺌
// unit: 'p' 면 화면 이름을 '잠언(ဆုံးမစကား)' 대신 '단락(စာပိုဒ်)'으로 (my-ui.json 의 <열쇠>_p — 운영자 결정 2026-12-19, DL-0001)
// dl: true 면 목록 화면에 해설 전체 PDF·DOCX·TXT 내려받기 (운영자 요청 2026-12-20 — 파일은 tools/my_talklearn_export.py 가
//   public/my-talk/<ID>/ 에 만들고, 해설·본문이 바뀌면 .github/workflows/my-talklearn-files.yml 이 저절로 다시 만듦)
const BOOKS = { 'DL-0001': { skip: [], unit: 'p', dl: true, vol: 'ch' }, 'DL-0005': { skip: ['예경문', '저자 소개', '머리말', '알아야 할 것, 생각해야 할 것', '일러두기'], dl: true } };

export function talkUnits(x) {
  const cfg = BOOKS[x.b.id] || {};
  const units = [];
  x.chapters.forEach((c, ci) => {
    if ((cfg.skip || []).includes((c.ko_t || '').trim())) return;
    for (const bl of c.blocks) {
      if (!bl.talk) continue;
      const rows = bl.talk.filter(r => (!r[2] || /[다까요][.?!]\s*$/.test(r[1] || '')) && r[0] && r[1]).map(r => [r[0], r[1].replace(/\u0002[^\u0003]*\u0003?/g, '').replace(/ {2,}/g, ' ').trim()]);
      if (!rows.length) continue;
      const pg = (bl.my.find(o => o.pg) || {}).pg || '';
      units.push({ key: 'o' + bl.o, ch: ci + 1, pg, rows });
    }
  });
  return units;
}

// 책 제목 — 잠언 1 앞에 한 화면(/my/talk/<ID>/title/), 해설 열쇠 'title' (운영자 요청 2026-12-19 — 모든 책에서 제목부터)
export const titleUnit = x => ({ key: 'title', ch: 0, pg: '', title: true, rows: [[x.par.title, x.b.title]] });

const loadLearn = id => { const f = path.join(root, 'content/my-talklearn', id + '.json'); return fs.existsSync(f) ? JSON.parse(fs.readFileSync(f, 'utf8')) : { units: {} }; };
// 장마다 따로 내려받는 책 (BOOKS 의 vol: 'ch' — 전체 한 파일이 Cloudflare Pages 한도 25MB 를 넘는 책, 운영자 요청 2026-12-24)
const volsOf = (x, units) => x.chapters.map((c, i) => ({ ch: i + 1, my: (c.my_t || c.ko_t || '').trim(), ko: (c.ko_t || '').trim() })).filter(c => units.some(u => u.ch === c.ch)).map((c, i) => ({ n: i + 1, ...c }));
// 품사 이름 (한국어 · 미얀마어)
const POS = { 명사: 'နာမ်', 동사: 'ကြိယာ', 형용사: 'နာမဝိသေသန', 부사: 'ကြိယာဝိသေသန', 대명사: 'နာမ်စား', 의존명사: 'မှီခိုနာမ်', 조사: 'ပစ္စည်း', 관형사: 'နာမ်ရှေ့ထား စကားလုံး', 수사: 'ဂဏန်း', 감탄사: 'အာမေဍိတ်' };
const nsp = s => String(s || '').replace(/\s+/g, '');
// 문법 제목 속 한국어 품사 이름은 미얀마어로 보임 (운영자 요청 2026-12-19 — 학습자가 '명사'를 읽지 못함)
const ptMy = (s, esc) => esc(s).replace(/의존명사|대명사|명사|형용사|동사|부사/g, m => `<span class="tl-ptm" lang="my">${POS[m]}</span>`);

export function talkPages({ list, layout, T, UI, esc, br, MYD }) {
  const pages = {};
  const books = list.filter(x => BOOKS[x.b.id]);
  if (!books.length) return pages;
  const hero = sub => `<section class="hero"><div class="wrap"><h1>${T('learn_talk')}</h1><p><span lang="ko">법문집으로 배우는 한국어</span></p>${sub || ''}</div></section>`;
  const aiNote = `<p class="muted small tl-ai">${T('tl_ai_note')}</p>`;
  // 이용 조건 (운영자 요청 2026-12-20) — 한국어 번역 글 CC BY-NC-ND 4.0 · 대역·단어 풀이·문법 등 학습 자료 CC BY-NC-SA 4.0
  const ND = 'https://creativecommons.org/licenses/by-nc-nd/4.0/', SA = 'https://creativecommons.org/licenses/by-nc-sa/4.0/';
  const licNote = `<p class="small km-lic tl-lic">${T('tl_license')} (<a href="${ND}" rel="noopener license">CC BY-NC-ND 4.0</a> · <a href="${SA}" rel="noopener license">CC BY-NC-SA 4.0</a>)<br><span lang="ko">${esc(UI.tl_license.ko)}</span></p>`;
  const licShort = `<p class="small muted km-lic-s"><a href="${ND}" rel="noopener">CC BY-NC-ND 4.0</a> (<span lang="ko">한국어 번역</span>) · <a href="${SA}" rel="noopener">CC BY-NC-SA 4.0</a> (${T('tl_nissaya')} · ${T('tl_vocab')} · ${T('tl_grammar')})</p>`;
  // 해설 전체 내려받기 (PDF·DOCX·TXT) — 파일은 public/my-talk/<ID>/ (tools/my_talklearn_export.py, 해설이 바뀌면 GitHub Actions 가 다시 만듦)
  const MD = n => String(n).replace(/[0-9]/g, d => '၀၁၂၃၄၅၆၇၈၉'[d]);
  const wcLink = s => s.replace('{wc}', '<a href="https://getartcraft.com/apps/wordcraft" rel="noopener">getartcraft.com/apps/wordcraft</a>');
  const mb = b => b >= 1048576 ? (b / 1048576).toFixed(1) + ' MB' : Math.max(1, Math.round(b / 1024)) + ' KB';
  function dlBox(x) {
    const id = x.b.id, mf = path.join(root, 'public/my-talk', id, 'index.json');
    if (!BOOKS[id].dl || !fs.existsSync(mf)) return '';
    const m = JSON.parse(fs.readFileSync(mf, 'utf8')), base = `/my-talk/${id}/${id}`;
    const nm = ext => esc(`${x.par.title} — ${x.b.title} (${UI.learn_talk.ko}).${ext}`);
    const info = [m.pdf && m.pdf.pages ? T('pages_n', m.pdf.pages) : '', `${T('edition_date')} ${MD(m.date || '')}`].filter(Boolean).join(' · ');
    // PDF 두 권 나눠 받기 (운영자 요청 2026-12-20 — 추가 선택): index.json 의 parts, 파일 <ID>-1.pdf·<ID>-2.pdf
    const un = BOOKS[id].unit, U = k => (UI[un && UI[k + '_' + un] ? k + '_' + un : k] || {});
    const rng = q => `${MD(Math.max(1, q.a))}–${MD(q.b)} ${esc(U('tl_unit').my || '')}`;
    if (m.vols) return `<div class="learn km tl-dl" id="dl">
<h2>${T('downloads')}</h2>
<p class="muted small">${T('dl_vols')} · ${T('edition_date')} ${MD(m.date || '')}<br><span lang="ko">${esc(UI.dl_vols.ko)}</span></p>
<ul class="km-eds">${m.vols.map(v => { const u = ext => `${base}-${v.n}.${ext}?v=${m.src}`, f = ext => esc(`${x.par.title} — ${x.b.title} (${UI.learn_talk.ko}) ${v.n}. ${v.ko}.${ext}`), lb = k => `aria-label="${esc(`${v.my} — ${UI[k].my}`)}"`;
      return `<li><span class="km-t">${MD(v.n)}. ${esc(v.my)} <span lang="ko">${esc(v.ko)}</span></span><span class="km-pg muted">${rng(v)} · ${T('pages_n', v.pdf.pages)}</span>
<span class="tl-dlb"><a class="btn pri" href="${u('pdf')}" download="${f('pdf')}" ${lb('dl_pdf')}>PDF <small>(${mb(v.pdf.bytes)})</small></a><a class="btn" href="${u('docx')}" download="${f('docx')}" ${lb('dl_docx')}>Word <small>(${mb(v.docx.bytes)})</small></a><a class="btn" href="${u('txt')}" download="${f('txt')}" ${lb('dl_txt')}>TXT <small>(${mb(v.txt.bytes)})</small></a></span></li>`; }).join('')}</ul>
<p class="muted small">${T('txt_note')}<br><span lang="ko">${esc(UI.txt_note.ko)}</span></p>
<p class="small km-docx-note">${wcLink(T('docx_note'))}<br><span lang="ko">${wcLink(esc(UI.docx_note.ko))}</span></p>
</div>`;
    const partsHtml = (m.parts || []).length ? `<span class="tl-dlp"><span class="tl-dlp-h">${T('dl_pdf_split')}<br><span lang="ko" class="muted small">${esc(UI.dl_pdf_split.ko)}</span></span>${m.parts.map(q => `<a class="btn" href="${base}-${q.n}.pdf?v=${m.src}" download="${esc(`${x.par.title} — ${x.b.title} (${UI.learn_talk.ko}) ${q.n}.pdf`)}">${T('dl_pdf_part', q.n)} <small>(${rng(q)} · ${T('pages_n', q.pages)} · ${mb(q.bytes)})</small></a>`).join('')}</span>` : '';
    return `<div class="learn km tl-dl" id="dl">
<h2>${T('downloads')}</h2>
<ul class="km-eds"><li><span class="km-t">${esc(x.par.title)} <span lang="ko">『${esc(x.b.title)}』</span></span><span class="km-pg muted">${info}</span>
<span class="tl-dlb"><a class="btn pri" href="${base}.pdf?v=${m.src}" download="${nm('pdf')}">${T('dl_pdf')} <small>(${mb(m.pdf.bytes)})</small></a><a class="btn" href="${base}.docx?v=${m.src}" download="${nm('docx')}">${T('dl_docx')} <small>(${mb(m.docx.bytes)})</small></a><a class="btn" href="${base}.txt?v=${m.src}" download="${nm('txt')}">${T('dl_txt')} <small>(${mb(m.txt.bytes)})</small></a></span>${partsHtml}</li></ul>
<p class="muted small">${T('txt_note')}<br><span lang="ko">${esc(UI.txt_note.ko)}</span></p>
<p class="small km-docx-note">${wcLink(T('docx_note'))}<br><span lang="ko">${wcLink(esc(UI.docx_note.ko))}</span></p>
</div>`;
  }

  pages['my/talk/index.html'] = layout({ title: UI.learn_talk.my, cls: 'talk', lrb: 'talk-', body: `${hero(`<p>${T('tl_desc')}</p>`)}
<div class="wrap sec"><ul class="bk-grid">${books.map(x => `<li class="bk"><a href="/my/talk/${x.b.id}/">${x.cover ? `<img src="${x.cover}" alt="" loading="lazy" width="150" height="212">` : '<span class="nocover"></span>'}<span class="bk-t">${esc(x.par.title)}</span><span class="bk-by">${esc(x.par.by || '')}</span><span class="bk-ko" lang="ko">${esc(x.b.title)}</span></a></li>`).join('')}</ul></div>` });

  for (const x of books) {
    const id = x.b.id, units = talkUnits(x), L = loadLearn(id);
    const un = BOOKS[id].unit, TB = (k, n) => T(un && UI[k + '_' + un] ? k + '_' + un : k, n);
    if (process.env.MY_DUMP) {
      const out = path.join(root, 'tools/out/my-talklearn'); fs.mkdirSync(out, { recursive: true });
      fs.writeFileSync(path.join(out, id + '.units.json'), JSON.stringify([{ n: 'title', ...titleUnit(x) }, ...units.map((u, i) => ({ n: i + 1, ...u }))], null, 1));
    }
    // 내려받기 파일용 자료 (MY_EXPORT=1 npm run build → tools/out/my-talklearn/<ID>.export.json → my_talklearn_export.py)
    if (process.env.MY_EXPORT && BOOKS[id].dl) {
      const out = path.join(root, 'tools/out/my-talklearn'); fs.mkdirSync(out, { recursive: true });
      const chk = u => { const d = L.units[u.key]; return d && nsp(d.ko_check) === nsp(u.rows[0][1]) ? d : null; };
      const UIx = k => (UI[un && UI[k + '_' + un] ? k + '_' + un : k] || {});
      fs.writeFileSync(path.join(out, id + '.export.json'), JSON.stringify({ id, title_my: x.par.title, title_ko: x.b.title, by: x.par.by || '', by_ko: x.b.byline || '', url: `https://dhammadana.kr/my/talk/${id}/`, register: L._register || '',
        ui: Object.fromEntries(['learn_talk', 'tl_desc', 'tl_ai_note', 'tl_nissaya', 'tl_vocab', 'tl_grammar', 'tl_by_sent', 'tl_title', 'orig_page', 'tl_myanmar', 'tl_license', 'tl_learned', 'tl_see', 'tl_pgno'].map(k => [k, UI[k] || {}]).concat([['tl_unit', UIx('tl_unit')], ['tl_count', UIx('tl_count')]])),
        pos: POS, units: [titleUnit(x), ...units].map((u, i) => ({ n: i, ...(BOOKS[id].vol ? { ch: u.ch } : {}), title: !!u.title, pg: u.pg, rows: u.rows, d: chk(u) })), ...(BOOKS[id].vol ? { vols: volsOf(x, units) } : {}) }, null, 0));
    }
    const tu = titleUnit(x);
    const ok = u => { const d = L.units[u.key]; return d && nsp(d.ko_check) === nsp(u.rows[0][1]) ? d : null; };
    const done = units.filter(ok).length;
    // 단락 목록 — 양이 많은 책(BOOKS 의 vol: 'ch')은 책의 장마다 접어 두고, 장 제목을 누르면 그 장의 단락이 펼쳐짐 (운영자 요청 2026-12-24)
    const li = (u, i) => `<li><a href="/my/talk/${id}/${i + 1}/"><span class="tn">${MYD(i + 1)}</span><span class="tt">${esc(u.rows[0][0].slice(0, 60))}${u.rows[0][0].length > 60 ? '…' : ''}<span class="tk" lang="ko">${esc(u.rows[0][1].slice(0, 50))}${u.rows[0][1].length > 50 ? '…' : ''}</span></span>${ok(u) ? '<span class="tl-ok" aria-label="✓">✓</span>' : ''}</a></li>`;
    const vols = BOOKS[id].vol ? volsOf(x, units) : [];
    const listH = vols.length > 1
      ? vols.map(v => { const us = units.map((u, i) => [u, i]).filter(([u]) => u.ch === v.ch), a = us[0][1] + 1, b = us[us.length - 1][1] + 1;
        return `<details class="tl-ch" id="c${v.n}"><summary><span class="tl-ch-t"><b>${esc(v.my)}</b><span class="tk" lang="ko">${esc(v.ko)}</span></span><span class="tl-ch-n">${MYD(a)}–${MYD(b)}<br>${TB('tl_count', us.length)}</span></summary><ol class="toc tl-list" start="${a}">${us.map(([u, i]) => li(u, i)).join('')}</ol></details>`; }).join('')
      : `<ol class="toc tl-list">${units.map(li).join('')}</ol>`;
    // 단락 화면의 '목록' 링크는 그 단락이 든 장이 펼쳐진 목록으로
    const listUrl = u => { const v = vols.length > 1 && vols.find(v => v.ch === u.ch); return `/my/talk/${id}/${v ? '#c' + v.n : ''}`; };
    pages[`my/talk/${id}/index.html`] = layout({ title: `${x.par.title} · ${UI.learn_talk.my}`, cls: 'talk', lrb: `talk-${id}`, body: `${hero(`<p>${esc(x.par.title)} · <span lang="ko">『${esc(x.b.title)}』</span></p>`)}
<div class="wrap sec">
<p class="muted">${TB('tl_count', units.length)} · ${T('tl_ready', done)}</p>${aiNote}${dlBox(x)}${licNote}
<p class="tl-title-l"><a href="/my/talk/${id}/title/"><span class="tn">${T('tl_title')}</span> <span class="tt">${esc(x.par.title)} <span class="tk" lang="ko">『${esc(x.b.title)}』</span></span>${ok(tu) ? ' <span class="tl-ok" aria-label="✓">✓</span>' : ''}</a></p>
${listH}</div>` });

    const seenG = new Set();   // 책 차례대로 나온 문법 이름
    const all = [tu, ...units], slug = i => i === 0 ? 'title' : String(i);
    all.forEach((u, i) => {
      const d = ok(u), n = i, url = `/my/talk/${id}/${slug(i)}/`;
      const src = u.title ? `${x.par.title} · ${UI.tl_title.my}` : `${x.par.title} · ${MYD(n)}`;
      const colS = (my, ko) => `<button type="button" class="tl-add" data-col="s" data-my="${esc(my)}" data-ko="${esc(ko)}" data-src="${esc(src)}" data-url="${url}" aria-pressed="false">☆ <span>${T('tl_collect')}</span></button>`;
      const sentH = u.rows.map(([my, ko], si) => {
        const s = d && d.sents && d.sents[si];
        const nis = s && s.nis && s.nis.length ? `<table class="tl-nis"><caption>${T('tl_nissaya')}</caption><tbody>${s.nis.map(([k, m]) => `<tr><td lang="ko">${esc(k)}</td><td>${esc(m)}</td></tr>`).join('')}</tbody></table>` : '';
        const note = s && s.note ? `<p class="tl-note">${esc(s.note)}</p>` : '';
        // 문장마다 단어 풀이·문법 (운영자 요청 2026-12-19 — 잠언 끝에 몰아 두지 않고 그 문장 바로 아래, 처음엔 접어 두고 개수만)
        const sv = s && s.vocab && s.vocab.length ? `<details class="tl-sd"><summary>${T('tl_vocab')} <span class="tl-n">(${MYD(s.vocab.length)})</span></summary>${wordCards(s.vocab)}</details>` : '';
        const sg = s && s.grammar && s.grammar.length ? `<details class="tl-sd"><summary>${T('tl_grammar')} <span class="tl-n">(${MYD(s.grammar.length)})</span></summary>${gramList(s.grammar, true)}</details>` : '';
        const rom = s && s.rom ? `<p class="tl-rom" lang="ko-Latn">${br(s.rom)}</p>` : '';
        return `<li class="tl-s"><p class="tl-my">${br(my)}</p><p class="tl-ko" lang="ko">${br(ko)}${say(ko)}</p>${rom}${colS(my, ko)}${nis}${note}${sv || sg ? `<div class="tl-sx">${sv}${sg}</div>` : ''}</li>`;
      }).join('');
      // 🔊 한국어 소리 (my.js 가 기기의 한국어 음성으로 읽음)
      function say(k) { return ` <button type="button" class="tl-say" data-say="${esc(k)}" aria-label="${T('tl_listen')}: ${esc(k)}" hidden>🔊</button>`; }
      // 낱말: [기본형, 뜻, 품사] 또는 [기본형, 뜻, 품사, 문장 속 꼴, 풀이, 로마자]
      function wordCards(list) { return `<ul class="tl-wc">${list.map(([k, m, pos, f, ex, r]) => `<li><p class="tl-wh"><b lang="ko">${esc(k)}</b>${say(k)}${r ? ` <span class="tl-rom" lang="ko-Latn">${esc(r)}</span>` : ''}<button type="button" class="tl-add" data-col="w" data-ko="${esc(k)}" data-my="${esc(m)}" data-src="${esc(src)}" data-url="${url}" aria-pressed="false" aria-label="${T('tl_add_word')}: ${esc(k)}">＋</button></p>${pos ? `<p class="tl-wp">${POS[pos] || ''} <small lang="ko">${esc(pos)}</small></p>` : ''}<p class="tl-wm">${esc(m)}</p>${f ? `<p class="tl-f" lang="ko">${esc(f)}</p>` : ''}${ex ? `<p class="tl-wx">${esc(ex)}</p>` : ''}</li>`).join('')}</ul>`; }
      function vocTable(list) { return `<table class="tl-voc"><thead><tr><th lang="ko">한국어</th><th>${T('tl_myanmar')}</th><th></th></tr></thead><tbody>${list.map(([k, m, pos, f, ex]) => `<tr><td><b lang="ko">${esc(k)}</b>${pos ? ` <small>${esc(pos)}${POS[pos] ? ` · ${POS[pos]}` : ''}</small>` : ''}${f ? `<span class="tl-f" lang="ko">${esc(f)}</span>` : ''}</td><td>${esc(m)}${ex ? `<span class="tl-wx">${esc(ex)}</span>` : ''}</td><td><button type="button" class="tl-add" data-col="w" data-ko="${esc(k)}" data-my="${esc(m)}" data-src="${esc(src)}" data-url="${url}" aria-pressed="false" aria-label="${T('tl_add_word')}: ${esc(k)}">＋</button></td></tr>`).join('')}</tbody></table>`; }
      // 문법: 문장마다 꼴은 책에서 처음 나오는 이름만 설명을 펼쳐 두고, 다음부터는 이름·보기만 (누르면 설명)
      function gramList(list, fold) { return `<ul class="tl-gram">${list.map(g => { const first = !seenG.has(g.pt); seenG.add(g.pt); const head = `<span class="tl-pt" lang="ko">${ptMy(g.pt, esc)}</span>`, ex = g.ex ? `<p class="tl-ex">${esc(g.ex)}${say(g.ex.split(/[(—]/)[0].replace(/.*→/, '').trim())}</p>` : ''; return fold ? `<li><details${first ? ' open' : ''}><summary>${head}</summary><p>${esc(g.my)}</p></details>${ex}</li>` : `<li><p class="tl-pt" lang="ko">${ptMy(g.pt, esc)}</p><p>${esc(g.my)}</p>${ex}</li>`; }).join('')}</ul>`; }
      const perSent = !!(d && (d.sents || []).some(s => (s.vocab && s.vocab.length) || (s.grammar && s.grammar.length)));
      const vocab = d && d.vocab && d.vocab.length ? vocTable(d.vocab) : `<p class="muted">${T('tl_soon')}</p>`;
      const gram = d && d.grammar && d.grammar.length ? gramList(d.grammar) : `<p class="muted">${T('tl_soon')}</p>`;
      const nav = `<nav class="chnav" aria-label="${TB('tl_list')}">${i > 0 ? `<a href="/my/talk/${id}/${slug(i - 1)}/" rel="prev">‹ ${T('prev')}</a>` : '<span></span>'}<a href="${listUrl(u)}">${TB('tl_list')}</a>${i < all.length - 1 ? `<a href="/my/talk/${id}/${slug(i + 1)}/" rel="next">${T('next')} ›</a>` : '<span></span>'}</nav>`;
      pages[`my/talk/${id}/${slug(i)}/index.html`] = layout({ title: `${u.title ? UI.tl_title.my : MYD(n)} · ${x.par.title} · ${UI.learn_talk.my}`, cls: 'talk tl-page', lr: { k: `talk-${id}`, c: UI.learn_talk.my, t: x.par.title, ko: x.b.title, s: u.title ? UI.tl_title.my : `${MYD(n)} ${(UI[un && UI['tl_unit_' + un] ? 'tl_unit_' + un : 'tl_unit']).my}`, p: u.title ? '' : `${MYD(n)} / ${MYD(units.length)}` }, body: `<article class="wrap tl">
<p class="tl-crumb"><a href="/my/talk/">${T('learn_talk')}</a> › <a href="${listUrl(u)}">${esc(x.par.title)}</a></p>
<h1 class="ch-t">${u.title ? T('tl_title') : `<span class="chn">${MYD(n)}</span> ${TB('tl_unit')}`}</h1>
<section class="tl-whole"><div class="tl-wmy">${u.rows.map(r => `<p>${br(r[0])}</p>`).join('')}</div><div class="tl-wko" lang="ko">${u.rows.map(r => `<p>${br(r[1])}</p>`).join('')}</div>
${u.title ? '' : `<p class="muted small">${T('orig_page', '§').replace('§', esc(MYD(u.pg)))} · <span lang="ko">『${esc(x.b.title)}』</span></p>`}</section>
<h2>① ${T('tl_by_sent')}</h2>${d ? '' : `<p class="muted">${TB('tl_soon_nis')}</p>`}<ol class="tl-sents">${sentH}</ol>
${perSent ? '' : `<h2>② ${T('tl_vocab')}</h2>${vocab}
<h2>③ ${T('tl_grammar')}</h2>${gram}`}
${aiNote}
${licShort}
${nav}
</article>` });
    });
  }

  // 내 서재 — 문장 수집 · 단어장 (이 기기에 저장: localStorage dd-my-col-s · dd-my-col-w, my.js 가 그림)
  pages['my/mynotes/index.html'] = layout({ title: UI.my_notes.my, cls: 'mine', body: `<section class="hero"><div class="wrap"><h1>${T('my_notes')}</h1><p>${T('mn_desc')}</p></div></section>
<div class="wrap sec" id="myNotes" data-empty="${esc(UI.mn_empty.my)}" data-del="${esc(UI.mn_del.my)}" data-mempty="${esc(UI.mn_memo_empty.my)}" data-pg="${esc(UI.lec_memo_pg.my)}">
<div class="mn-tabs" role="tablist"><button type="button" role="tab" data-tab="r" aria-selected="true">${T('lr_tab')} <span class="mn-n" data-n="r"></span></button><button type="button" role="tab" data-tab="u" aria-selected="false">${T('mn_uls')} <span class="mn-n" data-n="u"></span></button><button type="button" role="tab" data-tab="b" aria-selected="false">${T('mn_bms')} <span class="mn-n" data-n="b"></span></button><button type="button" role="tab" data-tab="s" aria-selected="false">${T('mn_sents')} <span class="mn-n" data-n="s"></span></button><button type="button" role="tab" data-tab="w" aria-selected="false">${T('mn_words')} <span class="mn-n" data-n="w"></span></button><button type="button" role="tab" data-tab="m" aria-selected="false">${T('mn_memos')} <span class="mn-n" data-n="m"></span></button></div>
<div id="mnList" role="tabpanel"></div>
<p class="muted small my-sync" data-on="${esc(UI.mn_sync_on.my)}"><span class="my-sync-t">${T('mn_local')} ${T('mn_sync_login')} <a href="/my/account/">${T('mn_login')} →</a></span></p>
</div>` });
  // 로그인 · 회원 가입 — 한국어 도서관과 같은 회원(/api/account), 아이디·비밀번호 (운영자 요청 2026-12-17, my.js 가 그림)
  const AK = ['acct_id', 'acct_id_rule', 'acct_pw', 'acct_pw_rule', 'acct_pw2', 'acct_email', 'acct_do_login', 'acct_do_signup', 'acct_signup_note', 'acct_code_warn', 'acct_done_signup', 'acct_written', 'acct_copy', 'acct_copied', 'acct_find', 'acct_logged', 'acct_sync_now', 'acct_synced', 'acct_logout', 'acct_logged_out', 'acct_more_ko', 'acct_pw_mismatch', 'acct_err', 'err_login', 'err_taken', 'err_id', 'err_pw', 'err_email', 'err_locked', 'err_busy', 'login', 'my_notes'];
  const AU = Object.fromEntries(AK.map(k => [k, (UI[k] || {}).my || k]));
  pages['my/account/index.html'] = layout({ title: UI.acct_title.my, cls: 'mine', body: `<section class="hero"><div class="wrap"><h1>${T('acct_title')}</h1><p>${T('acct_desc')}</p></div></section>
<div class="wrap sec my-acct" id="myAcctRoot" data-ui="${esc(JSON.stringify(AU))}"><p class="muted">…</p></div>` });
  return pages;
}
