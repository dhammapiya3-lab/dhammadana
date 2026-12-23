import sys; sys.path.insert(0,'/home/claude/sb/tools/translate')
from paths import *
import render,json,numpy as np
from PIL import Image
s=sys.argv[1]; pp=[int(x) for x in sys.argv[2].split(',')]; P=json.load(open(f'{SB}/ko/Dhammapada/{s}.json'))
def enh(a): 
    a=a.astype(float); return Image.fromarray(np.clip((a-195)*255/60,0,255).astype('uint8'))
W=Image.new('RGB',(1610,455*len(pp)),'red')
for i,p in enumerate(pp):
    f=f'{REV}/Dhammapada/{s}/{p:02d}.jpg'; o=Image.open(f).convert('RGB').resize((800,450))
    g=render.render(f,P[p-1]['boxes']); g=g if isinstance(g,Image.Image) else Image.fromarray(np.asarray(g)[...,::-1])
    g=g.convert('RGB').resize((800,450)); W.paste(enh(np.array(o)),(0,i*455)); W.paste(enh(np.array(g)),(810,i*455))
W.save(sys.argv[3],quality=85)
