"""책갈피·내 서재 차례 검사 (이용자 의견, 2027-01-02)
장 가운데로 내려가 '☆ 책갈피'를 누른 뒤 ① 읽던 자리가 그대로인지 ② 지금 보이는 문단에 리본이 달렸는지(전에는 장을 처음 연 쪽에 달렸음) ③ 내 서재 책갈피 링크로 열면 리본이 화면 위쪽에 보이는지 ④ 다시 누르면 지워지는지,
내 서재의 밑줄·책갈피가 최신 등록 순 / 책 쪽 순서로 바르게 놓이는지, 읽기 화면 위 메뉴에 '내 서재'가 있는지.

쓰는 법:  npm run build  →  python3 tools/check_bookmark.py [DL-0023 …] [--mobile]
"""
import sys, os, json, functools, threading, http.server
from playwright.sync_api import sync_playwright
DIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dist')
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def send_head(self):
        s = self.path.split('?')[0].strip('/').split('/')
        if len(s) == 3 and s[0] == 'read' and s[2].isdigit(): self.path = f'/read/{s[1]}/'
        return super().send_head()
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=DIST)); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = f'http://localhost:{srv.server_port}'; MOB = '--mobile' in sys.argv
ids = [a for a in sys.argv[1:] if a.startswith('DL-')] or ['DL-0023']
RIB = "() => { const b = document.querySelector('#rBody'), e = [...b.querySelectorAll('.bm-at')].find(e => e.getClientRects().length); return { y: e ? e.getBoundingClientRect().top : null, top: b.scrollTop, on: document.querySelector('#rMark').textContent, k: e ? (e.dataset.k || e.dataset.pg + ':' + e.dataset.s) : '', bm: JSON.parse(localStorage.getItem('dd-bm') || '[]') }; }"
bad, n = [], 0
def ck(ok, t):
    global n; n += 1; print('  ' + ('o' if ok else 'X'), t, flush=True)
    if not ok: bad.append(t)
