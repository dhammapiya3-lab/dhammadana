"""한국어 읽기 화면 원서 대조에 원서 글이 빠짐없이 나오는지 검사 (2026-12-23) — app.js PAR_ALL 의 책.
모든 장을 열어(문단 나란히·문장마다, 넓은 화면·휴대폰) 화면에 나온 원서 글자와 짝 자료의 원서 글자를 문단마다 견줍니다.
쓰는 법: npm run build → (cd dist && python3 -m http.server 4399 &) → python3 tools/check_par_all.py [책 ID…]
각주는 번호를 눌러 보는 것이라 세지 않고, 따로 '본문에 번호가 없는 각주'만 알립니다."""
import sys, json, re, os
from playwright.sync_api import sync_playwright
BASE = os.environ.get('DD_BASE', 'http://localhost:4399')
ids = sys.argv[1:] or re.findall(r'DL-\d{4}', re.search(r'const PAR_ALL = \[(.*?)\]', open('public/assets/app.js', encoding='utf-8').read()).group(1))
L = lambda t: ''.join(c for c in re.sub(r'\[\^[^\]\s]+\]', '', t) if c.isalnum() or 0x1000 <= ord(c) <= 0x109f)
GET = """() => { document.querySelectorAll('.par-only').forEach(b => b._open && b._open());
  const tx = e => { const c = e.cloneNode(true); c.querySelectorAll('sup.par-fn,.ph-say,.sr').forEach(x => x.remove()); return c.textContent; }, out = [];
  document.querySelectorAll('#rBody .par-or:not(.par-fnor) p[data-ox]').forEach(e => { const [l, i] = e.dataset.ox.split(':'); out.push([l, [+i], tx(e)]); });
  document.querySelectorAll('#rBody .ps').forEach(r => { const o = r.querySelector(':scope > .ps-o:not(.ps-o2)'); if (o) out.push([o.lang, r.dataset.ox.split(' ').map(x => +x.split(':')[1]), tx(o)]); r.querySelectorAll('.ps-o2').forEach(o => out.push([o.lang, o.dataset.ox.split(' ').map(x => +x.split(':')[1]), tx(o)])); });
  document.querySelectorAll('#rBody .tl-or').forEach(e => { if (e.lang) out.push([e.lang, null, tx(e)]); });
  return [out, document.querySelectorAll('#rBody .par-only').length, document.querySelectorAll('#rBody .par-fig').length, document.documentElement.scrollWidth - innerWidth]; }"""
bad = 0
with sync_playwright() as p:
    br = p.chromium.launch()
    for bid in ids:
        langs = [l for l in ('en', 'pi', 'my', 'th') if os.path.exists(f'content/parallel/{bid}.{l}.json')]
        D = {l: json.load(open(f'content/parallel/{bid}.{l}.json')) for l in langs}
        for mode in ('para', 'sent'):
            for vw in (1400, 390):
                pg = br.new_page(viewport={'width': vw, 'height': 850}); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.add_init_script(f"localStorage.setItem('dd-par-{bid}','\"{mode}\"');localStorage.setItem('dd-parl-{bid}','{json.dumps(langs)}')")
                pg.goto(f'{BASE}/read/{bid}/'); pg.wait_for_selector('#p-toc [data-ci]', state='attached'); pg.wait_for_selector('#rBody .par-on', state='attached')
                cis = pg.evaluate("[...new Set([...document.querySelectorAll('#p-toc [data-ci]')].map(x=>+x.dataset.ci))]"); n = len(cis)
                got, runs, figs, over = {l: {} for l in langs}, 0, 0, 0; toc = {l: '' for l in langs}
                for ci in cis:
                    pg.evaluate(f"document.querySelector('#p-toc [data-ci=\"{ci}\"]').click()"); pg.wait_for_timeout(120)
                    out, r, f, w = pg.evaluate(GET); runs += r; figs += f; over = max(over, w)
                    for l, ii, t in out:
                        if ii is None: toc[l] += L(t); continue
                        for i in ii: got[l].setdefault(i, []).append(L(t))
                for l in langs:
                    O = D[l]['orig']; tocs = {i for g in D[l]['groups'] if g.get('toc') for i in g['or']} | {x[0] for g in D[l]['groups'] if g.get('toc') for s in g['s'] for x in s['or']}
                    miss = []
                    for i, o in enumerate(O):
                        t = L(o['t'])
                        if not t or (o.get('k') == 'h' and re.fullmatch(r'\s*[A-Z]\s*', o['t'])) or o.get('k') in ('fn', 'sep') or (i in tocs and i not in got[l]): continue
                        h = got[l].get(i)
                        if not h: miss.append((i, 'whole', o['t'][:60])); continue
                        if any(t in x for x in h): continue
                        j = ''.join(h)   # 문장마다: 조각들이 문단을 덮는지 (조각에 다른 문단이 섞일 수 있어 글자 수로)
                        from collections import Counter
                        d = Counter(t) - Counter(j)
                        if d: miss.append((i, 'part', sum(d.values()), o['t'][:60]))
                    bad += len(miss); print(bid, l, mode, vw, '장', n, '빠진 원서 문단', len(miss), miss[:8], '차례 줄 문단', len(tocs))
                bad += len(errs); print('   짝 없는 원서 상자', runs, '그림', figs, '가로 넘침', over, '오류', errs[:2]); pg.close()
print('모두 통과' if not bad else f'확인할 곳 {bad}'); sys.exit(1 if bad else 0)
