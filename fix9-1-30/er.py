import cv2,json,numpy as np
from mk import Z,P
def full(k,d='base'):
  return cv2.imread(f'{d}/{k}.png')
def find(L,x,y,rad):
  # (x,y) 둘레에서 이마 표시 덩어리 고르기: 살색 바탕보다 붉거나(붉은 점) 어두운 작은 덩어리
  X0,Y0=max(0,x-rad),max(0,y-rad);R=L[Y0:y+rad,X0:x+rad].astype(np.float32);h,w=R.shape[:2]
  g=R[...,0]>np.percentile(R[...,0],55)
  sk=(R[...,1]>128)&(R[...,1]<160)&(R[...,2]>134)&(R[...,0]>70)
  ref=np.median(R[sk&g] if (sk&g).sum()>20 else R.reshape(-1,3),0)
  e=(R[...,1]-ref[1]);e=cv2.GaussianBlur(e,(0,0),.7)
  best=None
  for th in(20,14,10,7,5):
    n,lab,st,cc=cv2.connectedComponentsWithStats((e>th).astype(np.uint8))
    for i in range(1,n):
      a=st[i][4];bw,bh=st[i][2],st[i][3]
      if a<5 or bw>rad*1.0 or bh>rad*1.5 or st[i][0]==0 or st[i][1]==0 or st[i][0]+bw>=w or st[i][1]+bh>=h:continue
      d=np.hypot(cc[i][0]+X0-x,cc[i][1]+Y0-y)
      sc=e[lab==i].max()*min(a,60)**.3/(1+(d/(rad*.45))**2)
      if best is None or sc>best[0]*1.15:best=(sc,lab==i)
    if best is not None and th<=14 and best[0]>25:break
  return (None if best is None else (best[1],X0,Y0,ref,best[0]))
def wipe(I,m,ref_l=None):
  # m: 전체 크기 마스크(0/1) → 둘레 살색으로 메움(경계 선은 건드리지 않음)
  ys,xs=np.where(m>0);q=26;y0,y1,x0,x1=max(0,ys.min()-q),ys.max()+q,max(0,xs.min()-q),xs.max()+q
  R=I[y0:y1,x0:x1].astype(np.float32);c=m[y0:y1,x0:x1]
  L=cv2.cvtColor(I[y0:y1,x0:x1],cv2.COLOR_BGR2LAB).astype(np.float32)
  ring=cv2.dilate(c,np.ones((11,11),np.uint8))-c
  rv=L[ring>0];ref=np.median(rv[rv[:,0]>np.percentile(rv[:,0],35)],0)
  ok=((np.abs(L[...,1]-ref[1])<9)&(np.abs(L[...,2]-ref[2])<15)&(L[...,0]>ref[0]*.78)&(L[...,0]<ref[0]*1.25)&(c==0)).astype(np.float32)
  num=np.zeros_like(R);den=np.zeros(c.shape,np.float32)
  for sg,wt in((3,1),(7,.05),(16,.002)):
    num+=wt*cv2.GaussianBlur(R*ok[...,None],(0,0),sg);den+=wt*cv2.GaussianBlur(ok,(0,0),sg)
  f=num/np.maximum(den,1e-6)[...,None]
  g=cv2.GaussianBlur(np.random.default_rng(1).normal(0,2.2,c.shape),(0,0),.8)[...,None]*1.6
  al=cv2.GaussianBlur(c.astype(np.float32),(0,0),1.)[...,None]
  I[y0:y1,x0:x1]=np.clip(R*(1-al)+(f+g)*al,0,255).astype(np.uint8)
def mask_for(I,cx,cy,rad,dil=7):
  W=I.shape[1];s=W/1920
  x,y,r=int(cx*s),int(cy*s),int(rad*s)
  a=max(0,y-3*r);b=max(0,x-3*r)
  L=cv2.cvtColor(I[a:y+3*r,b:x+3*r],cv2.COLOR_BGR2LAB);f=find(L,x-b,y-a,r)
  if f is None:return None
  m=np.zeros(I.shape[:2],np.uint8);mm=f[0].astype(np.uint8);yy,xx=a+f[2],b+f[1];m[yy:yy+mm.shape[0],xx:xx+mm.shape[1]]=mm
  d=max(3,int(dil*s*.7)|1);return cv2.dilate(m,cv2.getStructuringElement(2,(d,d))),f[4]
if __name__=='__main__':
  import os
  os.makedirs('er',exist_ok=True);cur={};T=[]
  for i,(u,v) in P.items():
    k,x0,y0,sz=Z[i]
    if k not in cur:cur[k]=full(k)
    I=cur[k];s=I.shape[1]/1920;cx,cy=x0+u*sz/152,y0+v*sz/152;rad=max(9,sz*.10)
    O=I.copy();r=mask_for(I,cx,cy,rad)
    if r is not None: wipe(I,r[0])
    q=int(max(22,sz*.24)*s);X,Y=int(cx*s),int(cy*s);c=[]
    for J in(O,I):
      p=cv2.copyMakeBorder(J[max(0,Y-q):Y+q,max(0,X-q):X+q],0,0,0,0,1);c.append(cv2.resize(p,(92,92),interpolation=3))
    if r is not None:
      mm=cv2.resize(r[0][max(0,Y-q):Y+q,max(0,X-q):X+q],(92,92),interpolation=0);cs,_=cv2.findContours(mm,0,2);cv2.drawContours(c[0],cs,-1,(0,255,0),1)
    cv2.putText(c[0],str(i),(1,10),0,.36,(255,0,0),1);T.append(np.hstack(c))
  for k,I in cur.items():cv2.imwrite(f'er/{k}.png',I,[16,1])
  N=10
  while len(T)%N:T.append(T[0]*0)
  cv2.imwrite('er0.jpg',np.vstack([np.hstack(T[j:j+N]) for j in range(0,len(T),N)]),[1,92]);print(len(P),len(cur))
