import json,re
from openpyxl import Workbook
from openpyxl.styles import Font,Alignment,PatternFill
from openpyxl.utils import get_column_letter
base=json.load(open('/tmp/d34/base.json'))['body']
MK=re.compile(r'°°|\*\*')
baseC=MK.sub('',base)
f1=json.load(open('/tmp/d34/fl/final.json'))
f2=json.load(open('/home/claude/w/rows2.json'))
def pn(p):
    n=re.sub(r'\D','',p); return int(n) if n else 0
rows=[]
for s in f1:
    rows.append(dict(k=(s['pn'],0),r='1차',g=s['cat'],pg=s['pg'],pdf=s['pdf'],a=s['bef'],b=s['aft'],why='',n=1,d='고침'))
for s in f2:
    pp=s['pages']; first=pn(pp[0]) if pp else 0
    a=s['a'] if not s['re'] else s['ex']
    why=s['why']
    if not s['re'] and not s.get('note') and s['a'] not in ('ṃ',' ; ') and s['n'] and s['a'].replace('\\','') not in baseC:
        why=(why+' — ' if why else '')+'인쇄본은 1차 교정 전 꼴(지금 글은 1차에서 이미 한 번 고친 것)'
    if s['re']: why='[같은 꼴 여러 곳 — 첫 곳의 앞뒤 글] '+why
    pdfs=', '.join('' if p=='여러 쪽' else str(pn(p)+34) if pn(p) else '앞쪽' for p in pp)
    rows.append(dict(k=(first,1),r='2차',g=s['g'],pg=', '.join(pp),pdf=pdfs,a=a,b=s['b'] if not s['re'] else s['b'].replace('\\1','…'),why=why,n='' if s.get('note') else s['n'],d=''))
rows.sort(key=lambda x:x['k'])
F=Font(name='Arial',size=10);B=Font(name='Arial',size=10,bold=True);H=PatternFill('solid',fgColor='EFE6D8');Y=PatternFill('solid',fgColor='FFF7D6')
W=Alignment(wrap_text=True,vertical='top')
wb=Workbook();ws=wb.active;ws.title='최종 교정 목록'
head=['번호','회차','묶음','쪽 (인쇄)','PDF 쪽','인쇄본','교정 제안','이유·원어','곳 수','결정 (2차: O 고침 / X 그대로 / 다른 꼴)']
ws.append(head)
for c in ws[1]: c.font=B;c.fill=H;c.alignment=W
for i,r in enumerate(rows,1):
    ws.append([i,r['r'],r['g'],r['pg'],r['pdf'],r['a'],r['b'],r['why'],r['n'],r['d']])
    for c in ws[ws.max_row]:
        if isinstance(c.value,str) and c.value[:1] in '=+-@': c.data_type='s'
        c.font=F;c.alignment=W
        if r['r'].startswith('2차'): c.fill=Y
for i,w in enumerate([7,20,26,14,12,40,40,36,7,18],1): ws.column_dimensions[get_column_letter(i)].width=w
ws.freeze_panes='A2'
s2=wb.create_sheet('합계')
s2.append(['회차','묶음','줄 수','곳 수'])
for c in s2[1]: c.font=B;c.fill=H
keys=sorted(set((r['r'],r['g']) for r in rows))
for i,(rr,g) in enumerate(keys,2):
    s2.append([rr,g,f"=COUNTIFS('최종 교정 목록'!B:B,A{i},'최종 교정 목록'!C:C,B{i})",f"=SUMIFS('최종 교정 목록'!I:I,'최종 교정 목록'!B:B,A{i},'최종 교정 목록'!C:C,B{i})"])
n=len(keys)+1; j=n+1
for k,lab in enumerate(['1차','2차']):
    s2.append([lab+' 합계','',f'=SUMIF(A2:A{n},"{lab}",C2:C{n})',f'=SUMIF(A2:A{n},"{lab}",D2:D{n})'])
s2.append(['전체 합계','',f'=SUM(C2:C{n})',f'=SUM(D2:D{n})'])
for row in s2.iter_rows():
    for c in row: c.font=B if c.row==1 or c.row>n else F
for col,w in zip('ABCD',[30,46,9,9]): s2.column_dimensions[col].width=w
wb.save('/home/claude/out/업과 윤회의 법칙_최종 교정 목록.xlsx')
print(len(rows))
