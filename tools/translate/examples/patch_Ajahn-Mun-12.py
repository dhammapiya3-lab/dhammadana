# 아잔 만 12편 1쪽 지도 이름표 Chiang Mai·Burma — wipe 가 큰 그림에서 못 지워, 글자 자리의 어두운 획만 이름표 바탕색으로 메운 조각
import cv2,numpy as np
im=cv2.imread('/home/claude/sb/cache/orig/Ajahn-Mun/images/12-Disciples-01-Original.jpg'); K=2645/800
for name,r,t in(('12-01a',[296,68,372,103],[302.5,79,364.5,93.2]),('12-01b',[106,138,167,170],[115.5,147,155.5,159.5])):
    x0,y0,x1,y1=[round(v*K) for v in r]; c=im[y0:y1,x0:x1].copy(); g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY)
    p=np.zeros(g.shape,np.uint8); a=[int((v-r[i%2])*K) for i,v in enumerate(t)]; p[a[1]:a[3],a[0]:a[2]]=1
    m=cv2.dilate(((g<200)&(p>0)).astype(np.uint8),np.ones((7,7),np.uint8))&p; bg=np.median(c[(p>0)&(m==0)],0)
    n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,7,g.shape).astype(np.float32),(0,0),1)[...,None]; w=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)[...,None]
    cv2.imwrite(f'/home/claude/sb/fix/Ajahn-Mun/patch/{name}.png',np.clip(c*(1-w)+(bg+n)*w,0,255).astype(np.uint8))
