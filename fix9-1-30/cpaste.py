# 잘라 고친 것을 제자리에 붙이기. 원본 조각은 cr/, 새 그림은 gem/cNN.jpg, 결과는 new/ 에 바로 씀(처음 상태는 new0/)
import cv2,sys,os,shutil,numpy as np
import pst
from crops import C
pst.src=lambda k:f'cr/{k}.png';pst.NOCORNER=set(C)
B={} 
if os.path.exists('cbox.json'):
  import json;B=json.load(open('cbox.json'))
pst.BOX=B
os.makedirs('new0',exist_ok=True);T=[]
for k in sys.argv[1:]:
  s,x,y,w=C[k]
  if not os.path.exists(f'new0/{s}.png'):shutil.copy(f'new/{s}.png',f'new0/{s}.png')
  R,m,i=pst.do(k);print(k,s,i,flush=True)
  cv2.imwrite(f'crg/{k}.png',R,[16,1])
  a,b=[cv2.resize(z,(960,540),interpolation=2) for z in(cv2.imread(f'cr/{k}.png'),R)]
  cs,_=cv2.findContours(cv2.resize(m,(960,540),interpolation=0),0,2);cv2.drawContours(a,cs,-1,(0,255,0),1);cv2.putText(a,k+' '+s,(8,30),0,1,(0,0,255),2);T.append(np.hstack([a,b]))
for j in range(0,len(T),3):cv2.imwrite(f'pc{j//3}.jpg',np.vstack(T[j:j+3]),[1,85])
# 이야기 장마다 처음 상태에 조각을 모두 얹음
for s in {C[k][0] for k in sys.argv[1:]}:
  I=cv2.imread(f'new0/{s}.png');f=I.shape[1]/1920
  for k,(t,x,y,w) in C.items():
    if t==s and os.path.exists(f'crg/{k}.png'):
      R=cv2.imread(f'crg/{k}.png');yy,xx=round(y*f),round(x*f);I[yy:yy+R.shape[0],xx:xx+R.shape[1]]=R
  cv2.imwrite(f'new/{s}.png',I,[16,1])
