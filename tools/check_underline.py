"""밑줄 긋기 검사 (이용자 의견, 2027-01-02 — 『법구경 이야기』를 원서와 나란히 읽으며 밑줄을 긋는 분)
글을 골라 '밑줄 긋기'를 누른 뒤 ① 읽던 글이 화면 같은 높이에 있는지(3px) ② 고른 글에 밑줄이 보이는지 ③ 내 서재 링크(?ul=)로 열면 그 밑줄이 화면에 보이는지.
고르는 글: 한국어·원서마다 한 문단 안 / 두 문단에 걸쳐 / 각주 번호·줄 바꿈이 든 곳 / 먼저 그은 밑줄과 겹치게.

쓰는 법:  npm run build  →  python3 tools/check_underline.py [DL-0023 …] [--mobile]
"""
import sys, os, functools, threading, http.server
from playwright.sync_api import sync_playwright
DIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dist')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_head(self):
        s = self.path.split('?')[0].strip('/').split('/')
        if len(s) == 3 and s[0] == 'read' and s[2].isdigit(): self.path = f'/read/{s[1]}/'
        return super().send_head()
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=DIST)); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://localhost:{srv.server_port}'
MOB = '--mobile' in sys.argv
ids = [a for a in sys.argv[1:] if a.startswith('DL-')] or ['DL-0023']
# 화면에 놓고 고르기: kind 에 맞는 곳을 찾아 가운데로 넘기고 고름 → 고른 글·높이
PICK = r"""([kind, lang]) => {
  const vis = e => e.getClientRects().length && !e.closest('.fn,.par-fnor,.par-note,.par-oh,.ch-dup,details:not([open])');
  const txt = e => { const w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT), o = []; for (let n; n = w.nextNode();) if (n.data.trim()) o.push(n); return o; };
  const sel = lang === 'ko' ? '#rBody .reflow p[data-pg], #rBody .ps-k' : `#rBody .par-or[lang=${lang}] p[data-ox], #rBody .ps-o[lang=${lang}]`;
  let L = [...document.querySelectorAll(sel)].filter(e => vis(e) && e.textContent.trim().length > 60);
  if (lang === 'ko') L = L.filter(e => !e.closest('.par-or'));
  L = L.slice(Math.floor(L.length * .3));
  let a, b, so, eo; const first = e => txt(e)[0], last = e => { const t = txt(e); return t[t.length - 1]; };
  const inPar = e => { const t = txt(e).filter(n => n.data.length > 30)[0]; if (!t) return false; a = b = t; so = 8; eo = 28; return true; };
  let e;
  if (kind === 'one') e = L.find(inPar);
  if (kind === 'two') e = L.find((x, i) => { const y = L[i + 1]; if (!y || (lang !== 'ko' && x.parentNode !== y.parentNode && !x.matches('.ps-o')) || (lang === 'ko' && x.nextElementSibling !== y)) return false; a = last(x); b = first(y); if (a.data.length < 20 || b.data.length < 20) return false; so = a.data.length - 15; eo = 12; return true; });
  if (kind === 'fn') e = L.find(x => { const s = [...x.querySelectorAll('sup')].find(s => s.previousSibling && s.previousSibling.nodeType === 3 && s.previousSibling.data.length > 12 && s.nextSibling && s.nextSibling.nodeType === 3 && s.nextSibling.data.length > 12); if (!s) return false; a = s.previousSibling; b = s.nextSibling; so = a.data.length - 10; eo = 10; return true; });
  if (kind === 'br') e = L.find(x => { const s = [...x.querySelectorAll('br')].find(s => s.previousSibling && s.previousSibling.nodeType === 3 && s.previousSibling.data.length > 12 && s.nextSibling && s.nextSibling.nodeType === 3 && s.nextSibling.data.length > 12); if (!s) return false; a = s.previousSibling; b = s.nextSibling; so = a.data.length - 10; eo = 10; return true; });
  if (kind === 'over') { const u = [...document.querySelectorAll('#rBody u.ul')].find(u => vis(u) && (lang === 'ko' ? !u.closest('.par-or,.ps-o') : u.closest(`[lang=${lang}]`)) && u.nextSibling && u.nextSibling.nodeType === 3 && u.nextSibling.data.length > 15 && u.firstChild.data.length > 6); if (u) { e = u.parentNode; a = u.firstChild; b = u.nextSibling; so = 3; eo = 12; } }
  if (!e) return null;
  const r = document.createRange(); r.setStart(a, so); r.setEnd(b, eo);
  const B = document.querySelector('#rBody'); B.dispatchEvent(new WheelEvent('wheel', {bubbles: true})); B.scrollTop += r.getBoundingClientRect().top - innerHeight * .45;
  const s = getSelection(); s.removeAllRanges(); s.addRange(r); B.dispatchEvent(new MouseEvent('mouseup', {bubbles: true}));
  return s.toString();
}"""
TOP = "() => { const s = getSelection(); return s.rangeCount && !s.isCollapsed ? s.getRangeAt(0).getBoundingClientRect().top : null; }"
LAST = r"""() => { const l = JSON.parse(localStorage.getItem('dd-ul') || '[]'), h = l[l.length - 1]; if (!h) return null;
  const us = [...document.querySelectorAll(`#rBody u.ul`)].filter(u => (u.dataset.hid + ' ' + (u.dataset.hids || '')).split(' ').includes(String(h.k)) && u.getClientRects().length); const f = s => s.replace(/[\s\d\u00b2\u00b3\u00b9*]+/g, '').replace(/ㆍ/g, '·');
  return { k: h.k, p: h.p, o: h.o || '', text: h.text, n: us.length, same: f(us.map(u => u.textContent).join('')) === f(h.text), got: us.map(u => u.textContent).join('|').slice(0, 90), top: us.length ? us[0].getBoundingClientRect().top : null, H: innerHeight }; }"""
