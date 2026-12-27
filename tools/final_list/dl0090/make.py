#!/usr/bin/env python3
"""DL-0090 최종 교정 목록 — 교정 전 본문(커밋 46d875de)과 지금 본문을 줄마다 견주어 실제로 바뀐 낱말만 뽑음.
  python3 make.py 결과.xlsx docs.md   (한글 파일에만 있는 3곳은 HW 에 손으로)"""
import json, re, subprocess, difflib, sys, os
from collections import OrderedDict, Counter
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')
O = json.loads(subprocess.check_output(['git', '-C', R, 'show', '46d875de:content/texts/DL-0090.json']))['body'].split('\n')
N = json.load(open(R + '/content/texts/DL-0090.json'))['body'].split('\n'); assert len(O) == len(N)
F = [x for x in json.load(open(R + '/tools/dl0090_fixes.json'))]
CATS = ['오자·맞춤법', '빠알리어 한글 표기', '로마자', '띄어쓰기', '로마자와 뜻 사이 띄움']
PALI = '빠싸|팟사|옷타|빤자드|아로바|마로바|챡까|쩨따시|빔비사|나시까|도사|아호시|삼사라|빨리|따눙'
def cat(x):
    a, b = x['a'], x['b']
    if a.startswith('°°') and a.replace('°°', '').replace(' ', '') == b.replace('°°', '').replace(' ', ''): return CATS[4]
    if a.replace(' ', '') == b.replace(' ', ''): return CATS[3]
    if re.search(PALI, a): return CATS[1]
    if re.search('[A-Za-zāñ]', a) and not re.search('[가-힣]', a): return CATS[2]
    return CATS[0]
cl = lambda s: re.sub(r'°°|\*\*|\[\^\d+\]', '', s).strip()
rows = []; pg = ''
# 규칙을 차례로 적용하며 바뀐 자리를 따라감 — 규칙마다 한 줄, 앞뒤 낱말은 마지막 글에서
T = '\n'.join(O)
for x in F:
    p = 0; c = cat(x); T2 = T.replace(x['a'], x['b'])
    n = 0
    while (i := T.find(x['a'], p)) >= 0:
        pg = re.findall(r'=== (\d+)쪽', T[:i])[-1]
        l = T.rfind('\n', 0, i) + 1; e = T.find('\n', i); e = len(T) if e < 0 else e
        s0 = max(l, i - 14); e0 = min(e, i + len(x['a']) + 14)
        while s0 > l and not T[s0 - 1].isspace(): s0 -= 1
        while e0 < e and not T[e0].isspace(): e0 += 1
        A, B = cl(x['a']), cl(x['b'])
        if A == B: A, B = cl(T[s0:e0]), cl(T[s0:i] + x['b'] + T[i + len(x['a']):e0])  # 앞뒤 빈칸만 다른 곳은 앞뒤 글까지
        rows.append([c, int(pg), A, B, cl(T[s0:e0]), cl(T[s0:i] + x['b'] + T[i + len(x['a']):e0])]); p = i + len(x['a']); n += 1
    assert n == x['n'], x
    T = T2
assert T == '\n'.join(N), '지금 본문과 다름'
rows.sort(key=lambda r: (CATS.index(r[0]), r[1]))
HW = [['앞표지', '사단법인 빠디따라마', '사단법인 빤디따라마'], ['37쪽', '때만이업의', '때만이 업의'], ['54쪽', '있으면이', '있으면 이']]
f = lambda **k: Font(name='Arial', size=k.pop('size', 10), **k); W = Alignment(vertical='top', wrap_text=True); H = PatternFill('solid', start_color='E8EEF7')
wb = Workbook(); ws = wb.active; ws.title = '고친 곳'
ws['A1'] = '『의도』(DL-0090) 최종 교정 목록'; ws['A1'].font = f(size=13, bold=True)
ws['A2'] = f'실제로 고친 {len(rows)}곳입니다 (2026-12-27, 사이트 본문과 한글 파일에 똑같이 고침). 책 쪽은 인쇄된 번호이고 PDF 쪽은 한 쪽 뒤입니다. 한글 파일에서만 고친 3곳은 따로 시트에 있습니다.'; ws['A2'].font = f()
ws.append([]); ws.append(['번호', '묶음', '책 쪽', 'PDF 쪽', '고치기 전', '고친 뒤', '앞뒤 글 (고친 뒤)'])
for k, r in enumerate(rows, 1): ws.append([k, r[0], f'{r[1]}쪽', f'{r[1]+1}쪽', r[2], r[3], r[5]])
last = ws.max_row
s = wb.create_sheet('한글 파일에서만 고친 곳'); s.append(['한글 파일에서만 고친 곳 — 사이트에는 없는 글이거나 이미 띄어져 있던 곳']); s.append([]); s.append([]); s.append(['자리', '고치기 전', '고친 뒤'])
for r in HW: s.append(r)
c = wb.create_sheet('묶음별 합계'); c.append(['묶음별 고친 곳 수']); c.append([]); c.append([]); c.append(['묶음', '고친 곳 수'])
for i, n in enumerate(CATS, 5): c.append([n, f"=COUNTIF('고친 곳'!$B$5:$B${last},A{i})"])
c.append(['합계', f'=SUM(B5:B{4+len(CATS)})'])
for w, ws_ in ((ws, [6, 22, 8, 9, 30, 30, 62]), (s, [14, 30, 30]), (c, [30, 14])):
    for row in w.iter_rows(min_row=4):
        for x in row: x.font = f(bold=x.row == 4); x.alignment = W; x.fill = H if x.row == 4 else PatternFill()
    if w is not ws: w['A1'].font = f(size=13, bold=True)
    for a, v in zip('ABCDEFG', ws_): w.column_dimensions[a].width = v
    w.page_setup.orientation = 'landscape'; w.page_setup.paperSize = 9; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
ws.freeze_panes = 'A5'; ws.auto_filter.ref = f'A4:G{last}'; ws.print_title_rows = '4:4'; wb.save(sys.argv[1])
o = []
for n in CATS:
    g = OrderedDict()
    for r in rows:
        if r[0] == n: g.setdefault((r[2], r[3]), []).append(r[1])
    o += [f'## {n} ({sum(len(v) for v in g.values())}곳)', '', '| 고치기 전 | 고친 뒤 | 곳 | 책 쪽 |', '|---|---|---|---|']
    o += [f"| {a} | {b} | {len(v)} | {', '.join(map(str, OrderedDict.fromkeys(v)))} |" for (a, b), v in g.items()] + ['']
open(sys.argv[2], 'w').write('\n'.join(o)); print(len(rows), Counter(r[0] for r in rows))
