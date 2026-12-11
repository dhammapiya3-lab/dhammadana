# 2720x1530 그림용 표식 지우기 (dewm3의 틀을 0.5배로, 자리 W-124,H-120) — 2026-12-11
import cv2,numpy as np,dewm3
def main2(im,sc=0.5,dx=-124,dy=-120,k=None):
    H,W=im.shape[:2];A=cv2.resize(dewm3.A,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA);R=A.shape[0]//2
    cx,cy=W+dx,H+dy;y0,x0=cy-R,cx-R
    reg=im[y0:y0+2*R,x0:x0+2*R].astype(np.float32)
    def rem(kk):
        a=np.clip(A*kk,0,0.95)[...,None];return np.clip((reg-a*255.0)/np.maximum(1-a,0.05),0,255)
    if k is None:
        best=None
        t=A-cv2.GaussianBlur(A,(0,0),6)
        for kk in np.arange(0.3,2.5,0.05):
            o=rem(kk);g=cv2.cvtColor(o.astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32)
            hp=g-cv2.GaussianBlur(g,(0,0),6)
            e=abs(np.corrcoef(hp.ravel(),t.ravel())[0,1])
            if best is None or e<best[0]: best=(e,kk)
        k=best[1]
    im[y0:y0+2*R,x0:x0+2*R]=rem(k).astype(np.uint8)
    m=(A*k>0.03).astype(np.uint8)
    edge=cv2.dilate(m,np.ones((7,7),np.uint8))-cv2.erode(m,np.ones((3,3),np.uint8))
    full=np.zeros(im.shape[:2],np.uint8);full[y0:y0+2*R,x0:x0+2*R]=edge*255
    im[:]=cv2.inpaint(im,full,3,cv2.INPAINT_TELEA)
    return k
