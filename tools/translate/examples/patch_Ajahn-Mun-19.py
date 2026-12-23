# 아잔 만 19편 5쪽 둥근 초록 띠 위 UPEKKHĀ·MUDITĀ·KARUṆĀ 지운 조각 — 큰 원본을 극좌표로 펴서 띠 방향으로만 메움
import cv2,numpy as np,sys
im=cv2.imread(sys.argv[1]); K=2645/800; c=(1923.85,865.56); N=1440; Rm=620
pol=cv2.warpPolar(im,(Rm,N),c,Rm,cv2.WARP_POLAR_LINEAR).astype(np.float32); m=np.zeros((N,Rm),np.float32); rng=np.random.default_rng(1)
# rotate90 그림의 열 x → 각 1259-x, 행 y → 반지름 619... (900..1259, 왼쪽이 큰 각이 아니라 작은 각)
def band(a0,a1,r0,r1):
    A=pol[a0-14:a0,r0:r1].mean(0); B=pol[a1:a1+14,r0:r1].mean(0); t=np.linspace(0,1,a1-a0)[:,None,None]
    n=cv2.GaussianBlur(rng.normal(0,9,(a1-a0,r1-r0)).astype(np.float32),(0,0),1.3)[...,None]
    pol[a0:a1,r0:r1]=A*(1-t)+B*t+n; m[a0:a1,r0:r1]=1
band(900+108,900+256,620-184,620-116)
band(900+106,900+256,620-262,620-196)
band(900+92,900+272,620-341,620-274)
back=cv2.warpPolar(np.clip(pol,0,255).astype(np.uint8),(im.shape[1],im.shape[0]),c,Rm,cv2.WARP_POLAR_LINEAR|cv2.WARP_INVERSE_MAP)
M=cv2.warpPolar(m,(im.shape[1],im.shape[0]),c,Rm,cv2.WARP_POLAR_LINEAR|cv2.WARP_INVERSE_MAP); M=cv2.GaussianBlur(M,(0,0),1.5)[...,None]
o=np.clip(im*(1-M)+back*M,0,255).astype(np.uint8); r=[524,106,640,212]
x0,y0,x1,y1=[int(round(v*K)) for v in r]
# METTĀ: 다각형 안의 어두운 획만 메움
P=np.array([(553,197),(560,188),(572,183),(584,182),(598,184),(613,189),(613,207),(603,207),(598,200),(584,200),(570,200),(562,206),(554,206)],float)
pm=np.zeros(im.shape[:2],np.uint8); cv2.fillPoly(pm,[(P*K).astype(int)],1); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
q=(((g<150)&(pm>0)).astype(np.uint8)); q=cv2.dilate(q,np.ones((9,9),np.uint8))
Y0,Y1,X0,X1=[int(v*K) for v in(175,215,545,620)]; f=o.copy(); f[Y0:Y1,X0:X1]=cv2.GaussianBlur(cv2.inpaint(o[Y0:Y1,X0:X1],q[Y0:Y1,X0:X1]*255,7,cv2.INPAINT_TELEA),(0,0),2)
w=cv2.GaussianBlur(q.astype(np.float32),(0,0),1.2)[...,None]; o=np.clip(o*(1-w)+f*w,0,255).astype(np.uint8)
cv2.imwrite('/home/claude/sb/fix/Ajahn-Mun/patch/19-05.png',o[y0:y1,x0:x1]); cv2.imwrite('/tmp/x/p19.jpg',np.hstack([im[y0:y1,x0:x1],o[y0:y1,x0:x1]]))
