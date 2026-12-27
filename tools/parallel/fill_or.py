#!/usr/bin/env python3
"""묶음에 든 원서 문단인데 문장 짝에서 빠진 원서 문장을 '원서만 있는 줄'로 제자리에 넣음 (2026-12-28 DL-0091)
align.py 는 한국어 문단이 없는 묶음을 버리므로, 묶음 경계에 있던 짝 없는 원서 문장이 '문장마다' 보기에서 사라질 수 있다.
  python3 tools/parallel/fill_or.py <ID> <말> [--write]   — 두 번 돌려도 같음. 글자는 그대로, 자리만 더함."""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bid, lang = sys.argv[1:3]; f = f'{R}/content/parallel/{bid}.{lang}.json'
raw = open(f, encoding='utf-8').read(); D = json.loads(raw); O = D['orig']; n = 0
rows = {}
for g in D['groups']:
    if g.get('toc'): continue
    for s in g['s']:
        for i, a, b in s['or']: rows.setdefault(i, []).append((a, b, g, s))
for i, L in rows.items():
    t = O[i]['t']; L.sort(key=lambda x: x[:2]); gaps = []; p = 0
    for a, b, *_ in L + [(len(t), len(t))]:
        if a > p and t[p:a].strip():
            x = p + len(t[p:a]) - len(t[p:a].lstrip()); gaps.append((x, p + len(t[p:a].rstrip())))
        p = max(p, b)
    for a, b in gaps:
        prev = [r for r in L if r[1] <= a]; nxt = [r for r in L if r[0] >= b]
        g, s, d = (prev[-1][2], prev[-1][3], 1) if prev else (nxt[0][2], nxt[0][3], 0)
        k = next(x for x, y in enumerate(g['s']) if y is s) + d
        g['s'].insert(k, {'ko': [], 'or': [[i, a, b]]}); n += 1
        print('원서만 있는 줄 더함', i, repr(t[a:b][:60]))
if '--write' in sys.argv and n: open(f, 'w', encoding='utf-8').write(json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ('\n' if raw.endswith('\n') else ''))
print(f'{bid} {lang}: 더한 곳 {n}')
