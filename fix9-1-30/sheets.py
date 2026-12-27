import cv2,numpy as np
from lists import *
def sheet(L,out,n=3,w=640):
  T=[]
  for k in L:
    im=cv2.imread(f'base/{k}.png');h=w*9//16;t=cv2.resize(im,(w,h),interpolation=3)
    for v in range(200,1920,200):
      x=v*w//1920;cv2.line(t,(x,0),(x,5),(255,0,0),1);cv2.putText(t,str(v//100),(x+1,11),0,.32,(255,0,0),1)
      if v<1080:cv2.line(t,(0,x),(5,x),(255,0,0),1);cv2.putText(t,str(v//100),(6,x+3),0,.32,(255,0,0),1)
    cv2.rectangle(t,(12,12),(74,28),(255,255,255),-1);cv2.putText(t,k[1:],(14,25),0,.45,(0,0,255),1);T.append(t)
  while len(T)%n:T.append(T[0]*0)
  cv2.imwrite(out,np.vstack([np.hstack(T[i:i+n]) for i in range(0,len(T),n)]),[1,88])
if __name__=='__main__':
  A=sorted(GEM)
  for i in range(0,len(A),9):sheet(A[i:i+9],f'g{i//9:02d}.jpg');print(i//9,A[i:i+9])
  A=sorted(MARK-GEM)
  for i in range(0,len(A),9):sheet(A[i:i+9],f'm{i//9:02d}.jpg');print('m',i//9,A[i:i+9])
