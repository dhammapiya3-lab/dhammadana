# 9.3편 4·7·8·9·11·13쪽: 어두운(초록) 바탕 위 흰 글자와 그 둘레 그림자를 지운 조각
import cv2,numpy as np
S=3; SRC='/home/claude/rev/Dhammapada/09-03/%02d.jpg'; OUT='/home/claude/sb/fix/Dhammapada/patch/09-03-%02d.png'
def el(r): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
def noise(H,W,s,amp,seed=1):
    n=cv2.GaussianBlur(np.random.default_rng(seed).normal(0,1,(H,W)).astype(np.float32),(0,0),s); return (n/n.std()*amp)[...,None]
def save(p,f,R):
    c=np.clip(f,0,255).astype(np.uint8); cv2.imwrite(OUT%p,cv2.resize(c[R[1]:R[3],R[0]:R[2]],None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC))
    return cv2.resize(c[:,400:] if R[0]>300 else c[:225],None,fx=2,fy=2)
def mk(p,lines,R,thr=14,lo=95,it=250):
    a=cv2.imread(SRC%p); H,W=a.shape[:2]; g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,el(7)); d=np.zeros((H,W),np.uint8)
    for x0,y0,x1,y1,gr in lines:
        m=np.zeros((H,W),np.uint8); m[y0:y1,x0:x1]=((th[y0:y1,x0:x1]>thr)&(g[y0:y1,x0:x1]>lo)); 
        n,l,st,_=cv2.connectedComponentsWithStats(m,connectivity=8); pk=np.zeros(n); np.maximum.at(pk,l.ravel(),g.ravel()); ok=pk>165; ok[0]=False   # 흰 글자만(그림 줄무늬는 뺌)
        d|=cv2.dilate(ok[l].astype(np.uint8),el(gr))
    f=cv2.inpaint(a,d,4,cv2.INPAINT_TELEA).astype(np.float32); k=d>0
    for i in range(it): b=cv2.blur(f,(3,3)); f[k]=b[k]
    w=cv2.GaussianBlur(d.astype(np.float32),(0,0),1.2)[...,None]
    return save(p,f+(noise(H,W,.8,1.5)+noise(H,W,4,1.5,2))*w,R)
def green(p,R,top,bot):
    a=cv2.imread(SRC%p).astype(np.float32); H,W=a.shape[:2]
    t=cv2.GaussianBlur(a[top[0]:top[1]].mean(0)[None],(0,0),2)[0]; b=cv2.GaussianBlur(a[bot[0]:bot[1]].mean(0)[None],(0,0),2)[0]
    y=np.clip((np.arange(H)-top[1])/(bot[0]-top[1]),0,1)[:,None,None]; f=t[None]*(1-y)+b[None]*y+noise(H,W,.8,1.5)
    g=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_BGR2GRAY); d=np.zeros((H,W),np.uint8); d[66:402,459:520]=g[66:402,459:520]>222; d=cv2.dilate(d,el(9)); d[:,:452]=0; d[:58]=0
    q=cv2.inpaint(a.astype(np.uint8),d,4,cv2.INPAINT_TELEA).astype(np.float32); k=d>0
    for i in range(200): b_=cv2.blur(q,(3,3)); q[k]=b_[k]
    sh=np.zeros((H,W),np.float32); sh[90:330,486:762]=1; sh=cv2.GaussianBlur(sh,(0,0),sigmaX=16,sigmaY=45)[...,None]*.62; f=f*(1-sh)+np.array([66,84,48],np.float32)*sh
    r=np.clip((np.arange(W)-474)/22,0,1)[None,:,None]; return save(p,q*(1-r)+f*r,R)
v=[mk(7,[(456,64,775,106,4),(456,120,779,342,4)],(448,56,792,350)),
   mk(8,[(456,64,680,108,4),(456,120,776,412,4)],(448,56,792,420)),
   mk(9,[(456,64,798,106,4),(456,120,794,434,4)],(448,56,800,440)),
   mk(11,[(456,64,798,106,6),(456,120,794,335,6),(456,335,794,434,10)],(448,56,800,440)),
   green(13,(446,4,800,446),(44,58),(408,424))]
t=mk(4,[(232,34,568,84,4),(106,75,698,138,4)],(96,26,706,146))
cv2.imwrite('p.png',np.vstack([np.hstack(v[:2]),np.hstack(v[2:4])])); cv2.imwrite('p2.png',np.hstack([v[4],np.zeros((900,10,3),np.uint8)])); cv2.imwrite('p4.png',t)
