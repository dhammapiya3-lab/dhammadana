#!/usr/bin/env python3
"""python3 xlsx.py rows.json 결과.xlsx — 시트: 고친 곳 · 미얀마어 원문 · 나중에 확인할 곳 · 묶음별 합계
미얀마 글자 칸은 윈도에 들어 있는 글꼴 Myanmar Text, 인쇄본 그림(orig_27·16·38.png)도 함께."""
import json,sys,os
from openpyxl import Workbook
from openpyxl.drawing.image import Image
from openpyxl.styles import Font,Alignment,PatternFill
R=json.load(open(sys.argv[1]))
CATS=['오자·맞춤법','빠알리어 로마자','띄어쓰기','따옴표·문장부호','빠알리어 한글 표기','글 다듬기·통일 (운영자가 정하신 꼴)']
F=Font(name='Arial',size=10);B=Font(name='Arial',size=10,bold=True);T=Font(name='Arial',size=13,bold=True)
H=PatternFill('solid',start_color='E8EEF7');W=Alignment(vertical='top',wrap_text=True)
Y=PatternFill('solid',start_color='FFF6DC')
CHECK=[
('어색한 문장','31쪽 ‘무엇을 압니까?’ 둘째 문단','이와 같이 꺼지는 순간에도 어릿어릿하게 꺼지는 것의 처음부터 시작해서 꺼짐의 끝까지 여기서 숨을 내쉼과 동시에, 혹은 조금 공기를 내보냄과 동시에 배가 꺼지기 시작합니다.','‘꺼짐의 끝까지’ 다음에 이어질 말이 없습니다. 미얀마어 원본 16쪽 (PDF 23쪽)도 말하듯이 이어진 문장이고 ‘알아차려야 합니다’ 같은 말은 없습니다. 빠진 글이 아니라 말투를 그대로 옮긴 것으로 보입니다.','그대로 두거나 쉼표만 넣기: …꺼짐의 끝까지, 여기서 숨을 내쉼과 동시에, …'),
('어색한 문장','45쪽 끝에서 둘째 문단','부름들을 알아차리면 어릿어릿하게 부르는 것부터 시작하여 부름이 끝날 때까지 끝났습니다. 저절로 보게 될 것입니다.','‘끝날 때까지 끝났습니다’가 어색합니다. 미얀마어 원본 38~39쪽 (PDF 45~46쪽)은 ‘부름을 알아차리면, 희미하게 부르기 시작해서 부름이 다할 때까지 (그 부름이) 끝나 버린다. 스스로 보게 될 것이다’라는 뜻입니다.','부름들을 알아차리면, 어릿어릿하게 부르기 시작하여 끝까지 부르고는 끝나 버립니다. 스스로 보게 될 것입니다.'),
('빠알리어 표기','12쪽','까야가따사띠(kāyagatāsati)','현재 그대로 두었음 — 교정할지 확인 필요. 빤디따라마 기준(어간·어미 ㅆ)대로면 ‘싸띠’가 됩니다.','까야가따싸띠'),
('빠알리어 표기','39쪽','아닛짜사만냐락카나(aniccasāmaññalakkhaṇa)','현재 그대로 두었음 — 교정할지 확인 필요. 빤디따라마 기준(어간·어미 ㅆ)대로면 ‘싸만냐’가 됩니다.','아닛짜싸만냐락카나'),
]
MY=[('38쪽 ‘사만냐락카나’ 소제목 바로 위 문단',
'조건이 부합되어 생겨나는 물질 성분, 정신 성분들의 생성과 머묾과 소멸이라는 ‘작은 순간’에 ‘순간’ 혹은 세 종류의 기간을 상카따락카나(saṅkhatalakkhaṇa)라고 부릅니다.',
'조건이 부합되어 생겨나는 물질 성분, 정신 성분들의 생성과 머묾과 소멸이라는 작은 순간 셋, 혹은 세 종류의 기간을 상카따락카나(saṅkhatalakkhaṇa)라고 부릅니다.',
'『လမ်းခင်းစကားစု』 27쪽 (PDF 34쪽), 아래 문단',
'အကြောင်းတိုက်ဆိုင်လို့ ဖြစ်ပေါ်လာတဲ့ ရုပ်ဓာတ် နာမ်ဓာတ်တို့ရဲ့ ဖြစ်မှု,တည်မှု,ပျက်မှု ခဏငယ် သုံးချက် (ဝါ) အခိုက်အတန့် သုံးမျိုးကို သင်္ခတလက္ခဏာလို့ ခေါ်တယ်။',
'ခဏငယ် သုံးချက် = 작은 순간 셋\n(ဝါ) = 혹은, 곧\nအခိုက်အတန့် သုံးမျိုးကို = 세 종류의 기간을\nသင်္ခတလက္ခဏာလို့ ခေါ်တယ် = 상카따락카나라고 부른다','orig_27.png')]
MY+=[('31쪽 ‘무엇을 압니까?’ 둘째 문단',CHECK[0][2],'',
'『လမ်းခင်းစကားစု』 16쪽 (PDF 23쪽), 본문 4~7째 줄',
'ထို့အတူပဲ ပိန်တဲ့အခိုက်အတန့်မှာလည်းပဲ ရိပ်ရိပ်ကလေး ပိန်စကနေ စပြီးတော့ ပိန်ဆုံးသွားတဲ့အထိ ဒီက ရှိုက်လိုက်တာနဲ့ (သို့မဟုတ်) နည်းနည်းလေး လေထုတ်လိုက်တာနဲ့ ဝမ်းဗိုက်က ပိန်စပြုပြီ၊',
'ထို့အတူပဲ ပိန်တဲ့အခိုက်အတန့်မှာလည်းပဲ = 이와 같이 꺼지는 순간에도\nရိပ်ရိပ်ကလေး ပိန်စကနေ စပြီးတော့ = 어릿어릿하게 꺼지는 것의 처음부터 시작해서\nပိန်ဆုံးသွားတဲ့အထိ = 꺼짐이 끝날 때까지\nဒီက ရှိုက်လိုက်တာနဲ့ = 여기서 숨을 쉬자마자\n(သို့မဟုတ်) နည်းနည်းလေး လေထုတ်လိုက်တာနဲ့ = 혹은 조금 공기를 내보내자마자\nဝမ်းဗိုက်က ပိန်စပြုပြီ = 배가 꺼지기 시작한다','orig_16.png'),
('45쪽 끝에서 둘째 문단',CHECK[1][2],'',
'『လမ်းခင်းစကားစု』 38~39쪽 (PDF 45~46쪽), 38쪽 끝 두 줄과 39쪽 첫 줄',
'ဟော ဖောင်းတာလေးတွေ မှတ်လိုက်ရင် ရိပ်ရိပ်ကလေး ဖောင်းတာက စပြီး ဖောင်းဆုံးသွားတဲ့ အထိ အဆုံးသတ်သွားပြီ၊ ကိုယ်တိုင် မြင်လာမယ်။',
'ဖောင်းတာလေးတွေ မှတ်လိုက်ရင် = 부름들을 알아차리면\nရိပ်ရိပ်ကလေး ဖောင်းတာက စပြီး = 어릿어릿하게 부르는 것부터 시작하여\nဖောင်းဆုံးသွားတဲ့ အထိ = 부름이 끝날 때까지\nအဆုံးသတ်သွားပြီ = 끝나 버린다\nကိုယ်တိုင် မြင်လာမယ် = 스스로 보게 될 것이다','orig_38.png')]
M=Font(name='Myanmar Text',size=11)
if __name__=='__main__':
    wb=Workbook(); ws=wb.active; ws.title='고친 곳'
    ws['A1']='『위빳싸나 수행방법 • 수행보고 방법 길라잡이』(DL-0086) 최종 교정 목록 — 실제로 고친 곳만'
    ws['A2']='온라인으로 읽기 본문의 교정 전 글과 지금 글을 견준 목록입니다 (2026-12-24). 쪽은 온라인으로 읽기의 쪽(1~53)이고, 고치지 않고 남겨 둔 곳은 ‘나중에 확인할 곳’ 시트에, 고친 곳(38쪽)과 남겨 둔 문장(31·45쪽)의 미얀마어 원문은 ‘미얀마어 원문’ 시트에 있습니다.'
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
    m=wb.create_sheet('미얀마어 원문')
    m['A1']='미얀마어 원문 — 고친 곳의 근거와 나중에 확인할 문장'; m['A1'].font=T
    m['A2']='38쪽은 원문에 맞추어 고친 곳이고, 31쪽·45쪽은 본문을 그대로 둔 곳입니다. 원문은 스캔본에서 옮겨 적은 글이고, 인쇄본 그림을 함께 넣었습니다. 낱말 뜻은 AI가 읽은 뜻입니다.'; m['A2'].font=F
    r=4
    for pg,a,b,src,my,gl,img in MY:
        for k,v,h,f in[('쪽',pg,18,F)]+([('고치기 전',a,32,F),('고친 뒤',b,32,F)] if b else [('지금 문장 (그대로 둠)',a,32,F)])+[('원서',src,26,M),('미얀마어 원문',my,56,M),('낱말 뜻',gl,24*(gl.count(chr(10))+1),M)]:
            m.cell(r,1,k).font=B; m.cell(r,1).fill=H; m.cell(r,1).alignment=W
            m.cell(r,2,v).font=f; m.cell(r,2).alignment=W; m.row_dimensions[r].height=h; r+=1
        m.cell(r,1,'인쇄본 그림').font=B; m.cell(r,1).fill=H; m.cell(r,1).alignment=W
        g=Image(os.path.join(os.path.dirname(os.path.abspath(__file__)),img)); m.add_image(g,f'B{r}'); m.row_dimensions[r].height=g.height*.75+8; r+=2
    m.column_dimensions['A'].width=16; m.column_dimensions['B'].width=108
    c=wb.create_sheet('나중에 확인할 곳')
    c['A1']='나중에 확인할 곳 — 본문은 아직 그대로입니다'; c['A1'].font=T
    c['A2']='‘고친다면’은 제안입니다. 어색한 문장 2곳은 미얀마어 원본 『လမ်းခင်းစကားစု』와 견주었습니다 (AI가 읽은 뜻). 낱말 뜻과 인쇄본 그림은 ‘미얀마어 원문’ 시트에 있습니다. 정하신 내용은 마지막 칸에 적으시면 됩니다.'; c['A2'].font=Font(name='Myanmar Text',size=10)
    c.append([]); c.append(['번호','종류','쪽','지금 글','미얀마어 원문','어색한 점·확인할 점','고친다면 (제안)','정한 내용'])
    for x in c[4]: x.font=B;x.fill=H;x.alignment=W
    for k,x in enumerate(CHECK,1): c.append([k,*x[:3],{1:MY[1],2:MY[2]}[k][4] if k<3 else '',*x[3:],None])
    for row in c.iter_rows(min_row=5,max_row=c.max_row):
        for x in row: x.font=F;x.alignment=W
        row[4].font=M; row[7].fill=Y
    for q in(5,6): c.row_dimensions[q].height=150
    for a,w in zip('ABCDEFGH',[6,14,20,42,50,42,36,24]): c.column_dimensions[a].width=w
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
