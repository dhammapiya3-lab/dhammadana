# 마하시 19편 12쪽: 빛나는 금빛 제목(검붉은 그림자)을 지우고 둘레 색을 매끈하게 이어 메운 조각 만들기 — 덧칠한 자국이 안 보임 (render.py patch 상자용). 저장소 맨 위에서 돌림, 원본 큰 그림은 /tmp/orig 에
import cv2,numpy as np,os
a=cv2.imread('/tmp/orig/19-Nepal/12.jpg');z=a.shape[1]/800
R=[478,78,746,176];x0,y0,x1,y1=[int(round(v*z)) for v in R]
c=a[y0:y1,x0:x1].astype(np.float32)
hsv=cv2.cvtColor(c.astype(np.uint8),cv2.COLOR_BGR2GRAY)
# 글자(금빛)와 검붉은 테두리·그림자: 어두운 테두리로 찾음
box=np.zeros(hsv.shape,np.uint8);b=[int(v*z) for v in(496-478,96-78,728-478,168-78)];box[b[1]:b[3],b[0]:b[2]]=1
core=((c[...,2]<125)&(box>0)).astype(np.uint8)
n,l,s,_=cv2.connectedComponentsWithStats(core,8);keep=np.isin(l,[i for i in range(1,n) if s[i,4]>150]);
m=cv2.morphologyEx(keep.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((25,25)));m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(43,43)))
# 1/6 크기에서 매끈하게 이어 메움(둘레 색을 경계값으로)
k=6;h,w=m.shape;sm=(cv2.resize(m,(w//k,h//k),interpolation=cv2.INTER_AREA)>0)|(cv2.resize(m*255,(w//k,h//k),interpolation=cv2.INTER_AREA)>0)
bl=cv2.resize(c,(w//k,h//k),interpolation=cv2.INTER_AREA);bb=cv2.GaussianBlur(bl,(0,0),2)
wt=cv2.GaussianBlur((~sm).astype(np.float32),(0,0),2);v=cv2.GaussianBlur(bl*(~sm)[...,None],(0,0),2)/(wt[...,None]+1e-6)
f=np.where(sm[...,None],c[~m.astype(bool)].mean(0),v).astype(np.float32);v0=f.copy()
for _ in range(6000):
    g=cv2.blur(f,(3,3),borderType=cv2.BORDER_REPLICATE);f=np.where(sm[...,None],g,v0)
F=cv2.resize(f,(w,h),interpolation=cv2.INTER_CUBIC)
# 바탕 결: 줄 아래 깨끗한 곳의 결을 빌림
t=a[int(330*z):int(332*z)] # 안 씀
src=a[int(176*z):int(190*z),int(640*z):int(690*z)].astype(np.float32);src=src-cv2.GaussianBlur(src,(0,0),12)
sd=float(np.clip(src.std(),2,7));rng=np.random.default_rng(3)
N=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),2.2);N=N/N.std()+.6*(lambda q:q/q.std())(cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),9))
F=F+(N*sd*.4)[...,None]
al=cv2.GaussianBlur(m.astype(np.float32),(0,0),5);al=np.maximum(al,cv2.erode(m,np.ones((3,3))).astype(np.float32)*0+al);core2=cv2.dilate(keep.astype(np.uint8),np.ones((15,15)));al=np.where(core2>0,1,al)[...,None]
o=np.clip(c*(1-al)+F*al,0,255).astype(np.uint8);d='fix/Mahasi/patch';os.makedirs(d,exist_ok=True);cv2.imwrite(d+'/19-12-title.jpg',o,[1,95]);print(sd,o.shape,m.mean())
q=a.copy();q[y0:y1,x0:x1]=o;cv2.imwrite('/tmp/s/p.jpg',cv2.resize(q[int(70*z):int(340*z),int(440*z):int(790*z)],None,fx=.9,fy=.9))
