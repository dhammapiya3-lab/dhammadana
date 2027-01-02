# 8.11편 10·11쪽: 푸른 물감 모서리 위 영어 — 획만 좁게 잡아 둘레 색을 번지게 메움(무늬 옮기기는 덩어리가 져서 쓰지 않음)
import cv2,numpy as np
S=3
for n,(x0,y0,x1,y1) in((10,(40,300,150,412)),(11,(40,300,150,412))):
    a=cv2.imread(f'/home/claude/rev/Dhammapada/08-11/{n:02d}.jpg'); g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
    bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))); m=np.zeros_like(g); m[285:392,54:390]=((bh[285:392,54:390]>24)&(g[285:392,54:390]<115))*255
    m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5))); b=cv2.inpaint(a,m,4,cv2.INPAINT_TELEA).astype(np.float32); k=m>0
    for _ in range(60): t=cv2.blur(b,(3,3)); b[k]=t[k]
    cv2.imwrite(f'/home/claude/sb/fix/Dhammapada/patch/08-11-{n:02d}.png',cv2.resize(b.clip(0,255).astype(np.uint8)[y0:y1,x0:x1],None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC))
# 7쪽: 풀숲에 걸친 영어 글자와 손에 든 것 — 둘레 무늬를 옮겨 와 메움
a=cv2.imread('/home/claude/rev/Dhammapada/08-11/07.jpg'); g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11))); m=np.zeros_like(g)
for y0,y1,xe in((328,352,346),(362,402,416)): m[y0:y1,30:xe]=((bh[y0:y1,30:xe]>28)&(g[y0:y1,30:xe]<100))*255
n,l,s,_=cv2.connectedComponentsWithStats(m)
for i in range(1,n):
    if s[i,4]<8: m[l==i]=0
m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
f=cv2.inpaint(a,m,4,cv2.INPAINT_TELEA).astype(np.float32); kk=m>0   # 글자는 획만 좁게 번지게
for _ in range(12): t_=cv2.blur(f,(3,3)); f[kk]=t_[kk]
a=f.clip(0,255).astype(np.uint8); m[:]=0
cv2.fillPoly(m,[np.array([(466,305),(476,308),(483,308),(482,326),(465,352),(440,348),(446,322)])],255)
q=np.zeros_like(a); lab=cv2.cvtColor(a[240:440,200:560],cv2.COLOR_BGR2Lab); q=np.zeros_like(lab); cv2.setRNGSeed(2); cv2.xphoto.inpaint(lab,255-m[240:440,200:560],q,cv2.xphoto.INPAINT_SHIFTMAP)
b=a.copy(); k=m[240:440,200:560]>0; b[240:440,200:560][k]=cv2.cvtColor(q,cv2.COLOR_Lab2BGR)[k]
cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/08-11-07.png',cv2.resize(b[300:408,290:490],None,fx=3.3,fy=3.3,interpolation=cv2.INTER_CUBIC)); cv2.imwrite('/tmp/x/p7.png',cv2.resize(b[240:440,200:560],None,fx=3,fy=3))
