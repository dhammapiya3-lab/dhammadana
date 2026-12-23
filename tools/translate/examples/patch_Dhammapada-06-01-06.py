import cv2,numpy as np
im=cv2.imread('/home/claude/orig/Dhp-a-06-01-Radha-06-Original.jpg'); K=im.shape[1]/800
R=(36,114,482,312); x0,y0,x1,y1=[round(v*K) for v in R]
c=im[y0:y1,x0:x1]; g=c.max(2)
core=(g<110).astype(np.uint8)
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
m=cv2.dilate(core,el(17))*255
o=cv2.inpaint(c,m,9,cv2.INPAINT_TELEA)
# 메운 자리에 종이 결 조금
s=cv2.GaussianBlur(o,(0,0),2.5); a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.5)[...,None]
rng=np.random.default_rng(1); n=cv2.GaussianBlur(rng.normal(0,1,c.shape[:2]).astype(np.float32),(0,0),1.5); n=n/n.std()*1.5
p=np.clip(c*(1-a)+(s+n[...,None])*a,0,255).astype(np.uint8)
cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/06-01-06.png',p)
z=[round((v)*K) for v in (380-36,200-114,482-36,312-114)]
cv2.imwrite('/tmp/x/06-01/v.png',np.hstack([q[z[1]:z[3],z[0]:z[2]] for q in (c,p)])); cv2.imwrite('/tmp/x/06-01/v2.jpg',p)
