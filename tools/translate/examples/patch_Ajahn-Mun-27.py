# 큰 원본에서 지운 조각: 27편 12쪽 나무 줄기 위 글자(획만 골라 메움 — 나뭇결을 살림)
import cv2,numpy as np
O='/home/claude/sb/cache/orig/Ajahn-Mun/images/'; D='/home/claude/sb/fix/Ajahn-Mun/patch/'; K=2645/800
def go(f,r,polys,thr,dil,out,ker,kb=41,nz=5):
    im=cv2.imread(O+f); x0,y0,x1,y1=[int(v*K) for v in r]; b=im[y0:y1,x0:x1].copy(); g=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY)
    pm=np.zeros(g.shape,np.uint8)
    for p in polys: cv2.fillPoly(pm,[((np.array(p)-[r[0],r[1]])*K).astype(int)],1)
    bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(kb,kb)))
    m=((bh>thr)&(pm>0)).astype(np.uint8); m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(dil,dil)))
    o=cv2.inpaint(b,m*255,5,cv2.INPAINT_TELEA); s=cv2.GaussianBlur(o,ker,0); w=cv2.GaussianBlur(m.astype(np.float32),(5,5),0)[...,None]
    n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,nz,g.shape),(3,3),0)[...,None]
    q=np.clip(b*(1-w)+(s+n)*w,0,255).astype(np.uint8); cv2.imwrite(D+out,q); cv2.imwrite('/tmp/x/'+out,np.vstack([b,q]))
bx=lambda a,b,c,d:[(a,b),(c,b),(c,d),(a,d)]
go('27-Hypercritical-Naga-12-Original.jpg',(354,200,446,262),[bx(370,210,430,228),bx(365.5,228,434.5,251)],14,9,'27-12.png',(9,9),kb=31,nz=4)
