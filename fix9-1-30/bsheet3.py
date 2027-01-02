import json,cv2,numpy as np,sys
R=json.load(open('brow3.json'));a,n=int(sys.argv[1]),int(sys.argv[2]);T=[];C={}
for i,r in enumerate(R[a:a+n],a):
  if r[9] not in C:C={r[9]:cv2.imread(r[9])} if len(C)>40 else {**C,r[9]:cv2.imread(r[9])}
  P=cv2.warpAffine(C[r[9]],np.array(r[8]),(120,140),flags=2,borderMode=1);cv2.circle(P,(r[7][0],r[7][1]),int(r[7][2]*2.4)+3,(0,255,0),1);cv2.putText(P,f'{i} {r[1]}',(1,10),0,.34,(255,0,0),1);T.append(P)
while len(T)%16:T.append(T[0]*0)
cv2.imwrite(sys.argv[3],np.vstack([np.hstack(T[i:i+16]) for i in range(0,len(T),16)]),[1,90])
