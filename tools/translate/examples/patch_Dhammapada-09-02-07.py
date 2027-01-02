import cv2,numpy as np
from scipy.interpolate import CubicSpline
o=cv2.imread('/home/claude/rev/Dhammapada/09-02/07.jpg'); Z=4
X0,Y0,X1,Y1=340,150,480,350; c=cv2.resize(o[Y0:Y1,X0:X1],None,fx=Z,fy=Z,interpolation=cv2.INTER_CUBIC).astype(np.float32); H,W=c.shape[:2]
g=cv2.cvtColor(c.astype(np.uint8),cv2.COLOR_BGR2GRAY)
# 글자: 어두운 획 (글 자리 안, 부처님 어깨선은 뺌)
m=np.zeros((H,W),np.uint8)
for (x0,y0,x1,y1) in [(340,150,423,316)]: 
    q=[(x0-X0)*Z,(y0-Y0)*Z,(x1-X0)*Z,(y1-Y0)*Z]; m[q[1]:q[3],q[0]:q[2]]=(g<165)[q[1]:q[3],q[0]:q[2]]
n,l,st,_=cv2.connectedComponentsWithStats(m); core=(g<90)&(m>0); ok=np.bincount(l[core],minlength=n)>20; ok[0]=False
m=cv2.dilate(ok[l].astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17)))
E_=CubicSpline([150,182,195,225,262,285,300,322,350],[424,409,406,404,407,413,418,425.5,440])
yy,xx=np.mgrid[0:H,0:W]; ex=(E_(yy/Z+Y0)-X0)*Z; sd=(xx-ex)/Z  # + 안쪽
def fill(side):
    w=((side)&(m==0)).astype(np.float32); f=np.zeros_like(c); need=np.ones((H,W),np.float32)
    for s in (8,16,32,64,200):
        a=cv2.GaussianBlur(w,(0,0),s); v=cv2.GaussianBlur(c*w[...,None],(0,0),s)/(a[...,None]+1e-6); al=need*np.clip(a/0.25,0,1) if s<200 else need; f+=v*al[...,None]; need=need-al
    return f
fi,fo=fill(sd>1.2),fill(sd<-1.2); t=np.clip(sd/1.0+.5,0,1)[...,None]; F=fo*(1-t)+fi*t
F-= (np.exp(-((sd-.4)/.55)**2)*16)[...,None]*np.array([1.1,1,.9])
r=np.random.default_rng(1); nz=cv2.GaussianBlur(r.normal(0,1,(H,W)).astype(np.float32),(0,0),2.5); F+=(nz/nz.std()*1.6)[...,None]
a=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.5)[...,None]; a=np.maximum(a,m[...,None]*.0); R=np.clip(c*(1-a)+F*a,0,255).astype(np.uint8)
P=(388,188,432,318); q=[(P[0]-X0)*Z,(P[1]-Y0)*Z,(P[2]-X0)*Z,(P[3]-Y0)*Z]
import os; os.makedirs('/home/claude/sb/fix/Dhammapada/patch',exist_ok=True); cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/09-02-07.png',R[q[1]:q[3],q[0]:q[2]])
