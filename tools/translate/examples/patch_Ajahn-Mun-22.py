# 아잔 만 22편 3쪽 오른쪽 아래 'sangho'(초록 띠에 닿음) 지운 조각 — 큰 원본 cache/orig 에서 글자 둘레 다각형 안의 검은 획만 메움
import cv2,numpy as np
im=cv2.imread('/home/claude/sb/cache/orig/Ajahn-Mun/images/22-Powerful-Magic-03-Original.jpg'); K=2645/800
r=[462,206,526,304]; x0,y0,x1,y1=[int(round(v*K)) for v in r]; c=im[y0:y1,x0:x1].copy()
P=np.array([(465,299),(465,274),(478,250),(488,224),(502,212),(513,216),(514,240),(513,262),(504,270),(494,278),(481,297)],float)
pm=np.zeros(c.shape[:2],np.uint8); cv2.fillPoly(pm,[((P-[r[0],r[1]])*K).astype(int)],1)
g=c.max(2); m=((g<170)&(pm>0)).astype(np.uint8); m=cv2.dilate(m,np.ones((7,7),np.uint8))&pm
bg=np.median(c[(pm>0)&(m==0)],0); w=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)[...,None]
n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,5,g.shape).astype(np.float32),(0,0),1)[...,None]
o=np.clip(c*(1-w)+(bg+n)*w,0,255).astype(np.uint8)
cv2.imwrite('/home/claude/sb/fix/Ajahn-Mun/patch/22-03.png',o); cv2.imwrite('/tmp/x/p22.jpg',np.hstack([c,cv2.cvtColor(pm*255,cv2.COLOR_GRAY2BGR)//2+c//2,o]))
