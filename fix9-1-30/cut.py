import cv2,json,sys,numpy as np
from crops import *
T=[]
for k,(s,x,y,w) in C.items():
  I=cv2.imread(f'new/{s}.png');H,W=I.shape[:2];f=W/1920;h=w*9/16
  c=I[round(y*f):round((y+h)*f),round(x*f):round((x+w)*f)];cv2.imwrite(f'cr/{k}.png',c,[16,1])
  u=cv2.resize(c,(1600,900),interpolation=cv2.INTER_CUBIC);cv2.imwrite(f'cru/{k}.jpg',u,[1,90]);t=cv2.resize(u,(480,270),interpolation=3);cv2.putText(t,k+' '+s,(5,20),0,.6,(0,0,255),2);T.append(t)
json.dump(P,open('cru/Pc.json','w'))
while len(T)%4:T.append(T[0]*0)
cv2.imwrite('c.jpg',np.vstack([np.hstack(T[i:i+4]) for i in range(0,len(T),4)]),[1,88])
