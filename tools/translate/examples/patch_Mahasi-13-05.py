# 마하시 13편 5쪽 잎 이름표(Center 1~7)·9편 1쪽 지도(Rangoon): 글자 네모를 가로줄마다 왼쪽·오른쪽 바탕색으로 이어 메운 조각 (그늘·검은 얼룩 없이). 저장소 맨 위에서, 원본 큰 그림은 /tmp/orig
import cv2,numpy as np
def rows(a,z,r,m=1.5,sy=1.2,sd=2.0,seed=1,clamp=True,right=False):
    """r=글자 네모(800px, 둘레 그림자까지). 양옆 m px 띠의 색을 세로로 조금 흐려 가로로 이음"""
    x0,y0,x1,y1=[int(round(v*z)) for v in r]; w=int(m*z)
    L=np.median(a[y0:y1,x0-w:x0].astype(np.float32),1); R=np.median(a[y0:y1,x1:x1+w].astype(np.float32),1)
    k=max(1,sy*z); L,R=[cv2.GaussianBlur(v[:,None],(1,0),sigmaX=.1,sigmaY=k)[:,0] if 0 else cv2.GaussianBlur(v[:,None],(0,0),k)[:,0] for v in(L,R)]
    if right: L=R.copy()
    if clamp:  # 잎 아래 끝의 어두운 테두리에 닿은 줄은 바로 위 깨끗한 줄 색으로
        for v in (L,R):
            g=v.mean(1); q=np.percentile(g,70); bad=np.where(np.abs(g-q)>.22*q)[0]
            for i in bad:
                ok=np.setdiff1d(np.arange(len(g)),bad); v[i]=v[ok[np.argmin(np.abs(ok-i))]] if len(ok) else v[i]
    t=np.linspace(0,1,x1-x0)[None,:,None]; f=L[:,None]*(1-t)+R[:,None]*t
    n=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,f.shape[:2]).astype(np.float32),(0,0),1.5); f=f+(n/n.std()*sd)[...,None]
    al=np.zeros(f.shape[:2],np.float32); e=max(2,int(.8*z)); al[e:-e,e:-e]=1; al=cv2.GaussianBlur(al,(0,0),e/2)[...,None]
    a[y0:y1,x0:x1]=np.clip(a[y0:y1,x0:x1]*(1-al)+f*al,0,255).astype(np.uint8)
def save(a,z,r,name):
    x0,y0,x1,y1=[int(round(v*z)) for v in r]; cv2.imwrite('fix/Mahasi/patch/'+name,a[y0:y1,x0:x1],[1,95])
a=cv2.imread('/tmp/orig/13-Sasana-in-Sri-Lanka/05.jpg'); z=a.shape[1]/800
for r in [[165,195,200,205],[227,165,262,176],[308,185,343,196],[383,190,418,200],[461,185,496,196],[538,165,573,176],[602,188,638,199],[137,244,172,254],[383,264,418,274],[627,243,662,253],[383,324,418,335]]:
    rows(a,z,[r[0]-1.5,r[1]-1.5,r[2]+1.5,r[3]+1.5])
save(a,z,[120,150,680,350],'13-05-leaves.jpg')
# 9편 1쪽: 제목(붉은 벽 + 보리수 잎 위) — 글자·그림자만 지우고 잎 안은 잎 색, 밖은 벽 색으로 메운 뒤 가려졌던 잎 테두리·가운데 잎맥만 이어 그림
a=cv2.imread('/tmp/orig/09-Rangoon/01.jpg'); z=a.shape[1]/800
rows(a,z,[425.5,363,473,384],m=1.2,sy=3,clamp=False,right=True)
X0,Y0,X1,Y1=[int(v*z) for v in (66,92,736,168)]; c=a[Y0:Y1,X0:X1].astype(np.float32); h,w=c.shape[:2]
P=lambda q:np.array([[(x*z-X0),(y*z-Y0)] for x,y in q],np.float32)
l=[(357,92),(345,102),(334,112),(328,122),(320,131),(314,139),(311,147),(308,154),(299,168)]; r=[(446,92),(456,103),(467,113),(474,122),(480,131),(486,139),(492,147),(496,157),(502,168)]
leaf=np.zeros((h,w),np.uint8); cv2.fillPoly(leaf,[P(l+r[::-1]).astype(np.int32)],1)
xx=np.arange(w)/z+X0/z; mid=((xx>296)&(xx<505))[None,:]; yy=np.arange(h)/z+Y0/z; ins=((yy>105)&(yy<153))[:,None]
core=np.where(mid,c[...,0]>135,c[...,1]>125)&ins; core=cv2.morphologyEx(core.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))
n,lb,st,_=cv2.connectedComponentsWithStats(core); core=np.isin(lb,[i for i in range(1,n) if st[i,4]>60*(z/3.3)**2]).astype(np.uint8)
el=lambda v:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(int(v*z)|1,)*2)
m=np.where(leaf>0,cv2.dilate(core,el(5)),cv2.dilate(core,el(11))); m=cv2.dilate(np.roll(m,int(1*z),0)|m,np.ones((3,3))); f=np.zeros_like(c)
for reg in (leaf,1-leaf):
    s_=((m==0)&(cv2.erode(reg,el(4))>0)).astype(np.float32); out=np.zeros_like(c); need=np.ones((h,w),np.float32)
    for sg in (3,7,16,50):
        k=sg*z; wt=cv2.GaussianBlur(s_,(0,0),k); v=cv2.GaussianBlur(c*s_[...,None],(0,0),k)/(wt[...,None]+1e-6); al=need*np.clip(wt/.3,0,1) if sg<50 else need; out+=v*al[...,None]; need=need-al
    f=np.where(reg[...,None]>0,out,f)
rng=np.random.default_rng(2); nz=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),1.6); nz2=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),7); f+=(nz/nz.std()*4+nz2/nz2.std()*3)[...,None]
ln=f.copy()
for q in (l,r): cv2.polylines(ln,[P(q).astype(np.int32)],False,(18,30,52),max(2,int(1.3*z)),cv2.LINE_AA)
cv2.line(ln,tuple(int(v) for v in P([(401.3,92)])[0]),tuple(int(v) for v in P([(401.3,168)])[0]),(72,140,176),max(2,int(1.6*z)),cv2.LINE_AA)
al=np.clip(cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2),0,1)[...,None]; a[Y0:Y1,X0:X1]=np.clip(c*(1-al)+ln*al,0,255).astype(np.uint8)
save(a,z,[60,86,742,176],'09-01-title.jpg'); save(a,z,[414,352,486,396],'09-01-map.jpg')
