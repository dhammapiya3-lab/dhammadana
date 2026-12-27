import cv2,glob,numpy as np
T=[];Z=[]
for d in sorted(glob.glob('/home/claude/dhammadana/new/New-Jataka/02[1-5]*')):
  if d.endswith('-en'):continue
  for f in sorted(glob.glob(d+'/*.jpg')):
    im=cv2.imread(f);L=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int);H=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(int)
    a=L[...,1]; bg=cv2.medianBlur(L[...,1].astype(np.uint8),15).astype(int)
    m=((a-bg)>14)&(a>158)&(H[...,2]>90)
    n,lab,st,c=cv2.connectedComponentsWithStats(m.astype(np.uint8),connectivity=8)
    for i in range(1,n):
      x,y,w,h,A=st[i]
      if not(6<=A<=160 and w<=16 and h<=26 and h>=w*.8 and 90<y<880):continue
      r=im[max(0,y-6):y+h+6,max(0,x-7):x+w+7].reshape(-1,3);hs=H[max(0,y-6):y+h+6,max(0,x-7):x+w+7].reshape(-1,3)
      sk=((hs[:,0]>=4)&(hs[:,0]<=17)&(hs[:,1]>70)&(hs[:,1]<200)&(hs[:,2]>90)).mean()
      if sk<.55:continue
      cx,cy=x+w//2,y+h//2;s=60
      Z.append((f.split("/")[-2][:3]+"_"+f[-6:-4],int(x),int(y),int(w),int(h)));c0=im[max(0,cy-s):cy+s,max(0,cx-s):cx+s];c0=cv2.resize(c0,(150,150),interpolation=2);cv2.putText(c0,str(len(Z)),(2,14),0,.5,(255,0,0),2);T.append(c0)
print(len(T))
while len(T)%12:T.append(np.zeros((150,150,3),np.uint8))
for k in range(0,len(T),144):cv2.imwrite(f'dots{k//144}.jpg',np.vstack([np.hstack(T[j:j+12]) for j in range(k,min(k+144,len(T)),12)]))
import json;json.dump(Z,open('dots.json','w'))
