# 5.8편 9쪽: 옷 위의 흰·금빛 휜 영어를 큰 원본에서 획만 잡아 LaMa 로 메움 → fix/Dhammapada/patch/05-08-09.png
# /tmp/orig09.jpg = 원작 큰 그림, /tmp/lama/big-lama.pt = github enesmsahin/simple-lama-inpainting v0.1.0
import cv2,numpy as np,torch
im=cv2.imread('/tmp/orig09.jpg'); K=im.shape[1]/800
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
M=np.zeros(im.shape[:2],np.uint8)
def band(p,h):
    m=np.zeros(im.shape[:2],np.uint8); q=[((470+x/6)*K,(100+y/6)*K) for x,y in p]
    cv2.polylines(m,[np.int32(q)],False,255,int(2*h/6*K)); return m>0
low=band([(60,800),(85,850),(105,930),(150,1010),(200,1080),(250,1150),(310,1210),(390,1250),(450,1300),(560,1330),(650,1360),(750,1310),(860,1290),(910,1270),(990,1190),(1060,1130),(1110,1090),(1160,1020),(1195,960),(1225,900)],62)
gold=band([(1260,680),(1250,780),(1235,850),(1215,900)],56)|band([(1110,680),(1080,770),(1060,850),(1040,940)],56)|band([(330,740),(385,860)],56)|band([(950,640),(962,740),(935,830)],40)
g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,el(21)); bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,el(17))
m=((low&(th>22)&(g>150))|(gold&(bh>7))).astype(np.uint8)*255
n,l,s,_=cv2.connectedComponentsWithStats(m,8); m=np.where(np.isin(l,[q for q in range(1,n) if s[q,4]>=18]),255,0).astype(np.uint8)
m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,el(7)); glow=low&(cv2.dilate(m,el(41))>0); face=np.zeros_like(glow); face[:round(245*K),:round(506*K)]=True; glow&=~face; m=np.where(glow,cv2.dilate(m,el(37)),cv2.dilate(m,el(11)))  # 옷 위는 글자 둘레 뿌연 빛까지  (왼쪽 병사 얼굴 자리는 획만)
fx0,fy0,fx1,fy1=[round(v*K) for v in (562,178,618,262)]; m[fy0:fy1,fx0:fx1]=0
R=(470,196,712,356)  # 800px 자리
x0,y0,x1,y1=[round(v*K) for v in R]; pad=100; X0,Y0,X1,Y1=x0-pad,y0-pad,x1+pad,y1+pad
c=im[Y0:Y1,X0:X1]; mm=m[Y0:Y1,X0:X1]; h,w=(c.shape[0]//8)*8,(c.shape[1]//8)*8; c=c[:h,:w]; mm=mm[:h,:w]
net=torch.jit.load('/tmp/lama/big-lama.pt',map_location='cpu').eval()
F=.5; hs,ws=int(h*F)//8*8,int(w*F)//8*8; cs=cv2.resize(c,(ws,hs),interpolation=cv2.INTER_AREA); ms=cv2.resize(mm,(ws,hs),interpolation=cv2.INTER_NEAREST)
t=torch.from_numpy(cs[...,::-1].copy()).permute(2,0,1)[None].float()/255; k=(torch.from_numpy(ms)[None,None]>0).float()
with torch.no_grad(): o=net(t,k)[0].permute(1,2,0).numpy()[...,::-1]*255
o=cv2.resize(o.astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
a=cv2.GaussianBlur((mm>0).astype(np.float32),(0,0),2.5)[...,None]; o=np.clip(c*(1-a)+o*a,0,255).astype(np.uint8)
p=o[y0-Y0:y1-Y0,x0-X0:x1-X0]; cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/05-08-09.png',p)
v=im[y0:y1,x0:x1].copy(); v[m[y0:y1,x0:x1]>0]=(255,0,0); cv2.imwrite('/tmp/v.png',np.vstack([v,p]))
