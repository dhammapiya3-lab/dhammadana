import json,cv2,numpy as np
R=json.load(open('brow3.json'));S=[]
for i,r in enumerate(R[:2400]):
  x,y,z=r[7]
  if r[0]<20:continue
  if not(36<=x<=86 and 26<=y<=81):continue
  # 눈썹이면(가로로 긴 어두운 덩어리) 뺌: 점 좌우 10px 안이 이어서 어두우면
  S.append((i,r))
import collections
O=[];C={}
def pic(f):
  if f not in C:
    if len(C)>60:C.clear()
    C[f]=cv2.imread(f)
  return C[f]
T=[];keep=[]
S.sort(key=lambda a:a[1][9])
for i,r in S:
  P=cv2.warpAffine(pic(r[9]),np.array(r[8]),(120,140),flags=2,borderMode=1);L=cv2.cvtColor(P,cv2.COLOR_BGR2LAB).astype(np.float32);x,y,z=r[7]
  ref=np.median(L[max(0,y-22):y+12,max(0,x-16):x+17].reshape(-1,3),0);D=((ref[0]-L[...,0])*.6+np.maximum(L[...,1]-ref[1],0)*1.4);m=(D>max(6,.45*D[y-1:y+2,x-1:x+2].mean())).astype(np.uint8)
  n,lab,st,_=cv2.connectedComponentsWithStats(m,connectivity=4);q=lab[y,x]
  if q==0:continue
  w,h,a=st[q][2],st[q][3],st[q][4]
  if w>20 or h>34 or a>330:continue
  c=cv2.resize(P[max(0,y-34):y+30,max(0,x-32):x+32],(150,150),interpolation=2);cv2.putText(c,f'{i} {r[1]}',(1,11),0,.4,(255,0,0),1);T.append(c);keep.append(i)
json.dump(keep,open('bz.json','w'));print(len(S),len(keep))
N=12;k=132
for j in range(0,len(T),k):
  t=T[j:j+k]
  while len(t)%N:t.append(t[0]*0)
  cv2.imwrite(f'bz{j//k}.jpg',np.vstack([np.hstack(t[i:i+N]) for i in range(0,len(t),N)]),[1,88])
