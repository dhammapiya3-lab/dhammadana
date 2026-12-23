import sys,json,os,cv2,numpy as np; sys.path.insert(0,'/home/claude/sb/pipeline'); import render
from PIL import Image
for s in sys.argv[1:]:
    oc=json.load(open(f'/home/claude/sb/data/ocr/Dhammapada/{s}.json')); ko=json.load(open(f'/home/claude/sb/ko/Dhammapada/{s}.json'))
    for n,(o,k) in enumerate(zip(oc,ko),1):
        f='/home/claude/orig/'+os.path.basename(o['img']); bx=json.loads(json.dumps(k['boxes']))
        for b in bx:
            b['ko']=' '
            for p in b.get('parts') or []: p['ko']=' '
        g=render.render(f,bx); g=np.asarray(g.convert('RGB') if isinstance(g,Image.Image) else np.asarray(g)[...,::-1])
        a=np.asarray(Image.open(f).convert('RGB')); h,w=a.shape[:2]; S=(1322,h*1322//w); a=cv2.resize(a,S,interpolation=3); g=cv2.resize(g,S,interpolation=3)
        d=np.abs(a.astype(int)-g).max(2); sat=a.max(2).astype(int)-a.min(2)
        m=((d>28)&(sat>45)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
        c,l,st,_=cv2.connectedComponentsWithStats(m)
        r=[tuple(int(v*800/1322) for v in st[i][:4])+(int(st[i][4]),) for i in range(1,c) if st[i][4]>60]
        if r: print(s,n,sorted(r,key=lambda x:-x[4])[:8])
