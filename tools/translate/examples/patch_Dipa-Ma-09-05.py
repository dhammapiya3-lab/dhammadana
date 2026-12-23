# 디빠 마 09편 5쪽: 굵은 삼베 결 위 영어 — 큰 원본에서는 wipe 가 천의 결을 그림으로 보아 못 지움 → 지운 조각(render.py 'patch' 상자용)
import cv2,numpy as np,glob
im=cv2.imread(glob.glob('/home/claude/sb/cache/orig/Dipa-Ma/images/09-*-05-Original.jpg')[0]); k=im.shape[1]/800; el=lambda d:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d))
rng=np.random.default_rng(4)
def go(r,name):
    x0,y0,x1,y1=[round(v*k) for v in r]; b=im[y0:y1,x0:x1]; g=b.mean(2); core=(cv2.GaussianBlur(g.astype(np.float32),(3,3),0)<118).astype(np.uint8)
    n,l,s,_=cv2.connectedComponentsWithStats(core); core=np.isin(l,[i for i in range(1,n) if s[i,4]>25]).astype(np.uint8); m=cv2.dilate(core,el(15))
    base=b.astype(np.float32); w0=(1-m)[...,None].astype(np.float32); lo=cv2.GaussianBlur(base*w0,(0,0),14)/np.maximum(cv2.GaussianBlur(w0,(0,0),14)[...,None] if w0.ndim==3 else 1,1e-3)
    ty,tx=round(383*k),round(320*k); t=im[ty-round(120*k):ty-round(80*k),tx+round(20*k):tx+round(75*k)].astype(np.float32)   # 글 없는 천
    t-=cv2.GaussianBlur(t,(0,0),10); print(name,'결',t.std()); t=np.vstack([t,t[::-1]]); t=np.hstack([t,t[:,::-1]]); H,W=g.shape; t=np.tile(t,(H//t.shape[0]+1,W//t.shape[1]+1,1))[:H,:W]
    w=cv2.GaussianBlur(m.astype(np.float32),(5,5),0)[...,None]; o=np.clip(base*(1-w)+(lo+t)*w,0,255).astype(np.uint8); cv2.imwrite('/home/claude/sb/fix/Dipa-Ma/patch/'+name,o)
go((74,325,308,392),'09-05a.png'); go((400,300,742,392),'09-05b.png')
