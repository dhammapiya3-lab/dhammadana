#!/usr/bin/env python3
"""DL-0088 최종 교정 목록 자료 — 교정 커밋마다 본문을 차례로 견주어 바뀐 자리를 따라감(앞 커밋 글 → 뒤 커밋 글).
한 낱말 안에서 여러 번 고친 곳은 한 줄(처음 글 → 마지막 글). 교정이 아닌 커밋(무단 전재 문구 빼기)은 넣지 않음 — 운영자 요청 2026-12-25.
  python3 rows.py /tmp/rows.json"""
import json, re, sys, os, subprocess, difflib
from collections import Counter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')
NP = lambda t: re.sub(r'\s*무단 전재 및 무단 복제를 금합니다\.', '', t)   # 교정이 아님 — 견주기 전에 뺌
get = lambda c: NP(json.loads(subprocess.check_output(['git', '-C', R, 'show', f'{c}:content/texts/DL-0088.json']))['body'])
C = ['62975ab5', '4136f184', 'fd2c44fe', '5bb4a2bb', '5a0941f3', '2ef2e5cb', 'ed920b30', 'd202bb94', '24e29964', '9cf15dea', '436424a8']   # 첫 줄 = 교정 전
O = get(C[0]); tok = lambda s: re.findall(r'[A-Za-zÀ-ɏḀ-ỿ]+|[가-힣]|\s|.', s, re.S)
cur = [(c, i, i + 1) for i, c in enumerate(O)]; ED = []
for a, b in zip(C, C[1:]):
    A, B = ''.join(x[0] for x in cur), get(b); assert A == get(a)
    TA, TB = tok(A), tok(B); pa = [0]
    for t in TA: pa.append(pa[-1] + len(t))
    new = []
    # 줄로 먼저 맞춰 빠르게
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A.split('\n'), B.split('\n'), autojunk=False).get_opcodes():
        la, lb = A.split('\n'), B.split('\n')
        s0 = sum(len(x) + 1 for x in la[:i1]); ta = '\n'.join(la[i1:i2]) + '\n'; tb = '\n'.join(lb[j1:j2]) + '\n'
        if tag == 'equal': new += cur[s0:s0 + len(ta)]; continue
        x, y = tok(ta), tok(tb); px = [0]
        for t in x: px.append(px[-1] + len(t))
        for tg, k1, k2, m1, m2 in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
            p, q = s0 + px[k1], s0 + px[k2]
            if tg == 'equal': new += cur[p:q]; continue
            if q > p: lo, hi = cur[p][1], cur[q - 1][2]
            else: lo = hi = cur[p - 1][2]
            ED.append((lo, hi, b)); new += [(c, lo, hi) for c in ''.join(y[m1:m2])]
    cur = new[:len(B)]
assert ''.join(x[0] for x in cur) == get(C[-1])
now = json.load(open(R + '/content/texts/DL-0088.json'))['body']
assert get(C[-1]) == now, '지금 사이트 본문과 다름'
sp = lambda c: c.isspace()
g = []
for lo, hi, s in sorted(ED):
    while lo and not sp(O[lo - 1]): lo -= 1
    while hi < len(O) and not sp(O[hi]): hi += 1
    if g and lo <= g[-1][1] + 1: g[-1][1] = max(hi, g[-1][1]); g[-1][2].add(s)
    else: g.append([lo, hi, {s}])
marks = [(m.start(), m.group(1)) for m in re.finditer(r'(?m)^=== (.*?) ?===', O)]
page = lambda p: [n for a, n in marks if a <= p][-1]
cl = lambda s: re.sub(r'\*\*|°°|^(##|\^\^|::|>>|\+\+) ', '', s).replace('\n', ' ').strip()
rows = []
for lo, hi, ss in g:
    L, H = lo, hi
    for _ in range(2):   # 앞뒤 낱말 하나씩 — 같은 줄 안에서만
        if L > 1 and O[L - 1] == ' ' and len(O[L:H]) < 14:
            L -= 1
            while L and not sp(O[L - 1]): L -= 1
        if H < len(O) and O[H] == ' ' and len(O[L:H]) < 14:
            H += 1
            while H < len(O) and not sp(O[H]): H += 1
    ix = [i for i, c in enumerate(cur) if c[1] >= L and c[2] <= H]
    b, a = O[L:H], ''.join(cur[i][0] for i in range(ix[0], ix[-1] + 1))
    rows.append(dict(page=page(lo), before=cl(b), after=cl(a), src=sorted(ss, key=C.index), lo=lo))
json.dump(rows, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
print(len(rows), '곳 · 낱개', len(ED))
for i, r in enumerate(rows, 1): print(i, r['page'], '|', r['before'], '→', r['after'], '|', ','.join(r['src']))
