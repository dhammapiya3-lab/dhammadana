import sys,json,os,numpy as np; sys.path.insert(0,'/home/claude/sb/pipeline'); import render
from PIL import Image,ImageOps
rows=[]
for a in sys.argv[2:]:
    s,n,r=a.split(':'); n=int(n); x0,y0,x1,y1=map(int,r.split(','))
    f='/home/claude/orig/'+os.path.basename(json.load(open(f'/home/claude/sb/data/ocr/Dhammapada/{s}.json'))[n-1]['img'])
    g=render.render(f,json.load(open(f'/home/claude/sb/ko/Dhammapada/{s}.json'))[n-1]['boxes']); g=g if isinstance(g,Image.Image) else Image.fromarray(np.asarray(g)[...,::-1])
    k=2645/800; b=[int(v*k) for v in (x0,y0,x1,y1)]; o=Image.open(f).convert('RGB').crop(b); g=g.convert('RGB').crop(b); h=round(790*o.height/o.width)
    R=Image.new('RGB',(1590,h+6)); R.paste(o.resize((790,h)),(0,0)); R.paste(g.resize((790,h)),(800,0)); rows.append(R)
S=Image.new('RGB',(1590,sum(r.height for r in rows))); y=0
for r in rows: S.paste(r,(0,y)); y+=r.height
S.save(sys.argv[1],quality=92)
