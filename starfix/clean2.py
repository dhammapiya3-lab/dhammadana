import cv2,numpy as np
from rev import load,rv
from fit4 import M
PX0,PY0,PX1,PY1=85,85,1834,994
K=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
di=lambda m,r:cv2.dilate(m.astype(np.uint8),K(r))>0
er=lambda m,r:cv2.erode(m.astype(np.uint8),K(r),borderValue=1)>0
GEO={6:(49.25,49.05,35.5,.66,.42),8:(49.5,49.05,35.5,.66,.42),17:(49.75,49.05,35.75,.66,.42),16:(49.25,49.6,37,.65,.35)}
def heal(c,orig,m,ring=1,poi=1.,sig=5):
    """c: 되살린 조각, m: 자국 자리. 안팎 색 차이를 부드럽게 맞추고 윤곽 1~2화소를 메움"""
    inn=er(m,ring); rg=di(m,ring)&~inn
    a=inn&~er(m,ring+3); b=di(m,ring+3)&~di(m,ring)
    f=c.astype(np.float32)
    g=f.mean(2); 
    # 검은 선은 빼고 비교
    bl=cv2.morphologyEx(np.clip(g,0,255).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)).astype(np.float32); fl=(bl-g)<14
    def nb(sel,s=sig):
        w=(sel&fl).astype(np.float32); W=cv2.GaussianBlur(w,(0,0),s)
        return cv2.GaussianBlur(f*w[...,None],(0,0),s)/np.maximum(W,1e-4)[...,None],W
    A,wa=nb(a);B,wb=nb(b); d=np.clip(B-A,-22,22); w=np.minimum(wa,wb); W=cv2.GaussianBlur(w,(0,0),6)
    ds=cv2.GaussianBlur(d*w[...,None],(0,0),6)/np.maximum(W,1e-5)[...,None]
    f=np.where(inn[...,None],f+poi*ds,f)
    return cv2.inpaint(np.clip(f,0,255).astype(np.uint8),rg.astype(np.uint8)*255,2.5,cv2.INPAINT_TELEA)
def chroma(c,z,r=5):
    """z 자리의 색감(밝기 말고)을 둘레 색감으로 채움 — JPEG 색 번짐·분홍·회색 기를 없앰"""
    y=cv2.cvtColor(c,cv2.COLOR_BGR2YCrCb); q=y.copy(); q[...,0]=128
    q=cv2.inpaint(q,z.astype(np.uint8)*255,r,cv2.INPAINT_TELEA).astype(np.float32)
    w=cv2.GaussianBlur(di(z,1).astype(np.float32),(0,0),1.)[...,None]
    b=cv2.GaussianBlur(q,(0,0),2.); y=y.astype(np.float32); y[...,1:]=y[...,1:]*(1-w)+b[...,1:]*w
    return cv2.cvtColor(np.clip(y,0,255).astype(np.uint8),cv2.COLOR_YCrCb2BGR)
CM=np.load('/tmp/w/mask.npy')  # 1765,925 기준
def corner(I):
    y0,x0=925,1700; c=I[y0:PY1,x0:PX1].copy(); m=np.zeros(c.shape[:2],bool); s=CM[:69,:69]; m[:69,65:134]=s
    r=np.where(m[...,None],rv(c,np.full(c.shape[:2],.51,np.float32)),c)
    p=lambda z:cv2.copyMakeBorder(z,0,8,0,8,cv2.BORDER_REPLICATE)
    o=heal(p(np.clip(r,0,255)),None,p(m.astype(np.uint8))>0)
    pm=p(m.astype(np.uint8))>0; o=chroma(o,di(pm,3)&~er(pm,4))[:c.shape[0],:c.shape[1]]
    I[y0:PY1,x0:PX1]=o; return I
