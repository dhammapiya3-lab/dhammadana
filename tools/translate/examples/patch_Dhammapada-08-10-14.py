# 8.10편 14쪽: 연꽃 위 검은 큰 글자를 획만 찾아 메운 조각 (꽃잎 선을 살림)
import cv2,numpy as np
S=3; R=(70,156,744,314)
a=cv2.imread('/home/claude/rev/Dhammapada/08-10/14.jpg'); H,W=a.shape[:2]
g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
m=np.zeros((H,W),np.uint8)
for x0,y0,x1,y1 in [(84,172,732,216),(90,214,724,256),(134,256,676,296)]: m[y0:y1,x0:x1]=g[y0:y1,x0:x1]<150
d=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
def multi(a,d):
    # 라플라스 메우기: 획 둘레 색을 고르게 이어 붙임
    f=cv2.inpaint(a,d,4,cv2.INPAINT_TELEA).astype(np.float32); k=d>0
    for i in range(400):
        b=cv2.blur(f,(3,3)); f[k]=b[k]
    return f
f=multi(a,d)
# 글자에 끊긴 꽃잎·씨방 선을 지운 자리 안에서만 옅게 이어 줌
from scipy.interpolate import splprep,splev
def line(pts,wd,k):
    global f
    t,_=splprep(np.array(pts,float).T,s=0,k=min(3,len(pts)-1)); x,y=splev(np.linspace(0,1,200),t)
    L=np.zeros((H*4,W*4),np.uint8); cv2.polylines(L,[np.stack([np.array(x)*4,np.array(y)*4],1).astype(np.int32)],False,255,int(wd*4),cv2.LINE_AA)
    L=cv2.GaussianBlur(cv2.resize(L,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),.6)
    L=L*cv2.GaussianBlur((d>0).astype(np.float32),(0,0),.8)
    f=f*(1-L[...,None]*(1-np.array(k,np.float32)))
PK=(.80,.80,.91); YL=(.78,.91,.95)
line([(139,180),(146,198),(155,216)],1.5,PK)
line([(170,180),(172,205),(174,232),(179,258),(189,290)],1.4,(.86,.87,.94))
line([(231,177),(243,197),(255,223),(267,246),(275,266),(279,292)],1.5,PK)
line([(289,180),(296,203),(304,223),(313,240)],1.4,(.84,.87,.95))
line([(496,174),(493,186),(491,200)],1.3,(.86,.89,.95))
line([(600,175),(596,192),(585,212),(578,228),(574,246)],1.6,PK)
line([(706,174),(701,193),(692,212),(684,228),(672,250),(660,270),(646,286),(634,299)],1.6,PK)
line([(590,242),(608,246),(624,258),(633,276),(634,298)],1.5,(.86,.86,.94))
line([(562,253),(531,263),(504,276),(480,292)],1.6,(.80,.84,.93))
line([(436,181),(462,190),(480,206),(483,224),(468,243),(440,256),(405,260)],1.5,YL)
line([(372,182),(349,192),(336,210),(340,234),(362,253),(405,260)],1.5,YL)
n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(H,W)).astype(np.float32),(0,0),.8)
w=cv2.GaussianBlur(d.astype(np.float32),(0,0),1)[...,None]
o=f+(n/n.std()*0.8)[...,None]*w
c=np.clip(o,0,255).astype(np.uint8)[R[1]:R[3],R[0]:R[2]]
cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/08-10-14.png',cv2.resize(c,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC))
cv2.imwrite('/tmp/x/08-10/p14.png',cv2.resize(c,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC))
