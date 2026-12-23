import cv2,numpy as np,os
im=cv2.imread('/home/claude/orig/Dhp-a-05-11-Jambuka-02-Original.jpg');K=im.shape[1]/800
R=[352,283,402,324]; x0,y0,x1,y1=[int(round(v*K)) for v in R]
g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); L=np.zeros_like(g)
L[y0:1050,x0:1266]=(g[y0:1050,x0:1266]<95)*255
# 글자 덩이만: his 와 on 의 획
n,l,s,_=cv2.connectedComponentsWithStats(L,connectivity=8); m=np.zeros_like(g)
for i in range(1,n):
    X,Y,W,H,A=s[i]
    if A>20 and 940<Y<1000: m[l==i]=255; print(X,Y,W,H,A)
m[:, 1267:]=0; m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
P=60; c=im[y0-P:y1+P,x0-P:x1+P]; mm=m[y0-P:y1+P,x0-P:x1+P]
if os.path.exists('/tmp/lama/big-lama.pt'):
    import torch
    h,w=c.shape[0]//8*8,c.shape[1]//8*8; c=c[:h,:w]; mm=mm[:h,:w]
    net=torch.jit.load('/tmp/lama/big-lama.pt',map_location='cpu').eval()
    t=torch.from_numpy(c[...,::-1].copy()).permute(2,0,1)[None].float()/255
    with torch.no_grad(): o=net(t,torch.from_numpy(mm)[None,None].gt(0).float())[0].permute(1,2,0).numpy()[...,::-1]*255
else: o=cv2.inpaint(c,mm,7,cv2.INPAINT_TELEA).astype(np.float32)
# 어깨 선: 글자에 가린 윤곽을 이어 그림
S=8; V=np.array([(446,206),(430,222),(408,244),(380,267),(352,291),(333,315),(322,340)],np.float32)/3+np.array([1124-x0,906-y0])
from numpy import interp
tt=np.linspace(0,6,80); k=np.arange(7); Vx=np.polyval(np.polyfit(k,V[:,0],4),tt); Vy=np.polyval(np.polyfit(k,V[:,1],4),tt)
q=np.stack([Vx+P,Vy+P],1); H_,W_=mm.shape
out_=np.zeros((H_,W_),np.uint8); poly=np.vstack([q,[[q[-1,0]-4,q[-1,1]+40],[P-20,q[-1,1]+40],[P-20,P],[q[0,0],P]]]); cv2.fillPoly(out_,[np.round(poly*S).astype(np.int32)//S],255)
o=o.astype(np.float32).copy()
def fill(o,reg,src):
    w=cv2.GaussianBlur(src.astype(np.float32),(0,0),7); f=cv2.GaussianBlur(c.astype(np.float32)*src[...,None],(0,0),7)/(w[...,None]+1e-4); o[reg]=f[reg]
g2=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY); M_=mm>0; D=cv2.dilate(mm,np.ones((7,7)))>0
sel=(~D)&(out_>0)&(g2>225); D2=cv2.dilate(mm,np.ones((15,15)))>0; sel=(~D2)&(out_>0)&(g2>215); med=np.median(c[sel],0); w=cv2.GaussianBlur(sel.astype(np.float32),(0,0),12)[...,None]; b=cv2.GaussianBlur(c.astype(np.float32)*sel[...,None],(0,0),12); fl=(b+med*.02)/(w+.02); o[M_&(out_>0)]=fl[M_&(out_>0)]; fill(o,M_&(out_==0),((~D)&(out_==0)&(g2>90)&(g2<210)).astype(np.float32))
rng=np.random.default_rng(1); o+=cv2.GaussianBlur(rng.normal(0,1,M_.shape).astype(np.float32),(0,0),1.2)[...,None]*2.5*M_[...,None]
ln=np.zeros((H_*4,W_*4),np.uint8); cv2.polylines(ln,[np.round(q*4).astype(np.int32)],False,255,8,cv2.LINE_AA); ln=cv2.resize(ln,(W_,H_),interpolation=cv2.INTER_AREA).astype(np.float32)/255*.7
o=np.where(M_[...,None],o*(1-ln[...,None])+np.array([45,60,85],np.float32)*ln[...,None],o)
a=cv2.GaussianBlur((mm>0).astype(np.float32),(0,0),1.5)[...,None]
o=np.clip(c*(1-a)+o*a,0,255).astype(np.uint8)
p=o[P:P+y1-y0,P:P+x1-x0]; os.makedirs('/home/claude/sb/fix/Dhammapada/patch',exist_ok=True)
cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/05-11-02.png',p)
cv2.imwrite('t/p.png',cv2.resize(np.hstack([im[y0:y1,x0:x1],p]),None,fx=3,fy=3))
