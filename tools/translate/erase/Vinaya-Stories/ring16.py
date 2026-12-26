"""16편 9쪽: 둥근 고리 위 영어 획을 같은 반지름의 이웃 색으로 메움(극좌표) — patchz.py 뒤에 돌림"""
import cv2,json,numpy as np
from scipy.optimize import minimize
F='/home/claude/vs/full/16-Sick/09.jpg'; O=cv2.imread('/home/claude/vs/orig/16-Sick/09.jpg'); D='/home/claude/sb/fix/Vinaya-Stories/patch/16-9.jpg'; r=json.load(open('patchz.json'))['16-9']
g=cv2.GaussianBlur(cv2.cvtColor(O,6),(0,0),1.5)
def cost(c):
    p=cv2.warpPolar(g,(400,1440),(float(c[0]*2),float(c[1]*2)),400,cv2.WARP_POLAR_LINEAR+cv2.INTER_LINEAR).astype(np.float32); return float(p[:,120:380].std(0).mean())
best=min(((cost((x,y)),x,y) for x in np.arange(518,540,2) for y in np.arange(214,236,2))); m=minimize(cost,best[1:],method='Nelder-Mead',options=dict(xatol=.1,fatol=.001)); cx,cy=m.x; print(best,cx,cy)
full=cv2.imread(F); z=full.shape[1]/800; C=(float(cx*z),float(cy*z)); R=int(200*z); N=4800
P=cv2.warpPolar(full,(R,N),C,R,cv2.WARP_POLAR_LINEAR+cv2.INTER_LINEAR).astype(np.float32)
from patchz_mask import mask
M=mask(full.shape,z); PM=cv2.warpPolar(M,(R,N),C,R,cv2.WARP_POLAR_LINEAR+cv2.INTER_NEAREST)>0
P=np.roll(P,N//4+N//2,0); PM=np.roll(PM,N//4+N//2,0); Q=P.copy(); S=cv2.blur(P,(1,9)); a=np.arange(N)
for i in range(R):
    b=PM[:,i]
    if b.any() and (~b).sum()>50:
        k=~cv2.dilate(b.astype(np.uint8),np.ones((9,1),np.uint8)).ravel().astype(bool)
        for c in range(3): Q[b,i,c]=np.interp(a[b],a[k],S[k,i,c])
Q=np.roll(Q,-(N//4+N//2),0); n=np.random.default_rng(1).normal(0,3,Q.shape[:2]).astype(np.float32); Q+=cv2.GaussianBlur(n,(0,0),.8)[...,None]*1.5
back=cv2.warpPolar(Q,(full.shape[1],full.shape[0]),C,R,cv2.WARP_POLAR_LINEAR+cv2.WARP_INVERSE_MAP+cv2.INTER_LINEAR)
W=cv2.GaussianBlur(M.astype(np.float32),(0,0),1.5)[...,None]; o=np.clip(full*(1-W)+back*W,0,255).astype(np.uint8)
x0,y0,x1,y1=[int(round(v*z)) for v in r]; s=o[y0:y1,x0:x1]; old=cv2.imread(D); old=cv2.resize(old,(s.shape[1],s.shape[0])); q=int((375-r[0])*z); s[:,:q]=old[:,:q]; cv2.imwrite(D,s,[1,95]); cv2.imwrite('/tmp/a.jpg',cv2.resize(s,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA))
