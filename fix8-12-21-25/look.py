import cv2,sys,numpy as np
from warp import warp
T=[]
for k in sys.argv[2:]:
  C=cv2.imread(f'up/{k}.jpg');G=cv2.imread(f'gem/{k}.jpg');W,n,s,r=warp(G,C);print(k,G.shape[1::-1],n,s,round(r,2))
  a,b=[cv2.resize(x,(960,540),interpolation=3) for x in(C,W)]
  for v in range(100,1000,100):
    for im in(b,):
      cv2.line(im,(int(v*.96),0),(int(v*.96),8),(255,0,0),2);cv2.putText(im,str(v),(int(v*.96)+2,18),0,.35,(0,0,255),1)
      if v*.96<540:cv2.line(im,(0,int(v*.96)),(8,int(v*.96)),(255,0,0),2);cv2.putText(im,str(v),(10,int(v*.96)+4),0,.35,(0,0,255),1)
  d=cv2.absdiff(cv2.GaussianBlur(a,(9,9),0),cv2.GaussianBlur(b,(9,9),0)).max(2);h=(d>38).astype(np.uint8)
  cs,_=cv2.findContours(cv2.dilate(h,np.ones((9,9))),0,2);cv2.drawContours(b,[c for c in cs if cv2.contourArea(c)>300],-1,(0,255,0),1)
  cv2.putText(a,k,(8,36),0,1.1,(0,0,255),3);T.append(np.hstack([a,b]))
cv2.imwrite(sys.argv[1],np.vstack(T),[1,86])
