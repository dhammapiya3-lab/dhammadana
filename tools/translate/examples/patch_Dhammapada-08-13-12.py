# 8.13편 12쪽: 소용돌이 무늬 위 흰 글자 — 흐려 메우지 않고 둘레 무늬를 옮겨 와 메움(xphoto SHIFTMAP)
import cv2,numpy as np
S=3; R=(20,26,556,346)
def el(r): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2)
a=cv2.imread('/home/claude/rev/Dhammapada/08-13/12.jpg'); H,W=a.shape[:2]
g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,el(8)); d=np.zeros((H,W),np.uint8)
for x0,y0,x1,y1,gr,lo in [(32,38,540,92,4,150),(32,112,408,168,3,110),(44,230,392,332,3,110)]:
    m=np.zeros((H,W),np.uint8); m[y0:y1,x0:x1]=((th[y0:y1,x0:x1]>25)&(g[y0:y1,x0:x1]>lo))
    d|=cv2.dilate(m,el(gr)); d|=np.roll(np.roll(cv2.dilate(m,el(gr)),2,0),2,1)   # 글자 그림자까지
q=np.zeros_like(a); lab=cv2.cvtColor(a,cv2.COLOR_BGR2Lab); cv2.setRNGSeed(3)
cv2.xphoto.inpaint(lab,np.where(d>0,0,255).astype(np.uint8),q,cv2.xphoto.INPAINT_SHIFTMAP)
q=cv2.cvtColor(q,cv2.COLOR_Lab2BGR)
s=cv2.bilateralFilter(q,7,30,5); w=cv2.GaussianBlur(d.astype(np.float32),(0,0),1.5)[...,None]*.7
f=np.clip(q*(1-w)+s*w,0,255).astype(np.uint8)
# 제목 오른쪽 끝(불빛 둘레)은 가로 금이 생기므로 넓게 번지게 메움
b=a.astype(np.float32); b[d>0]=cv2.inpaint(a,d,4,cv2.INPAINT_TELEA)[d>0]; k=d>0
for i in range(500): b2=cv2.blur(b,(3,3)); b[k]=b2[k]
rx=np.clip((np.arange(W)-450)/45,0,1)[None,:,None]*(np.arange(H)<100)[:,None,None]*np.minimum(1,w/.7)
f=np.clip(f*(1-rx)+b*rx+np.random.default_rng(1).normal(0,1.5,(H,W,1))*rx,0,255).astype(np.uint8)
cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/08-13-12.png',cv2.resize(f[R[1]:R[3],R[0]:R[2]],None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC))
cv2.imwrite('/tmp/x/08-13/p12.jpg',cv2.resize(f,None,fx=2,fy=2))
