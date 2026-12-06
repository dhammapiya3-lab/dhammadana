import sys,re,difflib,unicodedata,os
sys.path.insert(0,'.')
R='/home/claude/dhammadana/tools/parallel/dl0055_my'
t=open('ou1.txt',encoding='utf-8').read()
parts=re.split(r'━+\s*페이지\s*(\d+)\s*━+',t); OU={int(parts[i]):parts[i+1] for i in range(1,len(parts),2)}
def norm(s):
    s=unicodedata.normalize('NFC',s)
    return ''.join(c for c in s if 'က'<=c<='႟' and c not in '၊။' and not ('၀'<=c<='၉'))
def mine(v,p):
    L=[l for l in open(f'{R}/{v}/{p:03d}.txt',encoding='utf-8').read().split('\n') if not l.startswith('@')]
    return norm('\n'.join(L))
for p in range(int(sys.argv[1]),int(sys.argv[2])+1):
    a=mine(1,p); srcs={'ou':norm(OU.get(p,''))}
    f=f'o6/v1_{p:03d}.txt'
    if os.path.exists(f): srcs['o6']=norm(open(f).read())
    diffs={}
    for k,b in srcs.items():
        sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
        for op,i1,i2,j1,j2 in sm.get_opcodes():
            if op!='equal' and (i2-i1)<=4 and (j2-j1)<=4:
                ctx=a[max(0,i1-6):i2+6]
                diffs.setdefault((i1,a[i1:i2]),[]).append((k,b[j1:j2],ctx))
    out=[(k,v) for k,v in diffs.items() if len(v)>=2 and v[0][1]==v[1][1]]
    for (i,mx),v in out: print(p, repr(mx),'->',repr(v[0][1]),'|',v[0][2])
