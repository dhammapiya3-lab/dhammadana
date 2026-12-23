#!/usr/bin/env python3
"""python3 xlsx.py rows.json 결과.xlsx — 시트: 고친 곳 · 나중에 확인할 곳 · 묶음별 합계"""
import json,sys
from openpyxl import Workbook
from openpyxl.styles import Font,Alignment,PatternFill
R=json.load(open(sys.argv[1]))
CATS=['오자·맞춤법','빠알리어 로마자','띄어쓰기','따옴표·문장부호','빠알리어 한글 표기','글 다듬기·통일 (운영자가 정하신 꼴)']
F=Font(name='Arial',size=10);B=Font(name='Arial',size=10,bold=True);T=Font(name='Arial',size=13,bold=True)
H=PatternFill('solid',start_color='E8EEF7');W=Alignment(vertical='top',wrap_text=True)
Y=PatternFill('solid',start_color='FFF6DC')
CHECK=[
('어색한 문장','31쪽 ‘무엇을 압니까?’ 둘째 문단','이와 같이 꺼지는 순간에도 어릿어릿하게 꺼지는 것의 처음부터 시작해서 꺼짐의 끝까지 여기서 숨을 내쉼과 동시에, 혹은 조금 공기를 내보냄과 동시에 배가 꺼지기 시작합니다.','‘꺼짐의 끝까지’ 다음에 이어질 말이 없습니다. 미얀마어 원본 16쪽 (PDF 23쪽)도 말하듯이 이어진 문장이고 ‘알아차려야 합니다’ 같은 말은 없습니다. 빠진 글이 아니라 말투를 그대로 옮긴 것으로 보입니다.','그대로 두거나 쉼표만 넣기: …꺼짐의 끝까지, 여기서 숨을 내쉼과 동시에, …'),
('어색한 문장','38쪽 ‘사만냐락카나’ 소제목 바로 위 문단','조건이 부합되어 생겨나는 물질 성분, 정신 성분들의 생성과 머묾과 소멸이라는 ‘작은 순간’에 ‘순간’ 혹은 세 종류의 기간을 상카따락카나(saṅkhatalakkhaṇa)라고 부릅니다.','‘작은 순간’ 뒤의 ‘에’ 때문에 앞뒤가 이어지지 않습니다. 미얀마어 원본 27쪽 (PDF 34쪽)은 ‘생성, 머묾, 소멸이라는 작은 순간 셋, 곧 세 종류의 기간을 상카따락카나라고 부른다’는 뜻입니다.','…소멸이라는 세 가지 ‘작은 순간’, 혹은 세 종류의 기간을 상카따락카나라고 부릅니다.'),
('어색한 문장','45쪽 끝에서 둘째 문단','부름들을 알아차리면 어릿어릿하게 부르는 것부터 시작하여 부름이 끝날 때까지 끝났습니다. 저절로 보게 될 것입니다.','‘끝날 때까지 끝났습니다’가 어색합니다. 미얀마어 원본 38~39쪽 (PDF 45~46쪽)은 ‘부름을 알아차리면, 희미하게 부르기 시작해서 부름이 다할 때까지 (그 부름이) 끝나 버린다. 스스로 보게 될 것이다’라는 뜻입니다.','부름들을 알아차리면, 어릿어릿하게 부르기 시작하여 끝까지 부르고는 끝나 버립니다. 스스로 보게 될 것입니다.'),
('빠알리어 표기','12쪽','까야가따사띠(kāyagatāsati)','현재 그대로 두었음 — 교정할지 확인 필요. 빤디따라마 기준(어간·어미 ㅆ)대로면 ‘싸띠’가 됩니다.','까야가따싸띠'),
('빠알리어 표기','39쪽','아닛짜사만냐락카나(aniccasāmaññalakkhaṇa)','현재 그대로 두었음 — 교정할지 확인 필요. 빤디따라마 기준(어간·어미 ㅆ)대로면 ‘싸만냐’가 됩니다.','아닛짜싸만냐락카나'),
('띄어쓰기','6쪽 끝부분','이렇게 사라질 때에는 ‘부름, 꺼짐’으로 다시 주시해 나가면 됩니다.','‘꺼져가는’처럼 붙여 쓰기로 통일한 7곳과 같은 꼴인데, 처음 셀 때 빠져 아직 띄어 써 있습니다.','다시 주시해나가면 됩니다.'),
]
if __name__=='__main__':
    wb=Workbook(); ws=wb.active; ws.title='고친 곳'
    ws['A1']='『위빳싸나 수행방법 • 수행보고 방법 길라잡이』(DL-0086) 최종 교정 목록 — 실제로 고친 곳만'
    ws['A2']='온라인으로 읽기 본문의 교정 전 글과 지금 글을 견준 목록입니다 (2026-12-23). 쪽은 온라인으로 읽기의 쪽(1~53)이고, 고치지 않고 남겨 둔 곳은 ‘나중에 확인할 곳’ 시트에 있습니다.'
    ws['A3']='한 낱말이나 바로 붙은 낱말을 여러 번 고친 곳은 한 곳으로 묶었습니다. 찾기 쉽게 앞뒤 낱말도 함께 적었습니다.'
    for a in('A2','A3'): ws[a].font=F
    ws['A1'].font=T; ws.append([]); ws.append(['번호','묶음','쪽','고치기 전','고친 뒤','근거','곳 수'])
    for c in ws[5]: c.font=B;c.fill=H;c.alignment=W
    for k,x in enumerate(R,1): ws.append([k,x['cat'],x['page'],x['before'],x['after'],x['src'],x['n']])
    last=ws.max_row
    for row in ws.iter_rows(min_row=6,max_row=last):
        for c in row: c.font=F;c.alignment=W
    for a,w in zip('ABCDEFG',[6,22,16,46,46,30,7]): ws.column_dimensions[a].width=w
    ws.freeze_panes='A6'; ws.auto_filter.ref=f'A5:G{last}'
    c=wb.create_sheet('나중에 확인할 곳')
    c['A1']='나중에 확인할 곳 — 본문은 아직 그대로입니다'; c['A1'].font=T
    c['A2']='‘고친다면’은 제안입니다. 어색한 문장 3곳은 미얀마어 원본 『လမ်းခင်းစကားစု』와 견주었습니다 (AI가 읽은 뜻). 정하신 내용은 마지막 칸에 적으시면 됩니다.'; c['A2'].font=F
    c.append([]); c.append(['번호','종류','쪽','지금 글','어색한 점·확인할 점','고친다면 (제안)','정한 내용'])
    for x in c[4]: x.font=B;x.fill=H;x.alignment=W
    for k,x in enumerate(CHECK,1): c.append([k,*x,None])
    for row in c.iter_rows(min_row=5,max_row=c.max_row):
        for x in row: x.font=F;x.alignment=W
        row[6].fill=Y
    for a,w in zip('ABCDEFG',[6,14,22,52,46,40,30]): c.column_dimensions[a].width=w
    c.freeze_panes='A5'
    s=wb.create_sheet('묶음별 합계'); s['A1']='묶음별 고친 곳 수'; s['A1'].font=T; s.append(['묶음','고친 곳 수'])
    for x in s[2]: x.font=B;x.fill=H
    for k,n in enumerate(CATS,3): s.append([n,f"=SUMIF('고친 곳'!$B$6:$B${last},A{k},'고친 곳'!$G$6:$G${last})"])
    e=3+len(CATS); s.append(['합계',f'=SUM(B3:B{e-1})'])
    for row in s.iter_rows(min_row=3,max_row=e):
        for x in row: x.font=B if x.row==e else F
    s.column_dimensions['A'].width=40; s.column_dimensions['B'].width=14
    for w in wb: w.page_setup.orientation='landscape'; w.page_setup.fitToWidth=1; w.page_setup.fitToHeight=0; w.sheet_properties.pageSetUpPr.fitToPage=True
    wb.save(sys.argv[2])
