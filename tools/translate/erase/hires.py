import sys,json,cv2,numpy as np,time,os; sys.path.insert(0,'/home/claude/sb/pipeline'); import render
from PIL import Image
out=[]
for a in sys.argv[2:]:
    s,n=a.split(':'); n=int(n); f=f'/home/claude/rev/Mahasi/{s}/{n:02d}.jpg'
    im=cv2.imread(f); W=2645; hi=cv2.resize(im,(W,round(im.shape[0]*W/im.shape[1])),interpolation=cv2.INTER_CUBIC); hi=np.clip(hi+np.random.default_rng(0).normal(0,3,hi.shape),0,255).astype(np.uint8); cv2.imwrite('/tmp/hi.jpg',hi)
    t=time.time(); g=render.render('/tmp/hi.jpg',json.load(open(f'/home/claude/sb/ko/Mahasi/{s}.json'))[n-1]['boxes']); print(a,round(time.time()-t,1))
    g=g if isinstance(g,Image.Image) else Image.fromarray(np.asarray(g)[...,::-1]); out.append(g.convert('RGB').resize((760,428)))
S=Image.new('RGB',(1530,432*((len(out)+1)//2)))
for i,g in enumerate(out): S.paste(g,((i%2)*766,(i//2)*432))
S.save(sys.argv[1],quality=88)
