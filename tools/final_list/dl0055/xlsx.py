"""DL-0055 최종 교정 목록 엑셀 (2026-12-06) — /tmp/d55fin/rows2.json(spans.py + 분류)에서"""
import json,re
from openpyxl import Workbook
from openpyxl.styles import Font,Alignment,PatternFill
R=json.load(open('/tmp/d55fin/rows2.json'))
CATS=['띄어쓰기','같은 표기 통일','맞춤법·오자·문장부호·음역','따옴표·괄호','로마자','문장·내용']
pk=lambda p:int(re.match(r'\d+',p).group()) if re.match(r'\d+',p) else 0
R.sort(key=lambda x:(CATS.index(x['cat']),pk(x['page']),x['pi'],x['pos']))
json.dump(R,open('/tmp/d55fin/rows3.json','w'),ensure_ascii=False)
wb=Workbook(); ws=wb.active; ws.title='고친 곳'
F=Font(name='Arial',size=10); B=Font(name='Arial',size=10,bold=True); T=Font(name='Arial',size=13,bold=True)
ws['A1']='『마하시 사야도의 12연기』(DL-0055) 최종 교정 목록 — 실제로 고친 곳만'; ws['A1'].font=T
ws['A2']='처음 본문(교정 파일에서 만든 첫 본문, 커밋 ef2c1cc)과 지금 사이트 본문을 쪽마다 맞대어 실제로 바뀐 글자만 뽑음(1회차·2회차 쪽마다 읽기 가·나·표기 통일·원서 대조 뒤 결정, 모두 2026-12-06). 본문을 처음 만들 때 넣은 운영자 교정 5곳(교정 파일 오자)도 함께 넣음. 고치지 않기로 한 곳은 넣지 않음.'; ws['A2'].font=F
ws['A3']='굵게 등 꾸밈 표시는 빼고 보임. 짧은 고침은 앞뒤 낱말까지 보임. 한 자리를 여러 번 고친 곳은 한 줄(처음 글 → 마지막 글), ‘근거’는 마지막 글이 들어간 회차. ⏎ 는 줄 바꿈.'; ws['A3'].font=F
ws.append([]); ws.append(['번호','묶음','쪽','고치기 전','고친 뒤','근거 (회차)','곳 수'])
for c in ws[5]: c.font=B; c.fill=PatternFill('solid',start_color='E8EEF7'); c.alignment=Alignment(vertical='center',wrap_text=True)
for k,x in enumerate(R,1): ws.append([k,x['cat'],x['page'],x['before'],x['after'],x['src'],x['n']])
last=ws.max_row
for row in ws.iter_rows(min_row=6,max_row=last):
    for c in row: c.font=F; c.alignment=Alignment(vertical='top',wrap_text=True)
for col,w in zip('ABCDEFG',[6,20,9,48,48,38,7]): ws.column_dimensions[col].width=w
ws.freeze_panes='A6'; ws.auto_filter.ref=f'A5:G{last}'
s=wb.create_sheet('묶음별 합계'); s['A1']='묶음별 고친 곳 수'; s['A1'].font=T
s.append(['묶음','고친 곳 수','줄 수'])
for c in s[2]: c.font=B; c.fill=PatternFill('solid',start_color='E8EEF7')
for k,cn in enumerate(CATS,3):
    s.append([cn,f"=SUMIF('고친 곳'!$B$6:$B${last},A{k},'고친 곳'!$G$6:$G${last})",f"=COUNTIF('고친 곳'!$B$6:$B${last},A{k})"])
e=3+len(CATS); s.append(['합계',f'=SUM(B3:B{e-1})',f'=SUM(C3:C{e-1})'])
for row in s.iter_rows(min_row=3,max_row=e):
    for c in row: c.font=F
for c in s[e]: c.font=B
s.column_dimensions['A'].width=28; s.column_dimensions['B'].width=12; s.column_dimensions['C'].width=10
s[f'A{e+2}']='‘같은 표기 통일’: 한글 음역 바로 뒤 로마자를 괄호 없이 붙여 씀(보디삿따Bodhisatta), 위빠사나 → 위빳사나, Sayadaw·Mahā- 이름 표기. ‘문장·내용’: 뜻을 바로잡은 곳(운영자가 정한 글·원서 대조 뒤 결정).'; s[f'A{e+2}'].font=F
wb.save('/tmp/d55fin/out/DL-0055_최종_교정_목록.xlsx')
import collections; print(last-5, collections.Counter(x['cat'] for x in R))
