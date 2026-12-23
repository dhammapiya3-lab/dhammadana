import cv2,numpy as np
from PIL import Image
a=cv2.imread('/home/claude/rev/Dhammapada/06-09/10.jpg'); H,W=a.shape[:2]
g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY); R=(185,24,640,134)
t=np.zeros((H,W),np.uint8); t[38:128,198:632]=1
core=((g<150)&(t>0)).astype(np.uint8)
m=cv2.dilate(core,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))>0
m[:,384:417]&=cv2.dilate(core,np.ones((3,3),np.uint8))[:,384:417]>0
up=[(384,73),(365,73),(340,75),(315,81),(297,87),(285,94),(270,100),(255,104),(235,107),(210,107)]
lo=[(205,115),(215,118),(245,119),(265,117),(285,112),(300,104),(315,98),(340,95),(384,95)]
up2=[(416,72),(450,72),(465,75),(490,83),(505,88),(520,96),(535,102),(550,106),(570,108),(590,107)]
lo2=[(595,115),(585,118),(560,119),(540,116),(525,114),(505,108),(490,102),(465,97),(416,95)]
S=8; big=np.zeros((H*S,W*S),np.uint8)
for q in (up+lo,up2+lo2): cv2.fillPoly(big,[np.int32(np.array(q)*S)],255)
for c in ((201,105),(595,105)): cv2.circle(big,(c[0]*S,c[1]*S),10*S,255,-1)
beam=cv2.resize(big,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
post=np.zeros((H,W),bool); post[:,385:416]=True
def fill(cls,sig):
    s=(cls&~m).astype(np.float32); f=np.zeros(a.shape,np.float32); need=np.ones((H,W),np.float32)
    for k in (1,2,4,10,30):
        w=cv2.GaussianBlur(s,(0,0),sigmaX=sig[0]*k,sigmaY=sig[1]*k); v=cv2.GaussianBlur(a.astype(np.float32)*s[...,None],(0,0),sigmaX=sig[0]*k,sigmaY=sig[1]*k)/(w[...,None]+1e-6)
        al=need*np.clip(w/.15,0,1); al=np.where(w>1e-4,al,0); f+=v*al[...,None]; need-=al
    return f+np.float32([240,247,248])*need[...,None]
near=cv2.dilate((beam>0).astype(np.uint8),np.ones((9,5),np.uint8))>0
bg=fill(~near&~post,(3,3)); bm=fill((beam>.99)&~post&(np.arange(W)[None]<594),(4,1.2)); pt=fill(post,(.6,3))
out=bg*(1-beam[...,None])+bm*beam[...,None]
e=cv2.GaussianBlur(cv2.morphologyEx((beam>.5).astype(np.float32),cv2.MORPH_GRADIENT,np.ones((2,2))),(0,0),.7); out*=(1-.10*np.clip(e,0,1))[...,None]
out=np.where(post[...,None],pt,out)
n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(H,W)).astype(np.float32),(0,0),.8); out+=(n/n.std()*1.3)[...,None]
al=cv2.GaussianBlur(m.astype(np.float32),(0,0),.7)[...,None]; al=np.maximum(al,m[...,None]); r=np.clip(a*(1-al)+out*al,0,255).astype(np.uint8)
c=r[R[1]:R[3],R[0]:R[2]]; cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/06-09-10.png',cv2.resize(c,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
v=np.clip((c.astype(float)-170)*3,0,255).astype(np.uint8); cv2.imwrite('beam.png',cv2.resize(np.vstack([v,c]),None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC))