with sync_playwright() as p:
    br = p.chromium.launch()
    for bid in ids:
        par = [f[8:-5] for f in sorted(os.listdir(os.path.join(DIST, 'parallel'))) if f.startswith(bid + '.') and 'spread' not in f]
        for mode in ['off'] + (['para', 'sent'] if par else []):
            cx = br.new_context(viewport={'width': 390, 'height': 800} if MOB else {'width': 1280, 'height': 800}, service_workers='block'); pg = cx.new_page(); pg.on('pageerror', lambda e: bad.append(f'{bid} 오류 {e}'))
            pg.goto(f'{BASE}/'); pg.evaluate("([id, m]) => { localStorage.setItem('dd-par-' + id, JSON.stringify(m)); localStorage.setItem('dd-install-off', 'true'); }", [bid, mode])
            pg.goto(f'{BASE}/read/{bid}/'); pg.wait_for_selector('#rNext', state='attached'); pg.wait_for_timeout(800)
            best = (0, None)
            for ci in pg.evaluate("[...document.querySelectorAll('#p-toc [data-ci]')].map(x => x.dataset.ci).filter((x, i, a) => x && a.indexOf(x) === i)")[:40]:
                pg.evaluate("c => document.querySelector(`#p-toc [data-ci='${c}']`).click()", ci); best = max(best, (pg.evaluate("document.querySelectorAll('#rBody [data-ox]').length * 1e6 + document.querySelector('#rBody').scrollHeight"), ci))
            pg.evaluate("c => document.querySelector(`#p-toc [data-ci='${c}']`).click()", best[1]); pg.wait_for_timeout(800)
            for f in (.3, .62):
                pg.evaluate("f => { const b = document.querySelector('#rBody'); b.dispatchEvent(new WheelEvent('wheel', {bubbles: true})); b.scrollTop = (b.scrollHeight - b.clientHeight) * f; }", f); pg.wait_for_timeout(700)
                a = pg.evaluate(RIB); pg.evaluate("document.querySelector('#rMark').click()"); pg.wait_for_timeout(300); b = pg.evaluate(RIB); nm = f'{bid} {mode} {int(f*100)}%'
                ck(abs(a['top'] - b['top']) < 3, nm + ' 책갈피를 눌러도 읽던 자리 그대로')
                m = b['bm'][-1] if b['bm'] else {}; ck(b['y'] is not None and -10 < b['y'] < 800 and '★' in b['on'], f"{nm} 보이는 문단에 리본 (y={b['y']}, {b['k']}, {b['on']})")
                p2 = cx.new_page(); p2.goto(f"{BASE}/mynotes/"); p2.evaluate("document.querySelector('[data-ntb=bm]').click()"); p2.evaluate("document.querySelector('#notesRoot .note-item a').click()")
                p2.wait_for_selector('#rNext', state='attached'); p2.wait_for_timeout(2000); q = p2.evaluate(RIB); ck(q['y'] is not None and 0 < q['y'] < 400 and '★' in q['on'], f"{nm} 내 서재에서 찾아가면 리본이 보임 (y={q['y']}, {q['k']})")
                if f == .3 and bid == ids[0]: p2.screenshot(path=f"/tmp/bm_{mode}{'_m' if MOB else ''}.png")
                p2.close(); pg.evaluate("document.querySelector('#rMark').click()"); pg.wait_for_timeout(200); c = pg.evaluate(RIB); ck(len(c['bm']) == len(b['bm']) - 1 and c['y'] is None and '☆' in c['on'], nm + ' 다시 누르면 지워짐')
            cx.close()
    # 내 서재 차례 · 메뉴
    cx = br.new_context(viewport={'width': 390 if MOB else 1280, 'height': 800}, service_workers='block'); pg = cx.new_page(); pg.on('pageerror', lambda e: bad.append(f'내 서재 오류 {e}')); pg.goto(f'{BASE}/')
    U = [{'k': k, 'id': i, 't': t, 'by': '', 'p': pp, 's': s, 'pl': str(pp), 'text': f'글{k}', 'note': '', 'd': '2027-01-02'} for k, i, t, pp, s in [(3000, 'DL-0024', '법구경 이야기 2', 9, 1), (1000, 'DL-0023', '법구경 이야기 1', 50, 4), (5000, 'DL-0023', '법구경 이야기 1', 50, 2), (2000, 'DL-0023', '법구경 이야기 1', 80, 0)]]
    M = [{'id': i, 't': t, 'p': pp, 'pl': str(pp), 'd': d, **({'ts': ts} if ts else {})} for i, t, pp, d, ts in [('DL-0024', '법구경 이야기 2', 9, '2026-12-30', 0), ('DL-0023', '법구경 이야기 1', 80, '2027-01-02', 1798866000000), ('DL-0023', '법구경 이야기 1', 50, '2026-12-31', 0)]]
    pg.evaluate("([u, m]) => { localStorage.setItem('dd-ul', JSON.stringify(u)); localStorage.setItem('dd-bm', JSON.stringify(m)); localStorage.setItem('dd-install-off', 'true'); localStorage.setItem('dd-notes-tab', '\"ul\"'); }", [U, M]); pg.goto(f'{BASE}/mynotes/')
    G = "[...document.querySelectorAll('#notesRoot .note-item .quote')].map(e => e.textContent).join(' ')"; B_ = "[...document.querySelectorAll('#notesRoot .note-item .meta a')].map(e => e.textContent.replace(/[^0-9]+/g, '-')).join(' ')"
    v = pg.evaluate(G); ck(v == '글5000 글2000 글1000 글3000', '밑줄 최신 등록 순: ' + v); pg.screenshot(path=f"/tmp/notes{'_m' if MOB else ''}.png")
    pg.click('[data-nsort=page]'); v = pg.evaluate(G); ck(v == '글5000 글1000 글2000 글3000', '밑줄 책 쪽 순서: ' + v)
    pg.click('[data-ntb=bm]'); v = pg.evaluate(B_); ck(v == '-1-50- -1-80- -2-9-', '책갈피 책 쪽 순서: ' + v); pg.click('[data-nsort=new]'); v = pg.evaluate(B_); ck(v == '-1-80- -1-50- -2-9-', '책갈피 최신 등록 순: ' + v)
    pg.goto(f'{BASE}/read/DL-0023/'); pg.wait_for_selector('#rNext', state='attached'); pg.evaluate("document.querySelector('#reader').classList.remove('chrome-off')"); pg.wait_for_timeout(600); pg.screenshot(path=f"/tmp/top{'_m' if MOB else ''}.png"); ck(pg.is_visible('#rNotes'), "위 메뉴에 '내 서재'"); pg.click('#rNotes'); ck('/mynotes/' in pg.url, "'내 서재'를 누르면 내 서재로")
    br.close()
print(f"책갈피·내 서재 검사 {'휴대폰' if MOB else '컴퓨터'}: {n}번 가운데 확인할 곳 {len(bad)}", *bad, sep='\n  '); sys.exit(1 if bad else 0)
