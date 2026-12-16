import json,re,bisect,sys
exec(open('/home/claude/w/rows2.py').read())
b=json.load(open('/home/claude/dhammadana/content/texts/DL-0034.json'))['body']
marks=[(m.start(),m.group(1)) for m in re.finditer(r'=== (.*?) ===',b)];pos=[m[0] for m in marks]
def pg(i):
    k=bisect.bisect(pos,i)-1; n=marks[k][1] if k>=0 else ''
    return n or '앞쪽'
# body without markers for matching, keep map
MK=re.compile(r'°°|\*\*')
clean=[];mp=[]
i=0
for m in MK.finditer(b):
    clean.append(b[i:m.start()]); mp.extend(range(i,m.start())); i=m.end()
clean.append(b[i:]); mp.extend(range(i,len(b))); C=''.join(clean)
out=[]
for g,a,bb,w,rx in R:
    if rx=='note':  # 정할 일만 적은 줄(번역 용어 등) — 본문에서 찾지 않음, 쪽은 '여러 쪽'
        out.append(dict(g=g,a=a,b=bb,why=w,re=False,note=True,n=0,pages=['여러 쪽'],ex=''));continue
    pat=a if rx else re.escape(a)
    ms=list(re.finditer(pat,C))
    pages=[]
    for m in ms:
        p=pg(mp[m.start()])
        if p not in pages: pages.append(p)
    ex=''
    if ms:
        m=ms[0]; ex=C[max(0,m.start()-18):m.end()+18].replace('\n',' ')
    out.append(dict(g=g,a=a,b=bb,why=w,re=rx,n=len(ms),pages=pages,ex=ex))
json.dump(out,open('/home/claude/w/rows2.json','w'),ensure_ascii=False,indent=1)
for o in out:
    if o['n']==0 and not o.get('note'): print('못찾음',o['g'][:3],o['a'])
print(len(out), sum(o['n'] for o in out))
