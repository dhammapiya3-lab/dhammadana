# 5.11편 11쪽: 그림 위 흰 글자의 획만 골라 지운 조각 (소매·옷이 검게 뭉개지지 않게)
import cv2,numpy as np
im=cv2.imread('/home/claude/orig/Dhp-a-05-11-Jambuka-11-Original.jpg'); K=im.shape[1]/800
def make(R,name,k):
    x0,y0,x1,y1=[int(round(v*K)) for v in R]; c=im[y0:y1,x0:x1]
    g=c.min(2); th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    seed=((th>70)&(g>150)).astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(seed,connectivity=8); m=np.zeros_like(seed)
    for i in range(1,n):
        if s[i][4]>12: m[l==i]=255
    if name.endswith('b'):
        q=lambda x,y:(int((x-R[0])*K),int((y-R[1])*K))
        X,Y=q(536,400); m[Y:,X:]=0
        X,Y=q(722,0)[0],q(0,368)[1]; m[:Y,X:]=0
    m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
    o=cv2.inpaint(c,m,9,cv2.INPAINT_TELEA)
    b=cv2.GaussianBlur(o,(0,0),9); a=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),1.5)[...,None]
    o=np.clip(o*(1-a)+b*a+np.random.default_rng(1).normal(0,2,o.shape)*a,0,255).astype(np.uint8)
    cv2.imwrite(f'/home/claude/sb/fix/Dhammapada/patch/{name}.png',o); return np.vstack([c,o])
a=make([34,38,412,102],'05-11-11a',31); b=make([34,301,768,430],'05-11-11b',23)
cv2.imwrite('/tmp/x/pa.jpg',cv2.resize(a,None,fx=.8,fy=.8)); cv2.imwrite('/tmp/x/pb.jpg',cv2.resize(b,None,fx=.65,fy=.65))
