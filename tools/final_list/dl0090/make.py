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
PALI = '요니소|꾸살라|빠싸|팟사|옷타|빤자드|아로바|마로바|챡까|쩨따시|빔비사|나시까|도사|아호시|삼사라|빨리|따눙'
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
# 검토한 부분 — 영어 원서와 뜻이 다른 곳 (운영자 요청 2026-12-27: 고치지 않고 따로 넣음, 고친 곳 수에 안 들어감). '*…*' 는 빨간 글자, 원서 번역은 AI
CHECK = [
 (1, '편집 : Anthony Billings & Maung Tin-Wa / *번역* : Pat McMahan', 'iii쪽 (PDF 3쪽)', '*transcription* by Pat McMahan', 'Pat McMahan *녹취*', '‘번역’이 아니라 ‘녹취’(말을 글로 옮겨 적음)입니다.', '녹취 : Pat McMahan'),
 (29, '잘못된 견해라는 것은 어떤 것이 영원하고 만족스러운 것이며 존재는 *영혼이나 자아自我의 소유 안에 있다*는 믿음을 갖는 것입니다.', '19쪽 (PDF 21쪽)', 'Wrong view is having the belief that things are permanent, satisfactory, and one *is in possession of a soul or self*.', '잘못된 견해란 모든 것이 영원하고 만족스러우며, 사람이 *영혼이나 자아를 가지고 있다*고 믿는 것이다.', '‘영혼이나 자아를 가지고 있다’는 뜻입니다.', '영혼이나 자아自我를 가지고 있다는'),
 (32, '이러한 확신과 이해를 통해서 사람들은 가치 있는 행위를 행하게 되고, 그리고 만약 *업을 이해하고 그로 인해 얻어지는 정신적 결과로* 이러한 공덕행이 이루어진다면 그것은 최상의 공덕행이 됩니다.', '21쪽 (PDF 23쪽)', 'With this belief and knowledge, one does meritorious deeds, and these meritorious deeds are the best meritorious deeds if they are done *with knowledge of kamma and its results in mind*.', '이러한 믿음과 앎으로 사람들은 공덕행을 하며, *업과 그 결과에 대한 앎을 마음에 두고* 한다면 그것은 최상의 공덕행이다.', '‘업과 그 결과를 알고 마음에 두고’라는 뜻입니다. ‘정신적 결과’라는 말은 원서에 없습니다.', '업과 그 결과를 알고 마음에 두면서'),
 (32, '만약 당신이 가치 있는 행위를 하면서 업을 *이해하기 바란다면*, 당신의 행위는 집착 없음ㆍ성냄 없음ㆍ어리석음 없음이라는 세 가지 선한 뿌리와', '21쪽 (PDF 23쪽)', 'If you *invoke the knowledge of kamma* when you do meritorious deeds, then your deeds are said to have three wholesome roots, which are non-attachment, non-anger, and non-delusion.', '공덕행을 할 때 *업에 대한 앎을 떠올린다면*, 그 행위는 집착 없음·성냄 없음·어리석음 없음이라는 세 가지 선한 뿌리를 지닌다고 말한다.', '‘업에 대한 앎을 떠올린다면’이라는 뜻입니다. 바로 앞 줄의 다음 문장이고, 33쪽으로 이어집니다.', '업에 대한 앎을 떠올린다면'),
 (41, '일곱 가지의 쩨따씨까는 감각적이거나 정신적인 인상(팟싸phassa), 느낌(웨다나vedanā), *지각 작용(산냐saññā), 집중(에깍가따ekaggatā)*, 생명력(지위따jīvita), 그리고 주의력(마나씨까라manasikāra)입니다.', '26쪽 (PDF 28쪽)', 'These seven cetasikas are sensorial or mental impression (phassa), feeling (vedanā), perception (saññā), *volition (cetanā)*, concentration (ekaggatā), vitality (jīvita), and advertence (manasikāra).', '이 일곱 가지 쩨따씨까는 감각적이거나 정신적인 인상, 느낌, 지각, *의도(쩨따나)*, 집중, 생명력, 주의력이다.', '일곱 가지라고 했으나 의도(쩨따나)가 빠져 여섯 가지만 있습니다.', '지각 작용(산냐saññā), 의도(쩨따나cetanā), 집중(에깍가따ekaggatā)'),
 (52, '그러나 다음 생 이후의 생에서 결과를 주는 업은 그 존재가 *늘 감정을 지니고 있는 존재*에서 벗어나지 못하는 한 절대로 쓸모없게 될 수 없습니다.', '34쪽 (PDF 36쪽)', 'But the kamma giving results in lives after the next life never becomes defunct as long as one does not escape from the *always sentiment beings*.', '그러나 다음 생 이후의 생들에서 결과를 주는 업은 *늘 의식이 있는 존재*에서 벗어나지 못하는 한 결코 쓸모없게 되지 않는다. (sentient 로 보고 옮김)', '원서의 sentiment 는 sentient(의식이 있는)의 오식으로 보입니다. 한국어판은 오식 그대로 ‘감정’으로 옮긴 것 같습니다.', '늘 의식이 있는 존재'),
]
f = lambda **k: Font(name='Arial', size=k.pop('size', 10), **k); W = Alignment(vertical='top', wrap_text=True); H = PatternFill('solid', start_color='E8EEF7')
wb = Workbook(); ws = wb.active; ws.title = '고친 곳'
ws['A1'] = '『의도』(DL-0090) 최종 교정 목록'; ws['A1'].font = f(size=13, bold=True)
ws['A2'] = f'실제로 고친 {len(rows)}곳입니다 (2026-12-27, 사이트 본문과 한글 파일에 똑같이 고침). 책 쪽은 인쇄된 번호이고 PDF 쪽은 한 쪽 뒤입니다. 한글 파일에서만 고친 3곳은 따로 시트에 있습니다. 고치지 않고 둔 6곳은 ‘검토한 부분’ 시트에 있습니다.'; ws['A2'].font = f()
ws.append([]); ws.append(['번호', '묶음', '책 쪽', 'PDF 쪽', '고치기 전', '고친 뒤', '앞뒤 글 (고친 뒤)'])
for k, r in enumerate(rows, 1): ws.append([k, r[0], f'{r[1]}쪽', f'{r[1]+1}쪽', r[2], r[3], r[5]])
last = ws.max_row
s = wb.create_sheet('한글 파일에서만 고친 곳'); s.append(['한글 파일에서만 고친 곳 — 사이트에는 없는 글이거나 이미 띄어져 있던 곳']); s.append([]); s.append([]); s.append(['자리', '고치기 전', '고친 뒤'])
for r in HW: s.append(r)
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
ck = wb.create_sheet('검토한 부분', 1); ck.append([f'검토한 부분 — 영어 원서와 뜻이 다른 곳 ({len(CHECK)}곳, 본문은 고치지 않음)'])
ck.append(['영어 원서 Volition(1999)과 견주다 찾은 곳입니다. 고친 곳 수에는 들어 있지 않습니다. 빨간 글자가 살펴본 곳입니다. 원서 번역은 AI가 옮긴 글이고 ‘고친다면’은 제안입니다. 정하신 내용은 노란 칸에 적으시면 됩니다.']); ck.append([])
ck.append(['번호', '책 쪽', 'PDF 쪽', '지금 글 (그대로 둠)', '영어 원서 쪽', '영어 원서', '원서 번역', '다른 점', '고친다면 (제안)', '정한 내용'])
_n = InlineFont(rFont='Arial', sz=10); _r = InlineFont(rFont='Arial', sz=10, color='FFC00000', b=True)
rich = lambda t: CellRichText(*[TextBlock(_r if i % 2 else _n, y) for i, y in enumerate(t.split('*')) if y])
for k, (p, a, ep, e, t, why, fix) in enumerate(CHECK, 1): ck.append([k, f'{p}쪽', f'{p+1}쪽', rich(a), ep, rich(e), rich(t), why, fix, None])
c = wb.create_sheet('묶음별 합계'); c.append(['묶음별 고친 곳 수']); c.append([]); c.append([]); c.append(['묶음', '고친 곳 수'])
for i, n in enumerate(CATS, 5): c.append([n, f"=COUNTIF('고친 곳'!$B$5:$B${last},A{i})"])
c.append(['합계', f'=SUM(B5:B{4+len(CATS)})'])
for w, ws_ in ((ck, [6, 8, 9, 40, 12, 40, 38, 30, 28, 22]), (ws, [6, 22, 8, 9, 30, 30, 62]), (s, [14, 30, 30]), (c, [30, 14])):
    for row in w.iter_rows(min_row=4):
        for x in row: x.font = f(bold=x.row == 4); x.alignment = W; x.fill = H if x.row == 4 else PatternFill()
    if w is not ws: w['A1'].font = f(size=13, bold=True)
    for a, v in zip('ABCDEFGHIJ', ws_): w.column_dimensions[a].width = v
    w.page_setup.orientation = 'landscape'; w.page_setup.paperSize = 9; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
for r in range(5, 5 + len(CHECK)): ck.cell(r, 10).fill = PatternFill('solid', start_color='FFF6DC')
ck['A2'].font = f(); ck.freeze_panes = 'A5'; ck.print_title_rows = '4:4'
ws.freeze_panes = 'A5'; ws.auto_filter.ref = f'A4:G{last}'; ws.print_title_rows = '4:4'; wb.save(sys.argv[1])
o = []
for n in CATS:
    g = OrderedDict()
    for r in rows:
        if r[0] == n: g.setdefault((r[2], r[3]), []).append(r[1])
    o += [f'## {n} ({sum(len(v) for v in g.values())}곳)', '', '| 고치기 전 | 고친 뒤 | 곳 | 책 쪽 |', '|---|---|---|---|']
    o += [f"| {a} | {b} | {len(v)} | {', '.join(map(str, OrderedDict.fromkeys(v)))} |" for (a, b), v in g.items()] + ['']
open(sys.argv[2], 'w').write('\n'.join(o)); print(len(rows), Counter(r[0] for r in rows))
