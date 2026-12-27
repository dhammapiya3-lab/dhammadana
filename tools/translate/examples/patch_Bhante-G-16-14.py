"""반떼 지 16편 14쪽: 깎은 머리 뒤로 날리는 머리카락 같은 자락을 하늘빛으로 메움 (2026-12-28, 운영자 원칙 '이상한 그림은 모두 고침')"""
import cv2,numpy as np
S='/home/claude/sb/cache/orig/Bhante-G/images/16-Malaysia-14-Original.jpg'; R=(200,210,276,250)
a=cv2.imread(S); z=a.shape[1]/800; c=lambda v:round(v*z)
m=np.zeros(a.shape[:2],np.uint8)
# 머리 뒤통수 선(x≈258)은 남기고 자락만. 좌표는 800px
cv2.fillPoly(m,[np.array([(214,236),(214,248),(222,247),(236,243),(248,245.5),(257.3,241.5),(256.8,236),(257.6,229),(250,233),(240,234),(228,231)])[:,None,:].__mul__(z).round().astype(np.int32)],255)
hd=np.zeros_like(m); cv2.ellipse(hd,(c(269),c(236)),(c(14),c(18)),0,0,360,255,-1); cv2.rectangle(hd,(c(258),c(236)),(c(290),c(262)),255,-1)   # 머리·목 색이 번져 나오지 않게 함께 가린 뒤 자락만 씀
t=cv2.inpaint(a,cv2.dilate(cv2.bitwise_or(m,hd),np.ones((5,5),np.uint8)),5,cv2.INPAINT_TELEA); b=a.copy(); b[m>0]=t[m>0]
# 종이결: 바로 위 하늘의 잔무늬를 얹음
h=c(26); ys,xs=np.where(m>0); src=a[ys-h,xs].astype(np.float32)-cv2.GaussianBlur(a,(0,0),6)[ys-h,xs]; b[ys,xs]=np.clip(b[ys,xs]+src*.8,0,255)
cv2.imwrite('/home/claude/sb/fix/Bhante-G/patch/16-14.png',b[c(R[1]):c(R[3]),c(R[0]):c(R[2])])
