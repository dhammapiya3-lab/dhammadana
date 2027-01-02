#!/usr/bin/env python3
"""얼굴마다 이마 표시(점·줄·U자) 찾아 지우기 — 공용 도구 (2027-01-02, 1~20·26~30번에서 눈으로 훑을 때 놓친 98장을 이것으로 찾음)
작업 폴더(pf) 안에서: python3 /home/claude/jataka_new/picfix/faces.py <명령>      처음 한 번: pip install --break-system-packages mtcnn-onnxruntime
  scan 021 022_06 …   완성본(out_new/ 에 있으면 그것, 없으면 저장소)에서 얼굴을 찾아 faces.json, 후보 모음 fc0.jpg~(점), fl0.jpg~(세로 줄·U자)
                      번호는 'p12'(점 후보)·'f34'(얼굴). 500장에 10분 넘게 걸리므로 백그라운드로
  pick p0 p3 …        점 후보를 marks2.json 에 더함
  look f34 …          그 얼굴을 눈금과 함께 크게(눈금은 얼굴 가운데 0, 단위는 두 눈 사이=64) -> look.jpg
  add f34:x:y:반너비:반높이[:h] …   눈금으로 읽은 자리를 더함. h = 눈썹·머리선에 붙은 표시까지 강제로(타원 안 모두)
  need                지울 장 가운데 글 없는 원본이 없는 장(드라이브에서 받아 picfix.py raw/base 할 것)
  erase               원본(new→er→base→raw)에서 지워 z2/ 로, 앞뒤 모음 fe0.jpg~ . 여러 번 돌려도 늘 처음 원본에서 시작
새로 만드는 이야기: 그 이야기 폴더(jataka_new/NNN-이름) 안에서 scan·pick·add 만 하고 `python3 ../finish.py NNN-이름 장…` (marks2.json 을 finish.py 가 읽어 지움)
이미 올린 이야기: 그다음 picfix.py fin(z2/ 를 가장 먼저 씀). 지운 뒤 scan 을 한 번 더 해 남은 것이 없는지 본다."""
import sys,os,json,glob,types,cv2,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import picfix as pf
rj=lambda f,d:json.load(open(f)) if os.path.exists(f) else d
W_=120;H_=140
def det():
  sys.modules['imghdr']=types.SimpleNamespace(what=lambda *a,**k:'jpeg');cv2.cv2=cv2;sys.modules['cv2.cv2']=cv2   # 지금 파이썬·OpenCV 에서 돌게
  from mtcnn_ort import MTCNN
  return MTCNN()
def sdir(no):   # 새로 만드는 이야기(아직 안 올린 것)는 jataka_new/NNN-이름/out 을 봄
  g=glob.glob(f'{pf.T}{no}-*/out');return g[0] if g else pf.sdir(no)
def pic(k):
  f=f'out_new/{k[:3]}/{k[4:]}.jpg';return f if os.path.exists(f) else f'{sdir(k[:3])}/{k[4:]}.jpg'
def crop(I,M):return cv2.warpAffine(I,np.array(M),(W_,H_),flags=2,borderMode=1)
def back(M,x,y):return [float(v) for v in cv2.invertAffineTransform(np.array(M))@np.array([x,y,1.])]
def lab(P):return cv2.cvtColor(P,cv2.COLOR_BGR2LAB).astype(np.float32)
def sheet(T,pre,N=16,per=224):
  for f in glob.glob(pre+'[0-9]*.jpg'):os.remove(f)
  for p in range(0,len(T),per):
    t=T[p:p+per]
    while len(t)%N:t.append(t[0]*0)
    cv2.imwrite(f'{pre}{p//per}.jpg',np.vstack([np.hstack(t[i:i+N]) for i in range(0,len(t),N)]),[1,88])
def faces(K):
  m=det();R=[]
  for k in K:
    I=cv2.imread(pic(k))
    try:D=m.detect_faces(cv2.cvtColor(cv2.resize(I,(2880,1620),interpolation=2),4))   # 1.5배로 키워야 작은 얼굴도 찾음
    except Exception:D=[]
    for r in D:
      if r['box'][2]<18 or r['confidence']<.8:continue
      a,b=(np.array(r['keypoints'][e])/1.5 for e in('left_eye','right_eye'));d=np.hypot(*(b-a));ed=max(d,r['box'][2]/1.5*.42);c=(a+b)/2;ang=np.degrees(np.arctan2(*(b-a)[::-1])) if d>1 else 0
      M=cv2.getRotationMatrix2D((float(c[0]),float(c[1])),0 if abs(ang)>50 else ang,64/ed);M[:,2]+=np.array([60,100])-c
      R.append({'k':k,'s':float(64/ed),'M':M.tolist()})
  return R
