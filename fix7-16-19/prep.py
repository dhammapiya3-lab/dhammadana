import cv2,json
S='/home/claude/src/new/New-Jataka/018-Matakabhatta/03.jpg'
# 이름: (원본, x0,y0,너비) 16:9
C={'A1616':('raw/016_13.jpg',0,0,2720),'B1637':('raw/016_37.jpg',1140,640,1500),'C1824':('raw/018_24.jpg',680,270,1420),
'D1608':('raw/016_08.jpg',1500,820,1100),'D1608b':('raw/016_08.jpg',330,820,900),'E1606':('raw/016_06.jpg',560,560,1700),
'F1823':('raw/018_23.jpg',850,470,1000),'G1814':('raw/018_14.jpg',1200,380,900),'H1809':('raw/018_09.jpg',1560,300,1050),'H1817':('raw/018_17.jpg',1850,380,640),
'I1905':('raw/019_05.jpg',560,560,1400),'J1803':(S,1020,430,700),'K1805':('raw/018_05.jpg',1180,880,1080),'K1805b':('raw/018_05.jpg',1900,1000,900),
'L1703':('raw/017_03.jpg',200,900,1040),'L1704':('raw/017_04.jpg',1700,900,1000),'M1706':('raw/017_06.jpg',1300,1000,900),'M1717':('raw/017_17.jpg',1720,900,1000)}
B={}
for k,(f,x,y,w) in C.items():
  I=cv2.imread(f);H,W=I.shape[:2];h=round(w*9/16)
  if w==W: h=H
  x=min(x,W-w);y=min(y,H-h);B[k]=(f,x,y,w,h)
  cv2.imwrite(f'up/{k}.jpg',cv2.resize(I[y:y+h,x:x+w],(1920,1080),interpolation=cv2.INTER_CUBIC),[1,93])
json.dump(B,open('box.json','w'));print(B)
import numpy as np,glob
t=[]
for k in C:
  o=cv2.resize(cv2.imread(f'up/{k}.jpg'),(640,360),interpolation=3);cv2.putText(o,k,(8,34),0,1.1,(0,0,255),3);t.append(o)
cv2.imwrite('ups.jpg',np.vstack([np.hstack(t[i:i+3]) for i in range(0,18,3)]))
