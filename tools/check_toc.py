"""목차 누르기 검사 — 책 소개 목차와 읽기 화면 목차 창에서 항목을 누르면 그 제목이 화면에 잘 보이는지 (운영자 요청, 2026-12-25)
아랫단계(소제목) 항목: 그 제목 문단이 화면 가운데(위 메뉴·아래 바에 가리지 않는 자리, 위에서 20~75%)에 보여야 함.
  장이 짧거나 장 끝이라 더 내려갈 수 없을 때는 화면 안에 다 보이면 됨. 장(윗단계) 항목: 그 장 첫머리가 맨 위에.
전에 읽던 자리가 같은 장에 적혀 있어도 목차에서 누른 곳이 먼저여야 하므로, 읽던 자리를 일부러 장 끝에 적어 두고 검사함.

쓰는 법:  npm run build  →  python3 tools/check_toc.py [DL-0088 …] [--mobile] [--all] [--quick]
  책 소개 링크는 책마다 고르게 6개(--all 이면 모두), 읽기 화면 목차 창은 늘 모두(--quick 이면 책마다 고르게 30개 — 목차가 몇백 줄인 책이 오래 걸릴 때 모든 책을 훑는 용).
"""
import sys, os, glob, json, threading, http.server, functools
from playwright.sync_api import sync_playwright
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); DIST = os.path.join(R, 'dist')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_head(self):   # _redirects 의 /read/:id/:page → /read/:id/ 흉내
        s = self.path.split('?')[0].strip('/').split('/')
        if len(s) == 3 and s[0] == 'read' and s[2].isdigit(): self.path = f'/read/{s[1]}/'
        return super().send_head()
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=DIST)); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://localhost:{srv.server_port}'
MOB, ALL, QUICK = '--mobile' in sys.argv, '--all' in sys.argv, '--quick' in sys.argv
ids = [a for a in sys.argv[1:] if a.startswith('DL-')] or sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(R, 'content/texts/DL-*.json')))
PROBE = r"""title => {
  const b = document.querySelector('#rBody'), k = x => x.normalize('NFC').replace(/\[\^[^\]]+\]|\*\*|°°/g,'').replace(/[^\p{L}\p{N}]/gu,''), w = k(title), w1 = k(title.split(/[(（]/)[0]), w0 = w1.replace(/^\d+/, '');   // 괄호 안 원어가 목차와 본문에서 다르거나(DL-0026) 번호가 그림 글자인 책(DL-0031)도 재게
  const br = b.getBoundingClientRect(), rt = document.querySelector('.r-top'), on = !document.querySelector('#reader').classList.contains('chrome-off');
  const top = on && rt ? Math.max(br.top, rt.getBoundingClientRect().bottom) : br.top, bot = Math.min(br.bottom, innerHeight);
  const tx = e => { const c = e.cloneNode(true); c.querySelectorAll('.fn-ref,.ph-say').forEach(x => x.remove()); return k(c.textContent); };
  const hs = [...b.querySelectorAll('p[data-pg],.ch-head,h2,h3,.pmark')].filter(e => { if (!e.getClientRects().length) return false; const t = tx(e); return t && (t === w || (t.length < 200 && (t.startsWith(w.slice(0, 10)) || (w1.length > 3 && t.startsWith(w1)) || (e.classList.contains('resume-at') && w0.length > 2 && t.includes(w0.slice(0, 10)))))); });
  const at = b.scrollTop <= 2 ? 'top' : b.scrollTop >= b.scrollHeight - b.clientHeight - 3 ? 'end' : 'mid';
  const mk = b.querySelector('.resume-at'), mr = mk && mk.getBoundingClientRect();
  return { n: hs.length, at, mark: mk ? [+(mk.dataset.pg || 0), (mr.top - br.top) / (bot - br.top), mr.top >= top - 2 && mr.top < bot] : null, ys: hs.map(e => { const r = e.getBoundingClientRect(); return [(r.top - br.top) / (bot - br.top), r.top >= top - 2 && r.bottom <= bot + 2]; }) };
}"""
def ok(r, sub, go=0):
    if not sub: return r['at'] == 'top'
    m = r.get('mark')   # 목차 글과 본문 제목 글이 조금 다른 책(DL-0026·0031): 사이트가 노란 테두리를 두른 문단이 목차의 쪽(또는 맞은편 쪽)이고 가운데에 있으면 됨
    if m and m[0] in (go, go + 1) and m[2] and (0.2 <= m[1] <= 0.75 or r['at'] != 'mid'): return True
    if not r['n']: return None   # 제목이 본문에 글로 없음(그림 제목 등) — 따로 알림
    return any(v and (0.2 <= y <= 0.75 or r['at'] != 'mid') for y, v in r['ys'])
