# marks2.json(완성본 좌표) → 글 없는 원본에서 지움 → z2/
import json,cv2,numpy as np,os,collections
from mk2 import erase
from base import geo
def src(k):
  for d,e in(('new','png'),('er','png'),('base','png'),('raw','jpg'),('raw2','jpg')):
    if os.path.exists(f'{d}/{k}.{e}'):return f'{d}/{k}.{e}'
os.makedirs('z2',exist_ok=True);G=collections.defaultdict(list);T=[]
for m in json.load(open('marks2.json')):G[m[0]].append(m)
for k,L in sorted(G.items()):
  I=cv2.imread(src(k));H,W=I.shape[:2];c,s,t=geo(W,H);O=I.copy();seen=[]
  for _,x,y,q,a,b,i in L:
    X=(x-86)/s+c;Y=(y-86+t)/s+c;erase(I,X,Y,q*s,a,b,2 if str(i)[0]=='h' else int(str(i)[0] in 'bn' and a>9));seen.append((X,Y,q*s))
  cv2.imwrite(f'z2/{k}.png',I,[16,1])
  for X,Y,q in seen:
    r=max(10,int(34/q));X,Y=int(X),int(Y);p=[cv2.resize(J[max(0,Y-r):Y+r,max(0,X-r):X+r],(95,104),interpolation=2 if r<50 else 3) for J in(O,I)];cv2.putText(p[0],k,(1,10),0,.34,(255,0,0),1);p[1][:,-1]=255;T.append(np.hstack(p))
while len(T)%10:T.append(T[0]*0)
h=(len(T)//20+1)*10
for j in(0,1):
  t=T[j*h:j*h+h]
  if t:cv2.imwrite(f'aq{j}.jpg',np.vstack([np.hstack(t[i:i+10]) for i in range(0,len(t),10)]),[1,90])
print(len(G),len(T))
