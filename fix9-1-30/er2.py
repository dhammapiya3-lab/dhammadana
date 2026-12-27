import cv2,numpy as np,os
from er import wipe
def emask(I,cx,cy,a,b):
  s=I.shape[1]/1920;cx,cy,a,b=cx*s,cy*s,a*s,b*s
  H,W=I.shape[:2];P=int(max(a,b)*1.7+8);x0,y0,x1,y1=max(0,int(cx-P)),max(0,int(cy-P)),min(W,int(cx+P)),min(H,int(cy+P))
  L=cv2.cvtColor(I[y0:y1,x0:x1],cv2.COLOR_BGR2LAB).astype(np.float32);L=cv2.GaussianBlur(L,(0,0),.6*s/1.4)
  yy,xx=np.mgrid[y0:y1,x0:x1];d=((xx-cx)/a)**2+((yy-cy)/b)**2;e=d<=1.05
  ring=(d>1.05)&(d<2.4);rv=L[ring];sk=(rv[:,0]>np.percentile(rv[:,0],30));ref=np.median(rv[sk],0);dl=np.std(rv[sk],0)
  D=np.sqrt(((L[...,0]-ref[0])*.55)**2+((L[...,1]-ref[1])*1.4)**2+((L[...,2]-ref[2])*.8)**2)
  t=8.5;c=(e&(D>t)).astype(np.uint8)
  # 눈썹·머리카락처럼 밖으로 이어지는 검은 선은 뺀다
  dark=((L[...,0]<ref[0]*.62)&(L[...,1]<ref[1]+9)).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(dark)
  for i in range(1,n):
    q=lab==i;o=(q&~e).sum()
    if o>.45*q.sum(): c[q]=0
  m=np.zeros((H,W),np.uint8);r=max(3,int(3.2*s)|1);k=cv2.dilate(c,cv2.getStructuringElement(2,(r,r)))
  keep=np.zeros_like(k)
  for i in range(1,n):
    q=lab==i
    if (q&~e).sum()>.45*q.sum(): keep[q]=1
  k[keep>0]=0;m[y0:y1,x0:x1]=k;return m
if __name__=='__main__':
  from ell import M
  cur={};T=[]
  for k,x,y,a,b,i in M:
    if k not in cur:cur[k]=cv2.imread(f'base/{k}.png')
    I=cur[k];O=I.copy();m=emask(I,x,y,a,b)
    if m.sum():wipe(I,m)
    else:print('없음',i)
    s=I.shape[1]/1920;q=int(max(a,b,9)*3.2*s);X,Y=int(x*s),int(y*s);c=[cv2.resize(J[max(0,Y-q):Y+q,max(0,X-q):X+q],(91,122),interpolation=3) for J in(O,I)]
    cv2.putText(c[0],str(i),(1,10),0,.36,(255,0,0),1);T.append(np.hstack(c))
  os.makedirs('er',exist_ok=True)
  for k,I in cur.items():cv2.imwrite(f'er/{k}.png',I,[16,1])
  N=10
  while len(T)%N:T.append(T[0]*0)
  cv2.imwrite('er2.jpg',np.vstack([np.hstack(T[j:j+N]) for j in range(0,len(T),N)]),[1,92]);print(len(M),len(cur),sorted(cur))
