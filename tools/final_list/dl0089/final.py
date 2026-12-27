import openpyxl,cv2
from openpyxl.drawing.image import Image
from openpyxl.styles import Font,Alignment,PatternFill,Border,Side
W='/home/claude/w/'
R=[('앞 1, 앞 3, 앞 4, 157쪽','2, 4, 5, 172','빤디따라마 슈에따웅곤 사야도','빤디따라마 쉐따웅꼰 사야도','사야도 이름을 다른 빤디따라마 책(『수행방법 길라잡이』, 『담마짝까』, 『평화로운 행복으로 가는 길』)의 표기와 같게 맞춤. 책 소개의 지은이 이름도 ‘쉐따웅곤’에서 ‘쉐따웅꼰’으로 함께 고침',W+'ask2/106.png'),
('13쪽 각주 8','28','kilesa(낄레사)','kilesa(낄레싸)','빠알리어 kilesa의 한글 표기를 『평화로운 행복으로 가는 길』에서 정한 ‘낄레싸’와 같게 맞춤',W+'ask2/n13.png'),
('54쪽','69','히리옫땁빠(hiri-ottappa) hiri-ottappa(히리옫땁빠)라는','히리옫땁빠(hiri-ottappa)라는','같은 말이 두 번 잇달아 인쇄됨. 한글 파일에는 하나만 있어 하나를 뺌',W+'ask2/098.png'),
('64쪽 본문, 각주 23','79','varitta sila (2곳)','vāritta sīla','빠알리어 장음 부호가 빠져 있음. 영어 원서 64쪽 본문과 각주 21의 표기대로 고침',W+'ask2/029.png'),
('64쪽 본문, 각주 24','79','caritta sila (2곳)','cāritta sīla','빠알리어 장음 부호가 빠져 있음. 영어 원서 64쪽 본문과 각주 22의 표기대로 고침',W+'ask2/030.png'),
('64쪽','79','“…윤기 있게 빛나게 됩니다.” 뒤에 다음 글이 더 있음:\n나뭇가지가 꺾이거나 시들어 버린다면 그 나무는 열매 맺을 수 없고 성장할 수 없습니다. 이와 마찬가지로 계율의 나뭇가지가 꺾이고 시들어 버린다면 도(道)와 과(果)의 열매를 맺을 수 없고 그것을 발전시킬 수 없습니다.','“…수행자의 계율은 광택제까지 칠한 나무처럼 윤기 있게 빛나게 됩니다.”로 끝남','영어 원서에 맞춤. 영어 원서 64쪽 ‘Polished Wood Shines Better’는 “as shiny as polished wood”로 끝나고 나뭇가지 글이 없음. 이 글은 영어 원서 62쪽 ‘Withered Trees Can’t Fruit’의 끝부분으로, 한국어판도 62쪽에 똑같은 글이 있음. 64쪽에 잘못 한 번 더 인쇄된 것으로 보고 뺌. 한글 파일에도 62쪽에만 있음. 62쪽 글은 그대로 둠','/mnt/user-data/outputs/62쪽 64쪽 영어 원서 대조.png'),
('131쪽','146','슈에다곤 탑','쉐다곤 탑','‘쉐따웅꼰’과 같은 방식으로 맞춤. 『평화로운 행복으로 가는 길』도 ‘쉐다곤’',W+'ask2/107.png'),
('163쪽','178','싸두, 싸두, 싸두','사두, 사두, 사두','앞 8쪽의 ‘사두! 사두! 사두!’와 같게 맞춤',W+'ask2/108.png'),
('165쪽','180','이찬솔님, 이예솔님 (두 번)','이찬솔님, 이예솔님 (한 번)','보시자 명단에 두 분이 두 번 인쇄됨. 한글 파일에는 한 번. 뒤에 다시 나온 줄을 뺌',W+'ask2/100.png')]
import sys,re
sys.path.insert(0,'/home/claude/w'); from spc import N,WHY,pg
KIND={'앞 1, 앞 3, 앞 4, 157쪽':'이름 표기','131쪽':'이름 표기','54쪽':'되풀이된 글','64쪽':'되풀이된 글','165쪽':'되풀이된 글'}
R=[(KIND.get(r[0],'빠알리어 표기'),*r,int(r[1].split(',')[0])) for r in R]
cl=lambda t:re.sub(r'\[\^(\d+)\]',r'(각주 \1)',t)
for i,(g,pp,a,b,why) in N:
    ns=pp.split(); R.append(('띄어쓰기',', '.join('앞 '+n[1:] if n[0]=='앞' else n for n in ns)+'쪽',', '.join(str(pg(n)) for n in ns),cl(a),cl(b),why or WHY[a],W+f'ask2/{i:03d}.png',pg(ns[0])))

