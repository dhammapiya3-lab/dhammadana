# 1·22장: 옅은 고리 모양 이마 점 지움 / 2장: 귓불의 금빛 귀고리를 살색 귓불로 고침
import cv2,numpy as np
def ring(im,x,y,a,b):
    m=np.zeros(im.shape[:2],np.uint8); cv2.ellipse(m,(x,y),(a,b),0,0,360,255,-1)
    return cv2.inpaint(im,m,4,cv2.INPAINT_NS)
def fix(n,im):
    if n==1: im=ring(im,1112,501,6,7)
    if n==22: im=ring(im,1359,356,8,9)
    if n==2: im=ear(im)
    return im
def ear(im):
    p=im[865:915,1145:1195].copy(); u=cv2.resize(p,(400,400),interpolation=cv2.INTER_CUBIC)
    col=np.array([118,166,214],np.float32)          # 귀 안쪽의 밝은 살색(BGR)
    m=np.zeros((400,400),np.uint8)
    cv2.fillPoly(m,[np.array([[186,100],[206,100],[210,130],[211,225],[203,240],[186,240],[177,225],[176,150],[180,125]],np.int32)],255)
    a=cv2.GaussianBlur(m,(0,0),4).astype(np.float32)[...,None]/255
    t=np.random.default_rng(1).normal(0,4,(400,400,1)).astype(np.float32); t=cv2.GaussianBlur(t,(0,0),3)[...,None]*4
    u=np.clip(u*(1-a)+(col+t)*a,0,255).astype(np.uint8)
    im[865:915,1145:1195]=cv2.resize(u,(50,50),interpolation=cv2.INTER_AREA); return im
