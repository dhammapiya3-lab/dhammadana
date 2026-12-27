#!/usr/bin/env python3
"""DL-0073 원서 — 영어 원서 192쪽 (PDF 209쪽)은 표가 있는 쪽이라 글 뽑기에서 통째로 빠져, 표 아래 두 줄이 없이 다음 쪽 'method; taught by …' 부터
시작하던 것을 바로잡음 (2026-12-28). 짝의 원서 글자 자리도 그만큼 옮김. 짝짓기를 다시 돌린 뒤에도 돌릴 것(두 번 돌려도 같음)."""
import json, os
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../content/parallel/DL-0073.en.json')
raw = open(f).read(); d = json.loads(raw)
A = 'Discerning, in this way, the five aggregates of the past, present, and future, and also discerning their causal relation, is what we call the fifth '
i = next((n for n, o in enumerate(d['orig']) if o['t'].startswith('method; taught by the Venerable Sāriputta')), None)
if i is None: print('이미 고침'); raise SystemExit
o = d['orig'][i]; o['t'] = A + o['t']; o['pg'], o['pdf'] = '192', 209
for g in d['groups']:
    for s in g.get('s') or []:
        for r in s.get('or') or []:
            if r[0] == i: r[1] = 0 if r[1] == 0 else r[1] + len(A); r[2] += len(A)
ind = 1 if '\n "' in raw[:200] else None
s = json.dumps(d, ensure_ascii=False, indent=ind, separators=None if ind else ((', ', ': ') if '": ' in raw[:80] else (',', ':')))
open(f, 'w').write(s + ('\n' if raw.endswith('\n') else ''))
print('고침: 원서 문단', i)
