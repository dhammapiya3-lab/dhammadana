// 미얀마어 화면 '한국어 강의' (/my/lecture/) — 운영자 요청 2026-12-17
// 한국해운조합(KSA) 「외국인 선원들을 위한 초급 한국어」 미얀마어판 35과: 과마다 유튜브 영상 + 교재 쪽 넘겨 보기.
// 과 목록은 content/my-lecture.json (원본 페이지 그대로), 교재 쪽 그림은 public/my-lecture/<과>/NN.webp
// (tools/my_lecture_pages.py <과> <교재.pdf>) — 그림이 없는 과는 영상 + 교재 내려받기 링크만.
// 페이지 아래에 만든 곳·출처(원본 페이지·유튜브 채널) 안내.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');

export function lecturePages({ layout, T, UI, esc, MYD }) {
  const f = path.join(root, 'content/my-lecture.json');
  if (!fs.existsSync(f)) return {};
  const D = JSON.parse(fs.readFileSync(f, 'utf8'));
  const pages = {};
  const L = D.lessons;
  const nPages = no => { const d = path.join(root, 'public/my-lecture', String(no)); return fs.existsSync(d) ? fs.readdirSync(d).filter(x => /^\d+\.webp$/.test(x)).length : 0; };
  const areaOf = no => [...D.areas].reverse().find(a => no >= a.from);
  const ltn = no => T('lec_lesson', no);
  const credit = `<section class="lec-credit" aria-labelledby="lecCr"><h2 id="lecCr" class="sr">${T('lec_src')}</h2>
<p>${T('lec_note')}</p>
<dl><dt>${T('lec_made')}</dt><dd><a href="${esc(D.maker_url)}" rel="noopener" lang="ko">${esc(D.maker)} ↗</a></dd>
<dt>${T('lec_src')}</dt><dd><a href="${esc(D.source)}" rel="noopener"><span lang="ko">${esc(D.title)}</span> · ${T('lec_src_page')} ↗</a><br><a href="${esc(D.channel)}" rel="noopener">${T('lec_channel')} · KSA ↗</a></dd></dl>
<p class="muted small" lang="ko">만든 곳: ${esc(D.maker)} · 출처: ${esc(D.source)}</p></section>`;

  // 과 목록
  const groups = D.areas.map((a, i) => {
    const to = (D.areas[i + 1] || { from: 1e9 }).from;
    const items = L.filter(x => x.no >= a.from && x.no < to).map(x => `<li><a href="/my/lecture/${x.no}/"><span class="tn">${MYD(x.no)}</span><span class="tt" lang="ko">${esc(x.title)}</span>${nPages(x.no) ? `<span class="tk lec-has">▶ ${T('lec_video')} · ${T('lec_has_book')}</span>` : `<span class="tk">▶ ${T('lec_video')}</span>`}</a></li>`).join('');
    return `<h2>${T(a.key)} <small lang="ko">${esc(a.ko)}</small></h2><ol class="toc lec-list">${items}</ol>`;
  }).join('\n');
  pages['my/lecture/index.html'] = layout({ title: UI.ko_lecture.my, cls: 'lec-page', desc: UI.lec_desc.my, lrb: 'lecture', body: `<section class="hero"><div class="wrap"><h1>${T('ko_lecture')}</h1><p><span lang="ko">${esc(D.title)} (미얀마어판)</span></p><p>${T('lec_desc')}</p></div></section>
<div class="wrap lec-wrap">
${groups}
<section class="lec-zip" aria-labelledby="lecZipH"><h2 id="lecZipH">${T('lec_zip_head')}</h2>
<p class="muted">${T('lec_zip_note', (L.reduce((a, x) => a + (x.pdf_size || 0), 0) / 1048576).toFixed(1))}</p>
<p><button type="button" class="btn pri lec-zipbtn" id="lecZip" data-name="${esc(D.zip_name)}" data-files="${esc(JSON.stringify(L.filter(x => x.pdf).map(x => [x.pdf, x.pdf_name])))}" data-busy="${esc(UI.lec_zip_busy.my)}" data-done="${esc(UI.lec_zip_done.my)}" data-fail="${esc(UI.lec_zip_fail.my)}">⬇ ${T('lec_zip')}</button> <span id="lecZipMsg" class="muted" aria-live="polite"></span></p>
</section>
${credit}
</div>` });

  // 과마다
  L.forEach((x, i) => {
    const n = nPages(x.no), a = areaOf(x.no);
    const book = n ? `<div class="lec-book" id="lecBook" data-n="${n}" data-base="/my-lecture/${x.no}/" tabindex="-1">
<div class="lb-stage"><img id="lbImg" src="/my-lecture/${x.no}/01.webp" alt="${T('lec_book')} 1 / ${n}" width="1334" height="750" decoding="async"></div>
<div class="lb-bar"><button type="button" class="lb-btn" data-lb="-1" aria-label="${T('lec_prev')}">‹</button>
<span class="lb-n" aria-live="polite"><span id="lbCur">1</span> / ${n}</span>
<input type="range" id="lbRange" min="1" max="${n}" value="1" aria-label="${T('lec_book')}">
<button type="button" class="lb-btn" data-lb="1" aria-label="${T('lec_next')}">›</button></div>
<p class="muted small lb-keys">${T('lec_keys')}</p></div>` : `<div class="lec-book none"><p>${T('lec_book_soon')}</p></div>`;
    const nav = `<nav class="chnav" aria-label="${T('lesson_list')}">${i > 0 ? `<a href="/my/lecture/${L[i - 1].no}/" rel="prev">‹ ${T('prev_lesson')}</a>` : '<span></span>'}<a href="/my/lecture/">${T('lesson_list')}</a>${i < L.length - 1 ? `<a href="/my/lecture/${L[i + 1].no}/" rel="next">${T('next_lesson')} ›</a>` : '<span></span>'}</nav>`;
    pages[`my/lecture/${x.no}/index.html`] = layout({ title: `${UI.lec_lesson.my.replace('{n}', MYD(x.no))} ${x.title} · ${UI.ko_lecture.my}`, cls: 'lec-page lec-one', lr: { k: 'lecture', c: '', t: UI.ko_lecture.my, ko: '한국어 강의', s: `${UI.lec_lesson.my.replace('{n}', MYD(x.no))} ${x.title}`, p: `${MYD(x.no)} / ${MYD(L.length)}` }, body: `<div class="wrap lec-wrap lec-one">
<div class="lec-top"><p class="lec-crumb"><a href="/my/lecture/">${T('ko_lecture')}</a> › ${T(a.key)}</p>${n ? `<span class="lec-lay" role="group" aria-label="${T('lec_lay')}"><button type="button" data-lay="side" aria-pressed="true">▥ ${T('lec_side')}</button><button type="button" data-lay="stack" aria-pressed="false">▤ ${T('lec_stack')}</button></span>` : ''}</div>
<h1 class="lec-h"><span class="chn">${ltn(x.no)}</span> <span lang="ko">${esc(x.title)}</span></h1>
<div class="lec-grid${n ? '' : ' nobook'}">
<div class="lec-video"><h2 class="sr">${T('lec_video')}</h2><div class="lv-box"><iframe src="https://www.youtube-nocookie.com/embed/${esc(x.yt)}?rel=0" title="${esc(UI.ko_lecture.my)} ${MYD(x.no)} — ${esc(x.title)}" loading="lazy" allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share" referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe></div></div>
<div class="lec-bookcol"><h2 class="sr">${T('lec_book')}</h2>${book}</div>
</div>
<section class="lec-memo" id="lecMemo" aria-labelledby="lecMemoH" data-no="${x.no}" data-title="${esc(x.title)}" data-src="${esc(UI.ko_lecture.my + ' · ' + UI.lec_lesson.my.replace('{n}', MYD(x.no)) + ' ' + x.title)}" data-saved="${esc(UI.lec_memo_saved.my)}" data-pg="${esc(UI.lec_memo_pg.my)}" data-del="${esc(UI.mn_del.my)}" data-go="${esc(UI.lec_memo_go.my)}">
<h2 id="lecMemoH">✎ ${T('lec_memo')}</h2>
<textarea id="lecMemoT" rows="4" placeholder="${esc(UI.lec_memo_ph.my)}" aria-labelledby="lecMemoH"></textarea>
<div class="lm-bar">${n ? `<label class="lm-pg"><input type="checkbox" id="lecMemoPg" checked> ${T('lec_memo_with_pg')}</label>` : ''}<button type="button" class="btn pri" id="lecMemoSave">${T('lec_memo_save')}</button><span class="lm-msg muted small" id="lecMemoMsg" role="status"></span></div>
<h3 class="lm-h">${T('lec_memo_list')}</h3>
<div id="lecMemoList"></div>
<p class="muted small my-sync" data-on="${esc(UI.mn_sync_on.my)}"><span class="my-sync-t">${T('mn_local')} ${T('mn_sync_login')} <a href="/my/account/">${T('mn_login')}</a></span> · <a href="/my/mynotes/#m">${T('my_notes')} →</a></p>
</section>
<p class="btns lec-links"><a class="btn" href="https://youtu.be/${esc(x.yt)}" rel="noopener">${T('lec_watch_yt')} ↗</a>${x.pdf ? `<a class="btn" href="${esc(x.pdf)}" download="${esc(x.pdf_name)}">⬇ ${T('lec_pdf')}</a>` : `<a class="btn" href="${esc(x.file)}" rel="noopener">${T('lec_dl_book')} ↗</a>`}</p>
${nav}
${credit}
</div>` });
  });
  return pages;
}
