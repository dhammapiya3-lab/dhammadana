# 디빠 마 11편 10쪽: 꽃 띠 사이 휜 영어 세 줄을 지운 조각(render.py 'patch' 상자용). 큰 원본에서 만듦
import cv2,numpy as np,glob
im=cv2.imread(glob.glob('/home/claude/sb/cache/orig/Dipa-Ma/images/11-*-10-Original.jpg')[0]); el=lambda d:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d))
P=[(95,300),(200,275),(325,270),(335,180),(460,178),(560,200),(620,225),(690,250),(780,290),(850,302),(950,300),(1050,300),(1115,272),(1170,235),(1230,225),(1262,290),(1340,245),(1385,222),(1425,212),(1450,160),(1472,45),(1506,45),(1500,110),(1482,180),(1440,275),(1400,322),(1350,366),(1300,405),(1240,455),(1180,480),(1080,510),(960,520),(860,512),(780,492),(700,474),(610,440),(540,416),(490,404),(400,385),(270,382),(160,392),(110,407),(45,427),(38,390)]
pm=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(pm,[np.array(P)+[840,560]],1); g=im.mean(2)
m=cv2.dilate(((g<188)&(pm>0)).astype(np.uint8),el(13))&cv2.dilate(pm,el(3)); o=cv2.inpaint(im,m*255,5,cv2.INPAINT_TELEA)
t=im[1100:1220,300+600:300+900].astype(np.float32); t=t-cv2.GaussianBlur(t,(0,0),10); print('결',t.std()); t=np.vstack([t,t[::-1]]); t=np.hstack([t,t[:,::-1]]); H,W=g.shape; t=np.tile(t,(H//t.shape[0]+1,W//t.shape[1]+1,1))[:H,:W]
w=cv2.GaussianBlur(m.astype(np.float32),(5,5),0)[...,None]; r=np.clip(im*(1-w)+(cv2.GaussianBlur(o,(0,0),2)+t.clip(-25,25)*.8)*w,0,255).astype(np.uint8)
k=im.shape[1]/800; x0,y0,x1,y1=[round(v*k) for v in (258,176,722,334)]; cv2.imwrite('/home/claude/sb/fix/Dipa-Ma/patch/11-10.png',r[y0:y1,x0:x1]); cv2.imwrite('/tmp/a.png',r[y0:y1,x0:x1])
