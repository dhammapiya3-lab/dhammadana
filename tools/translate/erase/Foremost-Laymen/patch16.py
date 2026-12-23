import sys; sys.path.insert(0,'/home/claude/sb/pipeline')
import cv2,numpy as np,os
from render import render
z=2645/800; src=[556,316,763,411.5]; tgt=[529,307,763,412.5]; bw=24
im=cv2.cvtColor(np.asarray(render('c16.jpg',[{'rect':[571,330,748,398],'ko':' ','wipe':[[574,333,746,395]],'manual':True}]).convert('RGB')),cv2.COLOR_RGB2BGR); o=cv2.imread('c16.jpg')
r=lambda q:[round(v*z) for v in q]; x0,y0,x1,y1=r(src); X0,Y0,X1,Y1=r(tgt); c=im[y0:y1,x0:x1]; W,H=X1-X0,Y1-Y0; m=round(bw*z)
ax=lambda L,N: np.concatenate([np.arange(m),np.linspace(m,L-m-1,N-2*m),np.arange(L-m,L)]).astype(np.float32)
mx,my=np.meshgrid(ax(c.shape[1],W),ax(c.shape[0],H)); p=cv2.remap(c,mx,my,cv2.INTER_LINEAR)
# 판 모양만(둥근 모서리 바깥은 원본 그대로)
S=im[y0-6:y1+6,x0-6:x1+6]; h=cv2.cvtColor(c,cv2.COLOR_BGR2HSV); k=np.zeros(c.shape[:2],np.uint8); g=np.full(c.shape[:2],cv2.GC_PR_FGD,np.uint8); R=int(20*z)
for a,b in ((0,0),(1,0),(0,1),(1,1)):
    yy=slice(0,R) if not b else slice(-R,None); xx=slice(0,R) if not a else slice(-R,None); k[yy,xx]=1
rr=int(13*z); k2=np.zeros(c.shape[:2],np.uint8); hh,ww=k2.shape; i=2
cv2.rectangle(k2,(rr,i),(ww-rr,hh-i),1,-1); cv2.rectangle(k2,(i,rr),(ww-i,hh-rr),1,-1)
for a in (rr,ww-rr):
    for b in (rr,hh-rr): cv2.circle(k2,(a,b),rr-i,1,-1)
M=cv2.GaussianBlur(cv2.remap(k2.astype(np.float32),mx,my,cv2.INTER_LINEAR),(5,5),0)[...,None]
f='fix/Foremost-Laymen/patch/03-Citta-16.jpg'; os.makedirs('/home/claude/sb/'+os.path.dirname(f),exist_ok=True)
cv2.imwrite('/home/claude/sb/'+f,(p*M+o[Y0:Y1,X0:X1]*(1-M)).astype(np.uint8),[1,93]); print(p.shape)
