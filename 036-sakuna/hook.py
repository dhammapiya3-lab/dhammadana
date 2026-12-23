# 1·13·31장: 턱 뒤로 살짝 보이는 반대쪽 귓불이 흰 귀고리처럼 보여 살색으로 칠함 / 29장: 옅은 이마 점 지움
import cv2,numpy as np
L={1:(864,518,10,[(350,245),(362,262),(362,310),(340,352),(310,365),(285,340)]),
13:(1756,518,10,[(272,230),(340,325),(315,355),(290,350),(272,320),(268,270)]),
31:(1132,569,12.5,[(380,200),(385,280),(340,380),(305,415),(260,405),(330,290)])}
def fix(n,im):
    if n in L:
        x0,y0,s,p=L[n]; r=60; X,Y=x0-6,y0-6
        big=cv2.resize(im[Y:Y+r,X:X+r],(r*8,r*8),interpolation=cv2.INTER_CUBIC).astype(np.float32)
        q=np.array([[(a/s+6)*8,(b/s+6)*8] for a,b in p],np.int32); m=np.zeros((r*8,r*8),np.uint8); cv2.fillPoly(m,[q],255)
        m=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5),np.uint8)),(0,0),2.5).astype(np.float32)[...,None]/255
        col=np.array([110,158,208],np.float32); dark=np.clip(big.mean(2,keepdims=True)/150,0,1)   # 펜 선은 그대로 남김
        big=big*(1-m*dark)+col*m*dark
        im[Y:Y+r,X:X+r]=cv2.resize(big.clip(0,255).astype(np.uint8),(r,r),interpolation=cv2.INTER_AREA)
    if n==29:
        k=np.zeros(im.shape[:2],np.uint8); cv2.circle(k,(963,448),5,255,-1); im=cv2.inpaint(im,k,4,cv2.INPAINT_NS)
    return im