from pali import PN,PW
for i,(g,pp,a,b,why) in PN: R.append(('빠알리어 표기',pp+'쪽',str(pg(pp)),cl(a),cl(b),PW[i],W+f'ask2/{i:03d}.png',pg(pp)))
from left_dec import LN
for i,(g,pp,a,b,why) in LN:
    n='앞 '+pp[1:] if pp[0]=='앞' else pp
    R.append(('오타·맞춤법' if i<=26 else '어색한 글·부호',n+'쪽',str(pg(pp)),cl(a),cl(b),why,W+f'ask2/{i:03d}.png',pg(pp)))
R.append(('번역','앞 10쪽','11','땅과 먼지 층 사이에 갇혀 있는 연기가','땅과 먼지 층 사이에 갇혀 있는 열기가','영어 원서의 heat(열기)가 ‘연기’로 옮겨져 있어 원서에 맞춤',W+'ask2/h1.png',11))
R.append(('번역','158쪽','173','코스 후에 환속하지 않는 이를 의미','코스 후에 환속하는 이를 의미','영어 원서와 반대의 뜻으로 옮겨져 있어 원서에 맞춤',W+'ask2/h2.png',173))
E={ # 고친 근거: 고치기 전 글의 한 부분 → 원서 문장·AI 번역·앞뒤 글
'갇혀 있는 연기가':'영어 원서 viii쪽 (PDF 7쪽), 편집자 서문:\n“With the heat trapped between the ground and the layer of dust above, it is stifling in Myanmar during summer.”\n번역(AI): 땅과 그 위의 먼지 층 사이에 갇힌 열기로 여름의 미얀마는 숨이 막힌다.\n\n앞뒤 글: 한국어판도 바로 다음 문장에서 “이 열기는 찌는 듯하며”로 받음.\n미얀마어 원서: 이 서문이 없어 견줄 글이 없음.',
'환속하지 않는 이를':'영어 원서 159쪽 (PDF 172쪽), 불교 문화 코스 안내 Aims c):\n“…benefactors of the Sāsana (referring to those who disrobe at the end of the course).”\n번역(AI): 불법에 이익을 줄 사람(코스가 끝나고 환속하는 이들을 말함)\n\n앞뒤 글: 바로 위 2)가 코스 뒤에도 출가자로 남는 사람(those who choose to remain in the robes)이므로, 3)은 환속하는 사람이어야 짝이 맞음.\n미얀마어 원서: 이 안내가 없어 견줄 글이 없음.',
'나뭇가지가 꺾이거나':'영어 원서 64쪽 (PDF 76쪽)의 마지막 문장:\n“So, yogis’ Morality becomes as shiny as polished wood.”\n번역(AI): 그래서 수행자의 계는 윤을 낸 나무처럼 빛나게 된다.\n\n이 문장 뒤에 나뭇가지 글이 없음.',
}
R.sort(key=lambda r:r[-1]); R=[r[:-1] for r in R]
wb=openpyxl.Workbook(); w=wb.active; w.title='고친 곳'
w.append(['번호','구분','쪽','PDF 쪽','고치기 전','고친 뒤','고친 이유','고친 근거 (원서 문장과 번역)','인쇄본 그림'])
for i,r in enumerate(R,1):
    w.append([i,*r[:6],next((v for k,v in E.items() if k in r[3]),''),'']); g=Image(r[6]); k=700/g.width; g.width=700; g.height=int(g.height*k); w.add_image(g,f'I{i+1}'); w.row_dimensions[i+1].height=min(405,max(g.height*.75+8,75))
