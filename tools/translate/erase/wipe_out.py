# 지운 뒤 rect 밖에서 바뀐 곳 찾기 + 전체 보기
import sys,json,cv2,numpy as np,glob; sys.path.insert(0,'/home/claude/sb/pipeline'); import render
for s in sys.argv[1:]:
    P=json.load(open(f'/home/claude/sb/ko/Mahasi/{s}.json'))
    for n,p in enumerate(P,1):
        o=cv2.imread(f'/home/claude/rev/Mahasi/{s}/{n:02d}.jpg'); x=o.copy(); m=np.zeros(o.shape[:2],bool)
        for b in p['boxes']:
            if b.get('wipe'):
                x=render.wipe(x,b['wipe'],800,b.get('dark',False),b.get('wthr',22),b.get('wgrow',2),b.get('wcore',45),b.get('wcut',False))
                for r in b['wipe']: m[max(0,r[1]-3):r[3]+3,max(0,r[0]-3):r[2]+3]=1
        d=(np.abs(o.astype(int)-x).max(2)>30)&~m
        if d.sum()>25: ys,xs=np.where(d); print(s,n,int(d.sum()),xs.min(),ys.min(),xs.max(),ys.max())
