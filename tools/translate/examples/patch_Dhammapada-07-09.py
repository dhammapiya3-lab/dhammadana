# 7.9편 10쪽 맨 아래: 원작에 남아 있던 흐린 영어 한 줄을 위아래 바탕색으로 메운 조각
import cv2,numpy as np
S=3; R=(180,416,620,450)
a=cv2.imread('/home/claude/rev/Dhammapada/07-09/10.jpg').astype(np.float32); o=a.copy()
s=cv2.GaussianBlur(a,(0,0),sigmaX=12,sigmaY=1)
y0,y1=423,446
top=s[419:y0].mean(0); bot=s[y1:449].mean(0)
for y in range(y0,y1+1):
    t=(y-y0)/(y1-y0); o[y]=top*(1-t)+bot*t
n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,a.shape[:2]).astype(np.float32),(0,0),.8); o+=(n/n.std()*.8)[...,None]
w=np.zeros(a.shape[:2],np.float32); w[y0:y1+1,190:611]=1; w=cv2.GaussianBlur(w,(0,0),sigmaX=2.5,sigmaY=1)[...,None]
c=np.clip(a*(1-w)+o*w,0,255).astype(np.uint8)[R[1]:R[3],R[0]:R[2]]
cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/07-09-10.png',cv2.resize(c,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC))