bad, n = [], 0
with sync_playwright() as p:
    for bid in ids:
        br = p.chromium.launch(); par = [f[8:-5] for f in sorted(os.listdir(os.path.join(DIST, 'parallel'))) if f.startswith(bid + '.') and 'spread' not in f]
        sets = [('off', [])] + [(m, s) for m in ('para', 'sent') for s in ([par] if par else [])]
        for mode, langs in sets:
            cx = br.new_context(viewport={'width': 390, 'height': 800} if MOB else {'width': 1280, 'height': 800}, service_workers='block'); pg = cx.new_page()
            pg.on('pageerror', lambda e: bad.append(f'{bid} 오류 {e}'))
            pg.goto(f'{BASE}/'); pg.evaluate("([id, m, l]) => { localStorage.setItem('dd-par-' + id, JSON.stringify(m)); localStorage.setItem('dd-parl-' + id, JSON.stringify(l)); localStorage.setItem('dd-install-off', 'true'); }", [bid, mode, langs])
            pg.goto(f'{BASE}/read/{bid}/'); pg.wait_for_selector('#rNext', state='attached'); pg.wait_for_timeout(800)
            # 원서 짝이 많은(없으면 글이 긴) 장으로
            best = (0, None)
            for ci in pg.evaluate("[...document.querySelectorAll('#p-toc [data-ci]')].map(x => x.dataset.ci).filter((x, i, a) => x && a.indexOf(x) === i)")[:40]:
                pg.evaluate("c => document.querySelector(`#p-toc [data-ci='${c}']`).click()", ci); best = max(best, (pg.evaluate("document.querySelectorAll('#rBody [data-ox]').length * 1e6 + document.querySelector('#rBody').scrollHeight"), ci))
            pg.evaluate("c => document.querySelector(`#p-toc [data-ci='${c}']`).click()", best[1]); pg.wait_for_timeout(1500)
            for lang in ['ko'] + langs:
                for kind in ('one', 'over', 'two', 'fn', 'br'):
                    nm = f'{bid} {mode} {lang} {kind}'; t = pg.evaluate(PICK, [kind, lang])
                    if t is None: print('  -', nm, '해당하는 곳 없음'); continue
                    pg.wait_for_timeout(450); y = pg.evaluate(TOP); url0 = pg.url
                    pg.evaluate("() => { const b = document.querySelector('#selUl'); b.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true, cancelable: true})); b.click(); }")
                    y1 = pg.evaluate(LAST); pg.wait_for_timeout(700); r = pg.evaluate(LAST); n += 1; why = []
                    if not r or not r['n']: why.append('밑줄 안 보임')
                    else:
                        if not r['same']: why.append('밑줄이 고른 글과 다름: ' + r['got'])
                        for q, w in ((y1, '바로'), (r, '0.7초 뒤')):
                            if q['top'] is not None and abs(q['top'] - y) > 3: why.append(f"{w} {q['top'] - y:.0f}px 옮겨짐")
                    # 내 서재 링크로 열기
                    if r:
                        p2 = cx.new_page(); p2.goto(f"{BASE}/read/{bid}/{r['p']}?ul={r['k']}"); p2.wait_for_selector('#rNext', state='attached'); p2.wait_for_timeout(1800); q = p2.evaluate(LAST); p2.close()
                        if not q or q['top'] is None or not (0 < q['top'] < q['H']): why.append('내 서재 링크로 못 찾음')
                    print('  ' + ('X' if why else 'o'), nm, '·', ' / '.join(why), '' if not why else '· ' + repr(t[:60]), flush=True)
                    if why: bad.append(nm)
            cx.close()
        br.close()
print(f"밑줄 검사 {'휴대폰' if MOB else '컴퓨터'}: {n}번 가운데 확인할 곳 {len(bad)}"); sys.exit(1 if bad else 0)
