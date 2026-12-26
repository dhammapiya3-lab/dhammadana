import cv2,numpy as np
a=cv2.imread('/home/claude/rev/Dhammapada/08-09/13.jpg'); H,W=a.shape[:2]; S=3
g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
m=np.zeros((H,W),np.uint8)
for x0,y0,x1,y1 in [(208,102,592,148),(148,170,652,218),(92,220,712,264),(100,264,704,310),(300,314,504,346)]:
    s=(g[y0:y1,x0:x1]<112).astype(np.uint8)
    # 씨앗: 아주 진한 획만
    n,l,st,_=cv2.connectedComponentsWithStats(s,connectivity=8)
    k=np.zeros_like(s)
    for i in range(1,n):
        if g[y0:y1,x0:x1][l==i].min()<85: k[l==i]=255
    m[y0:y1,x0:x1]=np.maximum(m[y0:y1,x0:x1],k)
d=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))
f=cv2.inpaint(a,d,4,cv2.INPAINT_TELEA).astype(np.float32)
b=cv2.GaussianBlur(f,(0,0),4)
w=cv2.GaussianBlur((d>0).astype(np.float32),(0,0),1.2)[...,None]
n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(H,W)).astype(np.float32),(0,0),.8)
o=f*(1-w)+b*w+(n/n.std()*1.8)[...,None]*w
R=(84,94,722,354)
c=np.clip(o,0,255).astype(np.uint8)[R[1]:R[3],R[0]:R[2]]
cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/08-09-13.png',cv2.resize(c,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC))
cv2.imwrite('/tmp/x/08-09/p13.png',cv2.resize(c,None,fx=2.4,fy=2.4))