def stroke(I,P,w,ox=1690,oy=850,dark=(10,8,38),al=.96):
    """P: 8배로 본 자리(ox,oy 기준). 별에 끊긴 먹선 잇기. w: 화소 굵기(양 끝으로 가늘게)"""
    h,W=120,120; L=np.zeros((h*8,W*8),np.uint8); P=np.array(P,float); t=np.linspace(0,len(P)-1,80)
    Q=np.stack([np.interp(t,range(len(P)),P[:,k]) for k in(0,1)],1); Q=cv2.GaussianBlur(np.pad(Q,((12,12),(0,0)),'reflect',reflect_type='odd'),(1,25),0)[12:-12]
    for k in range(len(Q)-1): cv2.line(L,tuple(np.round(Q[k]).astype(int).tolist()),tuple(np.round(Q[k+1]).astype(int).tolist()),255,int(round(w*8*(.75+.25*np.sin(np.pi*k/79)))),cv2.LINE_AA)
    m=cv2.GaussianBlur(cv2.resize(L,(W,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),.45)[...,None]*al
    I[oy:oy+h,ox:ox+W]=I[oy:oy+h,ox:ox+W]*(1-m)+np.array(dark,np.float32)*m
SEAM={6:([(155,425),(265,482),(340,545),(400,595),(465,660)],[(365,605),(410,655),(460,700)]),
 17:([(155,425),(250,472),(330,535),(400,600),(468,655)],[(365,605),(410,655),(465,695)]),
 8:([(160,440),(260,490),(330,548),(400,605),(470,660)],[(350,585),(400,645),(460,700)])}
def star(I,i):
    x,y,R,p,a=GEO[i]; c=I[855:955,1695:1795]; m=M(x,y,R,p); r=np.clip(rv(c,np.float32(a)*m),0,255)
    if i==16:
        r=heal(r,None,m>.5); I[855:955,1695:1795]=chroma(r,di(m>.3,2)); return I
    # 자루: 색감은 둘레 자루의 '밝기→색감' 관계에서 얻음
    z=di(m>.3,3); y0=cv2.cvtColor(np.clip(c,0,255).astype(np.uint8),cv2.COLOR_BGR2YCrCb).astype(np.float32)
    yy,xx=np.mgrid[0:100,0:100]; ref=~z&(yy>xx*-.35+38)&(yy<xx*.72+20)&(y0[...,0]>95)&(xx>40)
    o=heal(r,None,m>.5,ring=1); v=cv2.cvtColor(o,cv2.COLOR_BGR2YCrCb).astype(np.float32); w=cv2.GaussianBlur(z.astype(np.float32),(0,0),1.2)
    for k in(1,2):
        q=np.polyfit(y0[ref][:,0],y0[ref][:,k],2); t=np.polyval(q,np.clip(cv2.GaussianBlur(v[...,0],(0,0),1),*np.percentile(y0[ref][:,0],(2,98))))
        v[...,k]=v[...,k]*(1-w)+t*w
    I[855:955,1695:1795]=cv2.cvtColor(np.clip(v,0,255).astype(np.uint8),cv2.COLOR_YCrCb2BGR)
    u,d=SEAM[i]; stroke(I,u,1.5); stroke(I,d,1.8); return I
def five(I):
    # 5번: 별이 덧그려져 희미하게만 남음 → 같은 자루인 6번의 되살린 자리를 맞춰 옮김
    s=star(corner(load(6)),6); g=lambda z:cv2.cvtColor(np.clip(z,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
    a=(slice(800,994),slice(1600,1834)); G5,G6=g(I[a]),g(s[a]); mk=np.full(G5.shape,255,np.uint8); mk[45:165,85:205]=0
    W=np.eye(2,3,dtype=np.float32); cc,W=cv2.findTransformECC(G5,G6,W,cv2.MOTION_AFFINE,(3,300,1e-6),mk,3)
    w=cv2.warpAffine(np.clip(s[a],0,255).astype(np.uint8),W,(G5.shape[1],G5.shape[0]),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    print('5번 맞춤',round(cc,3),W.round(3).tolist()); m=di(M(49.25,49.05,35.5,.8)>.3,5); z=np.zeros(G5.shape,np.float32); z[55:155,95:195]=m
    z=cv2.GaussianBlur(z,(0,0),2)[...,None]; I[a]=I[a]*(1-z)+w*z; return I
def do(i,l=''):
    I=corner(load(i,l)); return five(I) if i==5 else star(I,i) if i in GEO else I
if __name__=='__main__':
    R={i:do(i) for i in range(1,31)}
    f=lambda z,k:cv2.resize(z.astype(np.uint8),None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    t=[f(R[i][920:998,1755:1840],4) for i in range(1,31)]
    cv2.imwrite('/tmp/w/c.png',np.vstack([np.hstack(t[r*6:r*6+6]) for r in range(5)]))
    cv2.imwrite('/tmp/w/q.png',np.vstack([np.hstack([f(R[i][850:960,1690:1800],8) for i in p]) for p in((6,8),(17,5))]))
