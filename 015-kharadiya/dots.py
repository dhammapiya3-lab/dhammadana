# 부처님 이마 점 지우기 (종합지침 4장 5항) — 점 둘레 짙은 덩어리만 골라 5px 넓혀 INPAINT_NS
import cv2,numpy as np
def dot(im,x,y,r=22):
    reg=im[y-r:y+r,x-r:x+r]; g=cv2.cvtColor(reg,cv2.COLOR_BGR2GRAY).astype(int)
    med=np.median(g); m=(g<med-35).astype(np.uint8)
    n,lab,st,cen=cv2.connectedComponentsWithStats(m)
    if n<2: return None
    d=[(np.hypot(cen[i][0]-r,cen[i][1]-r),i) for i in range(1,n) if st[i][4]<300]
    if not d: return None
    _,i=min(d); mm=(lab==i).astype(np.uint8)
    mm=cv2.morphologyEx(mm,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    cs,_=cv2.findContours(mm,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(mm,cs,-1,1,-1)
    mm=cv2.dilate(mm,np.ones((11,11),np.uint8))
    full=np.zeros(im.shape[:2],np.uint8); full[y-r:y+r,x-r:x+r]=mm*255
    im[:]=cv2.inpaint(im,full,5,cv2.INPAINT_NS); return int(st[i][4])
