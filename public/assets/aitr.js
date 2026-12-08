// AI 번역 도우미 (운영자 요청, 2026-12-05) — 원서 대조 읽기 화면에서 원문(영어·빠알리어·미얀마어 등)을 고르면
// 글 고르기 창의 '🌐 AI 번역'·'📖 문법 분석과 함께 번역'으로 이 창을 엶. app.js 가 처음 누를 때만 이 파일을 받음.
// - 용어집: 운영자의 빠알리 용어집 저장소(dhammapiya3-lab/pali-glossary)의 출판사 번역어(data/concepts-index.json —
//   매일 새벽 Google Drive 원본에서 저절로 갱신)를 받아, 고른 글의 빠알리 낱말과 맞는 것을 AI 에게 함께 줌.
// - 문법 분석: 빠알리 낱말은 DPD(Digital Pāḷi Dictionary, CC BY-NC 4.0)를 tipitakapali.org 공개 API 로 찾아 함께 줌.
// - AI: 이 기기에 개인 Gemini 열쇠가 있으면 Google 로 바로, 없으면 사이트 서버(/api/ai, 운영자 열쇠)로.
(function () {
  const V = "20261208b";
  const GLOSS = 'https://raw.githubusercontent.com/dhammapiya3-lab/pali-glossary/main/data/concepts-index.json';
  const DPD = w => `https://api.tipitakapali.org/api/dict/lookup?w=${encodeURIComponent(w)}&dict=dpd&d=yes`;
  const KEY = 'dd-ai-key';
  // 붙여 넣은 열쇠의 빈칸·따옴표·보이지 않는 글자·전각 글자를 정리 (2026-12-05 — 열쇠를 넣어도 '사이트에 AI 열쇠가 아직 설정되지 않았습니다'가 나오던 것)
  const keyClean = v => String(v || '').normalize('NFKC').replace(/[\s"'`‘’“”\u200b-\u200f\u2060\ufeff]/g, '');
  const keyGet = () => keyClean(localStorage.getItem(KEY));
  const $ = (s, el = document) => el.querySelector(s);
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const fold = s => String(s).normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();
  const DIA = /[āīūṃṁṅñṭḍṇḷĀĪŪṂṀṄÑṬḌṆḶ]/;
  let P = null;   // aiprompt.js
  const prompt = () => P || (P = import('/assets/aiprompt.js?v=' + V));

  // ── 용어집 ──
  let G = null;
  const ENDS = ['asmiṃ', 'amhā', 'ānaṃ', 'assa', 'āya', 'ehi', 'esu', 'ena', 'āni', 'ato', 'āti', 'anti', 'ati', 'aṃ', 'ā', 'o', 'e', 'i', 'ī', 'u', 'ū', 'a', 'ṃ'].map(fold).sort((a, b) => b.length - a.length);
  const stem = f => { for (const e of ENDS) if (f.length - e.length >= 3 && f.endsWith(e)) return f.slice(0, -e.length); return f; };
  function gloss() {
    if (G) return G;
    G = fetch(GLOSS).then(r => r.ok ? r.json() : null).then(j => {
      const ex = new Map(), st = new Map(), put = (m, k, e) => { if (!m.has(k)) m.set(k, []); m.get(k).push(e); };
      for (const e of (j && j.terms) || []) {
        const tr = String(e.tr || '').split(' · ').filter(x => !/:\s*(미수록|만들어지지 않음)\s*$/.test(x)).join(' · ');
        if (!tr) continue;
        const it = { t: e.t, tr: tr.replace(/\s*[(（][\u3400-\u9FFF\uF900-\uFAFF·,\s]+[)）]/g, '').replace(/[\u3400-\u9FFF\uF900-\uFAFF]+/g, '') }, f = fold(e.t).replace(/\s+/g, '');
        put(ex, f, it); put(st, stem(f), it);
      }
      return { ex, st };
    }).catch(() => null);
    return G;
  }
  const words = t => [...new Set((String(t).match(/\p{Script=Latin}+/gu) || []).filter(w => w.length >= 4))];
  async function glossFor(text, lang) {
    if (!words(text).length) return '';   // 로마자 낱말이 없으면(미얀마어 등) 용어집을 기다리지 않음
    const g = await Promise.race([gloss(), new Promise(z => setTimeout(() => z(null), 1500))]); if (!g) return '';   // 느린 인터넷이면 1.5초만 기다림
    const out = [], seen = new Set(), add = l => (l || []).forEach(e => { if (!seen.has(e.t) && out.length < 30) { seen.add(e.t); out.push(`${e.t} — ${e.tr}`); } });
    for (const w of words(text)) {
      const f = fold(w);
      add(g.ex.get(f));
      if (lang === 'pi' || DIA.test(w)) add(g.st.get(stem(f)));   // 영어 낱말은 끝을 떼어 비교하지 않음 (엉뚱한 낱말과 맞지 않게)
    }
    return out.join('\n');
  }

  // ── 미얀마 문자 빠알리 (2026-12-05 '미얀마 빨리어 표기도 정확하게 음역해줘'): DPD 낱말 목록으로 빠알리 낱말을 찾아 로마자로 → 음역 표·바로잡기 ──
  let LEXP = null;
  const lex = () => LEXP || (LEXP = fetch('/data/pali-words.txt').then(r => r.ok ? r.text() : '').then(t => new Set(t.split('\n').filter(l => l && l[0] !== '#'))).catch(() => (LEXP = null, new Set())));
  async function myWords(text) {
    if (!/[\u1000-\u109F]/.test(text)) return [];
    const d = await Promise.race([lex(), new Promise(z => setTimeout(() => z(null), 4000))]); if (!d) return [];
    const p = await prompt(); return p.myPali ? p.myPali(text, d) : [];
  }

  // ── DPD 사전 (문법 분석) ──
  const isPali = (text, lang) => lang === 'pi' || (!lang || lang === 'en') && words(text).filter(w => DIA.test(w)).length >= Math.max(2, words(text).length * 0.25);
  async function dpdFor(text, lang) {
    const ws = words(text).filter(w => lang === 'pi' || isPali(text, lang) || DIA.test(w)).slice(0, 10);
    if (!ws.length) return '';
    const one = async w => {
      const ac = new AbortController(), to = setTimeout(() => ac.abort(), 5000);
      try {
        const j = await (await fetch(DPD(w.toLowerCase()), { signal: ac.signal })).json();
        const es = (j.dpd || []).slice().sort((a, b) => (b.isExact ? 1 : 0) - (a.isExact ? 1 : 0)).slice(0, 2);
        const txt = es.map(e => { const d = new DOMParser().parseFromString(e.html || '', 'text/html'); d.querySelectorAll('table,script,style,button').forEach(x => x.remove()); return d.body.textContent.replace(/\s+/g, ' ').trim().slice(0, 700); }).filter(Boolean).join(' / ');
        return txt ? `${w}: ${txt}` : '';
      } catch (e) { return ''; } finally { clearTimeout(to); }
    };
    return (await Promise.all(ws.map(one))).filter(Boolean).join('\n');
  }

  // ── AI 부르기 ──
  // 글이 나오는 대로 onText(지금까지 글)로 그림 (운영자 요청, 2026-12-05 '너무 느림')
  async function call(q, onText, skipKey) {
    // 개인 열쇠도 사이트 서버를 거쳐 보냄(x-user-key — 서버는 저장하지 않음): 휴대폰에서 Google 로 바로 부르면
    // 'Failed to fetch'가 나는 일이 있었음 (운영자 알림, 2026-12-05). 연결이 끊기면 한 번 더 해 봄.
    // 저장된 개인 열쇠가 모양이 틀리거나 Google 이 맞지 않다고 하면 오류를 내지 않고 사이트(운영자) 열쇠로 다시 번역하고
    // 결과 아래에 알림만 보임 (운영자 요청, 2026-12-05).
    let key = skipKey ? '' : keyGet(), bad = !!skipKey;
    const p = await prompt();
    if (key && !/^[\x21-\x7e]{20,200}$/.test(key)) { key = ''; bad = true; }
    // Google 이 한 번 '맞지 않다'고 한 열쇠는 이 창에서 다시 보내지 않음 — 번역할 때마다 틀린 열쇠로 먼저 물었다가 다시 보내느라 늦던 것 (2026-12-07)
    const kh = key ? key.length + ':' + key.slice(-4) : ''; if (key && sessionStorage.getItem('dd-ai-keybad') === kh) { key = ''; bad = true; }
    const h = { 'content-type': 'application/json' }; if (key) h['x-user-key'] = key;
    let r;
    for (let i = 0; ; i++) {
      // dhammadana.kr 은 한국에서 홍콩(HKG) Cloudflare 로 이어져 Google 이 Gemini 를 막음 — dhammadana.pages.dev 는 서울(ICN)로 이어지므로
      // 그 주소의 같은 서버로 보냄(같은 사이트 코드·같은 비밀 변수). 그쪽이 안 되면 두 번째는 이 주소로 (2026-12-05).
      const url = (i === 0 && location.hostname.endsWith('dhammadana.kr')) ? 'https://dhammadana.pages.dev/api/ai' : '/api/ai';
      try { r = await fetch(url, { method: 'POST', headers: h, body: JSON.stringify(q) }); r._th = performance.now(); break; }
      catch (e) { if (i) { const x = new Error('인터넷 연결이 끊겼습니다. 잠시 뒤 ‘다시’를 눌러 주세요.'); x.code = 'net'; throw x; } await new Promise(z => setTimeout(z, 800)); }
    }
    if (r.ok && /event-stream/.test(r.headers.get('content-type') || '')) {
      const fx = x => p.fixPali(p.fixSrc(p.noHanja(x)), q.text, q.lang, q.pali);   // 빠알리 음역은 규칙표대로 바로잡음 (2026-12-05)
      let t; try { t = fx(await p.readSSE(r, x => onText(fx(x)))); } catch (e) { throw new Error(/network|fetch/i.test(e.message) ? '번역을 받는 중에 연결이 끊겼습니다. ‘다시’를 눌러 주세요.' : e.message); }
      if (!t) throw new Error('AI 가 답을 내지 못했습니다. 다시 해 보세요.');
      return { text: t, model: r.headers.get('x-ai-model') || '', fb: r.headers.get('x-ai-fallback') || '', think: r.headers.get('x-ai-think') || '', cache: r.headers.get('x-ai-cache') || '', ok: r.headers.get('x-ai-ok') || '', ck: r.headers.get('x-ai-ck') || '', url: r.url, own: key ? 1 : 0, keyBad: bad, th: r._th };
    }
    const j = await r.json().catch(() => ({ err: 'net', msg: `연결 오류 (${r.status})` }));
    if (key && j.err === 'badkey') { try { sessionStorage.setItem('dd-ai-keybad', kh); } catch (e) {} return call(q, onText, true); }
    const e = new Error(j.msg || '연결 오류'); e.code = j.err; throw e;
  }

  // ── 결과 글 꾸미기 (### 제목, - 목록, **굵게**) ──
  const inl = s => esc(s).replace(/\*\*([^*]+)\*\*/g, '<b>$1</b>');
  function md(t) {
    let h = '', ul = false;
    for (const ln of String(t).split('\n')) {
      const li = /^\s*[-*•]\s+(.*)/.exec(ln);
      if (li) { if (!ul) { h += '<ul>'; ul = true; } h += `<li>${inl(li[1])}</li>`; continue; }
      if (ul) { h += '</ul>'; ul = false; }
      const hd = /^#{1,6}\s+(.*)/.exec(ln);
      if (hd) h += `<h4>${inl(hd[1])}</h4>`; else if (ln.trim()) h += `<p>${inl(ln)}</p>`;
    }
    return h + (ul ? '</ul>' : '');
  }

  // ── 창 ──
  let box = null, last = null;
  function panel() {
    if (box) return box;
    box = document.createElement('section'); box.id = 'aiPanel'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-labelledby', 'aiH');
    box.innerHTML = `<div class="ai-h"><h3 id="aiH" tabindex="-1">🌐 AI 번역 도우미</h3><button type="button" class="ai-x" aria-label="닫기">✕</button></div>
<details class="ai-src"><summary>고른 원문</summary><p lang=""></p></details>
<div class="ai-out" aria-live="polite"></div>
<div class="ai-bar"><button type="button" data-a="copy">복사</button><button type="button" data-a="again">다시</button><button type="button" data-a="mode"></button><button type="button" data-a="key">⚙ 내 열쇠</button></div>
<div class="ai-key" hidden>
 <p>개인 Gemini 열쇠를 넣으면 사이트 사용량 한도와 상관없이 쓸 수 있습니다. 열쇠는 <b>이 기기에만</b> 저장되고, 번역할 때 사이트 서버를 거쳐 Google 로 보내집니다(서버에는 남기지 않음).</p>
 <ol><li><a href="https://aistudio.google.com/apikey" target="_blank" rel="noopener">Google AI Studio 열쇠 만들기 ↗</a>에 구글 계정으로 들어갑니다.</li><li>'API 키 만들기(Create API key)'를 누르고 나온 긴 글자를 복사합니다.</li><li>아래 칸에 붙여 넣고 '저장'을 누릅니다. (무료로 쓸 수 있습니다)</li></ol>
 <label>Gemini 열쇠 <input type="password" autocomplete="off" spellcheck="false" placeholder="AIza…"></label>
 <p class="ai-kwarn" role="alert" hidden>열쇠 모양이 아닙니다. Google AI Studio 에서 복사한 <b>AIza…</b> 로 시작하는 긴 글자를 그대로 붙여 넣어 주세요.</p><div class="ai-kb"><button type="button" data-a="ksave">저장</button><button type="button" data-a="kdel">이 기기에서 지우기</button></div>
</div>
<p class="ai-cr"><span class="ai-crw">AI</span> 번역은 틀릴 수 있으니 참고로만 쓰세요. 참고 자료: 빠알리 용어집 출판사 번역어, DPD(Digital Pāḷi Dictionary, CC BY-NC 4.0 · tipitakapali.org).</p>`;
    document.body.appendChild(box);
    $('.ai-x', box).onclick = close;
    // 열쇠 칸에서 Enter 를 누르거나 칸을 떠나도 저장 — '저장'을 누르지 않고 '다시'를 눌러 열쇠 없이 보내던 것 (2026-12-05)
    const ki = $('.ai-key input', box);
    ki.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); $('[data-a="ksave"]', box).click(); } });
    ki.addEventListener('input', () => { $('.ai-kwarn', box).hidden = true; });
    ki.addEventListener('change', () => { const v = keyClean(ki.value); if (v && v !== keyGet() && keyPut(v)) toast('열쇠를 이 기기에 저장했습니다'); });
    box.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); close(); } });
    box.addEventListener('click', e => {
      const a = e.target.closest('[data-a]'); if (!a) return;
      const k = a.dataset.a;
      if (k === 'copy') { const t = $('.ai-out', box).innerText.trim(); if (t) navigator.clipboard.writeText(t).then(() => toast('번역을 복사했습니다'), () => {}); }
      else if (k === 'fbg') fbSend('good');
      else if (k === 'fbb') { const n = $('.ai-fbn', box); n.hidden = false; $('textarea', n).focus(); }
      else if (k === 'fbsend') fbSend('bad');
      else if (k === 'again' && last) run({ ...last, fresh: 1 });   // '다시'는 저장된 번역을 쓰지 않고 새로 번역해 덮어씀 (2026-12-07)
      else if (k === 'mode' && last) run({ ...last, mode: last.mode === 'gr' ? 'tr' : 'gr', fresh: 0 });
      else if (k === 'key') { const kb = $('.ai-key', box); kb.hidden = !kb.hidden; if (!kb.hidden) { $('input', kb).value = keyGet(); $('.ai-kwarn', box).hidden = !(keyGet() && !keyShape(keyGet())); $('input', kb).focus(); } }
      else if (k === 'ksave') { const v = keyClean($('.ai-key input', box).value); if (v && keyPut(v)) { toast('열쇠를 이 기기에 저장했습니다'); $('.ai-key', box).hidden = true; if (last) run(last); } }
      else if (k === 'kdel') { localStorage.removeItem(KEY); $('.ai-key input', box).value = ''; $('.ai-kwarn', box).hidden = true; toast('이 기기에서 열쇠를 지웠습니다'); keyLab(); }
    });
    return box;
  }
  // 번역한 AI 이름 — 모델 이름(x-ai-model)을 읽기 쉬운 이름으로 (운영자 요청, 2026-12-05)
  function aiName(m, fb) {
    m = String(m || '');
    let n;
    if (/nemotron/i.test(m)) { const s = /ultra/i.test(m) ? ' Ultra' : /super/i.test(m) ? ' Super' : /lightning/i.test(m) ? ' Lightning' : /nano/i.test(m) ? ' Nano' : ''; n = 'NVIDIA Nemotron' + s + ' (OpenRouter 무료)'; }
    else if (/^openrouter\//i.test(m)) n = 'OpenRouter 무료 AI';
    else if (/gemini/i.test(m)) { const v = (m.match(/gemini-(\d+(?:\.\d+)?)/i) || [])[1]; n = 'Google Gemini' + (v ? ' ' + v : '') + (/lite/i.test(m) ? ' Flash-Lite' : /flash/i.test(m) ? ' Flash' : /pro/i.test(m) ? ' Pro' : ''); }
    else n = m || 'AI';
    return n + (fb ? ' — 예비 모델' : '');
  }
  // 열쇠 모양(글자 20~200자, 빈칸·한글 없음)이 아니면 저장하지 않고 칸 아래에 알림 — 엉뚱한 글자가 저장된 채 '(사용 중)'으로 보이던 것 (2026-12-07 시험)
  // Google 이 맞지 않다고 한 열쇠는 단추에 '(맞지 않음)'
  const keyShape = v => /^[\x21-\x7e]{20,200}$/.test(v);
  const keyBadNow = () => { const k = keyGet(); if (!k) return false; if (!keyShape(k)) return true; try { return sessionStorage.getItem('dd-ai-keybad') === k.length + ':' + k.slice(-4); } catch (e) { return false; } };
  function keyPut(v) {
    const w = $('.ai-kwarn', box);
    if (!keyShape(v)) { w.hidden = false; toast('열쇠 모양이 아닙니다'); return false; }
    w.hidden = true; localStorage.setItem(KEY, v); try { sessionStorage.removeItem('dd-ai-keybad'); } catch (e) {} keyLab(); return true;
  }
  const keyLab = () => { $('[data-a="key"]', box).textContent = !keyGet() ? '⚙ 내 열쇠' : keyBadNow() ? '⚙ 내 열쇠 (맞지 않음)' : '⚙ 내 열쇠 (사용 중)'; };
  const toast = m => (window.ddToast ? window.ddToast(m) : null);
  function close() { if (box) box.classList.remove('show'); if (box && box._back && box._back.focus) box._back.focus(); }

  // ── 번역 의견 단추 (운영자 요청, 2026-12-07): 의견은 신호로만 — 서버가 '이상해요'가 두 번 모이면 저장본을 쉬게 하고 운영자가 /admin/ai/ 에서 정함 ──
  let fbR = null;
  const fbDone = ck => { try { return (JSON.parse(localStorage.getItem('dd-ai-fb') || '{}'))[ck]; } catch (e) { return ''; } };
  function fbHtml(r) {
    fbR = r; if (!r.ck) return '';
    const d = fbDone(r.ck);
    if (d) return `<p class="ai-fb">${d === 'g' ? '👍 ‘번역이 좋아요’를 보내 주셨습니다.' : '👎 ‘번역이 이상해요’를 보내 주셨습니다.'} 고맙습니다.</p>`;
    return `<div class="ai-fb"><span>이 번역은 어떤가요?</span> <button type="button" data-a="fbg">👍 번역이 좋아요</button> <button type="button" data-a="fbb">👎 번역이 이상해요</button>
<div class="ai-fbn" hidden><label>어디가 이상한가요? (적지 않아도 됩니다) <textarea rows="2" maxlength="300"></textarea></label><button type="button" data-a="fbsend">보내기</button></div></div>`;
  }
  async function fbSend(kind) {
    const r = fbR; if (!r || !r.ck || !last) return;
    const note = kind === 'bad' ? $('.ai-fbn textarea', box).value : '';
    const url = /pages\.dev/.test(r.url || '') ? 'https://dhammadana.pages.dev/api/ai' : '/api/ai';
    try {
      const x = await (await fetch(url, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ fb: kind, ck: r.ck, note, src: last.text, t: r.text, m: r.model }) })).json();
      if (!x.ok) throw 0;
      try { const o = JSON.parse(localStorage.getItem('dd-ai-fb') || '{}'); o[r.ck] = kind === 'good' ? 'g' : 'b'; localStorage.setItem('dd-ai-fb', JSON.stringify(o)); } catch (e) {}
      const el = $('.ai-fb', box); if (el) el.outerHTML = fbHtml(r);
      toast(kind === 'good' ? '의견을 보냈습니다. 고맙습니다' : '의견을 보냈습니다. 운영자가 살펴보겠습니다');
    } catch (e) { toast('의견을 보내지 못했습니다. 잠시 뒤 다시 해 주세요'); }
  }

  async function run(q) {
    last = q; panel(); keyLab();
    const t0 = performance.now();
    const out = $('.ai-out', box), src = $('.ai-src p', box);
    src.textContent = q.text; src.lang = q.lang || '';
    $('[data-a="mode"]', box).textContent = q.mode === 'gr' ? '번역만 보기' : '📖 문법 분석과 함께';
    out.innerHTML = `<p class="ai-wait">${q.mode === 'gr' ? '용어집·사전을 찾고 번역과 문법 분석을 만드는 중…' : '용어집을 찾고 번역하는 중…'} </p>`;
    box.classList.add('show'); $('#aiH', box).focus();
    try {
      const pal = await myWords(q.text);
      const [g, d] = await Promise.all([glossFor(pal.length ? q.text + ' ' + pal.join(' ') : q.text, q.lang), q.mode === 'gr' ? dpdFor(q.text, q.lang) : '']);
      if (last !== q) return;
      const tp = performance.now();   // 용어집·사전 준비가 끝난 때
      let drawn = 0, first = 0;
      const r = await call({ mode: q.mode, text: q.text, lang: q.lang, book: q.book, ko: q.ko, gloss: g, dpd: d, pali: pal, fresh: q.fresh ? 1 : 0, bk: q.bk, ox: q.ox }, t => {
        if (!first) first = performance.now();
        if (last !== q) return; const now = Date.now(); if (now - drawn < 120) return; drawn = now;
        out.innerHTML = md(t) + '<p class="ai-wait">…</p>';
      });
      if (last !== q) return;
      const sec = x => (x / 1000).toFixed(1) + '초';
      const who = aiName(r.model, r.fb);
      $('.ai-crw', box).textContent = who.replace(/ —.*/, '').replace(/ \(.*\)/, '');
      out.innerHTML = md(r.text) + `<p class="ai-who">🤖 번역한 AI: <b>${esc(who)}</b></p>${fbHtml(r)}${r.cache ? `<p class="ai-cache">💾 ${r.ok ? '운영자가 확인한 ' : '저장된 '}번역입니다${/^\d{4}-/.test(r.cache) ? ` (${esc(new Date(r.cache).toLocaleDateString('ko-KR'))}에 번역)` : ''} — 같은 글을 먼저 번역한 결과를 바로 보여 드렸습니다. 새로 번역하려면 ‘다시’를 누르세요.</p>` : ''}${r.keyBad ? '<p class="ai-kbad">이 기기에 저장된 개인 열쇠가 맞지 않아 사이트 열쇠로 번역했습니다. ‘⚙ 내 열쇠’에서 지우거나 바르게 다시 넣어 주세요.</p>' : ''}<p class="ai-meta">준비 ${sec(tp - t0)} · ${r.th ? '응답 시작 ' + sec(r.th - t0) + ' · ' : ''}${first ? '첫 글 ' + sec(first - t0) + ' · ' : ''}다 됨 ${sec(performance.now() - t0)} · ${esc(r.model)}${r.think ? ' (생각 ' + esc(r.think) + ')' : ''}${r.own ? ' · 내 열쇠' : ''}${g ? ` · 용어집 ${g.split('\n').length}어` : ''}${d ? ` · DPD ${d.split('\n').length}어` : ''}</p>`;
      keyLab();   // 열쇠가 맞지 않았으면 단추에 '(맞지 않음)' (2026-12-07)
    } catch (e) {
      if (last !== q) return;
      out.innerHTML = `<p class="ai-err">${esc(e.message || '오류가 났습니다')}</p>` + (/nokey|quota|badkey/.test(e.code || '') ? '<p>아래 ‘⚙ 내 열쇠’를 눌러 개인 열쇠를 넣으면 바로 쓸 수 있습니다.</p>' : '');
      if (/nokey|badkey/.test(e.code || '')) { $('.ai-key', box).hidden = false; }
    }
  }

  gloss();   // 파일을 받자마자 용어집도 미리 받아 둠
  window.ddAI = {
    // q: { mode: 'tr'|'gr', text, lang, book, ko }
    open(q) { panel()._back = document.activeElement; run(q); },
    close,
  };
})();
