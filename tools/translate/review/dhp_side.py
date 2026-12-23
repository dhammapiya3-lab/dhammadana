import sys; sys.path.insert(0,'/home/claude/sb/tools/translate')
from paths import *
import render,json,numpy as np
from PIL import Image
import os; s=sys.argv[1]; os.makedirs(f"/tmp/x/{s}",exist_ok=True); P=json.load(open(f'{SB}/ko/Dhammapada/{s}.json')); n=len(P)
for a in range(0,n,3):
    W=Image.new('RGB',(1610,455*min(3,n-a)),'red')
    for i,p in enumerate(range(a+1,min(a+4,n+1))):
        f=f'{REV}/Dhammapada/{s}/{p:02d}.jpg'; o=Image.open(f).convert('RGB'); g=render.render(f,P[p-1]['boxes'])
        g=g if isinstance(g,Image.Image) else Image.fromarray(np.asarray(g)[...,::-1])
        W.paste(o.resize((800,450)),(0,i*455)); W.paste(g.convert('RGB').resize((800,450)),(810,i*455))
    W.save(f'/tmp/x/{s}/side{a//3+1}.jpg',quality=88)
