# tone.py : 12편 2쪽 뒤쪽 스님의 주황 가사 → 짙은 자주 (다각형 안만)
import cv2,numpy as np
def tone(p,poly,out,mul):
    f=f'out/{p}.jpg';i=cv2.imread(f);M=np.zeros(i.shape[:2],np.uint8)
    cv2.fillPoly(M,[np.int32(poly)],255)
    for q in out:cv2.fillPoly(M,[np.int32(q)],0)
    h=cv2.cvtColor(i,cv2.COLOR_BGR2HSV);M[((h[...,0]>20)&(h[...,0]<160))|(h[...,1]<125)]=0
    M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    m=cv2.GaussianBlur(M,(0,0),1.2).astype(np.float32)[...,None]/255
    g=i.astype(np.float32).mean(2,keepdims=True);o=g*np.float32(mul)
    cv2.imwrite(f,np.clip(o*m+i*(1-m),0,255).astype(np.uint8),[1,95])
P=lambda L:[(2150+x/1.6,820+y/1.6) for x,y in L]
tone('12-02',P([(216,192),(262,182),(300,170),(318,172),(318,245),(298,300),(292,380),(318,440),(318,662),(247,655),(250,300),(247,230)]),[P([(244,262),(262,262),(292,285),(296,306),(270,310),(244,296)])],[.75,.66,1.45])
