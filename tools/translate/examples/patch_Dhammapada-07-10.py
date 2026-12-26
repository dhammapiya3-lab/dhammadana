# 7.10편 10·12·14쪽: 그림 위에 얹힌 흰 글자를 획만 찾아 메운 조각
import cv2,numpy as np
S=3
def mk(p,lines,R,ks,thr,gr,sm):
    a=cv2.imread(f'/home/claude/rev/Dhammapada/07-10/{p:02d}.jpg'); H,W=a.shape[:2]
    g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
    th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(ks,ks)))
    m=np.zeros((H,W),np.uint8)
    for x0,y0,x1,y1 in lines: m[y0:y1,x0:x1]=(th[y0:y1,x0:x1]>thr)
    m[433:]=0 if p!=14 else m[433:]
    d=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*gr+1,)*2))
    if p!=14: d[433:]=0
    f=cv2.inpaint(a,d,4,cv2.INPAINT_TELEA)
    # 메운 자리와 그 둘레를 부드럽게: 글자 가까이의 검은 그림자가 얼룩지지 않게
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*sm+1,)*2)
    z=cv2.morphologyEx(d,cv2.MORPH_CLOSE,k); w=cv2.GaussianBlur(z.astype(np.float32),(0,0),sm/3)[...,None]
    if p!=14: b=cv2.GaussianBlur(f[:433],(0,0),sigmaX=sm,sigmaY=sm*.35); b=np.vstack([b,f[433:]]); w[433:]=0
    else:
        # 획을 메운 뒤 글자리 전체를 넓게 부드럽게(가로 줄무늬·네모 자국 없앰), 가장자리는 천천히 사라지게
        e=cv2.morphologyEx(d,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))
        b=cv2.GaussianBlur(f,(0,0),9); w=np.maximum(cv2.GaussianBlur(e.astype(np.float32),(0,0),7),cv2.GaussianBlur(d.astype(np.float32),(0,0),1.5))[...,None]
        b=b*0.9
    o=f*(1-w)+b*w
    n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(H,W)).astype(np.float32),(0,0),.8); o+=(n/n.std()*1.5)[...,None]*w
    c=np.clip(o,0,255).astype(np.uint8)[R[1]:R[3],R[0]:R[2]]
    cv2.imwrite(f'/home/claude/sb/fix/Dhammapada/patch/07-10-{p:02d}.png',cv2.resize(c,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC))
    return cv2.resize(c,(1200,round(c.shape[0]*1200/c.shape[1])))
v=[mk(10,[(104,362,692,433)],(90,350,706,446),13,30,2,9),
   mk(12,[(70,362,730,433)],(56,350,744,446),13,30,2,9),
   mk(14,[(146,126,612,178),(612,141,657,178),(192,170,610,218),(168,222,634,243),(162,241,640,262),(180,260,576,281),(249,279,552,300)],(110,96,692,330),15,22,2,3)]
cv2.imwrite('/tmp/x/07-10/p.png',np.vstack(v))
