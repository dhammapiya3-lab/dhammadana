"""DL-0055 최종 교정 목록 — 묶음 나누기 + 본문을 처음 만들 때 넣은 운영자 교정 5종 (2026-12-06)"""
import json,re,collections
R=json.load(open('/tmp/d55fin/rows.json'))
B={c:json.load(open(f'/tmp/d55fin/{c}.json'))['body'] for c in ['d75b00e','3efd0aa']}
ROM='A-Za-zāīūṭḍṇṅñṃṁḷ'
def cat(x):
    b,a,s=x['before'],x['after'],x['src']
    if '괄호 없이' in s or 'Mahā-' in s: return '같은 표기 통일'
    if re.sub(r'\s','',b)==re.sub(r'\s','',a): return '띄어쓰기'
    if '위빠사나' in b and '위빳사나' in a or 'Sayadaw' in a+b and re.sub('Sayadaw|Sayādaw','',b)==re.sub('Sayadaw|Sayādaw','',a): return '같은 표기 통일'
    if re.sub(r'[“”‘’"\'()\[\]]','',b)==re.sub(r'[“”‘’"\'()\[\]]','',a): return '따옴표·괄호'
    if re.sub(r'\s|-','',b.replace('Sutta','sutta'))==re.sub(r'\s|-','',a.replace('Sutta','sutta')): return '로마자'
    if s=='원서 대조 뒤 결정' and '찟따삼부따' not in a or '뜻이 바뀌는' in s: return '문장·내용'
    if re.sub(rf'[^{ROM}]','',b)!=re.sub(rf'[^{ROM}]','',a) and re.sub(rf'[{ROM}\s\-”“]','',b)==re.sub(rf'[{ROM}\s\-”“]','',a): return '로마자'
    if len(b)+len(a)>40 and re.sub(rf'[{ROM}\s]','',b)!=re.sub(rf'[{ROM}\s]','',a): return '문장·내용'
    return '맞춤법·오자·문장부호·음역'
cur=json.load(open('content/texts/DL-0055.json'))['body']
M=[]
for x in R:   # 마지막 커밋 뒤 고친 곳(830d6b5 다음) — 운영자가 원서 대조 뒤 결정을 다시 고침
    if x['src']=='처음 본문':
        x['src']='원서 대조 뒤 결정 (운영자가 다시 고침)'
        if M and M[-1]['pi']==x['pi'] and M[-1]['src']==x['src']:
            M[-1]['before']+=' '+x['before']; M[-1]['after']+=' '+x['after']; continue
    M.append(x)
R=M
for x in R:
    if x['page']=='31쪽' and x['src'].startswith('원서 대조 뒤'):
        x['before']='그렇다고 이야기나 유머가 섞인 법문을 경전 법문이라고 비하하는 것은 잘못입니다.'
        x['after']='이야기나 유머가 섞이지 않았다고 해서 경전을 비하하는 것은 잘못입니다.'
for x in R:
    if x['src']=='2회차 쪽마다 읽기 ‘나’':
        t=x['after'].replace('⏎','\n')
        if t in B['3efd0aa'] and t not in B['d75b00e']: x['src']='2회차 쪽마다 읽기 ‘나’ (1번 뜻이 바뀌는 곳 — 운영자가 적어 준 글)'
    x['cat']=cat(x); x['n']=1
OP=[('짝꾸빨라','짝쿠빨라','맞춤법·오자·문장부호·음역'),('Ashin sīāandā','Ashin Sīlānanda','로마자'),('Buddha-sāana','Buddha-sāsana','로마자'),('⑮ 음식의 조건(食緣]','⑮ 음식의 조건[食緣]','따옴표·괄호'),('정등각하셨다 ⑤) 사실대로','정등각하셨다 ⑤ 사실대로','따옴표·괄호')]
orig=json.load(open('/tmp/d55fin/ef2c1cc.json'))['body']
for a,b,c in OP:
    i=orig.find(b); m=list(re.finditer(r'=== *(.*?) *===',orig[:i]))
    R.append(dict(page=m[-1].group(1) if m else '?',pi=-1,pos=0,before=a,after=b,src='본문을 처음 만들 때 (운영자 교정, 교정 파일 오자)',cat=c,n=orig.count(b)))
json.dump(R,open('/tmp/d55fin/rows2.json','w'),ensure_ascii=False)
print(len(R),collections.Counter(x['cat'] for x in R))
