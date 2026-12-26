"""5편 2쪽 신문의 기운 영어 제목을 지운 조각 → fix/Bhante-G/patch/05-02.png (patch_rect 는 800px)"""
import cv2,numpy as np,os
SB='/home/claude/sb'; im=cv2.imread(f'{SB}/cache/orig/Bhante-G/images/05-Monks-School-02-Original.jpg'); k=im.shape[1]/800
f=lambda p:((530+p[0]/7.935)*k,(330+p[1]/7.935)*k)
P=np.array([f(p) for p in((180,402),(186,446),(240,482),(700,322),(722,246),(706,222))],np.int32)
R=[545,350,628,398]; x0,y0,x1,y1=[round(v*k) for v in R]
c=im[y0:y1,x0:x1].copy(); m=np.zeros(c.shape[:2],np.uint8); cv2.fillPoly(m,[P-[x0,y0]],255)
c=cv2.inpaint(c,m,7,cv2.INPAINT_TELEA); n=np.random.default_rng(1).normal(0,3,c.shape[:2]); n=cv2.GaussianBlur(n,(0,0),1)*2
c[m>0]=np.clip(c[m>0]+n[m>0][:,None],0,255).astype(np.uint8)
os.makedirs(f'{SB}/fix/Bhante-G/patch',exist_ok=True); cv2.imwrite(f'{SB}/fix/Bhante-G/patch/05-02.png',c)
