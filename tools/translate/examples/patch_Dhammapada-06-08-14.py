# 6.8편 14쪽: 연꽃 줄기 위에 겹친 영어 'vate' 를 큰 원본에서 획만 메움 → fix/Dhammapada/patch/06-08-14.png
import cv2,numpy as np
im=cv2.imread('/home/claude/orig/Dhp-a-06-08-500-Bhikkhus-14-Original.jpg'); K=im.shape[1]/800
R=(368,196,422,238); x0,y0,x1,y1=[round(v*K) for v in R]; pad=60
c=im[y0-pad:y1+pad,x0-pad:x1+pad].copy(); g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype(int); sat=c.max(2).astype(int)-c.min(2)
hsv=cv2.cvtColor(c,cv2.COLOR_BGR2HSV)
# 글자: 어둡고 색이 거의 없음(회색). 줄기 둘레는 빼고 바탕 위 글자만 INPAINT, 줄기는 위·아래 깨끗한 줄기를 기울기대로 이어 붙임
YA,YB=103,182; cx=lambda y:168-(y-105)*0.112; HW=21
H,W=g.shape; yy,xx=np.mgrid[0:H,0:W]; band=np.abs(xx-cx(yy))<=HW
m=((g<165)&(sat<60)&~(np.abs(xx-cx(yy))<=HW-5)).astype(np.uint8); m[:YA-15]=0; m[YB:]=0
m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
keep=band&((yy<YA)|(yy>YB)); m[keep]=0
mb=m.copy(); mb[(np.abs(xx-cx(yy))<=HW+3)&(yy>=YA)&(yy<=YB)]=1
o=cv2.inpaint(c,mb*255,7,cv2.INPAINT_TELEA)
src=c.astype(np.float32).copy()
def row(y,yt):   # y 줄을 yt 줄 자리로 기울기만큼 옮겨 읽음
    return cv2.remap(src,(np.arange(W,dtype=np.float32)+cx(y)-cx(yt))[None].astype(np.float32),np.full((1,W),y,np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[0]
q=o.astype(np.float32).copy()
for y in range(YA,YB+1):
    t=(y-YA)/(YB-YA); t=t*t*(3-2*t); r1=YA-1-(12-abs((y-YA)%24-12)); r2=YB+1+(12-abs((YB-y)%24-12))
    f=(1-t)*row(r1,y)+t*row(r2,y); al=np.clip((HW-np.abs(np.arange(W)-cx(y)))/4,0,1)[:,None]; q[y]=q[y]*(1-al)+f*al
o=np.clip(q,0,255).astype(np.uint8); m=m*(~band)
n=np.random.default_rng(1).normal(0,3,c.shape[:2]).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),1.2)*2
o=np.where(m[...,None]>0,np.clip(o+n[...,None],0,255),o).astype(np.uint8)
v=c.copy(); v[m>0]=(0,0,255)
cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/06-08-14.png',o[pad:-pad,pad:-pad]); cv2.imwrite('/tmp/x/06-08/p14.png',cv2.resize(np.hstack([c,v,o]),None,fx=1.7,fy=1.7))
