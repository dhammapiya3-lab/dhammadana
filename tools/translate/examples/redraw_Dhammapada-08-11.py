# 8.11편 2~6쪽: 제미나이 원본 → 별 표식 지움 → (4쪽) 왼팔 조각 붙임 → 2645×1488
import sys,cv2,numpy as np,json,os; sys.path.insert(0,'/home/claude/mr/tools'); import dewm_nb3 as d
OUT='/home/claude/sb/fix/Dhammapada/images'; os.makedirs('t',exist_ok=True)
J=json.load(open('/home/claude/sb/data/ocr/Dhammapada/08-11.json'))
def ghost(a):  # 앞 그림에서 따라 그린 별까지: 둘레 무늬를 옮겨 와 메움
    H,W=a.shape[:2]; y0,x0=H-420,W-460; c=a[y0:,x0:].copy(); h,w=c.shape[:2]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    m=((np.abs(xx-(w-112))/62)**.75+(np.abs(yy-(h-113))/62)**.75<=1).astype(np.uint8)
    lab=cv2.cvtColor(c,cv2.COLOR_BGR2Lab); q=np.zeros_like(lab); cv2.setRNGSeed(5); cv2.xphoto.inpaint(lab,(1-m)*255,q,cv2.xphoto.INPAINT_SHIFTMAP); q=cv2.cvtColor(q,cv2.COLOR_Lab2BGR)
    w_=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5)))*1.,(0,0),2)[...,None]; a[y0:,x0:]=(c*(1-w_)+q*w_).astype(np.uint8); return a
for n,f in((2,'r2'),(3,'r3'),(4,'r4'),(5,'r5'),(6,'p6')):
    a=cv2.imread(f'a/{f}.jpg')
    if n==4:
        s=cv2.resize(cv2.imread('a/s4.jpg'),(1280,720),interpolation=cv2.INTER_AREA); m=np.zeros((720,1280),np.float32); m[14:690,548:742]=1; m=cv2.GaussianBlur(m,(0,0),5)[...,None]
        r=a[540:1260,1380:2660]; 
        a[540:1260,1380:2660]=(r*(1-m)+s*m).astype(np.uint8)
    a,_=d.fix(a)
    if n in(3,4,5): a=ghost(a)
    if n==2: a=ghost(a) if 0 else a
    cv2.imwrite(f't/{n}.png',a); cv2.imwrite(f'{OUT}/'+os.path.basename(J[n-1]['img']),cv2.resize(a,(2645,1488),interpolation=cv2.INTER_AREA),[1,95])
