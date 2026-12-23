import cv2,numpy as np
def fix(n,im):
    if n==8:  # 부처님 귓불이 금귀고리처럼 노랗게 나와 살색으로
        for x0,x1,y0,y1 in ((1300,1313,292,322),(1375,1386,292,322)):
            p=im[y0:y1,x0:x1]; h=cv2.cvtColor(p,cv2.COLOR_BGR2HSV)
            m=((h[...,0]>=16)&(h[...,0]<=32)&(h[...,1]>75)&(h[...,2]>110))
            v=h[...,2].astype(float)/225; q=np.clip(np.array([112,160,215.])*np.minimum(v,1.08)[...,None],0,255); p[m]=q[m].astype(np.uint8)
    return im
