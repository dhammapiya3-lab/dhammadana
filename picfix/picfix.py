#!/usr/bin/env python3
"""이미 올린 '새로 그린 자따까' 그림 고치기 — 공용 도구 (2026-12-28, 1~30번 고칠 때 쓴 것을 한 벌로 묶음)
작업 폴더 안에서 돌린다: mkdir -p /home/claude/pf && cd /home/claude/pf && python3 /home/claude/jataka_new/picfix/picfix.py <명령>
장 이름은 늘 NNN_MM (7번 13장 = 007_13), 좌표는 늘 가로 1920 기준(글 없는 원본 그림을 1920x1080 으로 본 자리).
  raw ZIP…            드라이브 폴더를 받은 zip 에서 scene_MM.jpg 를 raw/ 로
  base 장…            사이트에서 이미 고친 곳(점·별)을 원본에 옮기고 오른쪽 아래 별을 지움 -> base/ , 사이트와 다른 정도를 알려 줌
  sheet OUT 장…       전체 묶음(눈금은 1920 기준 100단위)     zoom OUT 장:x:y:r …  얼굴 확대(눈금 10칸)
  marks               marks.json {장:[[x,y,반너비,반높이],…]} 의 이마 표시를 지움 -> er/ , 앞뒤 묶음 er.jpg
  up                  ask.json {장:"바꿀 것(영어)"} -> up/장.jpg, up/prompts.json, 한 번에 넣을 묶음 목록
  ug ZIP              제미나이 결과 zip -> gem/
  paste OUT 장…       바뀐 곳만 원본에 옮겨 붙임 -> new/ , 앞뒤 비교 OUT0.jpg… (일치점이 적으면 '다시 그릴 것')
  cut                 작은 사람·물건만 고치기: crops.json {"c01":["007_17",x,y,너비,"바꿀 것(영어)"]} (1920 기준, 16:9) -> up/c01.jpg, up/prompts.json
  cpaste OUT c01…     gem/c01.jpg 를 제자리에 붙임 -> new/ (처음 상태는 new0/ 에 남아 여러 번 돌려도 됨), 앞뒤 OUT0.jpg…
  fin                 z2/(faces.py 가 이마 표시를 지운 것) -> new/ -> er/ 순으로 골라 한국어·영어 완성본 out_new/NNN, NNN-en
box.json(있으면): {"장":{"in":[[x0,y0,x1,y1]],"out":[[…]],"add":[[꼭 새 그림으로 바꿀 자리]],"th":20,"min":350}}  whole.txt: 구도를 바꿔 통째로 쓰는 장"""
import sys,os,re,json,glob,zipfile,subprocess,cv2,numpy as np
T='/home/claude/jataka_new/';S=os.environ.get('SITEPIC','/home/claude/dhammadana/new/New-Jataka/');sys.path.insert(0,T)
KEEP="Edit the attached picture. Keep EVERYTHING else exactly as it is — same composition, same framing, same positions and poses, same faces, same ink-and-watercolour style, same colours and light. Change ONLY this: "
END=" Ancient India, about 2500 years ago. No forehead marks on anyone. No text, no letters. Output one edited image in the same 16:9 framing."
P1=[16,1]
rd=lambda f:cv2.imread(f)
def rjs(f,d):return json.load(open(f)) if os.path.exists(f) else d
def sdir(no,en=0):
  g=[x for x in glob.glob(S+no+'-*') if x.endswith('-en')==bool(en)]
  if not g:sys.exit(f'{no}번 완성본이 없음: dhammadana 저장소에서 sparse-checkout 에 /new/New-Jataka/{no}* 를 넣을 것')
  return g[0]
def site(k,en=0):return rd(f'{sdir(k[:3],en)}/{k[4:]}.jpg')
def geo(W,H): # compose.py 와 같은 자리 계산: 사이트x=86+(X-c)*s, 사이트y=86+(Y-c)*s-t
  c=int(W*.04);s=1748/(W-2*c);ex=int((H-2*c)*s)-908;return c,s,int(ex*.6) if ex>0 else 0
