# 2·11장: 옅은 이마 점을 둘레 살색으로 메움 / 9·33장: 귓불의 흰 틈이 귀고리처럼 보여 살색으로 칠함
import cv2,numpy as np
SPOT={2:[(1041,352,7)],11:[(1461,419,12)]}
LOBE={9:[(1591,553,5,13)],33:[(2235,374,6,15),(2175,387,5,10)]}
def fix(n,im):
    for x,y,r in SPOT.get(n,[]):
        k=np.zeros(im.shape[:2],np.uint8); cv2.circle(k,(x,y),r,255,-1); im=cv2.inpaint(im,k,5,cv2.INPAINT_TELEA)
    for x,y,a,b in LOBE.get(n,[]):
        k=np.zeros(im.shape[:2],np.uint8); cv2.ellipse(k,(x,y),(a,b),0,0,360,255,-1)
        m=cv2.GaussianBlur(k,(0,0),1.2).astype(np.float32)[...,None]/255
        m=m*np.clip((im[...,:1].astype(np.float32)-95)/50,0,1)   # 파랑이 많은(희끗한) 곳만
        im=(im*(1-m)+np.array([95,145,200],np.float32)*m).clip(0,255).astype(np.uint8)
    return im
