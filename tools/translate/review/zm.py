import sys,json,os
BKN=os.environ.get('BOOK','Ajahn-Mun')
sys.path[:0]=['/home/claude/sb/tools/translate','/home/claude/sb/pipeline']
from paths import SB,REV
from render import render
from PIL import Image
o=sys.argv[1]; L=[]
C={}
for a in sys.argv[2:]:
    sid,n,r=a.split(':'); n=int(n); x0,y0,x1,y1=map(int,r.split(',')); p=f'{REV}/{BKN}/{sid}/{n:02d}.jpg'
    bs=json.load(open(f'{SB}/ko/{BKN}/{sid}.json'))[n-1]['boxes']
    if p not in C: C[p]=render(p,bs).convert('RGB')
    im=C[p]; k=im.width/800; A=Image.open(p).convert('RGB').crop((x0,y0,x1,y1)); B=im.crop([int(v*k) for v in (x0,y0,x1,y1)])
    w=790; h=int(w*(y1-y0)/(x1-x0)); s=Image.new('RGB',(1600,h+4),'magenta'); s.paste(A.resize((w,h)),(0,0)); s.paste(B.resize((w,h)),(w+10,0)); L.append(s)
S=Image.new('RGB',(1600,sum(s.height for s in L))); y=0
for s in L: S.paste(s,(0,y)); y+=s.height
S.save(o,quality=88); print(S.size)
