# 12장: 만화처럼 그려진 입김을 같은 이야기의 모래(16장)로 덮어 지움
import cv2,numpy as np
D='/home/claude/jataka_new/034-maccha/'
def fix(n,im):
    if n!=12: return im
    p=np.array([[326,160],[352,160],[440,205],[520,205],[590,205],[640,240],[640,400],[600,485],[450,488],[400,420],[400,350],[395,300],[335,225],[322,185]],float)/1.6+[850,480]
    p=p.astype(np.int32); x,y,w,h=cv2.boundingRect(p)
    x-=6;y-=6;w+=12;h+=12
    s=cv2.imread(D+'raw/j34_16.jpg')[1010:1010+h,2130:2130+w]
    m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[p-[x,y]],255)
    return cv2.seamlessClone(s,im,m,(x+w//2,y+h//2),cv2.NORMAL_CLONE)
