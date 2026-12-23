import sys; sys.path.insert(0,'/home/claude/sb/tools/translate')
from paths import *
import render,json,cv2,numpy as np
from PIL import Image
sid=sys.argv[1]; out=sys.argv[2]
P=json.load(open(f'{SB}/ko/Dhammapada/{sid}.json')); ims=[]
for a in sys.argv[3:]:
    n,r=a.split(':'); n=int(n); r=list(map(int,r.split(',')))
    f=f'{REV}/Dhammapada/{sid}/{n:02d}.jpg'
    o=Image.open(f).convert('RGB'); g=render.render(f,P[n-1]['boxes'])
    g=g if isinstance(g,Image.Image) else Image.fromarray(np.asarray(g)[...,::-1])
    g=g.convert('RGB').resize(o.size,3); w=760; h=int(w*(r[3]-r[1])/(r[2]-r[0]))
    s=Image.new('RGB',(1530,h+8),'red'); s.paste(o.crop(r).resize((w,h),3),(0,0)); s.paste(g.convert('RGB').crop(r).resize((w,h),3),(770,0)); ims.append(s)
H=sum(i.height for i in ims); S=Image.new('RGB',(1530,H)); y=0
for i in ims: S.paste(i,(0,y)); y+=i.height
S.save(out,quality=90)
