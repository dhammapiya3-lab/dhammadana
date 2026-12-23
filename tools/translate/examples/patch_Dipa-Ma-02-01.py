# 디빠 마 02편 1쪽: 벽 모서리 선 위에 쓰인 영어를 지운 조각(render.py 'patch' 상자용). 큰 원본에서 남색 글자만 골라 메움
import cv2,numpy as np
from PIL import Image
im=np.array(Image.open('/home/claude/sb/cache/orig/Dipa-Ma/images/02-Awakening-01-Original.jpg').convert('RGB')); k=im.shape[1]/800
r=(72,72,492,332); x0,y0,x1,y1=[round(v*k) for v in r]; b=im[y0:y1,x0:x1].copy(); a=b.astype(int)
L=a.sum(2)/3; el=lambda d:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d))
rows=[(74,80,476,112),(74,132,396,162),(74,161,442,190),(74,190,430,220),(74,218,444,248),(74,247,218,276),(74,276,279,306),(74,304,228,331)]  # 글줄 네모(800px)
R=np.zeros(L.shape,np.uint8)
for q in rows: R[int(q[1]*k)-y0:int(q[3]*k)-y0,int(q[0]*k)-x0:int(q[2]*k)-x0]=1
core=((L<115)&(R>0)).astype(np.uint8); m=(cv2.dilate(core,el(25))&(L<170).astype(np.uint8))|cv2.dilate(core,el(13)); m=cv2.dilate(m,el(5))
o=cv2.inpaint(b,m*255,7,cv2.INPAINT_TELEA)
# 바느질 결: 지운 자리에 글 없는 벽의 결을 얹음
H,W=m.shape; tx0,ty0=round(300*k),round(52*k); t=im[ty0:ty0+round(20*k),tx0:tx0+round(180*k)].astype(np.float32); t-=cv2.GaussianBlur(t,(0,0),25)
t=np.vstack([t,t[::-1]]); t=np.hstack([t,t[:,::-1]]); t=np.tile(t,(H//t.shape[0]+1,W//t.shape[1]+1,1))[:H,:W]
w=cv2.GaussianBlur(m.astype(np.float32),(7,7),0)[...,None]; out=b*(1-w)+(cv2.GaussianBlur(o,(0,0),2)+t*0.8)*w
# 글자 뒤로 지나던 벽 모서리 선을 옅게 다시 이음
l=np.zeros((H,W),np.uint8); sh=np.array([200-x0,150-y0])
for pts in ([(371,60),(375,110),(371,240),(372,500),(376,795)],[(376,797),(560,801),(720,800)],[(376,800),(270,895),(165,995)]): cv2.polylines(l,[(np.array(pts)+sh).astype(np.int32)],False,255,4,cv2.LINE_AA)
rng=np.random.default_rng(3); l=cv2.GaussianBlur(l,(0,0),1.2).astype(np.float32)/255*0.62*cv2.GaussianBlur((rng.random((H,W))*1.0).astype(np.float32),(0,0),4)*2*w[...,0]
out=out*(1-l[...,None].clip(0,1))+np.array([78,72,70])*l[...,None].clip(0,1)
Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save('/home/claude/sb/fix/Dipa-Ma/patch/02-01.png'); print(r,out.shape)
