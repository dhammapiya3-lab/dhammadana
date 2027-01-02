# marks2.json 을 완성본 사본(pv/)에 적용, 앞뒤 보기
import json,cv2,numpy as np,os,glob,shutil,sys
from mk2 import erase
M=json.load(open('marks2.json'));R={r[1]:r[9] for r in json.load(open('brow3.json'))};shutil.rmtree('pv',ignore_errors=True);os.makedirs('pv');T=[];C={}
new=int(os.environ.get('FROM','0'))
for j,(k,x,y,s,a,b,i) in enumerate(M):
  if k not in C:C[k]=cv2.imread(R[k])
  O=C[k].copy();erase(C[k],x,y,s,a,b,str(i)[0] in 'bn' and a>9)
  if j>=new:
    q=max(8,int(34/s));X,Y=int(x),int(y);c=[cv2.resize(J[max(0,Y-q):Y+q,max(0,X-q):X+q],(95,110),interpolation=2) for J in(O,C[k])];cv2.putText(c[0],f'{j} {k}',(1,10),0,.34,(255,0,0),1);c[1][:,-1]=255;T.append(np.hstack(c))
for k,I in C.items():cv2.imwrite(f'pv/{k}.png',I,[16,1])
while len(T)%10:T.append(T[0]*0)
for p in range(0,len(T),150):cv2.imwrite(f'ap{p//150}.jpg',np.vstack([np.hstack(T[p+i:p+i+10]) for i in range(0,min(150,len(T)-p),10)]),[1,90])
print(len(M),len(C))