v=wb.create_sheet('검토할 부분'); v.append(['쪽','PDF 쪽','지금 글 (그대로 둠)','검토할 꼴','원어','까닭','근거 (원서 문장과 번역)','인쇄본 그림'])
v.append(['139쪽 본문, 각주 32','154','빳싿디-수카','빳싿디-쑤카','passaddhi-sukha','앞말은 ‘빳삳디’에서 ‘빳싿디’로 고침. ‘수카’는 『평화로운 행복으로 가는 길』에서 정한 ‘쑤카’와 다름'])
v.append(['139쪽 본문','154','산띠수카','산띠쑤카 (또는 산띠-쑤카)','santi-sukha','『평화로운 행복으로 가는 길』은 ‘산띠쑤카’로 정함. 이 책 같은 쪽의 다른 두 말은 줄표를 넣어 적음'])
v.append(['162쪽','177','보시로 모든 참가자에게','성적에 따라 모든 참가자에게','according to merit','영어 원서와 뜻이 다름. merit는 불교 글에서 ‘공덕’으로도 쓰여 ‘보시로’로 옮긴 듯하나(짐작), 여기서는 시험 뒤 상품을 주는 이야기라 ‘성적’의 뜻으로 보임. 운영자 결정으로 본문은 그대로 두고 검토할 부분으로 남김 (2026-12-27)','영어 원서 163쪽 (PDF 176쪽):\n“Prizes, however, are given according to merit to all participants, even to those poor novices who did not manage to pass a single test.”\n번역(AI): 그러나 상품은 시험을 하나도 통과하지 못한 사미들까지 포함해 모든 참가자에게 성적에 따라 준다.\n\n같은 낱말의 다른 자리: 영어 원서 159쪽 (PDF 172쪽)의 “by age and merit”를 한국어판은 “나이와 성적에 따라”로 옮김.\n미얀마어 원서: 이 안내가 없어 견줄 글이 없음.'])
v.row_dimensions[2].height=v.row_dimensions[3].height=60; g=Image(W+'ask2/h3.png'); g.height=int(g.height*700/g.width); g.width=700; v.add_image(g,f'H{v.max_row}'); v.row_dimensions[v.max_row].height=g.height*.75+8
v.append(['앞 9쪽','10','푸른 잎사귀를 빼앗긴 민망한 가지들은 이제 바싹 말라서 땅 위에 내던져져 있어서','푸른 잎사귀를 빼앗긴 민망한 가지들이 보입니다. 그 잎사귀들은 이제 바싹 말라서 땅 위에 흩어져 있어서','leaves … strewn on the ground','영어 원서와 뜻이 다름. 영어 원서에서 말라서 땅에 흩어진 것은 가지가 아니라 잎(leaves)임. 운영자 결정으로 뜻은 그대로 두고 검토할 부분으로 남김 (2026-12-27). ‘내던져 → 내던져져’는 맞춤법으로 먼저 고친 것','영어 원서 vii쪽 (PDF 6쪽), 편집자 서문:\n“Almost everywhere skeleton trees can be seen - nude trunks and shameless branches stripped of fresh green leaves which are now parched dry and strewn on the ground, soon perhaps to become fresh fuel for the unpredictable forest fire.”\n번역(AI): 거의 어디에서나 앙상한 나무를 볼 수 있다. 벌거벗은 둥치와 푸른 잎을 빼앗긴 민망한 가지들. 그 잎들은 이제 바싹 말라 땅에 흩어져 있어, 머지않아 예측할 수 없는 산불의 땔감이 될지도 모른다.\n\n미얀마어 원서: 이 서문이 없어 견줄 글이 없음.'])
g=Image(W+'ask2/h5.png'); g.height=int(g.height*700/g.width); g.width=700; v.add_image(g,f'H{v.max_row}'); v.row_dimensions[v.max_row].height=g.height*.75+8
th=Side(style='thin',color='CCCCCC')
for s,wd in((w,(6,14,16,10,38,34,44,62,101)),(v,(22,9,24,26,20,50,62,101))):
    for k,x in zip('ABCDEFGHI',wd): s.column_dimensions[k].width=x
    for r in s.iter_rows():
        for c in r: c.alignment=Alignment(wrap_text=True,vertical='center'); c.border=Border(th,th,th,th); c.font=Font(name='맑은 고딕',size=11,bold=c.row==1)
    for c in s[1]: c.fill=PatternFill('solid',fgColor='F1E6D2')
    s.row_dimensions[1].height=24; s.freeze_panes='A2'; s.auto_filter.ref=s.dimensions if s is w else None; s.page_setup.orientation='landscape'; s.page_setup.fitToWidth=1; s.page_setup.fitToHeight=0; s.sheet_properties.pageSetUpPr=openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
print(len(R)); wb.save('/mnt/user-data/outputs/한여름에 내린 비_최종 교정 목록.xlsx')
