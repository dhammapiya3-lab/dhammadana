#!/usr/bin/env python3
"""DL-0086 최종 교정 목록 자료 — 교정 전 본문에 tools/dl0086_fixes.json 을 차례로 적용하며 바뀐 자리를 원래 글자 자리로 따라감.
한 낱말 안에서 여러 번 고친 곳은 한 줄(처음 글 → 마지막 글). 결과가 사이트 본문과 다르면 멈춤.
  python3 rows.py <교정 전 본문.json> <결과 rows.json>   (교정 전 본문 = git show 03802ac3:content/texts/DL-0086.json)"""
import json,re,sys,difflib,os
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..')
O=json.load(open(sys.argv[1]))['body']; N=json.load(open(R+'/content/texts/DL-0086.json'))['body']
if '=== 94쪽 ===' in N: sys.exit('본문이 종이책 쪽입니다 — 먼저 python3 tools/dl0086_pages.py --a4 --write (끝나면 --book --write)')
def pages(b):
    p=re.split(r'(=== \d+쪽 ===\n)',b); return {re.search(r'\d+',p[i]).group():p[i+1] for i in range(1,len(p),2)}
OP,NP=pages(O),pages(N)
cur={p:[(c,i,i+1) for i,c in enumerate(t)] for p,t in OP.items()}   # 글자, 원래 자리
ED={p:[] for p in OP}
def edit(p,k,m,b,src):          # cur[p][k:m] → b
    L=cur[p]
    if m>k: lo,hi=L[k][1],L[m-1][2]
    else: lo=hi=(L[k-1][2] if k else 0)
    ED[p].append((lo,hi,src)); L[k:m]=[(c,lo,hi) for c in b]
def quotes(t):
    out=''
    for c in t:
        if c in '\'‘’"“”':
            q=out[-1:]; op=not q or q in ' \n(‘“*'
            c=('‘' if op else '’') if c in '\'‘’' else ('“' if op else '”')
        out+=c
    return out
S=lambda p:''.join(x[0] for x in cur[p])
for x in json.load(open(R+'/tools/dl0086_fixes.json')):
    if x.get('op')=='quotes':
        for p in cur:
            t=S(p); u=quotes(t)
            for i,(a,b) in enumerate(zip(t,u)):
                if a!=b: edit(p,i,i+1,b,('따옴표',x['g']))
        continue
    a,b,g=x['a'],x['b'],x['g']
    if '6번' in g or '원서' in g: c='글 다듬기·통일 (운영자가 정하신 꼴)'
    elif '5번' in g: c='빠알리어 한글 표기'
    elif '1번' in g or b in('고통스러운','내디딜 때') or b.endswith(')와') or b.endswith(')를'): c='오자·맞춤법'
    elif '2번' in g or 'lakkhaṇa' in b and '8-1' in g: c='빠알리어 로마자'
    elif '4번' in g or '8-1' in g and b.replace(',','')!=a and ',' in b or '8-1' in g and ',' in b: c='따옴표'
    else: c='띄어쓰기'
    for p,n in x['p'].items():
        at=[m.start() for m in re.finditer(re.escape(a),S(p))]
        if a in b: at=[k for k in at if S(p)[k:k+len(b)]!=b]
        assert len(at)==n,(p,a,n,at)
        for k in reversed(at):
            for tag,i1,i2,j1,j2 in reversed(difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes()):
                if tag!='equal': edit(p,k+i1,k+i2,b[j1:j2],(c,g))
for p in cur: assert S(p)==NP[p],p
PRI=['글 다듬기·통일 (운영자가 정하신 꼴)','빠알리어 한글 표기','오자·맞춤법','빠알리어 로마자','띄어쓰기','따옴표']
NAME={'따옴표':'따옴표·문장부호'}
sh=lambda g:re.sub(r'^목록 (\d)번.*',r'교정 목록 \1번',g).replace('목록 8-1','교정 목록 8-1').split(' —')[0].replace('목록 8-2','교정 목록 8-2')
rows=[]; tot=0
for p,t in OP.items():
    g=[]
    for lo,hi,s in sorted(ED[p]):
        tot+=1
        while lo and not t[lo-1].isspace(): lo-=1
        while hi<len(t) and not t[hi].isspace(): hi+=1
        if g and (lo<g[-1][1] or lo==g[-1][1]+1 and t[lo-1]==' '): g[-1][1]=max(hi,g[-1][1]); g[-1][2].append(s)
        else: g.append([lo,hi,[s]])
    for lo,hi,ss in g:
        L,H=lo,hi
        if len(t[L:H].strip())<9 and L and t[L-1]==' ':
            L-=1
            while L and not t[L-1].isspace(): L-=1
        if len(t[L:H].strip())<9 and H<len(t) and t[H]==' ':
            H+=1
            while H<len(t) and not t[H].isspace(): H+=1
        if t[L:H].endswith('있도록'):
            while L and t[L-1]!='\n': L-=1
        if any('원서' in s[1] for s in ss): H=t.index('기간을',H)+3   # 원문대로 고친 구절은 끝까지 보임
        # 나중 글: 원래 자리가 [L,H] 안인 글자
        i0=next(i for i,c in enumerate(cur[p]) if c[1]>=L and c[2]>L or c[1]==L==c[2] and L==lo)
        i1=max(i for i,c in enumerate(cur[p]) if c[2]<=H and c[1]<=H)+1
        cl=lambda s:re.sub(r'\*\*|^## |^● |^\^\^ ','',s).replace('\n',' ⏎ ').strip()
        cs=sorted({s[0] for s in ss},key=PRI.index); so=[]
        for s in ss:
            if sh(s[1]) not in so: so.append(sh(s[1]))
        rows.append(dict(cat=NAME.get(cs[0],cs[0]),page=p+'쪽',before=cl(t[L:H]),after=cl(''.join(c[0] for c in cur[p][i0:i1])),src=', '.join(sorted(so)),n=1))
W='빠알리어 한글 표기'
for pg,b in [('책 소개 글',"'위빳사나 수행 방법' 기초 법문"),('차례','위빳사나 수행 방법 1'),('차례','26. … 위빳사나 지혜가 생겨난다.'),('저자 소개','위빳사나 수행의 거목'),('저자 소개','특히 위빳사나 수행 중'),('저자 소개','위빳사나 수행을 체계화하여'),('저자 소개','법문을 통해 위빳사나의 본질을'),('옮긴이 소개','위빳사나 수행을 하던 어머니의')]:
    rows.append(dict(cat=W,page='책 정보 — '+pg,before=b,after=b.replace('위빳사나','위빳싸나'),src='교정 목록 5번' if pg in('책 소개 글','차례') else '교정 목록 8-2',n=1))
bad=[r for r in rows if r['before']==r['after']]; assert not bad,bad
json.dump(rows,open(sys.argv[2],'w'),ensure_ascii=False,indent=1)
from collections import Counter
print(len(rows),tot,Counter(r['cat'] for r in rows))
