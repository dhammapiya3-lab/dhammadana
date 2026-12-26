"""31편 4쪽: 그늘진 돌 위 영어 획만 골라 메움(blackhat+inpaint)"""
import cv2,numpy as np
i=cv2.imread('/home/claude/vs/orig/31-Seniority/04.jpg'); x0,y0,x1,y1=2*100,2*48,2*710,2*130
s=i[y0:y1,x0:x1].copy(); g=cv2.cvtColor(s,6); k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(19,19))
m=(cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,k)>24).astype(np.uint8)
z=np.zeros_like(m)
for a in ((150,57,650,80),(118,76,692,101),(250,97,572,121)): z[2*a[1]-y0:2*a[3]-y0,2*a[0]-x0:2*a[2]-x0]=1
m=cv2.dilate(m*z,np.ones((7,7),np.uint8)); r=cv2.inpaint(s,m,7,cv2.INPAINT_TELEA)
n=np.random.default_rng(1).normal(0,3.5,g.shape); r=np.where(m[...,None]>0,np.clip(r+cv2.GaussianBlur(n,(0,0),.8)[...,None]*1.6,0,255),r).astype(np.uint8)
cv2.imwrite('/home/claude/sb/fix/Vinaya-Stories/patch/31-Seniority-04.jpg',r,[1,95]); cv2.imwrite('/tmp/p.jpg',np.vstack([s,r]))
