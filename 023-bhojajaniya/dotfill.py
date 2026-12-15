# 이마 점을 둘레 살색 중간값으로 메움(작은 얼굴용, 종합지침 4장 5항)
import cv2,numpy as np
def fill(im,x,y,r=11):
    Y,X=np.ogrid[:im.shape[0],:im.shape[1]];d=np.hypot(X-x,Y-y)
    ring=im[(d>r+3)&(d<r+9)];col=np.median(ring,axis=0)
    m=np.clip((r+3-d)/4,0,1)[...,None]
    im[:]=(im*(1-m)+col*m).astype(np.uint8)
