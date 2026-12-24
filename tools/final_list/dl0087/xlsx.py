#!/usr/bin/env python3
"""python3 xlsx.py rows.json 결과.xlsx — 시트: 고친 곳 · 검토해볼 부분 · 묶음별 합계 (만든 뒤 recalc)"""
import json, sys
from openpyxl import Workbook
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from openpyxl.styles import Font, Alignment, PatternFill
R = json.load(open(sys.argv[1]))
CATS = ['오자·빠진 글자', '빠알리어·미얀마어 한글 표기', '글 다듬기', '띄어쓰기', '따옴표']
F = Font(name='Arial', size=10); B = Font(name='Arial', size=10, bold=True); T = Font(name='Arial', size=13, bold=True)
H = PatternFill('solid', start_color='E8EEF7'); Y = PatternFill('solid', start_color='FFF6DC')
W = Alignment(vertical='top', wrap_text=True)
CHECK = [('37쪽 아래쪽, 38쪽으로 이어지는 문장', '화면용 PDF 33쪽 (PDF 36쪽)',
  ('주시하기에 주시되어지는 대상에 마음이 ', '고정되어 떨어지게 되어', ' 항상하지 않은 모습, 고통스러운 모습, 그것들 고유의 특성들대로 되어지는 모습들을 알게 되면, 얼마나 좋은 감각적 대상들과 만나게 되든, 기꺼워하는 딴하(갈애)가 생기지 않게 되기에 극단적인 한쪽에서 벗어나게 됩니다.'),
  '화면용 PDF 와 데이지용 한글 파일의 글이 같아서 입력 실수로 보이지는 않습니다. ‘고정되어’(대상에 붙음)와 ‘떨어지게’(대상에서 떨어짐으로도 읽힘)가 서로 반대로 들립니다. ‘마음이 대상 위로 떨어져 거기에 머문다’는 뜻으로 옮긴 말일 수 있으나, 원문을 확인하지 못한 짐작입니다.',
  '마음이 대상에 머무는 뜻이 맞다면: …대상에 마음이 고정되어 항상하지 않은 모습, …\n원문이나 옮긴이께 확인한 뒤 정하시는 것이 안전합니다.')]
wb = Workbook(); ws = wb.active; ws.title = '고친 곳'
ws['A1'] = '『담마짝까(dhammacakka, 법륜)란 무엇인가?』(DL-0087) 최종 교정 목록 — 실제로 고친 곳만'; ws['A1'].font = T
ws['A2'] = '온라인으로 읽기 본문의 교정 전 글과 지금 글을 견준 목록입니다 (2026-12-24). 쪽은 종이책 쪽(3~42쪽)이고 온라인으로 읽기의 쪽과 같습니다.'
ws['A3'] = '한 낱말이나 바로 붙은 낱말을 여러 번 고친 곳은 한 곳으로 묶었고, 찾기 쉽게 앞뒤 낱말도 함께 적었습니다. 고치지 않고 남겨 둔 문장은 ‘검토해볼 부분’ 시트에 있습니다.'
for a in ('A2', 'A3'): ws[a].font = F
ws.append([]); ws.append(['번호', '묶음', '쪽', '고치기 전', '고친 뒤', '근거', '곳 수'])
for c in ws[5]: c.font = B; c.fill = H; c.alignment = W
for k, x in enumerate(R, 1): ws.append([k, x['cat'], x['page'], x['before'], x['after'], x['src'], x['n']])
last = ws.max_row
for row in ws.iter_rows(min_row=6, max_row=last):
    for c in row: c.font = F; c.alignment = W; c.quotePrefix = False
for a, w in zip('ABCDEFG', [6, 26, 12, 44, 44, 34, 7]): ws.column_dimensions[a].width = w
ws.freeze_panes = 'A6'; ws.auto_filter.ref = f'A5:G{last}'; ws.print_title_rows = '5:5'
c = wb.create_sheet('검토해볼 부분')
c['A1'] = '검토해볼 부분 — 본문은 아직 그대로입니다'; c['A1'].font = T
c['A2'] = '빨간 글자가 살펴볼 곳입니다. ‘고친다면’은 제안이고, 정하신 내용은 노란 칸에 적으시면 됩니다.'; c['A2'].font = F
c.append([]); c.append(['번호', '종이책 쪽', '화면용 PDF 쪽', '지금 글', '살펴볼 점', '고친다면 (제안)', '정한 내용'])
for x in c[4]: x.font = B; x.fill = H; x.alignment = W
fn = InlineFont(rFont='Arial', sz=10); rd = InlineFont(rFont='Arial', sz=10, color='FFC00000', b=True)
for k, (p, q, (a, m, z), why, fix) in enumerate(CHECK, 1):
    c.append([k, p, q, None, why, fix, None]); r = c.max_row
    for x in c[r]: x.font = F; x.alignment = W
    c.cell(r, 4).value = CellRichText(TextBlock(fn, a), TextBlock(rd, m), TextBlock(fn, z))
    c.cell(r, 7).fill = Y; c.row_dimensions[r].height = 150
for a, w in zip('ABCDEFG', [6, 20, 16, 50, 46, 40, 28]): c.column_dimensions[a].width = w
s = wb.create_sheet('묶음별 합계'); s['A1'] = '묶음별 고친 곳 수'; s['A1'].font = T; s.append(['묶음', '고친 곳 수'])
for x in s[2]: x.font = B; x.fill = H
for k, n in enumerate(CATS, 3): s.append([n, f"=SUMIF('고친 곳'!$B$6:$B${last},A{k},'고친 곳'!$G$6:$G${last})"])
e = 3 + len(CATS); s.append(['합계', f'=SUM(B3:B{e-1})'])
for row in s.iter_rows(min_row=3, max_row=e):
    for x in row: x.font = B if x.row == e else F
s.column_dimensions['A'].width = 40; s.column_dimensions['B'].width = 14
for w in wb: w.page_setup.orientation = 'landscape'; w.page_setup.paperSize = 9; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(sys.argv[2])
