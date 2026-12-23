# 디빠 마 10편 3쪽: 휜 리본 위 영어를 지운 조각(render.py 'patch' 상자용). 큰 원본에서 만듦
import cv2,numpy as np,glob
im=cv2.imread(glob.glob('/home/claude/sb/cache/orig/Dipa-Ma/images/10-*-03-Original.jpg')[0]); el=lambda d:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d))
P=[(80,195),(150,205),(200,235),(290,245),(400,225),(500,175),(600,118),(700,102),(800,105),(900,125),(1000,160),(1100,170),(1230,150),(1295,138),(1295,240),(1200,255),(1080,255),(980,238),(860,195),(760,185),(700,205),(600,225),(520,275),(420,310),(330,335),(200,325),(80,285)]
pm=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(pm,[np.array(P)+[1050,150]],1); g=im.mean(2)
m=cv2.dilate(((g<178)&(pm>0)).astype(np.uint8),el(15)); m&=cv2.dilate(pm,el(9)); o=cv2.inpaint(im,m*255,5,cv2.INPAINT_TELEA)
t=im[395:440,2020:2180].astype(np.float32) if 0 else im[300:338,2120:2280].astype(np.float32); t=t-cv2.GaussianBlur(t,(0,0),10); t=np.vstack([t,t[::-1]]); t=np.hstack([t,t[:,::-1]]); H,W=g.shape; t=np.tile(t,(H//t.shape[0]+1,W//t.shape[1]+1,1))[:H,:W]
t*=0 if t.std()>14 else 1; print('결',t.std())
w=cv2.GaussianBlur(m.astype(np.float32),(5,5),0)[...,None]; r=np.clip(im*(1-w)+(cv2.GaussianBlur(o,(0,0),2)+t*.8)*w,0,255).astype(np.uint8)
k=im.shape[1]/800; x0,y0,x1,y1=[round(v*k) for v in (336,72,716,158)]; cv2.imwrite('/home/claude/sb/fix/Dipa-Ma/patch/10-03.png',r[y0:y1,x0:x1])
