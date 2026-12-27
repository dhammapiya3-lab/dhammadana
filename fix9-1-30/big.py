import cv2,numpy as np,json
from mk import Z,P
T=[];G={}
for i,(u,v) in P.items():
  k,x0,y0,sz=Z[i];I=cv2.imread(f'base/{k}.png');s=I.shape[1]/1920
  cx,cy=x0+u*sz/152,y0+v*sz/152;q=max(15,sz*.17)
  G[i]=(k,cx-q,cy-q,2*q)
  M=np.float32([[180/(2*q*s),0,-(cx-q)*s*180/(2*q*s)],[0,180/(2*q*s),-(cy-q)*s*180/(2*q*s)]])
  t=cv2.warpAffine(I,M,(180,180),flags=cv2.INTER_LINEAR,borderMode=1)
  for a in range(1,10):
    c=(0,0,255) if a==5 else (255,255,0)
    L=8 if a==5 else 4
    cv2.line(t,(a*18,0),(a*18,L),c,1);cv2.line(t,(0,a*18),(L,a*18),c,1);cv2.line(t,(a*18,179),(a*18,179-L),c,1);cv2.line(t,(179,a*18),(179-L,a*18),c,1)
  cv2.putText(t,str(i),(10,16),0,.45,(255,0,0),1);t[-1]=255;t[:,-1]=255;T.append(t)
json.dump(G,open('G.json','w'))
N=10
while len(T)%N:T.append(T[0]*0)
for a in range(0,len(T),50):cv2.imwrite(f'b{a//50}.jpg',np.vstack([np.hstack(T[j:j+N]) for j in range(a,min(a+50,len(T)),N)]),[1,92])
