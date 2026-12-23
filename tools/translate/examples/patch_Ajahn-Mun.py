# 아잔 만 09편 10쪽 담 위 'Fear', 12편 9쪽 빛줄기 위 'etched into his heart' 지운 조각 만들기 (render.py 'patch' 상자용)
import cv2,numpy as np
R='/home/claude/rev/Ajahn-Mun/'; O='/home/claude/sb/fix/Ajahn-Mun/patch/'; S=3
def go(f,r,poly,sel,out,dil,ks):
    x0,y0,x1,y1=r; im=cv2.imread(R+f)[y0:y1,x0:x1]; b=cv2.resize(im,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
    m=np.zeros(b.shape[:2],np.uint8); pm=m.copy(); cv2.fillPoly(pm,[((np.array(poly)-[x0,y0])*S).astype(int)],1)
    m=(sel(b)&(pm>0)).astype(np.uint8); m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(dil,dil)))
    o=cv2.inpaint(b,m*255,9,cv2.INPAINT_TELEA); g=ks(o); w=cv2.GaussianBlur(m.astype(np.float32),(5,5),0)[...,None]
    if out[:2]=='12':
        l=np.zeros_like(m); cv2.polylines(l,[np.array([[80,29],[62,41],[38,56],[8,79]])],False,1,7,cv2.LINE_AA); l=cv2.GaussianBlur(l.astype(np.float32),(3,3),0)[...,None]; g=g*(1-l)+np.array([30,24,22])*l
    n=np.random.default_rng(1).normal(0,2.5,b.shape[:2])[...,None]; n=cv2.GaussianBlur(n,(3,3),0)[...,None]
    cv2.imwrite(O+out,np.clip(b*(1-w)+(g+n)*w,0,255).astype(np.uint8)); cv2.imwrite('/tmp/x/'+out,np.vstack([b,cv2.cvtColor(m*255,cv2.COLOR_GRAY2BGR),cv2.imread(O+out)]))
gray=lambda b:cv2.cvtColor(b,cv2.COLOR_BGR2GRAY).astype(int)
def dark(b):
    g=gray(b).astype(np.uint8); return cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))>16
go('09-Mind-Reading/10.jpg',(98,154,180,244),[(100,196),(126,184),(172,162),(178,172),(172,196),(146,218),(118,242),(104,242)],dark,'09-10.png',7,lambda o:cv2.GaussianBlur(o,(5,31),0))
def gold(b):
    h=cv2.cvtColor(b,cv2.COLOR_BGR2HSV).astype(int); g=gray(b).astype(np.uint8); return cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))>14
go('12-Disciples/09.jpg',(210,236,340,302),[(216,242),(222,241),(332,287),(328,297),(214,259)],gold,'12-09.png',7,lambda o:cv2.GaussianBlur(o,(9,9),0))
