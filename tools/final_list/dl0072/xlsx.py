import json,re,collections
from openpyxl import Workbook
from openpyxl.styles import Font,Alignment,PatternFill
R=json.load(open('/tmp/d72fin/rows2.json'))
CATS=['띄어쓰기','문장부호','맞춤법·오자·음역','낱말·문장 다듬기']
wb=Workbook(); ws=wb.active; ws.title='고친 곳'
F=Font(name='Arial',size=10); B=Font(name='Arial',size=10,bold=True); T=Font(name='Arial',size=13,bold=True)
ws['A1']='『재가 불자와 관련된 빅쿠 계율』(DL-0072) 최종 교정 목록 — 실제로 고친 곳만'; ws['A1'].font=T
ws['A2']='교정 전 본문(커밋 55172d9, 2026-12-15 처음 만든 본문 — 인쇄본 PDF 글자)과 지금 사이트 본문을 쪽마다 맞대어 실제로 바뀐 글자만 뽑음. 담마다야다 반떼가 성북점자도서관 데이지 입력 파일에 파랑·빨강으로 표시한 교정과, 반떼가 몇 곳만 고친 표현을 책 전체에 같은 꼴로 맞춘 곳(운영자 결정)을 넣음. 고치지 않기로 한 곳(95쪽 ‘있는데’, ‘한편 그때’ 9곳, 33쪽 ‘구걸하는 자’·94쪽 ‘구걸의 형태’, 32쪽 마지막 ‘절반 이하로’ 등)은 넣지 않음.'; ws['A2'].font=F
ws['A3']='쪽은 사이트 쪽 이름(인쇄본 PDF 쪽). 미주(131쪽~)는 반떼 교정 파일의 쪽과 다를 수 있음. 굵게·기울임 표시는 빼고, 짧은 고침은 앞뒤 낱말까지 보임. 한 자리를 여러 번 고친 곳은 한 줄. ⏎ 는 줄 바꿈. ‘근거’의 번호는 반떼 교정 표시 검토 문서의 번호.'; ws['A3'].font=F
for c in ('A2','A3'): ws[c].alignment=Alignment(wrap_text=True,vertical='top')
ws.merge_cells('A2:G2'); ws.merge_cells('A3:G3'); ws.row_dimensions[2].height=58; ws.row_dimensions[3].height=44
ws.append([]); ws.append(['번호','묶음','쪽','고치기 전','고친 뒤','근거','곳 수'])
for c in ws[5]: c.font=B; c.fill=PatternFill('solid',start_color='E8EEF7'); c.alignment=Alignment(vertical='center',wrap_text=True)
for k,x in enumerate(R,1): ws.append([k,x['cat'],x['page'],x['before'],x['after'],x['src'],x['n']])
last=ws.max_row
for row in ws.iter_rows(min_row=6,max_row=last):
    for c in row: c.font=F; c.alignment=Alignment(vertical='top',wrap_text=True)
for col,w in zip('ABCDEFG',[6,16,8,46,46,40,7]): ws.column_dimensions[col].width=w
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
s.column_dimensions['A'].width=22; s.column_dimensions['B'].width=12; s.column_dimensions['C'].width=10
s[f'A{e+2}']='반떼 교정 표시가 있는 곳과 같은 꼴 통일(반떼 표시는 없으나 운영자 결정으로 같은 표현을 맞춘 곳)은 ‘고친 곳’ 시트 ‘근거’ 칸으로 가를 수 있음.'; s[f'A{e+2}'].font=F
s.append(['근거','고친 곳 수'])
for c in s[e+3]: c.font=B
for k,(lab,pat) in enumerate([('반떼 교정 표시','반떼 교정*'),('같은 꼴 통일','같은 꼴 통일*')],e+4):
    s.append([lab,f"=SUMIF('고친 곳'!$F$6:$F${last},\"{pat}\",'고친 곳'!$G$6:$G${last})"])
    for c in s[k]: c.font=F
wb.save('/tmp/d72fin/out/DL-0072_최종_교정_목록.xlsx')
print(last-5,collections.Counter(x['cat'] for x in R),collections.Counter('통일' if x['src'].startswith('같은') else '반떼' for x in R))