def skin(L,m):K=cv2.blur(L,(25,25));m[(K[...,0]<60)|(K[...,1]<130)]=-99
def dots(L):   # 사방 열두 쪽보다 모두 어둡거나 붉은 점
  C=[];O=[]
  for z in(2.5,3.5,5.,7.):
    g=cv2.GaussianBlur(L,(0,0),z*.6);D=g[...,0]-1.2*g[...,1];q=z*2.1;m=None
    for t in range(12):
      s=cv2.warpAffine(D,np.float32([[1,0,-q*np.cos(t*np.pi/6)],[0,1,-q*np.sin(t*np.pi/6)]]),(W_,H_),borderMode=1)-D;m=s if m is None else np.minimum(m,s)
    m[:24]=-99;m[82:]=-99;m[:,:30]=-99;m[:,90:]=-99;skin(L,m);mx=cv2.dilate(m,np.ones((11,11)))
    C+=[(float(m[y,x]),int(x),int(y)) for y,x in zip(*np.where((m==mx)&(m>9)))]
  for sc,x,y in sorted(C,reverse=True)[:12]:
    if any(abs(x-o[1])+abs(y-o[2])<12 for o in O):continue
    ref=np.median(L[max(0,y-22):y+12,max(0,x-16):x+17].reshape(-1,3),0);D=(ref[0]-L[...,0])*.6+np.maximum(L[...,1]-ref[1],0)*1.4
    n,lb,st,_=cv2.connectedComponentsWithStats((D>max(5,.4*D[y-1:y+2,x-1:x+2].mean())).astype(np.uint8),connectivity=4);q=lb[y,x];w,h=st[q][2],st[q][3]
    if q and w<=20 and h<=34 and w<=h*1.8 and st[q][4]>=8:O.append((sc,x,y,st[q][0]+w/2,st[q][1]+h/2,max(7,w/2+4),max(8,h/2+4)))
  return O
def line(L):
  b=-9
  for w in(3,5):
    for sg in(1,-1):
      g=cv2.GaussianBlur(L,(0,0),w*.45);D=sg*g[...,0]-(1.3*g[...,1] if sg>0 else 0);m=cv2.blur(np.minimum(np.roll(D,w+1,1),np.roll(D,-w-1,1))-D,(1,11));skin(L,m);b=max(b,float(m[30:76,40:80].max()))
  return b
