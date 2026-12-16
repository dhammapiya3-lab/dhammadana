import json,re,bisect,sys
R=[]
exec(open('/home/claude/w/rows2.py').read())
NOLD=len(R)
if len(sys.argv)>1: exec(open(sys.argv[1]).read())
b=json.load(open('/home/claude/dhammadana/content/texts/DL-0034.json'))['body']
marks=[(m.start(),m.group(1)) for m in re.finditer(r'=== (.*?) ===',b)];pos=[m[0] for m in marks]
def pg(i):
    k=bisect.bisect(pos,i)-1; return (marks[k][1] if k>=0 else '') or '앞쪽'
MK=re.compile(r'°°|\*\*');clean=[];mp=[];i=0
for m in MK.finditer(b):
    clean.append(b[i:m.start()]); mp.extend(range(i,m.start())); i=m.end()
clean.append(b[i:]); mp.extend(range(i,len(b))); C=''.join(clean)
spans=[]
for k,(g,a,bb,w,rx) in enumerate(R):
    if rx=='note': spans.append([]); continue
    pat=a if rx else re.escape(a)
    spans.append([(m.start(),m.end()) for m in re.finditer(pat,C)])
for k in range(NOLD,len(R)):
    g,a,bb,w,rx=R[k]
    ov=set()
    for s,e in spans[k]:
        for j in range(len(R)):
            if j==k: continue
            for s2,e2 in spans[j]:
                if s2<e and s<e2: ov.add(j)
    pages=[]
    for s,e in spans[k]:
        p=pg(mp[s]); 
        if p not in pages: pages.append(p)
    flag='' if spans[k] or rx=='note' else ' ★못찾음'
    print(f'[{k}] n={len(spans[k])} {",".join(pages[:12])}{flag} | {a[:40]!r}')
    for j in sorted(ov): print('    ↳ 겹침',j, R[j][0][:4], repr(R[j][1][:50]),'→',repr(R[j][2][:40]))
