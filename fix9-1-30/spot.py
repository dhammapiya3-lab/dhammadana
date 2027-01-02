# 이마 점 후보 찾기: 둘레가 고른 살색인 작은 어두운/붉은 점 + 아래쪽에 눈(어두운 점들) → 모음 그림
import cv2,numpy as np,glob,os,json,sys
from multiprocessing import Pool
B='/home/claude/dhammadana/new/New-Jataka/'
def one(a):
  k,f=a;I=cv2.imread(f);J=cv2.cvtColor(I,cv2.COLOR_BGR2LAB).astype(np.float32);R=[]
  for sz in(1.3,2.0,3.0):
    c=cv2.GaussianBlur(J,(0,0),sz)
    q=int(round(sz*3.6));K=np.zeros((2*q+1,2*q+1),np.float32);cv2.circle(K,(q,q),q,1,1);K/=K.sum()
    m=cv2.filter2D(J,-1,K);v=np.sqrt(np.maximum(cv2.filter2D(J*J,-1,K)-m*m,0))
    dL=m[...,0]-c[...,0];da=c[...,1]-m[...,1]
    L,A,Bb=m[...,0],m[...,1]-128,m[...,2]-128
    skin=(L>75)&(L<215)&(A>5)&(A<34)&(Bb>12)&(Bb<48)&(v[...,0]<16)
    s=dL+1.5*np.maximum(da,0);s=np.where(skin&(dL>5),s,0)
    mx=cv2.dilate(s,np.ones((9,9)));ys,xs=np.where((s==mx)&(s>15))
    for y,x in zip(ys,xs):
      if y<40 or y>960 or x<40 or x>1880:continue
      w=int(6*sz)
      e=J[y+2*w//3:y+int(3.6*w),x-int(2.6*w):x+int(2.6*w),0];h=J[max(0,y-int(5*w)):y-w//2,x-2*w:x+2*w,0]
      if e.size==0 or (e<70).mean()<.03 or (h<75).mean()<.06 and (h.std()<22):continue
      R.append((float(s[y,x]),k,int(x),int(y),sz))
  R.sort(reverse=True);O=[]
  for r in R:
    if all(abs(r[2]-o[2])+abs(r[3]-o[3])>10 for o in O):O.append(r)
  return O
if __name__=='__main__':
  T=[]
  for d in sorted(os.listdir(B)):
    if d.endswith('-en'):continue
    n=int(d[:3])
    if not(1<=n<=20 or 26<=n<=30):continue
    for f in sorted(glob.glob(B+d+'/*.jpg')):
      q=f'out_new/{d[:3]}/{f[-6:]}';T.append((f'{d[:3]}_{f[-6:-4]}',q if os.path.exists(q) else f))
  with Pool(2) as p:R=[r for o in p.imap(one,T,8) for r in o]
  print(len(T),len(R));json.dump([list(r)+[dict(T)[r[1]]] for r in R],open('spot.json','w'))
