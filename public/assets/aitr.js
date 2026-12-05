// AI 번역 도우미 (운영자 요청, 2026-12-05) — 원서 대조 읽기 화면에서 원문(영어·빠알리어·미얀마어 등)을 고르면
// 글 고르기 창의 '🌐 AI 번역'·'📖 문법 분석과 함께 번역'으로 이 창을 엶. app.js 가 처음 누를 때만 이 파일을 받음.
// - 용어집: 운영자의 빠알리 용어집 저장소(dhammapiya3-lab/pali-glossary)의 출판사 번역어(data/concepts-index.json —
//   매일 새벽 Google Drive 원본에서 저절로 갱신)를 받아, 고른 글의 빠알리 낱말과 맞는 것을 AI 에게 함께 줌.
// - 문법 분석: 빠알리 낱말은 DPD(Digital Pāḷi Dictionary, CC BY-NC 4.0)를 tipitakapali.org 공개 API 로 찾아 함께 줌.
// - AI: 이 기기에 개인 Gemini 열쇠가 있으면 Google 로 바로, 없으면 사이트 서버(/api/ai, 운영자 열쇠)로.
(function () {
  const V = '20261205b';
  const GLOSS = 'https://raw.githubusercontent.com/dhammapiya3-lab/pali-glossary/main/data/concepts-index.json';
  const DPD = w => `https://api.tipitakapali.org/api/dict/lookup?w=${encodeURIComponent(w)}&dict=dpd&d=yes`;
  const KEY = 'dd-ai-key';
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
        const it = { t: e.t, tr }, f = fold(e.t).replace(/\s+/g, '');
        put(ex, f, it); put(st, stem(f), it);
      }
      return { ex, st };
    }).catch(() => null);
    return G;
  }
  const words = t => [...new Set((String(t).match(/\p{Script=Latin}+/gu) || []).filter(w => w.length >= 4))];
  async function glossFor(text, lang) {
    const g = await gloss(); if (!g) return '';
    const out = [], seen = new Set(), add = l => (l || []).forEach(e => { if (!seen.has(e.t) && out.length < 30) { seen.add(e.t); out.push(`${e.t} — ${e.tr}`); } });
    for (const w of words(text)) {
      const f = fold(w);
      add(g.ex.get(f));
      if (lang === 'pi' || DIA.test(w)) add(g.st.get(stem(f)));   // 영어 낱말은 끝을 떼어 비교하지 않음 (엉뚱한 낱말과 맞지 않게)
    }
    return out.join('\n');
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
  async function call(q, onText) {
    const key = localStorage.getItem(KEY), p = await prompt();
    if (!key) {
      const r = await fetch('/api/ai', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(q) });
      if (r.ok && /event-stream/.test(r.headers.get('content-type') || '')) {
        const t = await p.readSSE(r, onText); if (!t) throw new Error('AI 가 답을 내지 못했습니다. 다시 해 보세요.');
        return { text: t, model: r.headers.get('x-ai-model') || '' };
      }
      const j = await r.json().catch(() => ({ err: 'net', msg: `연결 오류 (${r.status})` }));
      if (!r.ok || j.err) { const e = new Error(j.msg || '연결 오류'); e.code = j.err; throw e; }
      return j;
    }
    const pr = p.buildPrompt(q);
    for (const m of p.AI_MODELS) {
      const go = think => fetch(`https://generativelanguage.googleapis.com/v1beta/models/${m}:streamGenerateContent?alt=sse`, { method: 'POST', headers: { 'content-type': 'application/json', 'x-goog-api-key': key }, body: JSON.stringify(p.geminiBody(pr, think)) });
      let r = await go(true);
      if (r.status === 404) continue;
      if (r.status === 400) {
        const s = await r.text();
        if (/API key/i.test(s)) { const e = new Error('넣으신 열쇠가 맞지 않습니다. 열쇠를 다시 확인해 주세요.'); e.code = 'badkey'; throw e; }
        if (!p.thinkErr(s)) throw new Error(s.slice(0, 300));
        r = await go(false);
      }
      if (r.status === 429) { const e = new Error('이 열쇠의 무료 사용량이 잠시 다 찼습니다. 1분쯤 뒤에 다시 해 보세요.'); e.code = 'quota'; throw e; }
      if (!r.ok) { const j = await r.json().catch(() => ({})); throw new Error((j.error && j.error.message) || `AI 오류 (${r.status})`); }
      const t = await p.readSSE(r, onText); if (!t) throw new Error('AI 가 답을 내지 못했습니다. 다시 해 보세요.');
      return { text: t, model: m, own: 1 };
    }
    throw new Error('AI 모델을 찾지 못했습니다.');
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
 <p>개인 Gemini 열쇠를 넣으면 사이트 사용량 한도와 상관없이 쓸 수 있습니다. 열쇠는 <b>이 기기에만</b> 저장되고 Google 로 바로 보내집니다.</p>
 <ol><li><a href="https://aistudio.google.com/apikey" target="_blank" rel="noopener">Google AI Studio 열쇠 만들기 ↗</a>에 구글 계정으로 들어갑니다.</li><li>'API 키 만들기(Create API key)'를 누르고 나온 긴 글자를 복사합니다.</li><li>아래 칸에 붙여 넣고 '저장'을 누릅니다. (무료로 쓸 수 있습니다)</li></ol>
 <label>Gemini 열쇠 <input type="password" autocomplete="off" spellcheck="false" placeholder="AIza…"></label>
 <div class="ai-kb"><button type="button" data-a="ksave">저장</button><button type="button" data-a="kdel">이 기기에서 지우기</button></div>
</div>
<p class="ai-cr">AI(Google Gemini) 번역은 틀릴 수 있으니 참고로만 쓰세요. 참고 자료: 빠알리 용어집 출판사 번역어, DPD(Digital Pāḷi Dictionary, CC BY-NC 4.0 · tipitakapali.org).</p>`;
    document.body.appendChild(box);
    $('.ai-x', box).onclick = close;
    box.addEventListener('keydown', e => { if (e.key === 'Escape') { e.stopPropagation(); close(); } });
    box.addEventListener('click', e => {
      const a = e.target.closest('[data-a]'); if (!a) return;
      const k = a.dataset.a;
      if (k === 'copy') { const t = $('.ai-out', box).innerText.trim(); if (t) navigator.clipboard.writeText(t).then(() => toast('번역을 복사했습니다'), () => {}); }
      else if (k === 'again' && last) run(last);
      else if (k === 'mode' && last) run({ ...last, mode: last.mode === 'gr' ? 'tr' : 'gr' });
      else if (k === 'key') { const kb = $('.ai-key', box); kb.hidden = !kb.hidden; if (!kb.hidden) { $('input', kb).value = localStorage.getItem(KEY) || ''; $('input', kb).focus(); } }
      else if (k === 'ksave') { const v = $('.ai-key input', box).value.trim(); if (v) { localStorage.setItem(KEY, v); toast('열쇠를 이 기기에 저장했습니다'); $('.ai-key', box).hidden = true; keyLab(); if (last) run(last); } }
      else if (k === 'kdel') { localStorage.removeItem(KEY); $('.ai-key input', box).value = ''; toast('이 기기에서 열쇠를 지웠습니다'); keyLab(); }
    });
    return box;
  }
  const keyLab = () => { $('[data-a="key"]', box).textContent = localStorage.getItem(KEY) ? '⚙ 내 열쇠 (사용 중)' : '⚙ 내 열쇠'; };
  const toast = m => (window.ddToast ? window.ddToast(m) : null);
  function close() { if (box) box.classList.remove('show'); if (box && box._back && box._back.focus) box._back.focus(); }

  async function run(q) {
    last = q; panel(); keyLab();
    const out = $('.ai-out', box), src = $('.ai-src p', box);
    src.textContent = q.text; src.lang = q.lang || '';
    $('[data-a="mode"]', box).textContent = q.mode === 'gr' ? '번역만 보기' : '📖 문법 분석과 함께';
    out.innerHTML = `<p class="ai-wait">${q.mode === 'gr' ? '용어집·사전을 찾고 번역과 문법 분석을 만드는 중…' : '용어집을 찾고 번역하는 중…'} </p>`;
    box.classList.add('show'); $('#aiH', box).focus();
    try {
      const [g, d] = await Promise.all([glossFor(q.text, q.lang), q.mode === 'gr' ? dpdFor(q.text, q.lang) : '']);
      if (last !== q) return;
      let drawn = 0;
      const r = await call({ mode: q.mode, text: q.text, lang: q.lang, book: q.book, ko: q.ko, gloss: g, dpd: d }, t => {
        if (last !== q) return; const now = Date.now(); if (now - drawn < 120) return; drawn = now;
        out.innerHTML = md(t) + '<p class="ai-wait">…</p>';
      });
      if (last !== q) return;
      out.innerHTML = md(r.text) + `<p class="ai-meta">${esc(r.model)}${r.own ? ' · 내 열쇠' : ''}${g ? ` · 용어집 ${g.split('\n').length}어` : ''}${d ? ` · DPD ${d.split('\n').length}어` : ''}</p>`;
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
