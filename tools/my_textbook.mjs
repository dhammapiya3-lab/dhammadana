// 미얀마어 화면 '한국어 교재' (/my/textbook/) — 운영자 요청 2026-12-17
// CC 라이선스 한국어 교재(영어 설명)를 미얀마어로 옮긴 것: 『Korean in One Bite』(셰필드대, CC BY-NC-SA 4.0)·
// 『Korean Through Folktales』(포틀랜드 주립대, CC BY-NC 4.0). 한국어 본문·예문은 원서 그대로, 영어 설명만 미얀마어로.
// 원고: tools/my_textbook/*.md (간단 표시) → tools/my_textbook/build.py → content/my-textbooks/<slug>.json (blocks)
// + public/my-textbook/<파일>(PDF·DOCX·TXT). 목록·출처는 content/my-textbook.json.
// 페이지: /my/textbook/ (교재 목록·내려받기) · /my/textbook/<slug>/<장 번호>/ (장마다 읽기, 0 = 앞부분)
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');

export function textbookPages({ layout, T, UI, esc, MYD, src = 'content/my-textbook.json' }) {
  let ANS = {}; try { ANS = JSON.parse(fs.readFileSync(path.join(root, 'content/my-textbook-answers.json'), 'utf8')); } catch (e) {}
  const EN = /^content\/en-/.test(src);
  const f = path.join(root, src);
  if (!fs.existsSync(f)) return {};
  const D = JSON.parse(fs.readFileSync(f, 'utf8'));
  const pages = {};
  // 글 안 꾸밈: **굵게** · *기울임* · 주소 링크 · 한글 묶음은 lang=ko (화면 낭독기가 한국어로 읽게)
  const ko = s => s.replace(/([가-힣ㄱ-ㅣ][가-힣ㄱ-ㅣ0-9 .,!?~·…()\-“”‘’'"/:;+=→_%]*[가-힣ㄱ-ㅣ.?!)”’]|[가-힣ㄱ-ㅣ])/g, '<span lang="ko">$1</span>');
  const inl = t => {
    const parts = String(t).split(/(https?:\/\/[^\s)]+)/);
    return parts.map((p, i) => i % 2 ? `<a href="${esc(p)}" rel="noopener">${esc(p)}</a>` :
      ko(esc(p)).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/(^|[^\w*])\*([^*]+?)\*(?![\w*])/g, '$1<i>$2</i>')
        // 빈칸(___ 셋 넘게) → 입력 칸 (운영자 요청 2026-12-19). 적은 답은 my.js 가 이 기기에 저장(dd-my-tb-ans)
        .replace(/\( {1,}\)/g, () => `(<input type="text" class="tb-blank tb-blank-s" size="4" autocomplete="off" autocapitalize="off" spellcheck="false" lang="ko">)`)
        .replace(/_{3,}/g, m => `<input type="text" class="tb-blank" size="${Math.min(40, Math.max(5, Math.round(m.length * .6)))}" autocomplete="off" autocapitalize="off" spellcheck="false" lang="ko">`)).join('');
  };
  // 영상·소리 그 자리에서 재생 (운영자 요청 2026-12-19): YouTube·SoundCloud 주소마다 '여기서 보기·듣기' 단추 —
  // 누르면 my.js 가 그 자리에 재생기(iframe)를 넣음(링크가 많아 처음부터 다 불러오지 않음). 바깥 사이트로 여는 링크도 함께.
  const SCID = (() => { try { return JSON.parse(fs.readFileSync(path.join(root, 'tools/my_textbook/sc_ids.json'), 'utf8')); } catch (e) { return {}; } })();
  const ytId = u => { let m = u.match(/youtu\.be\/([\w-]{11})/) || u.match(/[?&]v=([\w-]{11})/); return m ? m[1] : ''; };
  const mediaOf = u => {
    const id = ytId(u);
    if (id) return { k: 'yt', src: `https://www.youtube-nocookie.com/embed/${id}?rel=0&autoplay=1` };
    const sec = u.match(/\/(s-[A-Za-z0-9]+)$/);
    if (sec) { // 비공개 소리: 트랙 번호 + secret_token 으로만 재생기에 들어감 (sc_ids.json) — 번호가 없으면 링크만
      const tid = SCID[u]; if (!tid) { console.warn('사운드클라우드 비공개 주소의 트랙 번호 없음 — tools/my_textbook/sc_ids.json:', u); return null; }
      return { k: 'sc', src: `https://w.soundcloud.com/player/?url=${encodeURIComponent(`https://api.soundcloud.com/tracks/${tid}?secret_token=${sec[1]}`)}&color=%23b45309&auto_play=true&hide_related=true&show_comments=false&show_reposts=false&show_teaser=false&visual=false` };
    }
    if (/^https:\/\/soundcloud\.com\//.test(u)) return { k: 'sc', src: `https://w.soundcloud.com/player/?url=${encodeURIComponent(u)}&color=%23b45309&auto_play=true&hide_related=true&show_comments=false&show_reposts=false&show_teaser=false&visual=false` };
    return null;
  };
  const player = (u, lab) => {
    const m = mediaOf(u); if (!m) return '';
    const yt = m.k === 'yt';
    return `<div class="tb-media ${m.k}" data-src="${esc(m.src)}"${lab ? '' : ' data-bare="1"'}>${lab ? `<p class="tb-mlab">${lab}</p>` : ''}<p class="tb-mrow"><button type="button" class="btn pri tb-mbtn">${yt ? '▶ ' + T('tb_play_v') : '🔊 ' + T('tb_play_a')}</button> <a class="tb-mout" href="${esc(u)}" rel="noopener" target="_blank">${yt ? T('tb_open_yt') : T('tb_open_sc')} ↗</a></p><div class="tb-mbox"></div></div>`;
  };
  const mediaLine = d => { const m = String(d).match(/^(▶|🔊) ([^:]+): (https:\/\/\S+)$/); return m && mediaOf(m[3]) ? player(m[3], `${m[1]} ${inl(m[2])}`) : ''; };
  const mediaAfter = d => (String(d).match(/https?:\/\/[^\s)]+/g) || []).map(u => player(u, '')).join('');
  // 원서 그림(저자가 그린 연습 그림·대화 만화 — 운영자 요청 2026-12-19, tools/my_textbook/make_imgs.py)
  const imgWH = src => { try { const b = fs.readFileSync(path.join(root, 'public', src)); return b.readUInt32BE(0) === 0x89504e47 ? ` width="${b.readUInt32BE(16)}" height="${b.readUInt32BE(20)}"` : ''; } catch (e) { return ''; } };
  const sizeOf = p => { try { return fs.statSync(path.join(root, 'public', p)).size; } catch (e) { return 0; } };
  const mb = n => (n / 1048576).toFixed(1) + ' MB';

  // 고르기 문제 (운영자 요청 2026-12-19 '하나를 체크해서 고를 수 있게'): 듣고 동그라미·맞아요/틀려요·번호 고르기·종류가 다른 낱말·①~④ 자리·a/b/c 뜻 고르기
  //   묶음 열쇠 grp = '<장>-s<절>-<묶음>' (절 = 장 안 ## 순번, 묶음 = 그 절 안 고르기 무리 순번), 문항 순번 data-i — 정답은 content/my-textbook-answers.json [책][grp][i]
  const CHOICES = [];
  const choiceMap = (B, ci, bk) => {
    const at = new Map(), after = new Map(), skip = new Set();
    const ANSB = ANS[bk.slug] || {};
    let n = 0, ex = 0, run = false, idx = 0, h2t = '', instr = '', media = '', grp = '', G = null;
    const S = v => typeof v === 'string' ? v : '';
    const optRe = /^(\d)\) (.+?)(?= \d\) |$)/;
    const parseOpts = t => { const o = []; let m; t = t.trim(); while (t && (m = t.match(optRe))) { o.push(`${m[1]}) ${m[2]}`); t = t.slice(m[0].length).trim(); } return t ? null : o; };
    const start = () => { if (!run) { ex++; idx = 0; grp = `${ci}-s${n}-${ex}`; G = { book: bk.slug, title: bk.title_ko || bk.title || bk.slug, ch: ci, sec: h2t, instr, media, grp, items: [] }; CHOICES.push(G); } run = true; };
    const grpHtml = (no, opts, cls, q, dq) => {
      start(); const i = idx++; let a = (ANSB[grp] || [])[i] || '';
      if (EN && /[\u1000-\u109f]/.test(a)) a = a.split('|').map(v => { const m = v.match(/^(\d+\)|[a-e]\.|[①-④])/); return m && opts.find(o => o.startsWith(m[1])) || v; }).join('|'), ANSB[grp][i] = a; // 영어 교재: 미얀마어 보기로 적힌 정답을 같은 번호의 영어 보기로
      G.items.push({ i, no, q: q || dq || '', opts });
      return `<div class="tb-ch${cls ? ' ' + cls : ''}" role="radiogroup" aria-label="${esc(no)}" data-grp="${grp}" data-i="${i}"${a ? ` data-ans="${esc(a)}"` : ''}>${cls === 'tb-ch-v' || cls === 'tb-ch-pos' ? '' : `<span class="m">${esc(no)}</span>`}${q ? `<span class="q" lang="ko">${inl(q)}</span><span class="tb-opts">` : ''}${opts.map(o => `<button type="button" class="tb-opt" role="radio" aria-checked="false"${/[가-힣]/.test(o) ? ' lang="ko"' : ''}>${inl(o)}</button>`).join('')}${q ? '</span>' : ''}</div>`;
    };
    for (let bi = 0; bi < B.length; bi++) {
      const [k, d] = B[bi], t = S(d);
      if (k === 'h2') { n++; h2t = t; ex = 0; run = false; instr = ''; media = ''; continue; }
      if (k === 'h3') { run = false; continue; }
      if (k === 'li') { const u = S(d[1]).match(/https:\/\/(soundcloud\.com|youtu)\S+/); if (u && !run) media = u[0]; continue; }
      if (k !== 'p') { run = false; continue; }
      const u = t.match(/https:\/\/(soundcloud\.com|youtu)\S+/); if (u) { if (!run) media = u[0]; run = false; continue; }
      let m;
      // 맞아요 / 틀려요
      if ((m = t.match(/^(\d+)\. (.+?) — 맞아요 \/ 틀려요$/))) { at.set(bi, grpHtml(m[1] + '.', ['맞아요', '틀려요'], 'tb-tf', m[2])); continue; }
      // 듣고 동그라미(0과)·종류가 다른 낱말: '1) 이 / 아', '1) 자다 많다 없다 크다'
      if (/Listen and circle/.test(h2t) && /^\d+\) [가-힣]+( \/ | )[가-힣]+( [가-힣]+)*$/.test(t) || /စကားလုံးကို ဝိုင်း|Circle the word that/.test(instr) && /^\d+\) \S/.test(t) && /[가-힣]/.test(t) && !/[_(]/.test(t)) {
        m = t.match(/^(\d+)\) (.+)$/);
        at.set(bi, grpHtml(m[1] + ')', m[2].split(/ \/ /.test(m[2]) ? ' / ' : ' ')));
        continue;
      }
      // ①②③④ 자리 고르기
      if ((m = t.match(/^(\d+)\) (?=.*①)(?=.*②)(?=.*③)(?=.*④)/))) { after.set(bi, grpHtml(m[1] + ')', ['①', '②', '③', '④'], 'tb-ch-pos', '', t)); continue; }
      // 번호 문항 + 아래 li 보기 '1) … 2) …'
      if (/^\d+\. /.test(t)) {
        let j = bi + 1, opts = [], ok = true;
        while (j < B.length && B[j][0] === 'li') { const o = parseOpts(S(B[j][1][1])); if (!o) { ok = false; break; } opts.push(...o); j++; }
        if (ok && opts.length >= 3 && opts.length <= 5 && opts.every((o, x) => o.startsWith(`${x + 1}) `)) && !opts.some(o => /_{3,}|\(\s+\)/.test(o))) {
          after.set(bi, grpHtml(t.match(/^\d+\./)[0], opts, 'tb-ch-v', '', t));
          for (let x = bi + 1; x < j; x++) skip.add(x);
          bi = j - 1; continue;
        }
      }
      // a. b. c. 뜻 고르기 (Folktales 속담)
      if (/^\d+\) “/.test(t) && B[bi + 1] && B[bi + 1][0] === 'p' && /^a\. /.test(S(B[bi + 1][1]))) {
        let j = bi + 1; const opts = [];
        while (j < B.length && B[j][0] === 'p' && new RegExp('^' + 'abcde'[opts.length] + '\\. ').test(S(B[j][1]))) { opts.push(S(B[j][1])); j++; }
        after.set(bi, grpHtml(t.match(/^\d+\)/)[0], opts, 'tb-ch-v', '', t));
        for (let x = bi + 1; x < j; x++) skip.add(x);
        bi = j - 1; continue;
      }
      run = false; instr = t;
    }
    return { at, after, skip };
  };
  // 입력 칸·손글씨 칸 정답 (운영자 요청 2026-12-20 '타이핑으로 답을 넣는 문제도 정답 확인') — tools/my_textbook/blank_answers.py 가 만든
  //   ANS[책]._blanks[장] = {n, nc, g: [{b: {칸 순번: 답}, c: {손글씨 칸 순번: 답}, ex}]}. 칸 순번은 장 페이지 안 차례(입력 칸 / data-g 가 빈 손글씨 칸).
  //   칸 수(n·nc)가 다르면 원고가 바뀐 것이므로 그 장은 넣지 않고 알림. ex = 예시 답(맞고 틀림 없음), '∅' = 비워 두는 것이 정답.
  const blankAns = (h, slug, ci) => {
    const B = ((ANS[slug] || {})._blanks || {})[ci]; if (!B) return h;
    const RB = /<input (?:data-ans="[^"]*" data-grp="[^"]*" )?type="text" class="tb-blank/g, RC = /<div class="tb-tr" data-g=""/g;
    const nb = (h.match(RB) || []).length, nc = (h.match(RC) || []).length;
    if (nb !== B.n || nc !== (B.nc || 0)) { console.warn(`  ! 한국어 교재 ${slug} ${ci}장: 칸 수가 정답 자료와 다름(입력 ${nb}/${B.n}, 손글씨 ${nc}/${B.nc || 0}) — 이 장 칸 정답은 넣지 않음 (blank_answers.py 를 고칠 것)`); return h; }
    const mb = {}, mc = {};
    B.g.forEach((g, gi) => { const v = { g: `B${ci}-${gi}`, ex: !!g.ex }; for (const [i, a] of Object.entries(g.b || {})) mb[i] = { ...v, a }; for (const [i, a] of Object.entries(g.c || {})) mc[i] = { ...v, a }; });
    const at = o => ` data-ans="${esc(o.a)}" data-grp="${o.g}"${o.ex ? ' data-ex="1"' : ''}`;
    let ib = 0, ic = 0;
    return h.replace(RB, m => { const o = mb[ib++]; return o && !m.includes('data-ans') ? `<input${at(o)} type="text" class="tb-blank` : m; })
      .replace(/<div class="tb-tr" data-g=""( data-ans="[^"]*")?/g, (m, had) => { const o = mc[ic++]; return o && !had ? `<div class="tb-tr" data-g=""${at(o)}` : m; });
  };
  for (const bk of D.books) {
    const J = JSON.parse(fs.readFileSync(path.join(root, bk.data), 'utf8'));
    // 장 나누기: 첫 # 앞은 앞부분(0), # 마다 한 장
    const chs = [{ title: UI.tb_front.my, blocks: [] }];
    for (const b of J.blocks) {
      if (b[0] === 'h1') chs.push({ title: b[1], blocks: [] });
      else chs[chs.length - 1].blocks.push(b);
    }
    bk._chs = chs;
    // 소제목(##) 주소: 장 안 순번
    const heads = []; // [장, 순번, 제목, 단계]
    chs.forEach((c, ci) => { heads.push([ci, 0, c.title, 1]); let n = 0; c.blocks.forEach(b => { if (b[0] === 'h2') heads.push([ci, ++n, b[1], 2]); }); });
    const url = (ci, n) => `/my/textbook/${bk.slug}/${ci}/${n ? '#s' + n : ''}`;
    const render = (c, ci) => {
      const out = []; let ul = 0, n = 0;
      const close = () => { while (ul) { out.push('</ul>'); ul--; } };
      const CH = choiceMap(c.blocks, ci, bk);
      // 고르기 묶음 뒤 같은 절의 빈칸(예: 전화번호 ___)은 그 묶음 정답 줄의 뒤쪽 값으로 (운영자 요청 2026-12-19)
      let lastG = '', lastN = 0;
      const ansIn = h => { const L = lastG && (ANS[bk.slug] || {})[lastG]; if (!L || L.length <= lastN) return h; return h.replace(/<input type="text" class="tb-blank/g, m => { const a = L[lastN++]; return a ? `<input data-ans="${esc(a)}" data-grp="${lastG}" type="text" class="tb-blank` : m; }); };
      const seenG = h => { for (const m of h.matchAll(/data-grp="([^"]+)"/g)) { if (m[1] !== lastG) { lastG = m[1]; lastN = 0; } lastN++; } };
      c.blocks.forEach(([k, d], bi) => {
        if (CH.skip.has(bi)) return;
        if (CH.at.has(bi)) { close(); out.push(CH.at.get(bi)); seenG(CH.at.get(bi)); return; }
        if (k === 'h2') lastG = '';
        const o0 = out.length;
        if (k !== 'li') close();
        if (k === 'h2') out.push(`<h2 id="s${++n}">${inl(d)}</h2>`);
        else if (k === 'h3') out.push(`<h3>${inl(d)}</h3>`);
        else if (k === 'p' && /^\(\d+\)( ㅇ)+$/.test(d)) out.push(`<div class="tb-wr tb-wr-free"><span class="m" lang="ko">${esc(d)}</span><div class="tb-tr" data-g=""></div></div>`); // 0과 9: ㅇ 에 모음 더해 쓰기
        else if (k === 'p' && /^\d+\)$/.test(d)) out.push(`<p class="ex">${esc(d)} <input type="text" class="tb-blank tb-blank-l" autocomplete="off" autocapitalize="off" spellcheck="false" lang="ko"></p>`); // 번호만 있는 줄 = 문장 쓰기
        else if (k === 'p' && /(→|^\d+\) [^\s:]{1,8}:)$/.test(d)) out.push(`<p class="ex">${inl(d)} <input type="text" class="tb-blank tb-blank-l" autocomplete="off" autocapitalize="off" spellcheck="false" lang="ko"></p>`); // '… →'·'1) 과일:' 뒤 답 칸
        else if (k === 'p' && /^\d+\) *\( {3,}\)$/.test(d)) out.push(`<p class="ex">${esc(d.match(/^\d+\)/)[0])} <input type="text" class="tb-blank tb-blank-d" size="8" autocomplete="off" autocapitalize="off" spellcheck="false" lang="ko"></p>`); // 듣고 적기 칸 → 입력 칸 (운영자 요청 2026-12-20 — 정답 ✓·✗; 2026-12-19 에는 손글씨 칸이었음)
        else if (k === 'p') { const ml = mediaLine(d); out.push(ml || `<p${/^(예|A:|B:|\(\d+\)|\d+[.)])/.test(d) ? ' class="ex"' : ''}>${inl(d)}</p>${mediaAfter(d)}`); }
        else if (k === 'li') { const [lv, t] = d; while (ul < lv + 1) { out.push('<ul>'); ul++; } while (ul > lv + 1) { out.push('</ul>'); ul--; } out.push(`<li>${inl(t)}${mediaAfter(t)}</li>`); }
        else if (k === 'dlg') out.push(`<div class="tb-dlg"><span class="sp" lang="ko">${esc(d[0])}</span><span class="tx">${inl(d[1])}</span></div>`);
        else if (k === 'img') { const wh = imgWH(d[1]); out.push(`<figure class="tb-fig"><a href="${esc(d[1])}" target="_blank" rel="noopener"><img src="${esc(d[1])}" alt="${esc(d[0])}" loading="lazy"${wh}></a></figure>`); }
        else if (k === 'write') out.push(`<div class="tb-wr"><span class="m" lang="ko">${esc(d)}</span><div class="tb-tr" data-g="${esc(d)}"></div></div>`);
        else if (k === 'table') {
          // ✎ 칸: 머리 줄에 ✎ 가 있는 칸이 비어 있으면 바로 왼쪽 칸 글자를 흐리게 깔고 따라 그리기
          const wi = d[0].findIndex(x => /✎/.test(x));
          // 빈칸 채우기 표 (운영자 요청 2026-12-19): 그 밖의 빈 칸은 머리 칸이 짧으면(글자·낱말 칸) 손글씨 칸, 길면(문장 칸) 입력 칸.
          // 빼는 것: 낱말 상자의 마지막 줄 끝 빈칸, '[…]' 묶음 이름 줄, 설명 표(VCS+서)
          const S = v => String(v ?? '').trim();
          const last = d.length - 1, info = d[0].some(x => /VCS\+서/.test(S(x)));
          const bank = d.slice(1, last).every(r => r.every(S)) && d[0].every(S); // 빈칸이 마지막 줄에만 → 낱말 상자
          const trail = (ri, ci) => bank && ri === last && d[last].slice(ci).every(x => !S(x));
          const fill = (r, ri, ci) => ri > 0 && ci > 0 && !info && !S(r[ci]) && !trail(ri, ci) && !/^\[/.test(S(r[0])) && r.some(S) || (ri > 0 && ci > 0 && !info && !S(r[ci]) && !r.some(S) && d[0].some(S));
          // 음절 표 정답 (운영자 요청 2026-12-19 '정답 확인'): 왼쪽 칸 자음 + 머리 칸 모음 → 음절, 머리 칸이 받침 없는 음절이면 왼쪽 자음을 받침으로 — 한글 짜임으로 계산
          const CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ', JUNG = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ', JONG = ' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ';
          const ansOf = (ri, ci) => {
            const c = S(d[ri][0]), h = S(d[0][ci]);
            if (c.length !== 1 || h.length !== 1) return '';
            if (CHO.includes(c) && JUNG.includes(h)) return String.fromCharCode(0xAC00 + (CHO.indexOf(c) * 21 + JUNG.indexOf(h)) * 28);
            const k = h.charCodeAt(0) - 0xAC00;
            if (k >= 0 && k < 11172 && k % 28 === 0 && JONG.indexOf(c) > 0) return String.fromCharCode(0xAC00 + k + JONG.indexOf(c));
            return '';
          };
          const cell = (x, r, ri, ci) => {
            if (ri && ci === wi && wi > 0 && !S(x) && r[wi - 1]) return `<td class="tb-trc"><div class="tb-tr" data-g="${esc(S(r[wi - 1]))}"></div></td>`;
            if (wi < 0 && fill(r, ri, ci) || wi < 0 && ri > 0 && ci === 0 && !r.some(S) && d[0].some(S)) {
              const h = S(d[0][ci]);
              const an = ri > 0 && ci > 0 ? ansOf(ri, ci) : '';
              return h.length <= 6 && !(EN && h === 'Answer') ? `<td class="tb-trc sm"><div class="tb-tr" data-g=""${an ? ` data-ans="${an}"` : ''}></div></td>` : `<td><input type="text" class="tb-blank tb-blank-c" autocomplete="off" autocapitalize="off" spellcheck="false" lang="ko"></td>`;
            }
            return `<td>${inl(x)}</td>`;
          };
          out.push(`<div class="tb-tw"><table class="tb-t${wi > 0 ? ' tb-twr' : ''}">${d.map((r, ri) => '<tr>' + r.map((x, ci) => cell(x, r, ri, ci)).join('') + '</tr>').join('')}</table></div>`);
        }
        else if (k === 'toc') out.push(`<ol class="toc tb-toc">${heads.filter(h => h[0] > 0).map(h => `<li class="l${h[3]}"><a href="${url(h[0], h[1])}">${inl(h[2])}</a></li>`).join('')}</ol>`);
        else if (k === 'index') out.push(`<div class="tb-idx">${J.index.map(([a, b]) => `<p><b lang="ko">${esc(a)}</b> — ${inl(b)}</p>`).join('')}</div>`);
        for (let x = o0; x < out.length; x++) out[x] = ansIn(out[x]);
        if (CH.after.has(bi)) { close(); out.push(CH.after.get(bi)); seenG(CH.after.get(bi)); }
      });
      close();
      return out.join('\n');
    };
    const files = bk.files.map(x => `<a class="btn" href="${esc(x.url)}" download="${esc(x.name)}">⬇ ${esc(x.kind)} <small>(${mb(sizeOf(x.url))})</small></a>`).join('');
    bk._files = files;
    const credit = `<section class="lec-credit tb-credit" aria-labelledby="tbCr"><h2 id="tbCr" class="sr">${T('tb_src')}</h2>
<p>${T('tb_ai')}</p>
<dl><dt>${T('tb_orig')}</dt><dd>${inl(bk.orig)}</dd>
<dt>${T('tb_orig_license')}</dt><dd><a href="${esc(bk.orig_license_url || bk.license_url)}" rel="noopener">${esc(bk.orig_license || bk.license)} ↗</a></dd>
<dt>${T('tb_license')}</dt><dd><a href="${esc(bk.license_url)}" rel="noopener">${esc(bk.license)} ↗</a></dd>
<dt>${T('tb_src')}</dt><dd><a href="${esc(bk.source)}" rel="noopener">${esc(bk.source)} ↗</a></dd></dl>
<p class="muted small">${T('tb_changed')}</p></section>`;
    chs.forEach((c, ci) => {
      if (EN) { const L = CHOICES.length; choiceMap(c.blocks, ci, bk); CHOICES.length = L; } // 영어 보기로 정답을 먼저 바꿔 둠
      const nav = `<nav class="chnav" aria-label="${T('tb_toc')}">${ci > 0 ? `<a href="/my/textbook/${bk.slug}/${ci - 1}/" rel="prev">‹ ${T('prev_lesson')}</a>` : '<span></span>'}<a href="/my/textbook/#${bk.slug}">${T('tb_toc')}</a>${ci < chs.length - 1 ? `<a href="/my/textbook/${bk.slug}/${ci + 1}/" rel="next">${T('next_lesson')} ›</a>` : '<span></span>'}</nav>`;
      const opts = chs.map((x, i) => `<option value="/my/textbook/${bk.slug}/${i}/"${i === ci ? ' selected' : ''}>${esc(x.title.replace(/\*\*/g, ''))}</option>`).join('');
      const pv = ci > 0 ? `<a class="tb-step" href="/my/textbook/${bk.slug}/${ci - 1}/" rel="prev" aria-label="${T('prev_lesson')}">‹</a>` : '<span class="tb-step off" aria-hidden="true">‹</span>';
      const nx = ci < chs.length - 1 ? `<a class="tb-step" href="/my/textbook/${bk.slug}/${ci + 1}/" rel="next" aria-label="${T('next_lesson')}">›</a>` : '<span class="tb-step off" aria-hidden="true">›</span>';
      const sel = `<div class="tb-jump"><label for="tbSel${ci}" class="tb-jump-h"><span aria-hidden="true">📖</span> ${T('tb_toc')} <span class="tb-jump-n">${MYD(ci + 1)} / ${MYD(chs.length)}</span></label><div class="tb-jump-row">${pv}<select id="tbSel${ci}" onchange="location.href=this.value">${opts}</select>${nx}</div></div>`;
      pages[`my/textbook/${bk.slug}/${ci}/index.html`] = layout({ title: `${c.title.replace(/\*\*/g, '')} · ${bk.title}`, cls: 'tb-page', desc: bk.desc_my, lr: { k: `tb-${bk.slug}`, c: UI.ko_textbook.my, t: bk.title, ko: '', s: c.title.replace(/\*\*/g, ''), p: `${MYD(ci + 1)} / ${MYD(chs.length)}` }, body: `<div class="wrap tb-wrap">
<p class="lec-crumb"><a href="/my/textbook/">${T('ko_textbook')}</a> › <a href="/my/textbook/#${bk.slug}" lang="${bk.lang_title || 'en'}">${esc(bk.title)}</a></p>
${sel}
<h1 class="tb-h">${inl(c.title)}</h1>
<article class="tb-body" data-tr-hint="${esc(UI.tb_tr_hint.my)}" data-tr-clear="${esc(UI.tb_tr_clear.my)}" data-tr-lab="${esc(UI.tb_tr_lab.my)}" data-m-close="${esc(UI.tb_close_m.my)}" data-bl-lab="${esc(UI.tb_blank_lab.my)}" data-bl-hint="${esc(UI.tb_blank_hint.my)}" data-wm-lab="${esc(UI.tb_wm.my)}" data-wm-mix="${esc(UI.tb_wm_mix.my)}" data-wm-pen="${esc(UI.tb_wm_pen.my)}" data-wm-key="${esc(UI.tb_wm_key.my)}" data-qwm="${esc(UI.tb_qwm.my)}" data-qwm-pen="${esc(UI.tb_qwm_pen.my)}" data-qwm-key="${esc(UI.tb_qwm_key.my)}" data-ck="${esc(UI.tb_check.my)}" data-ck-hide="${esc(UI.tb_check_hide.my)}" data-ck-ans="${esc(UI.tb_check_ans.my)}" data-ck-score="${esc(UI.tb_check_score.my)}" data-ck-pen="${esc(UI.tb_check_pen.my)}"${ANS[bk.slug] ? ` data-ans="${esc(JSON.stringify(EN ? Object.fromEntries(Object.entries(ANS[bk.slug]).filter(([k]) => k.startsWith(ci + '-'))) : { ...ANS[bk.slug], _blanks: undefined }))}"` : ''} data-ck-ex="${esc(UI.tb_check_ex.my)}" data-ck-none="${esc(UI.tb_check_none.my)}">
${blankAns(render(c, ci), bk.slug, ci)}
</article>
${nav}
<p class="btns tb-files">${files}</p>
${credit}
</div>` });
    });
  }

  // 교재 목록
  const cards = D.books.map(bk => `<section class="tb-card" id="${bk.slug}" aria-labelledby="h-${bk.slug}">
<h2 id="h-${bk.slug}"><span lang="${bk.lang_title || 'en'}">${esc(bk.title)}</span></h2>
${bk.title_ko ? `<p class="tb-ko" lang="ko">${esc(bk.title_ko)}</p>` : ''}
${bk.title_my && bk.title_my !== bk.title ? `<p class="tb-sub">${inl(bk.title_my)}</p>` : ''}
<p class="muted">${inl(bk.by)}</p>
<p>${inl(bk.desc_my)}</p>
<p class="btns"><a class="btn pri" href="/my/textbook/${bk.slug}/0/">📖 ${T('tb_read')}</a>${bk._files}</p>
<details class="tb-chs"><summary>${T('tb_toc')} (${MYD(bk._chs.length)})</summary><ol class="toc">${bk._chs.map((c, i) => `<li><a href="/my/textbook/${bk.slug}/${i}/"><span class="tn">${MYD(i)}</span><span class="tt">${inl(c.title)}</span></a></li>`).join('')}</ol></details>
<p class="muted small">${T('tb_license')}: <a href="${esc(bk.license_url)}" rel="noopener">${esc(bk.license)}</a> · ${T('tb_src')}: <a href="${esc(bk.source)}" rel="noopener">${T('tb_orig_link')} ↗</a></p>
</section>`).join('\n');
  pages['my/textbook/index.html'] = layout({ title: UI.ko_textbook.my, cls: 'tb-page', desc: UI.tb_desc.my, lrb: 'tb-', body: `<section class="hero"><div class="wrap"><h1>${T('ko_textbook')}</h1><p>${T('tb_desc')}</p></div></section>
<div class="wrap tb-wrap">
<p class="tb-ai">${T('tb_ai')}</p>
${cards}
</div>` });
  if (process.env.TB_DUMP) { fs.mkdirSync(path.join(root, 'tools/out'), { recursive: true }); fs.writeFileSync(path.join(root, 'tools/out/my-textbook-choices.json'), JSON.stringify(CHOICES, null, 1)); }
  return pages;
}