bad, none, cnt = [], [], 0
with sync_playwright() as p:
    for bid in ids:
        man = os.path.join(DIST, 'texts', bid + '.json')
        if not os.path.exists(os.path.join(DIST, 'read', bid, 'index.html')): continue
        br = p.chromium.launch()   # 책마다 새로 — 메모리가 쌓이지 않게
        cx = br.new_context(viewport={'width': 390, 'height': 800} if MOB else {'width': 1280, 'height': 800}, service_workers='block')
        pg = cx.new_page(); pg.goto(f'{BASE}/book/{bid}/')
        try: pg.wait_for_selector('#tocMount a', timeout=8000)
        except Exception: links = []
        else: links = pg.evaluate("[...document.querySelectorAll('#tocMount li')].map(l => [l.querySelector('a').getAttribute('href'), l.querySelector('a').textContent.trim(), l.classList.contains('sub')])")
        subs = [i for i, l in enumerate(links) if l[2]]; tops = [i for i, l in enumerate(links) if not l[2]]
        pick = lambda a, n: a if ALL or len(a) <= n else [a[int(j * (len(a) - 1) / (n - 1))] for j in range(n)]
        N = pg.evaluate("async u => { const m = document.querySelector('#tocMount'); return m ? (await (await fetch(m.dataset.manifest)).json()).pages.length : 0 }", 0) if links else 0
        for i in sorted(set(pick(subs, 5) + pick(tops, 2))):
            href, title, sub = links[i]; cnt += 1
            pgno = int(href.split('?')[0].rstrip('/').split('/')[-1])
            last = min(N, pgno + 1)   # 읽던 자리: 바로 다음 쪽 — 같은 장이면 예전에는 그쪽으로 끌려감
            pg.evaluate("([b,p]) => { localStorage.setItem('dd-pos-'+b, p); localStorage.setItem('dd-pos-'+b+'.at', JSON.stringify({p, s:1, f:0, ts:Date.now()})); }", [bid, last])
            pg.goto(BASE + href); pg.wait_for_selector('#rBody .reflow', state='attached', timeout=20000); pg.wait_for_timeout(1100)
            r = pg.evaluate(PROBE, title); o = ok(r, sub, pgno)
            if o is None: none.append(f'{bid} · {title[:50]}')
            elif not o: bad.append(f"{bid} · 책 소개 목차 · {title[:50]} · {r['at']} {[round(y, 2) for y, _ in r['ys']][:3]}")
        pg.goto(f'{BASE}/read/{bid}/1?view=text')
        try: pg.wait_for_selector('#p-toc [data-go]', state='attached', timeout=15000)
        except Exception: br.close(); continue
        pg.wait_for_timeout(500)
        m = pg.evaluate("[...document.querySelectorAll('#p-toc [data-tj]')].map(b => [b.dataset.tj, b.textContent.trim(), +b.dataset.go])")
        if QUICK and len(m) > 30: m = [m[round(i * (len(m) - 1) / 29)] for i in range(30)]
        for tj, title, go in m:
            cnt += 1
            pg.evaluate("j => document.querySelector(`#p-toc [data-tj=\"${j}\"]`).click()", tj); pg.wait_for_timeout(90)
            r = pg.evaluate(PROBE, title); o = ok(r, True, go)
            if o is None: none.append(f'{bid} · {title[:50]}')
            elif not o: bad.append(f"{bid} · 읽기 화면 목차 · {title[:50]} · {r['at']} {[round(y, 2) for y, _ in r['ys']][:3]}")
        print(bid, '항목', cnt, '문제', len(bad), flush=True); br.close()
none = sorted(set(none))
print('\n'.join(bad[:200]))
if none: print(f'(제목이 본문에 글로 없어 재지 못함 {len(none)}: ' + ' / '.join(none[:12]) + ')')
print('모두 잘 보임' if not bad else f'문제 {len(bad)}곳', '· 누른 항목', cnt)