def scan(A):
  K=[]
  for a in A:K+=[a] if '_' in a else [f'{a}_{f[-6:-4]}' for f in sorted(glob.glob(sdir(a)+'/*.jpg'))]
  R=faces(K);Q=[];Z=[];C=(None,None)
  for i,r in enumerate(R):
    f=pic(r['k'])
    if C[0]!=f:C=(f,cv2.imread(f))
    P=crop(C[1],r['M']);L=lab(P)
    for o in dots(L):
      t=cv2.resize(cv2.copyMakeBorder(P,34,34,34,34,1)[o[2]:o[2]+68,o[1]:o[1]+68],(120,120),interpolation=2);Q.append((o,i,t))
    if r['s']<5:Z.append((line(L),i,cv2.resize(P[18:88,20:100],(120,105),interpolation=2)))
  Q.sort(key=lambda q:-q[0][0]);Z.sort(key=lambda z:-z[0])
  for j,q in enumerate(Q):cv2.putText(q[2],f"p{j} {R[q[1]]['k']}",(1,10),0,.34,(255,0,0),1)
  for z in Z:cv2.putText(z[2],f"f{z[1]} {R[z[1]]['k']}",(1,9),0,.34,(255,0,0),1)
  json.dump({'faces':R,'dots':[[q[1],*map(float,q[0][3:])] for q in Q]},open('faces.json','w'));sheet([q[2] for q in Q[:900]],'fc');sheet([z[2] for z in Z[:max(112,len(Z)//12)]],'fl')
  print(f'{len(K)}장, 얼굴 {len(R)}, 점 후보 {len(Q)} -> fc*.jpg, 세로 줄 후보 -> fl*.jpg (뒤로 갈수록 흐린 것)')
def put(L):
  M=rj('marks2.json',[]);N=[m for m in L if not any(m[0]==o[0] and abs(m[1]-o[1])+abs(m[2]-o[2])<2 and m[4:6]==o[4:6] for o in M)];json.dump(M+N,open('marks2.json','w'));print('더함',len(N),'모두',len(M)+len(N))
def one(F,i,x,y,a,b,h=0):r=F[i];return [r['k'],*back(r['M'],x,y),r['s'],float(a),float(b),h]
def pick(A):
  J=rj('faces.json',None);put([one(J['faces'],int(J['dots'][int(a[1:])][0]),*J['dots'][int(a[1:])][1:]) for a in A])
def look(A):
  F=rj('faces.json',None)['faces'];T=[]
  for a in A:
    r=F[int(a[1:])];P=cv2.resize(crop(cv2.imread(pic(r['k'])),r['M']),(480,560),interpolation=2)
    for g in range(-50,60,10):x=(60+g)*4;cv2.line(P,(x,0),(x,8),(255,0,0),1);cv2.putText(P,str(g),(x+2,18),0,.38,(255,0,0),1)
    for g in range(-90,40,10):y=(100+g)*4;cv2.line(P,(0,y),(8,y),(255,0,0),1);cv2.putText(P,str(g),(10,y+4),0,.38,(255,0,0),1)
    cv2.putText(P,f"{a} {r['k']}",(200,40),0,.6,(0,0,255),2);T.append(P)
  while len(T)%4:T.append(T[0]*0)
  cv2.imwrite('look.jpg',np.vstack([np.hstack(T[i:i+4]) for i in range(0,len(T),4)]),[1,90])
def add(A):
  F=rj('faces.json',None)['faces'];L=[]
  for a in A:p=a.split(':');L.append(one(F,int(p[0][1:]),60+float(p[1]),100+float(p[2]),p[3],p[4],int(len(p)>5)))
  put(L)
def sr(k):
  for d,e in(('new','png'),('er','png'),('base','png'),('raw','png'),('raw','jpg')):
    if os.path.exists(f'{d}/{k}.{e}'):return f'{d}/{k}.{e}'
def need():
  N=sorted({m[0] for m in rj('marks2.json',[]) if not sr(m[0])});print(len(N),*N)
def wipe1(I,x,y,s,a,b,hard):
  a,b=a/s,b/s;H,W=I.shape[:2];P=int(max(a,b)*2.2+8);x0,y0,x1,y1=max(0,int(x-P)),max(0,int(y-P)),min(W,int(x+P)),min(H,int(y+P))
  L=lab(I[y0:y1,x0:x1]);yy,xx=np.mgrid[y0:y1,x0:x1];d=((xx-x)/a)**2+((yy-y)/b)**2;e=d<=1;rv=L[(d>1)&(d<3)];ref=np.median(rv[rv[:,0]>np.percentile(rv[:,0],35)],0)
  D=np.sqrt(((L[...,0]-ref[0])*.55)**2+((L[...,1]-ref[1])*1.4)**2+((L[...,2]-ref[2])*.6)**2);c=(e&(D>(3.5 if hard else 5))).astype(np.uint8);keep=np.zeros_like(c)
  if not hard:   # 눈썹·머리카락처럼 밖으로 이어지는 검은 선은 둠
    n,lb,_,_=cv2.connectedComponentsWithStats(((L[...,0]<ref[0]*.62)&(L[...,1]<ref[1]+9)).astype(np.uint8))
    for i in range(1,n):
      q=lb==i
      if (q&~e).sum()>.35*q.sum():keep[q]=1
  r=max(3,int(2.6/s+1.5)|1);k=cv2.dilate(c,cv2.getStructuringElement(2,(r,r)));k[cv2.dilate(keep,np.ones((3,3),np.uint8))>0]=0;m=np.zeros((H,W),np.uint8);m[y0:y1,x0:x1]=k
  if m.any():pf.wipe(I,m)
def apply(I,L):   # I(글 없는 원본)에서 L 의 표시를 지움. finish.py 도 씀
  c,s,t=pf.geo(I.shape[1],I.shape[0]);Q=[]
  for _,x,y,q,a,b,h in L:X,Y=(x-86)/s+c,(y-86+t)/s+c;wipe1(I,X,Y,q*s,a,b,h);Q.append((int(X),int(Y),max(10,int(36/(q*s)))))
  return Q
def erase():
  G={};T=[];os.makedirs('z2',exist_ok=True)
  for m in rj('marks2.json',[]):G.setdefault(m[0],[]).append(m)
  for k,L in sorted(G.items()):
    if not sr(k):print('원본 없음',k);continue
    I=cv2.imread(sr(k));O=I.copy();Q=apply(I,L)
    cv2.imwrite(f'z2/{k}.png',I,[16,1])
    for X,Y,r in Q:
      p=[cv2.resize(J[max(0,Y-r):Y+r,max(0,X-r):X+r],(110,110),interpolation=2 if r<55 else 3) for J in(O,I)];cv2.putText(p[0],k,(1,10),0,.36,(255,0,0),1);p[1][:,-2:]=255;T.append(np.hstack(p))
  sheet(T,'fe',8,112);print(len(G),'장',len(T),'곳 -> z2/, fe*.jpg')
if __name__=='__main__':
  c,A=(sys.argv[1] if len(sys.argv)>1 else ''),sys.argv[2:]
  if c in('scan','pick','look','add'):globals()[c](A)
  elif c in('need','erase'):globals()[c]()
  else:print(__doc__)
