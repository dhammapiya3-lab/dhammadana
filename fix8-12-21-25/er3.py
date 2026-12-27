import cv2,numpy as np
from marks import M
from erase import erase
T=[]
for k in M:
  O=cv2.imread(f'raw/{k}.jpg');I=erase(k,O)
  for m in M[k]:
    X=int(m[0]*1.4326-15);Y=int(m[1]*1.4326-8);r=max(60,int(m[3]*3.4));y0=max(0,Y-r);c=cv2.resize(I[y0:y0+2*r,X-r:X+r],(240,240),interpolation=2);cv2.putText(c,k,(3,14),0,.45,(255,0,0),1);T.append(c)
while len(T)%8:T.append(T[0]*0)
cv2.imwrite('er3.jpg',np.vstack([np.hstack(T[j:j+8]) for j in range(0,len(T),8)]),[1,92])