def to_raw(im,W,H,fl):
  c,s,t=geo(W,H);return cv2.warpAffine(im,np.float32([[s,0,86-c*s],[0,s,86-c*s-t]]),(W,H),flags=fl|cv2.WARP_INVERSE_MAP)
def src(k):
  for d in('er','base','raw'):
    for e in('png','jpg'):
      if os.path.exists(f'{d}/{k}.{e}'):return f'{d}/{k}.{e}'
  sys.exit(k+' 원본 없음')
def compose(no,L,src_dir,out,en):
  e=dict(os.environ);cap=T+(f'en/captions_{no}_en.json' if en else f'captions_{no}.json')
  if en:e['CAPFONT']=T+'fonts/LiberationSerif-Regular.ttf'
  subprocess.run(['python3',T+'compose.py',src_dir,cap,out,'99',*L],env=e,cwd=T,capture_output=True,text=True,check=True)
def stories(K):
  G={}
  for k in sorted(set(K)):G.setdefault(k[:3],[]).append(k[4:])
  return G
def destar(R,no):
  import dewm3,dewm15
  if no in('001','003','004'):dewm3.main(R)          # 큰 별
  elif '006'<=no<='010':dewm15.main2(R)              # 작은 별
  else:return False                                  # 002 와 11번부터는 원본에 별이 없음
  return True
def raw(Z):
  os.makedirs('raw',exist_ok=True);n={}
  for z in Z:
    q=zipfile.ZipFile(z)
    for i in q.infolist():
      m=re.search(r'(\d{3})[^/]*/scene_(\d\d)\.jpg$',i.filename)
      if m:open(f'raw/{m[1]}_{m[2]}.jpg','wb').write(q.read(i));n[m[1]]=n.get(m[1],0)+1
  print('이야기별 장 수',n)
def base(K):
  os.makedirs('base',exist_ok=True);C=os.path.abspath('chk')
  for no,L in stories(K).items():
    os.makedirs(f'chk/s{no}',exist_ok=True)
    for m in L:cv2.imwrite(f'chk/s{no}/scene_{m}.png',rd(f'raw/{no}_{m}.jpg'),P1)
    compose(no,L,f'{C}/s{no}',f'{C}/{no}',0)
    for m in L:
      k=f'{no}_{m}';R=rd(f'raw/{k}.jpg');H,W=R.shape[:2];a=rd(f'chk/{no}/{m}.jpg');b=site(k);q=cv2.absdiff(a,b).max(2);big=(q[88:992,88:1832]>40).mean()*100
      d=(cv2.GaussianBlur(q,(5,5),0)>14).astype(np.uint8);d[:88]=0;d[:,:88]=0;d[992:]=0;d[:,1832:]=0
      if d.any():
        M=to_raw(cv2.dilate(d,cv2.getStructuringElement(2,(13,13))).astype(np.float32),W,H,1);A=cv2.GaussianBlur(M,(0,0),2)[...,None];R=np.clip(R*(1-A)+to_raw(b,W,H,2)*A,0,255).astype(np.uint8)
      Q=rd(f'raw/{k}.jpg')
      if destar(Q,no): # 액자에 가려 사이트 그림으로 채울 수 없는 테두리 쪽
        c,s,t=geo(W,H);A=np.zeros((H,W),np.float32);A[H-330:,int((1829-86)/s+c):]=1;A[int((988-86+t)/s+c):,W-360:]=1;A=cv2.GaussianBlur(A,(0,0),1.2)[...,None];R=np.clip(R*(1-A)+Q*A,0,255).astype(np.uint8)
      cv2.imwrite(f'base/{k}.png',R,P1);print(k,f'{W}x{H} 사이트와 크게 다른 점 {big:.2f}%','<- 큰 차이: 드라이브 원본이 옛 판인지 눈으로 볼 것' if big>.5 else '',flush=True)
