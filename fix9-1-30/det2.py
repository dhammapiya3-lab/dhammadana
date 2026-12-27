import cv2,json,numpy as np
from lists import *
T=[];Z=[]
for k in sorted(MARK):
  im=cv2.imread(f'base/{k}.png');W=im.shape[1]
  im=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_AREA if W>1920 else cv2.INTER_CUBIC)
  L=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int);l,a,b=L[...,0],L[...,1],L[...,2]
  u=lambda x,n:cv2.medianBlur(x.astype(np.uint8),n).astype(int)
  bg=u(a,21);lb=u(l,21);bb=u(b,21)
  sk=(bg>131)&(bg<164)&(bb>134)&(bb<180)&(lb>60)&(lb<215)
  D=a-bg;C=[]
  dark=(l<lb-45)
  for th in(9,14):
    n,lab,st,cc=cv2.connectedComponentsWithStats(((D>th)&sk).astype(np.uint8),connectivity=8)
    for i in range(1,n):
      x,y,w,h,ar=[int(v) for v in st[i]]
      if not(6<=ar<=400 and w<=24 and 3<=h<=34 and h>=w*.75 and 60<y<880 and 60<x<1860):continue
      if ar/(w*h)<.45:continue
      m=lab[y:y+h,x:x+w]==i;red=D[y:y+h,x:x+w][m].mean()
      g=max(4,h//2);R=np.s_[max(0,y-g):y+h+g,max(0,x-g):x+w+g]
      ring=np.ones_like(l[R],bool);ring[g-2:g+h+2,g-2:g+w+2]=False
      if (np.abs(D[R][ring])<7).mean()<.75:continue
      if dark[R][ring].mean()>.28:continue
      # 눈썹·눈: 아래쪽 양옆에 어두운 선
      s=max(8,h);yy=slice(y+h//2,y+h+int(2.2*s));le=dark[yy,max(0,x-3*s):x];ri=dark[yy,x+w:x+w+3*s]
      e=max(le.mean(),ri.mean());e2=min(le.mean(),ri.mean())
      if e<.07 or e2<.015:continue
      if any(abs(c[1]-(x+w//2))<8 and abs(c[2]-(y+h//2))<8 for c in C):continue
      C.append((k,x+w//2,y+h//2,w,h,float(red)*(min(e2,.15)+.05)))
  C.sort(key=lambda c:-c[5])
  for c in C[:14]:
    Z.append(c);r=max(30,int(c[4]*2.4));p=cv2.copyMakeBorder(im,r,r,r,r,1)
    t=cv2.resize(p[c[2]:c[2]+2*r,c[1]:c[1]+2*r],(92,92),interpolation=2);cv2.putText(t,str(len(Z)),(2,11),0,.4,(255,0,0),1);T.append(t)
from collections import Counter
print(len(Z),'없음',[k for k in sorted(MARK) if k not in {z[0] for z in Z}]);json.dump(Z,open('det.json','w'))
N=20
while len(T)%N:T.append(T[0]*0)
for q in range(0,len(T),N*11):cv2.imwrite(f'det{q//(N*11)}.jpg',np.vstack([np.hstack(T[j:j+N]) for j in range(q,min(q+N*11,len(T)),N)]),[1,88])
