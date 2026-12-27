import sys,re,json; sys.path.insert(0,'/home/claude/w')
from props import *
pg=lambda n:int(n[1:])+1 if n[0]=='앞' else int(n)+15
o=[A,P_,S,Q]; R.sort(key=lambda r:(o.index(r[0]),999 if r[0]==Q else pg(r[1].split()[0])))
N=[(i,r) for i,r in enumerate(R,1) if r[0]==S]
WHY={'제2 대 원장':'‘대’는 차례를 나타내는 말. ‘제2대’로 붙임','의미 상의':'‘-상’(그것에 관한)은 앞말에 붙여 씀','보시자 분들':'높임의 ‘-분’은 앞말에 붙여 씀','풀 덤불사이로':'‘사이’는 앞말과 띄어 씀','숨막힐':'‘숨’과 ‘막히다’는 띄어 씀','숨막히게':'‘숨’과 ‘막히다’는 띄어 씀','이해 못합니다':'부정의 ‘못’은 뒷말과 띄어 씀','걸어 온':'‘걸어오다’는 한 낱말','이익을위해':'빈칸이 빠짐','삶속에서':'‘속’은 앞말과 띄어 씀','자애관,몸에':'쉼표 뒤 빈칸이 빠짐','기차 역':'‘기차역’은 한 낱말','향해가는':'‘향해’와 ‘가는’은 띄어 씀','올리는 것 들에는':'‘-들’은 앞말에 붙여 씀','수학문제':'빈칸이 빠짐','조준하여똑바로':'빈칸이 빠짐','발 한 쪽만':'‘한쪽’은 한 낱말','여러차례':'‘차례’는 앞말과 띄어 씀','읽어내려 갈':'‘내려가다’가 한 낱말이라 ‘읽어 내려갈’','동요없음':'빈칸이 빠짐','지쳐있을':'‘있다’는 앞말과 띄어 씀','사미출가자':'빈칸이 빠짐','감독 하에':'‘-하에’는 앞말에 붙여 씀','각반에':'‘각’은 뒷말과 띄어 씀','기뻐할만한':'‘만하다’는 앞말과 띄어 씀','도전할만한':'‘만하다’는 앞말과 띄어 씀. 제목 1곳, 본문 1곳'}
if __name__=='__main__':
    p='tools/dl0089/body.md'; s=open(p).read(); q=re.split(r'(^<<< (?:앞 \d+|\d+) >>>\s*$)',s,flags=re.M); tot=0
    for i,(g,pp,a,b,w) in N:
        for x in pp.split():
            c=0
            for k in range(1,len(q),2):
                if re.search(r'<<< (.*) >>>',q[k]).group(1).replace(' ','')==x: c+=q[k+1].count(a); q[k+1]=q[k+1].replace(a,b)
            if not c: print('없음',i,x,a)
            tot+=c
        if not w and a not in WHY: print('이유 없음',a)
    s=''.join(q); open(p,'w').write(s); print(len(N),N[0][0],N[-1][0],'곳',tot)
    for i,(g,pp,a,b,w) in N:
        if a in s: print('남음',i,a,[s[m.start()-12:m.end()+8].replace('\n','/') for m in re.finditer(re.escape(a),s)])
    j=open('content/books/DL-0089.json').read()
    for i,(g,pp,a,b,w) in N:
        for m in re.finditer(re.escape(a),j): print('책 정보',a,j[max(0,m.start()-25):m.end()+15])