def grid(T_,n,out):
  while len(T_)%n:T_.append(T_[0]*0)
  cv2.imwrite(out,np.vstack([np.hstack(T_[i:i+n]) for i in range(0,len(T_),n)]),[1,90])
def sheet(out,K):
  t=[]
  for k in K:
    I=cv2.resize(rd(src(k)),(640,360),interpolation=3)
    for v in range(200,1920,200):
      cv2.putText(I,str(v//100),(v//3,10),0,.32,(255,0,0),1)
      if v<1080:cv2.putText(I,str(v//100),(2,v//3),0,.32,(255,0,0),1)
    cv2.putText(I,k,(14,26),0,.55,(0,0,255),2);t.append(I)
  grid(t,3,out)
def zoom(out,A):
  t=[]
  for a in A:
    k,x,y,r=a.split(':');x,y,r=float(x),float(y),float(r);I=rd(src(k));s=I.shape[1]/1920;n=300;f=n/(2*r*s)
    c=cv2.warpAffine(I,np.float32([[f,0,-(x-r)*s*f],[0,f,-(y-r)*s*f]]),(n,n),flags=1,borderMode=1)
    for g in range(1,10):
      q=(0,0,255) if g==5 else (255,255,0);cv2.line(c,(g*30,0),(g*30,7),q,1);cv2.line(c,(0,g*30),(7,g*30),q,1)
    cv2.putText(c,k,(12,18),0,.5,(255,0,0),1);t.append(c)
  grid(t,6,out)
def emask(I,cx,cy,a,b): # 타원 안에서 둘레 살색과 다른 곳만. 눈썹·머리카락처럼 밖으로 이어지는 검은 선은 뺀다
  s=I.shape[1]/1920;cx,cy,a,b=cx*s,cy*s,a*s,b*s;H,W=I.shape[:2];P=int(max(a,b)*1.7+8);x0,y0,x1,y1=max(0,int(cx-P)),max(0,int(cy-P)),min(W,int(cx+P)),min(H,int(cy+P))
  L=cv2.GaussianBlur(cv2.cvtColor(I[y0:y1,x0:x1],cv2.COLOR_BGR2LAB).astype(np.float32),(0,0),.6*s/1.4);yy,xx=np.mgrid[y0:y1,x0:x1];d=((xx-cx)/a)**2+((yy-cy)/b)**2;e=d<=1.05
  rv=L[(d>1.05)&(d<2.4)];ref=np.median(rv[rv[:,0]>np.percentile(rv[:,0],30)],0)
  D=np.sqrt(((L[...,0]-ref[0])*.55)**2+((L[...,1]-ref[1])*1.4)**2+((L[...,2]-ref[2])*.8)**2);c=(e&(D>8.5)).astype(np.uint8)
  n,lab,_,_=cv2.connectedComponentsWithStats(((L[...,0]<ref[0]*.62)&(L[...,1]<ref[1]+9)).astype(np.uint8));keep=np.zeros_like(c)
  for i in range(1,n):
    q=lab==i
    if (q&~e).sum()>.45*q.sum():keep[q]=1
  c[keep>0]=0;r=max(3,int(3.2*s)|1);c=cv2.dilate(c,cv2.getStructuringElement(2,(r,r)));c[keep>0]=0;m=np.zeros((H,W),np.uint8);m[y0:y1,x0:x1]=c;return m
def wipe(I,m):
  ys,xs=np.where(m>0);q=26;y0,y1,x0,x1=max(0,ys.min()-q),ys.max()+q,max(0,xs.min()-q),xs.max()+q;R=I[y0:y1,x0:x1].astype(np.float32);c=m[y0:y1,x0:x1]
  L=cv2.cvtColor(I[y0:y1,x0:x1],cv2.COLOR_BGR2LAB).astype(np.float32);rv=L[(cv2.dilate(c,np.ones((11,11),np.uint8))-c)>0];ref=np.median(rv[rv[:,0]>np.percentile(rv[:,0],35)],0)
  ok=((np.abs(L[...,1]-ref[1])<9)&(np.abs(L[...,2]-ref[2])<15)&(L[...,0]>ref[0]*.78)&(L[...,0]<ref[0]*1.25)&(c==0)).astype(np.float32);u=np.zeros_like(R);v=np.zeros(c.shape,np.float32)
  for g,w in((3,1),(7,.05),(16,.002)):u+=w*cv2.GaussianBlur(R*ok[...,None],(0,0),g);v+=w*cv2.GaussianBlur(ok,(0,0),g)
  f=u/np.maximum(v,1e-6)[...,None]+cv2.GaussianBlur(np.random.default_rng(1).normal(0,2.2,c.shape),(0,0),.8)[...,None]*1.6
  A=cv2.GaussianBlur(c.astype(np.float32),(0,0),1.)[...,None];I[y0:y1,x0:x1]=np.clip(R*(1-A)+f*A,0,255).astype(np.uint8)
def marks():
  os.makedirs('er',exist_ok=True);t=[]
  for f in glob.glob('er/*.png'):os.remove(f)        # 앞 시도에서 잘못 지운 것이 남지 않게 늘 처음부터
  for k,L in sorted(json.load(open('marks.json')).items()):
    I=rd(f'base/{k}.png');O=I.copy();s=I.shape[1]/1920
    for x,y,a,b in L:
      m=emask(I,x,y,a,b)
      if m.any():wipe(I,m)
      else:print('못 찾음',k,x,y)
    cv2.imwrite(f'er/{k}.png',I,P1)
    for x,y,a,b in L:
      q=int(max(a,b,9)*3.2*s);X,Y=int(x*s),int(y*s);p=np.hstack([cv2.resize(J[max(0,Y-q):Y+q,max(0,X-q):X+q],(150,150),interpolation=3) for J in(O,I)]);cv2.putText(p,k,(2,12),0,.42,(255,0,0),1);t.append(p)
  grid(t,6,'er.jpg');print(len(t),'곳')
def up():
  os.makedirs('up',exist_ok=True);A=json.load(open('ask.json'));json.dump({k:KEEP+v+END for k,v in A.items()},open('up/prompts.json','w'));cur=[os.path.abspath('up/prompts.json')];z=os.path.getsize('up/prompts.json')
  for k in sorted(A):
    I=rd(src(k));f=f'up/{k}.jpg';cv2.imwrite(f,cv2.resize(I,(1792,1008),interpolation=cv2.INTER_AREA if I.shape[1]>1800 else 2),[1,86]);n=os.path.getsize(f)
    if z+n>3.6e6:print(json.dumps(cur));cur=[];z=0
    cur.append(os.path.abspath(f));z+=n
  print(json.dumps(cur));print(len(A),'장')
def ug(z):
  os.makedirs('gem',exist_ok=True);q=zipfile.ZipFile(z);L=[]
  for i in q.infolist():
    assert re.fullmatch(r'(\d{3}_\d\d|c\d\d)\.jpg',i.filename);open('gem/'+i.filename,'wb').write(q.read(i));L.append(i.filename[:-4])
  print(*L)
def fit(G,I):
  H,W=I.shape[:2];a,b=[cv2.resize(cv2.cvtColor(x,6),(1920,1080),interpolation=3) for x in(G,I)];o=cv2.SIFT_create(9000);k1,d1=o.detectAndCompute(a,None);k2,d2=o.detectAndCompute(b,None)
  g=[p[0] for p in cv2.BFMatcher().knnMatch(d1,d2,k=2) if len(p)==2 and p[0].distance<.75*p[1].distance]
  if len(g)<8:return None,0
  M,s=cv2.findHomography(np.float32([k1[x.queryIdx].pt for x in g]),np.float32([k2[x.trainIdx].pt for x in g]),cv2.RANSAC,3.)
  return (None,0) if M is None else (np.diag([W/1920,H/1080,1])@M@np.diag([1920/G.shape[1],1080/G.shape[0],1]),int(s.sum()))
def paste1(k,SRC=None):
  import dewm_nb3
  I=rd(SRC or src(k));H,W=I.shape[:2];G=rd(f'gem/{k}.jpg')
  if G.shape[1]==2688:G,_=dewm_nb3.fix(G)            # 제미나이가 새로 찍은 별
  if os.path.exists('whole.txt') and k in open('whole.txt').read().split():return cv2.resize(G,(W,H),interpolation=2),np.ones((1080,1920),np.uint8),-1
  M,n=fit(G,I)
  if n<200:return None,None,n
  w=cv2.warpPerspective(G,M,(W,H),flags=2,borderMode=1).astype(np.float32);sm=lambda x:cv2.GaussianBlur(cv2.resize(x,(1920,1080),interpolation=3),(0,0),3.5).astype(np.float32)
  c,g=sm(I),sm(np.clip(w,0,255).astype(np.uint8));off=np.median((c-g)[60:1020:4,60:1860:4].reshape(-1,3),0);d=np.abs(c-g-off).max(2);b=rjs('box.json',{}).get(k,{});z=np.zeros((1080,1920),np.uint8)
  if 'in' in b:
    for x0,y0,x1,y1 in b['in']:z[y0:y1,x0:x1]=1
  else:z[40:1040,40:1880]=1
  for x0,y0,x1,y1 in b.get('out',[]):z[y0:y1,x0:x1]=0
  m=cv2.morphologyEx(((d>b.get('th',20))&(z>0)).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((25,25),np.uint8));nn,lab,st,_=cv2.connectedComponentsWithStats(m)
  for t in range(1,nn):
    if st[t][4]<b.get('min',350):m[lab==t]=0
  m=cv2.dilate(m,cv2.getStructuringElement(2,(17,17)))*z;cs,h=cv2.findContours(m,cv2.RETR_CCOMP,2)
  for q,x in enumerate(cs):
    if h[0][q][3]>=0 and cv2.contourArea(x)<2500:cv2.drawContours(m,[x],-1,1,-1)
  for x0,y0,x1,y1 in b.get('add',[]):m[y0:y1,x0:x1]=1
  A=cv2.GaussianBlur(cv2.resize(m,(W,H),interpolation=1).astype(np.float32),(0,0),4)[...,None];return np.clip(I*(1-A)+(w+off)*A,0,255).round().astype(np.uint8),m,n
def paste(out,K):
  os.makedirs('new',exist_ok=True);t=[];bad=[]
  for k in K:
    R,m,n=paste1(k)
    if R is None:
      bad.append(k);print(k,f'일치점 {n}: 엉뚱한 그림 -> 다시 그릴 것',flush=True)
      if os.path.exists(f'new/{k}.png'):os.remove(f'new/{k}.png')
      continue
    cv2.imwrite(f'new/{k}.png',R,P1);print(k,'일치점',n,'바뀐 넓이 %.1f%%'%(m.mean()*100),flush=True);a,b=[cv2.resize(x,(960,540),interpolation=3) for x in(rd(src(k)),R)]
    cs,_=cv2.findContours(cv2.resize(m,(960,540),interpolation=0),0,2);cv2.drawContours(a,cs,-1,(0,255,0),1);cv2.putText(a,k,(8,30),0,1,(0,0,255),2);t.append(np.hstack([a,b]))
  for i in range(0,len(t),3):cv2.imwrite(f'{out}{i//3}.jpg',np.vstack(t[i:i+3]),[1,85])
  if bad:print('다시 그릴 것:',*bad)
def best(k):
  for d in('new','er','base','raw'):
    for e in('png','jpg'):
      if os.path.exists(f'{d}/{k}.{e}'):return f'{d}/{k}.{e}'
  sys.exit(k+' 원본 없음')
def cbox(I,x,y,w):f=I.shape[1]/1920;return round(y*f),round((y+w*9/16)*f),round(x*f),round((x+w)*f)
def cut():
  os.makedirs('up',exist_ok=True);os.makedirs('new0',exist_ok=True);P={};C=json.load(open('crops.json'))
  for c,(k,x,y,w,t) in C.items():
    assert x+w<=1835 and y+w*9/16<=1000,(c,'그림 밖으로 나감')
    f=f'new0/{k}.png'
    if not os.path.exists(f):cv2.imwrite(f,rd(best(k)),P1)
    I=rd(best(k));a,b,l,r=cbox(I,x,y,w);cv2.imwrite(f'up/{c}.jpg',cv2.resize(I[a:b,l:r],(1600,900),interpolation=2),[1,90]);P[c]=KEEP+t+END
  json.dump(P,open('up/prompts.json','w'));print(len(P),'조각. up/prompts.json 과 up/c*.jpg 를 넣을 것(한 번에 3.6MB 까지)')
def cpaste(out,K):
  C=json.load(open('crops.json'));os.makedirs('crp',exist_ok=True);os.makedirs('new',exist_ok=True);t=[]
  for c in K:
    k,x,y,w,_=C[c];I=rd(f'new0/{k}.png')
    for c2,(k2,x2,y2,w2,_) in C.items():       # 겹치는 조각이 있으면 먼저 붙인 것 위에
      if k2==k and c2<c and os.path.exists(f'crp/{c2}.png'):a,b,l,r=cbox(I,x2,y2,w2);I[a:b,l:r]=rd(f'crp/{c2}.png')
    a,b,l,r=cbox(I,x,y,w);o=I[a:b,l:r].copy();cv2.imwrite('crp/_.png',o);R,m,n=paste1(c,'crp/_.png')
    if R is None:print(c,k,f'일치점 {n}: 다시 그릴 것');continue
    cv2.imwrite(f'crp/{c}.png',R,P1);I[a:b,l:r]=R
    for c2,(k2,x2,y2,w2,_) in C.items():
      if k2==k and c2>c and os.path.exists(f'crp/{c2}.png'):a2,b2,l2,r2=cbox(I,x2,y2,w2);I[a2:b2,l2:r2]=rd(f'crp/{c2}.png')
    cv2.imwrite(f'new/{k}.png',I,P1);print(c,k,'일치점',n,flush=True);t.append(np.hstack([cv2.resize(z,(960,540),interpolation=2) for z in(o,R)]));cv2.putText(t[-1],f'{c} {k}',(8,30),0,1,(0,0,255),2)
  for i in range(0,len(t),3):cv2.imwrite(f'{out}{i//3}.jpg',np.vstack(t[i:i+3]),[1,85])
def fin():
  ask=set(rjs('ask.json',{}));mk=set(rjs('marks.json',{}));z2={f[:6] for f in os.listdir('z2')} if os.path.isdir('z2') else set();nw={f[:6] for f in os.listdir('new')} if os.path.isdir('new') else set();K=sorted(ask|mk|z2|nw);wait=[k for k in ask if k not in nw];R=os.getcwd()
  for no,L in stories([k for k in K if k not in wait]).items():
    os.makedirs(f's_new/{no}',exist_ok=True)
    for m in L:
      k=f'{no}_{m}';cv2.imwrite(f's_new/{no}/scene_{m}.png',rd(f'z2/{k}.png' if k in z2 else f'new/{k}.png' if k in nw else f'er/{k}.png'),P1)
    for en in(0,1):compose(no,L,f'{R}/s_new/{no}',f'{R}/out_new/{no}'+('-en' if en else ''),en)
    print(no,len(L),*L,flush=True)
  print('아직',len(wait),*sorted(wait))
if __name__=='__main__':
  c,a=(sys.argv[1] if len(sys.argv)>1 else ''),sys.argv[2:]
  F={'raw':lambda:raw(a),'base':lambda:base(a),'sheet':lambda:sheet(a[0],a[1:]),'zoom':lambda:zoom(a[0],a[1:]),'marks':marks,'up':up,'ug':lambda:ug(a[0]),'paste':lambda:paste(a[0],a[1:]),'cut':cut,'cpaste':lambda:cpaste(a[0],a[1:]),'fin':fin}
  F[c]() if c in F else print(__doc__)
