"""반떼 지 21편 5쪽: 원작 그림의 난민들 다리 위에 남은 푸른 띠를 위아래 그림으로 메운 조각 → fix/Bhante-G/patch/21-05.png (조각 자리 356,210,444,240)"""
import cv2,glob,numpy as np
a=cv2.imread(glob.glob('/home/claude/sb/cache/orig/Bhante-G/images/21-*-05-Original.jpg')[0]); z=a.shape[1]/800
x0,y0,x1,y1=[round(v*z) for v in (356,210,444,240)]
X0,Y0,X1,Y1=[round(v*z) for v in (340,190,460,250)]; k=(X1-X0)/396
u0,u1=round(X0+79*k),round(X0+319*k); v0,v1=round(Y0+90*k),round(Y0+141*k); h=v1-v0
f=a.astype(np.float32); r=np.random.default_rng(3)
t=(np.arange(h)/(h-1))[:,None,None]; t=t*t*(3-2*t)
up=f[v0-h:v0,u0:u1][::-1]; dn=f[v1:v1+h,u0:u1][::-1]      # 위는 거꾸로 비춘 그림, 아래도 거꾸로 비춘 그림을 이어 붙임
q=np.clip((np.arange(u1-u0)-(u1-u0)*.76)/((u1-u0)*.05),0,1)[None,:,None]; t=t*(1-q)+q      # 오른쪽 사람은 손이 겹쳐 보이지 않게 아래 그림만
f[v0:v1,u0:u1]=up*(1-t)+dn*t
m=np.zeros(a.shape[:2],np.float32); m[v0-2:v1+2,u0-2:u1+2]=1; m=cv2.GaussianBlur(m,(0,0),1.2)[...,None]
o=a*(1-m)+f*m; cv2.imwrite('/home/claude/sb/fix/Bhante-G/patch/21-05.png',np.clip(o,0,255).astype(np.uint8)[y0:y1,x0:x1])
