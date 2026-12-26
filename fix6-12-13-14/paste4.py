import cv2,numpy as np,align
from paste2 import put,save
for g,k,b,boxes in (('W1202C','012_02',(2080,440,2640,755),[(2370,470,2625,740)]),('N1205C','012_05',(1760,560,2560,1010),[(1775,600,2060,830),(2355,680,2540,900)])):
    base=f'new/{k}.png'; I=cv2.imread(base); x0,y0,x1,y1=b
    w,h=x1-x0,y1-y0; big=cv2.resize(I[y0:y1,x0:x1],(1920,1080),interpolation=cv2.INTER_LANCZOS4); cv2.imwrite('raw/_t.jpg',big,[1,97])
    G=cv2.imread(f'gem/{g}.jpg'); print(G.shape); cv2.imwrite('gem/_g.jpg',cv2.resize(G,(1920,1080),interpolation=3),[1,97])
    _,W=align.warp('_g','_t'); F=I.copy(); F[y0:y1,x0:x1]=cv2.resize(W,(w,h),interpolation=3)
    cv2.imwrite(f'new/{k}_before4.png',I); save(k,put(k,boxes,base,F,7))
