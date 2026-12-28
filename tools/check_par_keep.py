"""원서 대조를 켜고 끄고 바꿀 때 읽던 자리가 그대로인지 검사 (운영자 알림, 2026-12-29)
장 가운데 몇 곳으로 내려가 위 메뉴 '⇄ 원서 대조'에서 끄기 → 문단 나란히 → 문장마다 → 끄기 → 문장마다 → 문단 나란히 → 끄기 를 차례로 누르고,
누르기 전 화면 맨 위(메뉴 아래)에 보이던 한국어 글이 누른 뒤에도 같은 높이(40px 안)에 있는지 잼.

쓰는 법:  npm run build  →  python3 tools/check_par_keep.py [DL-0013 …] [--mobile] [--slow(원서 자료 2초 늦게)]
"""
import sys, os, glob, functools, threading, http.server, time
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
MOB, SLOW = '--mobile' in sys.argv, '--slow' in sys.argv
ids = [a for a in sys.argv[1:] if a.startswith('DL-')] or sorted({os.path.basename(f)[:7] for f in glob.glob(os.path.join(DIST, 'parallel', 'DL-*.json')) if 'spread' not in f})
# 보이는 한국어 글자(원서·각주·쪽 이름 빼고)마다 화면 높이. want 가 없으면 메뉴 아래 처음 보이는 글 20자, 있으면 그 글이 있는 높이들
PROBE = r"""want => {
  const b = document.querySelector('#rBody'), t = document.querySelector('.r-top'), top = Math.max(b.getBoundingClientRect().top, t.getBoundingClientRect().bottom) + 4;
  const w = document.createTreeWalker(b.querySelector('.reflow'), NodeFilter.SHOW_TEXT, n => { const p = n.parentElement; return !p.closest('p[data-pg],.ps-k') || p.closest('.fn,.par-or,.ps-o,.tl-or,.fn-ref,sup,.ch-dup,.par-pg,.par-note') || !p.getClientRects().length ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT; });
  let s = '', at = []; for (let n; n = w.nextNode();) for (let i = 0; i < n.data.length; i++) if (/[\p{L}\p{N}]/u.test(n.data[i])) { s += n.data[i]; at.push([n, i]); }
  const y = k => { const r = document.createRange(); r.setStart(at[k][0], at[k][1]); r.setEnd(at[k][0], at[k][1] + 1); return r.getBoundingClientRect().top; };
  if (!want) { let k = 0; while (k < at.length && y(k) < top - 4) k++; return k + 20 < at.length ? [s.slice(k, k + 20), y(k), top, innerHeight] : null; }
  const o = []; for (let i = s.indexOf(want); i >= 0; i = s.indexOf(want, i + 1)) o.push(y(i)); return o;
}"""
SEQ = ['para', 'sent', 'off', 'sent', 'para', 'off']; bad, n = [], 0
with sync_playwright() as p:
    for bid in ids:
        br = p.chromium.launch(); cx = br.new_context(viewport={'width': 390, 'height': 800} if MOB else {'width': 1280, 'height': 800}, service_workers='block'); pg = cx.new_page()
        if SLOW: pg.route('**/parallel/*.json', lambda r: (time.sleep(2), r.continue_()))
        pg.goto(f'{BASE}/read/{bid}/'); pg.wait_for_selector('#rNext', state='attached')
        cs = pg.evaluate("[...document.querySelectorAll('#p-toc [data-ci]')].map(x => x.dataset.ci).filter((x, i, a) => x && a.indexOf(x) === i)")
        # 가장 긴 장에서 (짧은 장은 넘길 자리가 없음)
        best = (0, None)
        for ci in cs[:12]:
            pg.evaluate("c => document.querySelector(`#p-toc [data-ci='${c}']`).click()", ci); h = pg.evaluate("document.querySelector('#rBody').scrollHeight"); best = max(best, (h, ci))
        pg.evaluate("c => document.querySelector(`#p-toc [data-ci='${c}']`).click()", best[1]); pg.wait_for_timeout(300)
        for f in (.13, .37, .62, .81):
            pg.evaluate("f => { const b = document.querySelector('#rBody'); b.dispatchEvent(new WheelEvent('wheel', {bubbles: true})); b.scrollTop = (b.scrollHeight - b.clientHeight) * f; document.querySelector('#reader').classList.remove('chrome-off'); }", f); pg.wait_for_timeout(500)
            prev = 'off'
            for m in SEQ:
                a = pg.evaluate(PROBE, None)
                if not a: break
                pg.evaluate("m => { const x = document.querySelector(`[data-parm=${m}]`); x.dispatchEvent(new PointerEvent('pointerdown', {bubbles: true})); x.click(); }", m)
                pg.wait_for_timeout(4200 if SLOW else 1500)
                ys = pg.evaluate(PROBE, a[0]); d = min((abs(y - a[1]) for y in ys), default=None); n += 1
                end = pg.evaluate("(() => { const b = document.querySelector('#rBody'); return b.scrollTop >= b.scrollHeight - b.clientHeight - 3; })()")
                if d is None or d > 40 and not end: bad.append(f"{bid} · {int(f*100)}% · {prev}→{m} · {'글을 못 찾음' if d is None else f'{d:.0f}px 옮겨짐'} · {a[0]}")
                prev = m
            if prev != 'off': pg.evaluate("document.querySelector('[data-parm=off]').click()"); pg.wait_for_timeout(400)
        br.close(); print(bid, '지금까지 자리가 바뀐 곳', len(bad), flush=True)
print('\n'.join(bad[:60])); print(f"원서 대조 자리 검사 {'휴대폰' if MOB else '컴퓨터'}: {len(ids)}권 {n}번 가운데 자리가 바뀐 곳 {len(bad)}")
sys.exit(1 if bad else 0)
