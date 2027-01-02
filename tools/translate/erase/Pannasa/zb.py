"""python3 zb.py out 편-쪽:x0,y0,x1,y1 … 원본(왼)·새 그림(오른) 두 칸씩 크게"""
import sys,cv2,glob,numpy as np
R=[]
for a in sys.argv[2:]:
    k,r=a.split(':'); s,n=k.split('-'); f=glob.glob(f'orig/{s}-*/{int(n):02d}.jpg')[0]; o=cv2.imread(f); g=cv2.resize(cv2.imread(f.replace('orig/','/tmp/fb/')),(o.shape[1],o.shape[0])); x0,y0,x1,y1=[int(2*float(v)) for v in r.split(',')]
    p=np.hstack([cv2.resize(i[y0:y1,x0:x1],None,fx=390/(x1-x0),fy=390/(x1-x0),interpolation=cv2.INTER_CUBIC) for i in (o,g)]); p=cv2.copyMakeBorder(p,13,3,0,10,0,value=(255,255,255)); cv2.putText(p,a,(1,10),0,.4,(0,0,255),1); R.append(p)
c=[[],[]]; h=[0,0]
for p in R: j=h[0]>h[1]; c[j].append(p); h[j]+=p.shape[0]
H=max(h); cv2.imwrite(sys.argv[1],np.hstack([np.vstack(q+[np.full((H-t,790,3),255,np.uint8)]) for q,t in zip(c,h)]),[1,90])
