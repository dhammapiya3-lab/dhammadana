import json,cv2,numpy as np,os
R=json.load(open('brow3.json'));
for i,r in enumerate(R):r.append(i)
R.sort(key=lambda r:r[9]);T=[];C=(None,None)
for r in R:
  f=f'pv/{r[1]}.png' if os.path.exists(f'pv/{r[1]}.png') else r[9]
  if 64/r[4]>5:continue
  if C[0]!=f:C=(f,cv2.imread(f))
  P=cv2.warpAffine(C[1],np.array(r[8]),(120,140),flags=2,borderMode=1);L=cv2.cvtColor(P,cv2.COLOR_BGR2LAB).astype(np.float32);b=(-9,0,0)
  for w in(3,5):
   for sg in(1,-1):
    g=cv2.GaussianBlur(L,(0,0),w*.45);D=sg*g[...,0]-(1.3*g[...,1] if sg>0 else 0);m=np.minimum(np.roll(D,w+1,1),np.roll(D,-w-1,1))-D
    m=cv2.blur(m,(1,11))
    K=cv2.blur(L,(25,25));m[(K[...,0]<60)|(K[...,1]<130)]=-9;m[:30]=-9;m[76:]=-9;m[:,:40]=-9;m[:,80:]=-9
    i=np.unravel_index(np.argmax(m),m.shape)
    if m[i]>b[0]:b=(float(m[i]),int(i[1]),int(i[0]))
  T.append((b[0],r[10],r[1],P[18:88,20:100],b[1],b[2]))
T.sort(key=lambda t:-t[0]);O=[]
for t in T[:320]:
  c=cv2.resize(t[3],(118,104),interpolation=2);cv2.putText(c,f'{t[1]} {t[2]}',(1,9),0,.33,(255,0,0),1);O.append(c)
for p in(0,160):cv2.imwrite(f'ln{p//160}.jpg',np.vstack([np.hstack(O[p+i:p+i+16]) for i in range(0,160,16)]),[1,88])
