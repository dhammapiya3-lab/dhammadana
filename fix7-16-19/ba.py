import cv2,glob,numpy as np,sys
P=[('016','06'),('016','08'),('016','16'),('016','37'),('017','03'),('017','04'),('017','06'),('017','17'),('018','03'),('018','05'),('018','09'),('018','14'),('018','17'),('018','23'),('018','24'),('019','05')]
def L(i,n,new): return cv2.imread(f'out_new/{i}/{n}.jpg' if new else [g for g in glob.glob(f'/home/claude/src/new/New-Jataka/{i}-*') if not g.endswith('-en')][0]+f'/{n}.jpg')
for s in range(0,16,4):
  r=[]
  for i,n in P[s:s+4]:
    a,b=[cv2.resize(L(i,n,q),(1000,562),interpolation=3) for q in(0,1)];cv2.putText(b,f'{i}-{n}',(10,40),0,1.2,(255,255,255),3);r.append(np.hstack([a,b]))
  cv2.imwrite(f'ba{s//4}.jpg',np.vstack(r))
