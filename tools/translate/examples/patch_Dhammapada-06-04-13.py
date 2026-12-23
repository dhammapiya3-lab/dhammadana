# 6.4편 13쪽: 영어가 지나간 금빛 물방울을 되살림 → fix/Dhammapada/patch/06-04-13.png (800px 원본을 4배로 늘려 획만 메우고 가려진 둘레 선을 이음)
import cv2,numpy as np
im=cv2.imread('/home/claude/rev/Dhammapada/06-04/13.jpg'); R=(500,172,572,322); pad=20; K=4
x0,y0,x1,y1=R; c=im[y0-pad:y1+pad,x0-pad:x1+pad]; c=cv2.resize(c,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC)
g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY)
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
bh=cv2.morphologyEx(g,cv2.MORPH_CLOSE,el(41)).astype(int)-g
core=(bh>95).astype(np.uint8); m=(cv2.dilate(core,el(15))>0)
o=cv2.inpaint(c,m.astype(np.uint8)*255,9,cv2.INPAINT_TELEA)
# 메운 자리만 살짝 흐리게
b=cv2.GaussianBlur(o,(0,0),5); a=cv2.GaussianBlur(m.astype(np.float32),(0,0),2)[...,None]; o=o*(1-a)+b*a
np.save('/tmp/x/06-04/o.npy',o); np.save('/tmp/x/06-04/m.npy',m)
X=lambda x:(x-(x0-pad))*K; Y=lambda y:(y-(y0-pad))*K
# 물방울 반쪽 폭 (원본에서 잰 값, y 800px)
hw=np.array([(216,1.5),(222,3),(230,5.6),(238,9),(246,12.6),(252,14.8),(258,16),(264,16.2),(270,14.8),(275,11.5),(278,7.5),(280,0)])
ax=536.4; ys=np.linspace(216,280,200); ws=np.interp(ys,hw[:,0],hw[:,1])
S=16
drop=np.vstack([np.c_[ax-ws,ys],np.c_[ax+ws,ys][::-1]]); P=np.int32([[X(x)*S,Y(y)*S] for x,y in drop])
fill=np.zeros(g.shape,np.uint8); cv2.fillPoly(fill,[P],255,cv2.LINE_AA,4); line=np.zeros(g.shape,np.uint8); cv2.polylines(line,[P],True,255,3,cv2.LINE_AA,4)
yy=np.arange(o.shape[0])/K+(y0-pad); xx=np.arange(o.shape[1])/K+(x0-pad)
# 안쪽은 안쪽 바탕색만, 바깥은 바깥 바탕색만으로 메움
def nb(src):
    f=np.zeros(c.shape,np.float32); need=np.ones(g.shape,np.float32)
    for sg in (4,8,16,32,64):
        w=cv2.GaussianBlur(src,(0,0),sg); v=cv2.GaussianBlur(c.astype(np.float32)*src[...,None],(0,0),sg)/(w[...,None]+1e-6); al=need*np.clip(w/.25,0,1); f+=v*al[...,None]; need-=al
    return f+bgc*need[...,None]
bgc=np.median(c[(~m)&(fill==0)&(g>225)],0); M2=cv2.dilate(m.astype(np.uint8),el(7))>0
fi=cv2.erode(fill,el(13))>0; fo=cv2.dilate(fill,el(13))==0
I=nb((fi&~M2).astype(np.float32)); O=nb((fo&~M2).astype(np.float32)); w=fill[...,None]/255.; w=cv2.GaussianBlur(w,(0,0),1.5)[...,None]
F=I*w+O*(1-w); a=np.minimum(1,cv2.GaussianBlur(M2.astype(np.float32),(0,0),2))[...,None]; o=c*(1-a)+F*a
ml=cv2.GaussianBlur((M2).astype(np.float32),(0,0),2)*(line/255.)*0.55; ml[:Y(250)]=0; ml=ml[...,None]; o=o*(1-ml)+np.array([110,165,200])*ml
o=np.clip(o,0,255).astype(np.uint8); p=o[pad*K:-pad*K,pad*K:-pad*K]; cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/06-04-13.png',p)
cv2.imwrite('/tmp/x/06-04/z.png',np.hstack([c[pad*K:-pad*K,pad*K:-pad*K],p]))
