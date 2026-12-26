"""python3 cmp.py out 편-쪽:x0,y0,x1,y1 … 원본(위)·새 그림(아래)"""
import sys,cv2,glob,numpy as np
cols=[[],[]];h=[0,0]
for a in sys.argv[2:]:
    k,*r=a.split(':'); s,n=k.split('-'); f=glob.glob(f'/home/claude/vs/orig/{s}-*/{int(n):02d}.jpg')[0]; o=cv2.imread(f); g=cv2.imread(f.replace('/home/claude/vs/orig','/tmp/fb')); g=cv2.resize(g,(o.shape[1],o.shape[0]))
    x0,y0,x1,y1=map(int,r[0].split(',')) if r else (0,0,800,450)
    p=[]
    for i in (o,g): i=i[2*y0:2*y1,2*x0:2*x1]; p.append(cv2.resize(i,(760,int(i.shape[0]*760/i.shape[1])),interpolation=cv2.INTER_AREA if i.shape[1]>760 else cv2.INTER_CUBIC))
    p=np.vstack(p); cv2.putText(p,a,(4,12),0,.42,(0,0,255),1); j=0 if h[0]<=h[1] else 1; cols[j].append(p); h[j]+=p.shape[0]+4; cols[j].append(np.full((4,760,3),(0,0,255),np.uint8))
H=max(h); cv2.imwrite(sys.argv[1],np.hstack([np.vstack(c+[np.full((H-t,760,3),255,np.uint8)]) for c,t in zip(cols,h)]),[1,88])
