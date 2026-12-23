# 4.3편 12쪽: 부드럽게 번진 검은 바탕 위 흰 영어를 '열기(opening)'로 지워 번진 가장자리를 그대로 살린 조각 만들기 (render.py 'patch' 상자용)
import cv2,numpy as np
a=cv2.imread('/home/claude/rev/Dhammapada/04-03/12.jpg')
X0,Y0,X1,Y1=40,318,760,446
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
o=cv2.GaussianBlur(cv2.morphologyEx(a,cv2.MORPH_OPEN,el(11)),(0,0),2.5)
d=(cv2.subtract(a,cv2.morphologyEx(a,cv2.MORPH_OPEN,el(11))).max(2)>14).astype(np.uint8)
box=np.zeros_like(d); box[326:440,54:746]=1            # 영어가 있던 자리만
m=cv2.GaussianBlur(cv2.dilate(d*box,el(9)).astype(np.float32),(0,0),1.5)[...,None]
r=np.clip(a*(1-m)+o*m,0,255).astype(np.uint8)
cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/04-03-12.png',r[Y0:Y1,X0:X1])
