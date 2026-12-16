import json,re,difflib,pickle,bisect
base=json.load(open('/tmp/d34/base.json'))['body']
cur,tags,dtag=pickle.load(open('/tmp/d34/fl/prov.pkl','rb'))
fixes=json.load(open('/home/claude/dhammadana/tools/dl0034_fixes.json'))
ol=base.split('\n'); nl=cur.split('\n')
# page of each new line
pg=[];p=''
for l in nl:
    m=re.match(r'^=== (.*?) ===$',l)
    if m: p=m.group(1) or p
    pg.append(p)
def src(i):
    if i<=246: return '1차 교정 목록 (2026-11-18)'
    if i<=248: return '1차 — 운영자 요청 (깃자꾸따·띄어쓰기, 2026-11-18)'
    if i<=252: return '1차 — 운영자 결정 (경 이름, 2026-11-18)'
    if i<=281: return '1차 — 운영자 결정 (이름 표기 통일, 2026-11-18)'
    if i==282: return '운영자 요청 (번역 후기, 2026-11-19)'
    if i==283: return '운영자 요청 (돌아가신 지, 2026-11-22)'
    return '운영자 결정 (Asappurisa, 2026-12-06)'
MK=re.compile(r'\*\*|°°|\[\^[^\]]*\]:?')
spots=[]
lsm=difflib.SequenceMatcher(None,ol,nl,autojunk=False)
for op,a1,a2,b1,b2 in lsm.get_opcodes():
    if op=='equal': continue
    A='\n'.join(ol[a1:a2]); B='\n'.join(nl[b1:b2])
    TB=[];DB={};off=0
    for k in range(b1,b2):
        TB+=tags[k]+[set()]
        for q,v in dtag[k].items(): DB[off+q]=v
        off+=len(nl[k])+1
    # line index of B positions
    lidx=[];
    for k in range(b1,b2): lidx+= [k]*(len(nl[k])+1)
    sm=difflib.SequenceMatcher(None,A,B,autojunk=False)
    ops=[o for o in sm.get_opcodes() if o[0]!='equal']
    # merge ops close together within same word
    groups=[]
    for o in ops:
        if groups:
            g=groups[-1]; gapA=A[g[2]:o[1]]
            if len(gapA)<=3 and not re.search(r'\s',gapA) or gapA=='' :
                groups[-1]=('x',g[1],o[2],g[3],o[4]); continue
        groups.append(o)
    for _,i1,i2,j1,j2 in groups:
        # expand to word boundaries (space/newline)
        s1=i1
        while s1>0 and not A[s1-1].isspace(): s1-=1
        e1=i2
        while e1<len(A) and not A[e1].isspace(): e1+=1
        t1=j1
        while t1>0 and not B[t1-1].isspace(): t1-=1
        e2=j2
        while e2<len(B) and not B[e2].isspace(): e2+=1
        bef=A[s1:e1]; aft=B[t1:e2]
        # if a whitespace-only change, include neighbor words
        if re.sub(r'\s','',A[i1:i2])=='' and re.sub(r'\s','',B[j1:j2])=='' or len(MK.sub('',bef))<2:
            s1=max(0,s1-1)
            while s1>0 and not A[s1-1].isspace(): s1-=1
            e1=min(len(A),e1+1)
            while e1<len(A) and not A[e1].isspace(): e1+=1
            t1=max(0,t1-1)
            while t1>0 and not B[t1-1].isspace(): t1-=1
            e2=min(len(B),e2+1)
            while e2<len(B) and not B[e2].isspace(): e2+=1
            bef=A[s1:e1]; aft=B[t1:e2]
        ent=set()
        for x in range(j1,max(j2,j1+1)):
            if x<len(TB): ent|=TB[x]
        for x in range(j1,j2+1):
            if x in DB: ent|=DB[x]
        k=lidx[min(j1,len(lidx)-1)]
        spots.append(dict(pg=pg[k] or '앞쪽',bef=MK.sub('',bef).replace('\n',' ⏎ '),aft=MK.sub('',aft).replace('\n',' ⏎ '),
                          dA=A[i1:i2],dB=B[j1:j2],ent=sorted(ent)))
# merge spots with same position text duplicates (overlapping expansions)
out=[]
for s in spots:
    if out and out[-1]['pg']==s['pg'] and out[-1]['aft']==s['aft'] and out[-1]['bef']==s['bef']:
        out[-1]['ent']=sorted(set(out[-1]['ent'])|set(s['ent'])); out[-1]['dA']+=s['dA']; out[-1]['dB']+=s['dB']; continue
    out.append(s)
for s in out: s['src']='; '.join(sorted(set(src(i) for i in s['ent']))) or '?'
json.dump(out,open('/tmp/d34/fl/spots.json','w'),ensure_ascii=False,indent=0)
print(len(out), sum(1 for s in out if s['src']=='?'))
