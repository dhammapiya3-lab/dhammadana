# Nano Banana 3 표식 지우기 (그림 2688x1512, 오른쪽 아래 반투명 흰 별) — 2026-12-19
# 별 모양: 중심 (W-112, H-113), 반지름 53, |x/r|^0.65+|y/r|^0.65<=1 (26번 4장에서 맞춤)
# 반투명 흰색(불투명도 a)을 거꾸로 빼서 밑그림을 되살린다.
import cv2,numpy as np
B=240; CX,CY,R,P=128,127,53,0.65
yy,xx=np.mgrid[0:B,0:B].astype(np.float32)
D=(np.abs(xx-CX)/R)**P+(np.abs(yy-CY)/R)**P
def soft(scale=1.0):
    d=((np.abs(xx-CX)/(R*scale))**P+(np.abs(yy-CY)/(R*scale))**P)
    M=(d<=1).astype(np.float32)
    return cv2.GaussianBlur(M,(0,0),1.2)
def fix(im,a=0.5,scale=1.03,edge=True):
    H,W=im.shape[:2]; c=im[H-B:H,W-B:W].astype(np.float32)
    S=soft(scale)
    if a is None:
        ring=((D>1.25)&(D<1.6)); inner=(D<0.55)
        # 별 안 밝기와 바로 바깥 밝기로 불투명도 추정(배경이 고르다고 가정)
        bi=np.median(c[inner],0); bo=np.median(c[ring],0)
        a=float(np.clip(np.median((bi-bo)/np.maximum(255-bo,15)),0.05,0.8))
    A=(a*S)[...,None]
    out=(c-A*255)/np.maximum(1-A,0.15)
    out=np.clip(out,0,255).astype(np.uint8)
    if edge:  # 테두리에 남는 가는 선만 살짝 메움
        band=((S>0.04)&(S<0.96)).astype(np.uint8)
        band=cv2.dilate(band,np.ones((3,3),np.uint8))
        out=cv2.inpaint(out,band*255,3,cv2.INPAINT_NS)
    im[H-B:H,W-B:W]=out; return im,a
