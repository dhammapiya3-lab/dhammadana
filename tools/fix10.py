# 10편 (먼저 comp2.py 로 10-01 03 04 05 06 07 08 11 12 13; 09·10·15쪽은 두 번째 그림 g/b10NN.jpg 를 씀)
import cv2,numpy as np
from comp2 import detail,go,C
for p in ('09','10','15'): go(f'10-{p}',cv2.imread(f'k/10-{p}.jpg'),f'g/b10{p}.jpg',C[f'10-{p}'])
def w(p,g,r,b,s=5,src=None):
    i=cv2.imread(src or f'out/10-{p}.jpg');cv2.imwrite(f'out/10-{p}.jpg',detail(i,g,r,[b],s),[1,95])
w('02','g/d1002.jpg',(1760,680,480,270),[.325,.07,.71,.87],3,'k/10-02.jpg')   # 손 셋 → 합장
w('04','g/d1004.jpg',(560,785,1152,648),[.285,.03,.57,.905])                   # 작은 두 스님 어깨
w('13','g/d1013.jpg',(850,560,960,540),[.10,.18,.90,.845])                     # 책을 든 손
w('09','g/d1009.jpg',(330,850,996,560),[.355,.02,.595,.955],3)            # 맨 왼쪽 스님 가사(주황 → 자주)
def tone(p,boxes,fn,sig=3):
    i=cv2.imread(f'out/10-{p}.jpg');H,W=i.shape[:2];h=cv2.cvtColor(i,cv2.COLOR_BGR2HSV);M=np.zeros((H,W),np.uint8)
    for x,y,a,b in boxes:M[y:b,x:a]=255
    o,m=fn(i.astype(np.float32),h);m=cv2.GaussianBlur((m&(M>0)).astype(np.float32),(0,0),1.5)[...,None]
    cv2.imwrite(f'out/10-{p}.jpg',np.clip(o*m+i*(1-m),0,255).astype(np.uint8),[1,95])
# 10쪽: 오른쪽 가사의 녹빛을 짙은 자주로
def rust(i,h):
    m=((h[...,0]<=8)|(h[...,0]>=172))&(h[...,1]>140)&(h[...,2]<175)
    o=i*np.float32([1.0,.80,.90]);return o,m
tone('10',[(1330,1040,2540,1372)],rust)
# 11쪽: 문 안쪽의 흐린 스님(캄보디아) — 연보라 → 흐린 주황
def och(i,h):
    m=((h[...,0]<=9)|(h[...,0]>=165))&(h[...,1]>40)&(h[...,2]>50)
    g=i.mean(2,keepdims=True);return g*np.float32([.55,.92,1.42]),m
tone('11',[(655,1095,790,1290),(1890,1090,2010,1290)],och)
# 9쪽: 건물 간판의 뜻 없는 글자 지움
i=cv2.imread('out/10-09.jpg');y,b,x,a=918,955,1965,2085;r=i[y:b,x:a];g=cv2.cvtColor(r,6);m=(g>cv2.medianBlur(g,31)+6).astype(np.uint8)
i[y:b,x:a]=cv2.inpaint(r,cv2.dilate(m,np.ones((3,3),np.uint8)),4,cv2.INPAINT_TELEA);cv2.imwrite('out/10-09.jpg',i,[1,95])
