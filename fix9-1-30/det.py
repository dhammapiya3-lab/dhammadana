import cv2,json,numpy as np
from lists import *
T=[];Z=[]
for k in sorted(MARK):
  im=cv2.imread(f'base/{k}.png');W=im.shape[1]
  im=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_AREA if W>1920 else cv2.INTER_CUBIC)
  L=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int);l,a,b=L[...,0],L[...,1],L[...,2]
  bg=cv2.medianBlur(a.astype(np.uint8),21).astype(int);lb=cv2.medianBlur(l.astype(np.uint8),21).astype(int);bb=cv2.medianBlur(b.astype(np.uint8),21).astype(int)
  sk=(bg>131)&(bg<162)&(bb>136)&(bb<178)&(lb>70)&(lb<215)
  red=((a-bg)>9)&(l>45)&sk
  wh=((l-lb)>26)&(a<bg-2)&sk
  dark=(l<75).astype(np.float32)
  skin=((a>130)&(a<162)&(b>138)&(b<180)&(l>75)).astype(np.float32)
  C=[]
  for ty,m in(('r',red),('w',wh)):
    n,lab,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8)
    for i in range(1,n):
      x,y,w,h,ar=[int(v) for v in st[i]]
      if not(5<=ar<=420 and w<=(26 if ty=='r' else 40) and 3<=h<=36 and h>=w*(.7 if ty=='r' else .25) and 60<y<900 and 60<x<1860):continue
      s=max(7,h)
      side=np.concatenate([skin[y:y+h,max(0,x-s):x].ravel(),skin[y:y+h,x+w:x+w+s].ravel()])
      if side.size==0 or side.mean()<(.8 if ty=='r' else .85):continue
      q=dark[y+h//2:y+h+int(1.8*s)+6,max(0,x-int(2.5*s)-8):x+w+int(2.5*s)+8]
      if q.mean()<.05:continue
      C.append((k,x+w//2,y+h//2,w,h,ty))
  for c in C:
    Z.append(c);r=max(34,int(c[4]*2.6));p=cv2.copyMakeBorder(im,r,r,r,r,1)
    t=cv2.resize(p[c[2]:c[2]+2*r,c[1]:c[1]+2*r],(110,110),interpolation=2);cv2.putText(t,f'{len(Z)}'+('w' if c[5]=='w' else ''),(2,12),0,.42,(255,0,0),1);T.append(t)
from collections import Counter
print(len(Z),Counter(z[0] for z in Z), '없음',[k for k in MARK if k not in {z[0] for z in Z}])
json.dump(Z,open('det.json','w'))
N=17
while len(T)%N:T.append(T[0]*0)
for q in range(0,len(T),N*12):cv2.imwrite(f'det{q//(N*12)}.jpg',np.vstack([np.hstack(T[j:j+N]) for j in range(q,min(q+N*12,len(T)),N)]),[1,88])
