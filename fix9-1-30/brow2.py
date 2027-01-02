# brow.json 의 얼굴마다, 사방 여덟 쪽보다 모두 어두운(또는 붉은) 점만 점수로
import json,cv2,numpy as np
R=json.load(open('brow.json'));O=[];C=(None,None)
R.sort(key=lambda r:r[9])
for r in R:
  if C[0]!=r[9]:C=(r[9],cv2.imread(r[9]))
  P=cv2.warpAffine(C[1],np.array(r[8]),(120,140),flags=2,borderMode=1);L=cv2.cvtColor(P,cv2.COLOR_BGR2LAB).astype(np.float32)
  best=(-99,0,0)
  for z in(2.5,3.5,5.,7.):
    g=cv2.GaussianBlur(L,(0,0),z*.6);D=g[...,0]-1.2*g[...,1];q=z*2.1;m=None
    for t in range(12):
      dx,dy=q*np.cos(t*np.pi/6),q*np.sin(t*np.pi/6);s=cv2.warpAffine(D,np.float32([[1,0,-dx],[0,1,-dy]]),(120,140),borderMode=1)-D
      m=s if m is None else np.minimum(m,s)
    m[:22]=-99;m[97:]=-99;m[:,:26]=-99;m[:,94:]=-99
    # 살색 자리만
    K=cv2.blur(L,(25,25));m[(K[...,0]<70)|(K[...,1]<131)]=-99
    i=np.unravel_index(np.argmax(m),m.shape)
    if m[i]>best[0]:best=(float(m[i]),int(i[1]),int(i[0]),z)
  N=cv2.invertAffineTransform(np.array(r[8]))@np.array([best[1],best[2],1.]);r[0]=best[0];r[5],r[6]=float(N[0]),float(N[1]);r[7]=[best[1],best[2],best[3] if len(best)>3 else 0];O.append(r)
O.sort(key=lambda r:-r[0]);json.dump(O,open('brow2.json','w'));print([round(r[0],1) for r in O[::100]])
