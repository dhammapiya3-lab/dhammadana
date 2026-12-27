# 제미나이가 고친 그림에서 실제로 바뀐 곳만 원본(이마 표시 지운 것)에 옮겨 붙임
import cv2,json,numpy as np,sys,os
from warp import warp
sys.path.insert(0,'/home/claude/jataka_new');import dewm_nb3,dewm3
def src(k): return f'er/{k}.png' if os.path.exists(f'er/{k}.png') else f'base/{k}.png'
BOX=json.load(open('box.json')) if os.path.exists('box.json') else {}   # k:{'in':[[x0,y0,x1,y1]..], 'out':[..]} 1920 기준
WHOLE={'001_23'}
NOCORNER={k for k in open('nocorner.txt').read().split()}
INNER=set()
def do(k,th=20):
  I=cv2.imread(src(k));H,W=I.shape[:2];G=cv2.imread(f'gem/{k}.jpg');G,_=dewm_nb3.fix(G)
  if k in WHOLE: return whole(k,I,G)
  C=cv2.resize(I,(1920,1080),interpolation=cv2.INTER_AREA if W>1920 else cv2.INTER_CUBIC);w,n,s,r=warp(G,C)
  c=cv2.GaussianBlur(C,(0,0),3.5).astype(np.float32);g=cv2.GaussianBlur(w,(0,0),3.5).astype(np.float32)
  off=np.median((c-g)[60:1020:4,60:1860:4].reshape(-1,3),0);d=np.abs(c-g-off).max(2)
  z=np.zeros((1080,1920),np.uint8);b=BOX.get(k,{})
  if 'in' in b:
    for x0,y0,x1,y1 in b['in']:z[y0:y1,x0:x1]=1
  else: z[40:1040,40:1880]=1
  for x0,y0,x1,y1 in b.get('out',[]):z[y0:y1,x0:x1]=0
  if k in NOCORNER: z[930:1046,1775:1888]=0
  m=((d>b.get('th',th))&(z>0)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8))
  nn,lab,st,_=cv2.connectedComponentsWithStats(m);mn=b.get('min',350)
  for t in range(1,nn):
    if st[t][4]<mn:m[lab==t]=0
  m=cv2.dilate(m,cv2.getStructuringElement(2,(17,17)))*z
  # 구멍 메우기
  cs,h=cv2.findContours(m,cv2.RETR_CCOMP,2)
  for q,x in enumerate(cs):
    if h[0][q][3]>=0 and cv2.contourArea(x)<2500:cv2.drawContours(m,[x],-1,1,-1)
  if k not in NOCORNER: m[940:1046,1775:1888]=1   # 모서리는 별을 지운 새 그림으로(원본의 별도 함께 사라짐)
  for x0,y0,x1,y1 in b.get('add',[]):m[y0:y1,x0:x1]=1   # 꼭 새 그림으로 바꿀 자리
  # 원본 크기로
  o=cv2.SIFT_create(9000);A=cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=1).astype(np.float32),(0,0),4)[...,None]
  # 색 차이는 둘레에 맞춰 조금씩
  w2=np.clip(w+off,0,255).astype(np.uint8);w2=cv2.resize(w2,(W,H),interpolation=cv2.INTER_CUBIC if W>1920 else cv2.INTER_AREA).astype(np.float32)
  if W>1920:
    P=warpfull(G,I);
    if k in INNER: P=np.clip(P,0,255).astype(np.uint8);dewm3.main(P);P=P.astype(np.float32)
    w2=P+off
  R=np.clip(I*(1-A)+w2*A,0,255).round().astype(np.uint8)
  return R,m,(n,s,round(r,2),off.round(1).tolist(),round(m.mean()*100,1))
def warpfull(G,I):
  H,W=I.shape[:2];a=cv2.resize(cv2.cvtColor(G,6),(1920,1080),interpolation=3);b=cv2.resize(cv2.cvtColor(I,6),(1920,1080),interpolation=3)
  o=cv2.SIFT_create(9000);k1,d1=o.detectAndCompute(a,None);k2,d2=o.detectAndCompute(b,None)
  g=[x for x,y in cv2.BFMatcher().knnMatch(d1,d2,k=2) if x.distance<.75*y.distance]
  P=np.float32([k1[x.queryIdx].pt for x in g]);Q=np.float32([k2[x.trainIdx].pt for x in g]);M,_=cv2.findHomography(P,Q,cv2.RANSAC,3.)
  S1=np.diag([1920/G.shape[1],1080/G.shape[0],1]);S2=np.diag([W/1920,H/1080,1])
  return cv2.warpPerspective(G,S2@M@S1,(W,H),flags=2,borderMode=1).astype(np.float32)
def whole(k,I,G):
  H,W=I.shape[:2];R=cv2.resize(G,(W,H),interpolation=cv2.INTER_CUBIC);return R,np.ones((1080,1920),np.uint8),('통째',)
if __name__=='__main__':
  import glob
  os.makedirs('new',exist_ok=True);T=[]
  for k in sys.argv[2:]:
    R,m,i=do(k);cv2.imwrite(f'new/{k}.png',R,[16,1]);print(k,i,flush=True)
    a,b=[cv2.resize(x,(960,540),interpolation=3) for x in(cv2.imread(src(k)),R)]
    cs,_=cv2.findContours(cv2.resize(m,(960,540),interpolation=0),0,2);cv2.drawContours(a,cs,-1,(0,255,0),1);cv2.putText(a,k,(8,30),0,1,(0,0,255),2);T.append(np.hstack([a,b]))
  for i in range(0,len(T),3):cv2.imwrite(f'{sys.argv[1]}{i//3}.jpg',np.vstack(T[i:i+3]),[1,85])
