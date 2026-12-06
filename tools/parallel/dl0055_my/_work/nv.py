import sys,re,glob,collections,unicodedata
D='/home/claude/dhammadana/tools/parallel/dl0055_my/'
v=sys.argv[1]; pages=[int(x) for x in sys.argv[2:]]
tok=lambda s:[t for t in re.split(r'[\s၊။,\-–“”‘’()\[\]@#+|:>%~]+',s) if t and not re.fullmatch(r'[၀-၉]+',t)]
C=collections.Counter()
for f in glob.glob(D+'*/*.txt'):
    n=int(f[-7:-4]) if f[-7:-4].isdigit() else -1
    if f.split('/')[-2]==v and n in pages: continue
    C.update(tok(open(f,encoding='utf-8').read()))
for p in pages:
    t=open(f'{D}{v}/{p:03d}.txt',encoding='utf-8').read()
    new=[w for w in dict.fromkeys(tok(t)) if C[w]==0]
    print(p,'새 낱말:',' '.join(new))
