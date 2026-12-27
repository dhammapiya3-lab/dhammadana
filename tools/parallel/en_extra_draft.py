#!/usr/bin/env python3
"""영어 화면에 빠진 원서 쪽의 글 초안 뽑기 → 읽고 고쳐 content/en-extra/<ID>.txt 로 (형식은 docs/guides/en-site.md '원서에서 빠진 쪽').
  python3 tools/parallel/en_extra_draft.py <ID> 원서.pdf 3,241,242        글 쪽 (문단은 PDF 글 덩이대로)
  python3 tools/parallel/en_extra_draft.py <ID> 원서.pdf 406-422 --cols 2  찾아보기 세 칸 (칸마다 위에서 아래로, 들여쓰기는 전각 빈칸)"""
import sys, re, pymupdf
from wordfreq import zipf_frequency as Z
ID, pdf, spec = sys.argv[1:4]; cols = int(sys.argv[sys.argv.index('--cols') + 1]) if '--cols' in sys.argv else 0
P90 = {'à':'ā','ã':'ī','å':'ū','â':'Ā','ë':'ḷ','ñ':'ṭ','õ':'ṇ','ï':'ṅ','¤':'ñ','ÿ':'ṁ'}
src = open(__file__.replace('en_extra_draft', 'en_dl0073')).read()
g = {}; i0 = src.index('\nMAP = {'); exec(src[i0:src.index('\nSPACE_FIX = ', i0)], g)
def cv(s):
    t, f = s['text'], s['font']
    if ID == 'DL-0073' and ('CSX' in f or f.startswith('Arial')): t = ''.join(g['MAP'].get(c, c) for c in t)
    if ID == 'DL-0073': t = ''.join(g['SYM'].get(c, c) for c in t)
    if ID == 'DL-0090' and 'Pali' in f: t = ''.join(P90.get(c, c) for c in t)
    if ID in ('DL-0023',): t = t.replace('‖', '’').replace('―', '‘')
    return t
def join(a, b):
    m = re.search(r'([^\W\d_]+)-$', a); n = re.match(r'[^\W\d_]+', b)
    if m and n and n[0][0].islower():
        so = m[1] + n[0]; r = Z(so.lower(), 'en') > 1.2 and not Z(m[1], 'en') > 4.5 or Z(so.lower(), 'en') > 3
        print('  이음', m[1] + '-' + n[0], '→', so if r else '줄표 둠', file=sys.stderr); return (a[:-1] if r else a) + b
    return a + ' ' + b
Y0 = {('DL-0034', 406): 226, ('DL-0073', 316): 110}   # 찾아보기 첫 쪽: 머리말·약어 상자 아래부터
ps = []
for x in spec.split(','):
    a, _, b = x.partition('-'); ps += range(int(a), int(b or a) + 1)
d = pymupdf.open(pdf)
for p in ps:
    print(f'\n@@ PDF {p}\n'); pg = d[p - 1]; W = pg.rect.width; bl = []
    for b in pg.get_text('dict')['blocks']:
        L = []
        for l in b.get('lines', []):
            t = ''.join(cv(s) for s in l['spans']).replace('\xad', '-')
            if t.strip(): L.append((l['bbox'], re.sub(r'\s+', ' ', t).strip(), max(s['size'] for s in l['spans'] if s['text'].strip())))
        if L: bl.append(L)
    if cols:   # 찾아보기 3칸: 굵은 줄 = 큰 항목, 나머지는 들여쓰기만큼 전각 빈칸
        cw = {'DL-0034': .2685, 'DL-0073': .26}[ID] * W
        ls = []
        for b in pg.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                t = re.sub(r'\s+', ' ', ''.join(cv(s) for s in l['spans'])).strip(); fs = [s for s in l['spans'] if s['text'].strip()]
                if t and l['bbox'][1] > Y0.get((ID, p), 36): ls.append([min(s['origin'][1] for s in fs), fs[0]['bbox'][0], t, bool(fs[0]['flags'] & 16)])
        big = [x for x in ls if not re.fullmatch('[A-Z]', x[2])]
        x0 = min(x[1] for x in big)
        for c in range(3):
            q = sorted([x for x in ls if int((x[1] - x0 + 4) / cw) == c], key=lambda x: (round(x[0] / 2), x[1])); r = []
            for x in q:
                if r and abs(r[-1][0] - x[0]) < 3: r[-1][2] += ('' if re.match(r'[.,)]', x[2]) else ' ') + x[2]
                else: r.append(list(x))
            if not r: continue
            m = min(x[1] for x in r if not re.fullmatch('[A-Z]', x[2]))
            for x in r:
                if re.fullmatch(r'[A-Z]', x[2]): print(f'\n# {x[2]}\n'); continue
                print(('' if x[3] else '\u2003' * (1 + round((x[1] - m) / (.0135 * W)))) + x[2])
            print()
        continue
    mx = max(x[0][2] for L in bl for x in L)
    for L in bl:
        out = L[0][1]
        for u, v in zip(L, L[1:]): out = join(out, v[1]) if u[0][2] > mx - 45 else out + ('  ' if abs(u[0][1] - v[0][1]) < 3 else '\n') + v[1]
        print(out + '\n')
