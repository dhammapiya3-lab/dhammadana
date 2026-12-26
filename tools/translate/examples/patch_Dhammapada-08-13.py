# 8.13편 8·10·11·12쪽: 어두운 그림 위 흰 글자를 획만 찾아 메운 조각
import cv2,numpy as np
S=3
def el(r): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
def mk(p,lines,R,thr=9):
    a=cv2.imread(f'/home/claude/rev/Dhammapada/08-13/{p:02d}.jpg'); H,W=a.shape[:2]
    g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,el(8))
    d=np.zeros((H,W),np.uint8)
    for x0,y0,x1,y1,gr in lines:
        m=np.zeros((H,W),np.uint8); m[y0:y1,x0:x1]=((th[y0:y1,x0:x1]>thr)&(g[y0:y1,x0:x1]>70)).astype(np.uint8)
        d|=cv2.dilate(m,el(gr))
    f=cv2.inpaint(a,d,4,cv2.INPAINT_TELEA).astype(np.float32); k=d>0
    for i in range(600):
        b=cv2.blur(f,(3,3)); f[k]=b[k]
    n=np.random.default_rng(1).normal(0,1,(H,W)).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),.8); n/=n.std()
    n2=cv2.GaussianBlur(np.random.default_rng(2).normal(0,1,(H,W)).astype(np.float32),(0,0),4); n2/=n2.std()
    w=cv2.GaussianBlur(d.astype(np.float32),(0,0),1.2)[...,None]
    f=f+(n*1.6+n2*1.2)[...,None]*w
    c=np.clip(f,0,255).astype(np.uint8)[R[1]:R[3],R[0]:R[2]]
    cv2.imwrite(f'/home/claude/sb/fix/Dhammapada/patch/08-13-{p:02d}.png',cv2.resize(c,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC))
    return cv2.resize(np.clip(f,0,255).astype(np.uint8)[:,:560],None,fx=2,fy=2)
v=[mk(8,[(26,86,394,136,5),(26,148,416,222,4),(26,242,404,362,4)],(14,74,430,374)),
   mk(10,[(26,44,446,95,5),(26,114,396,254,4),(26,254,298,282,4),(26,282,282,310,4),(26,310,256,338,4),(26,338,166,398,4)],(14,32,460,410)),
   mk(11,[(26,44,390,95,5),(26,112,398,170,4),(26,170,312,198,4),(26,198,262,226,4),(26,226,368,253,4),(26,253,316,280,4),(26,280,316,309,4),(26,309,290,336,4),(26,336,299,367,4),(26,367,290,394,4)],(14,32,410,406)),
   mk(12,[(32,40,540,92,6),(32,112,408,168,4),(44,230,392,332,4)],(20,26,556,346))]
cv2.imwrite('/tmp/x/08-13/p.png',np.vstack([np.hstack(v[:2]),np.hstack(v[2:])]))
