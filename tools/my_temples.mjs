// 미얀마어 화면 '한국의 미얀마 사원' (/my/temples/) — 운영자 요청 2026-12-17
// 자료 content/my-temples.json (지역별 절: 이름·스님·주소·가까운 역·전화·지도·온라인 모임·마지막 확인 날짜).
// 빈 칸은 '확인 중'. 종교 정보만 — 정치 활동은 적지 않음.
// 아래 '알려 주기' 칸: 새 절·틀린 정보를 보내면 functions/api/mytemple.js 가 비공개 창고(PAPER mytemple/)에 두고
// 운영자에게 메일 — 운영자가 /admin/mytemple/ 에서 확인한 뒤 이 자료 파일을 고쳐야 화면에 올라감.
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');

export function templePages({ layout, T, UI, esc, MYD }) {
  const f = path.join(root, 'content/my-temples.json');
  if (!fs.existsSync(f)) return {};
  const D = JSON.parse(fs.readFileSync(f, 'utf8'));
  const wait = `<span class="tp-wait">${T('t_checking')}</span>`;
  const myDate = d => { const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(d || ''); return m ? `${MYD(+m[1])}-${MYD(m[2])}-${MYD(m[3])}` : ''; };
  const tel = p => `<a href="tel:${esc(p.replace(/[^\d+]/g, ''))}">${esc(p)}</a>`;
  const card = t => {
    const rows = [];
    rows.push([T(t.monk_role === 'teacher' ? 't_teacher' : 't_monk'), t.monk_my ? `${esc(t.monk_my)}${t.monk_ko ? ` <small class="muted" lang="ko">${esc(t.monk_ko)}</small>` : ''}` : t.monk_ko ? `<span lang="ko">${esc(t.monk_ko)}</span>` : wait]);
    rows.push([T('t_addr'), t.addr ? `<span lang="ko" class="tp-addr">${esc(t.addr)}</span> <button type="button" class="tp-copy" data-copy="${esc(t.addr)}">${T('t_copy')}</button>` : wait]);
    if (t.station) rows.push([T('t_station'), `${t.station_my ? esc(t.station_my) + ' · ' : ''}<span lang="ko">${esc(t.station)}</span>`]);
    rows.push([T('t_phone'), t.phone && t.phone.length ? t.phone.map(tel).join(' · ') + (t.phone_note_ko ? ` <small class="muted" lang="ko">(${esc(t.phone_note_ko)})</small>` : '') : wait]);
    // 법회 날 칸은 보이지 않음 (운영자 요청 2026-12-20 — 자료 service_* 는 남겨 둠)
    if (0) rows.push([T('t_service'), t.service_my || t.service_ko ? `${esc(t.service_my || '')}${t.service_ko ? ` <small class="muted" lang="ko">${esc(t.service_ko)}</small>` : ''}` : wait]);
    if (t.addr) {
      const q = encodeURIComponent(t.map_q || t.addr.replace(/\s*\(.*?\)\s*/g, ' ').replace(/,\s*\S+층.*$/, '').replace(/\s+\d+층.*$/, '').trim());
      rows.push([T('t_map'), `<a href="https://map.naver.com/p/search/${q}" rel="noopener">${T('t_map_naver')} ↗</a> · <a href="https://www.google.com/maps/search/?api=1&amp;query=${q}" rel="noopener">${T('t_map_google')} ↗</a>`]);
    }
    if (t.online && t.online.length) rows.push([T('t_online'), t.online.map(o => `<a href="${esc(o.url)}" rel="noopener">${esc(o.label)} ↗</a>`).join(' · ')]);
    if (t.note_ko || t.note_my) rows.push([T('t_note'), [t.note_my ? esc(t.note_my) : '', t.note_ko ? `<span lang="ko">${esc(t.note_ko)}</span>` : ''].filter(Boolean).join('<br>')]);
    const chk = myDate(t.checked);
    return `<li class="tp" id="t-${esc(t.id)}"><h3>${t.name_my ? `${esc(t.name_my)} <small lang="ko">${esc(t.name_ko)}</small>` : `<span lang="ko">${esc(t.name_ko)}</span>`}</h3>
<dl>${rows.map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('')}</dl>
<p class="tp-foot"><span class="tp-chk${chk ? '' : ' no'}">${T('t_checked')}: ${chk || T('t_checking')}</span> <a class="tp-fix" href="#report" data-temple="${esc(t.name_ko)}">${T('t_fix')}</a></p></li>`;
  };
  const regs = D.regions.map(r => ({ r, l: D.temples.filter(t => t.region === r.id && !t.hidden) })).filter(x => x.l.length);
  const jump = `<nav class="tp-jump" aria-label="${T('t_regions')}">${regs.map(({ r, l }) => `<a href="#r-${r.id}">${esc(r.my)} <small lang="ko">${esc(r.ko)}</small> <span class="muted">(${MYD(l.length)})</span></a>`).join('')}</nav>`;
  const secs = regs.map(({ r, l }) => `<section class="tp-reg" id="r-${r.id}" aria-labelledby="rh-${r.id}"><h2 id="rh-${r.id}">${esc(r.my)} <small lang="ko">${esc(r.ko)}</small></h2>
<ul class="tp-list">${l.map(card).join('\n')}</ul></section>`).join('\n');
  const report = `<section class="tp-report" id="report" aria-labelledby="repH"><h2 id="repH">${T('r_head')}</h2>
<p>${T('r_desc')}</p>
<p class="muted small">${T('r_politics')}</p>
<form id="tpForm" novalidate data-msg="${esc(JSON.stringify({ ok: UI.r_ok.my, err: UI.r_err.my, empty: UI.r_empty.my, slow: UI.r_slow.my, many: UI.r_many.my, busy: UI.r_busy.my }))}">
<fieldset><legend>${T('r_kind')}</legend>
<label><input type="radio" name="kind" value="new" checked> ${T('r_kind_new')}</label>
<label><input type="radio" name="kind" value="fix"> ${T('r_kind_fix')}</label></fieldset>
<label class="fl">${T('r_temple')}<input type="text" name="temple" maxlength="120" autocomplete="off"></label>
<label class="fl">${T('r_body')}<textarea name="body" rows="6" maxlength="2000" required></textarea></label>
<label class="fl">${T('r_contact')}<input type="text" name="contact" maxlength="120" autocomplete="off"><small class="muted">${T('r_contact_note')}</small></label>
<input type="text" name="website" tabindex="-1" autocomplete="off" class="hp" aria-hidden="true">
<p><button type="submit" class="btn pri">${T('r_send')}</button> <span id="tpMsg" role="status" aria-live="polite"></span></p>
</form></section>`;
  const n = D.temples.filter(t => !t.hidden).length;
  return {
    'my/temples/index.html': layout({ title: UI.temples.my, cls: 'tp-page', desc: UI.t_desc.my, body: `<section class="hero"><div class="wrap"><h1>${T('temples')}</h1><p><span lang="ko">한국의 미얀마 사원</span></p><p>${T('t_desc')}</p></div></section>
<div class="wrap tp-wrap">
<p class="tp-warn">${T('t_note_call')}</p>
<p class="muted">${T('t_count', n)}</p>
${jump}
${secs}
${report}
</div>` })
  };
}
