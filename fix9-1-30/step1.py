import json,cv2,numpy as np,os
from mk2 import erase
from pick1 import P
R=json.load(open('brow3.json'));M=[]
for i in P:
  r=R[i];x,y,z=r[7];s=64/r[4];I=cv2.imread(r[9]);Q=cv2.warpAffine(I,np.array(r[8]),(120,140),flags=2,borderMode=1);L=cv2.cvtColor(Q,cv2.COLOR_BGR2LAB).astype(np.float32)
  ref=np.median(L[max(0,y-22):y+12,max(0,x-16):x+17].reshape(-1,3),0);D=((ref[0]-L[...,0])*.6+np.maximum(L[...,1]-ref[1],0)*1.4);m=(D>max(5,.33*D[y-1:y+2,x-1:x+2].mean())).astype(np.uint8)
  n,lab,st,_=cv2.connectedComponentsWithStats(m,connectivity=4);q=lab[y,x];w,h=st[q][2],st[q][3];cx,cy=st[q][0]+w/2,st[q][1]+h/2
  if q==0 or w>26 or h>40:w,h,cx,cy=12,16,x,y
  N=cv2.invertAffineTransform(np.array(r[8]))@np.array([cx,cy,1.]);M.append([r[1],float(N[0]),float(N[1]),s,max(7,w/2+4),max(8,h/2+4),i])
json.dump(M,open('marks2.json','w'))
import apply2
