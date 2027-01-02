# 9.4편 5·6·7쪽: 어두운 그림 위 흰 글자를 획만 찾아 메운 조각
import cv2,numpy as np
S=3
def el(r): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
def mk(p,lines,R,thr=9):
    a=cv2.imread(f'/home/claude/rev/Dhammapada/09-04/{p:02d}.jpg'); H,W=a.shape[:2]
    g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,el(8))
    d=np.zeros((H,W),np.uint8)
    for x0,y0,x1,y1,gr in lines:
        m=np.zeros((H,W),np.uint8); m[y0:y1,x0:x1]=((th[y0:y1,x0:x1]>thr)&(g[y0:y1,x0:x1]>50)).astype(np.uint8)
        d|=cv2.dilate(m,el(gr))
    f=cv2.inpaint(a,d,4,cv2.INPAINT_TELEA).astype(np.float32); k=d>0
    for i in range(600):
        b=cv2.blur(f,(3,3)); f[k]=b[k]
    n=np.random.default_rng(1).normal(0,1,(H,W)).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),.8); n/=n.std()
    n2=cv2.GaussianBlur(np.random.default_rng(2).normal(0,1,(H,W)).astype(np.float32),(0,0),4); n2/=n2.std()
    w=cv2.GaussianBlur(d.astype(np.float32),(0,0),1.2)[...,None]
    f=f+(n*1.6+n2*1.2)[...,None]*w
    c=np.clip(f,0,255).astype(np.uint8)[R[1]:R[3],R[0]:R[2]]
    cv2.imwrite(f'/home/claude/sb/fix/Dhammapada/patch/09-04-{p:02d}.png',cv2.resize(c,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC))
    return cv2.resize(np.clip(f,0,255).astype(np.uint8)[:,:500],None,fx=1.6,fy=1.6)
v=[mk(5,[(50,54,458,110,4),(50,126,362,184,4)],(40,44,470,194)),
   mk(6,[(68,160,292,274,4)],(58,150,304,284)),
   mk(7,[(50,64,312,108,4),(50,124,274,224,4),(50,334,324,396,4)],(40,54,336,406))]
cv2.imwrite('/tmp/x/09-04/p.png',np.hstack(v))
