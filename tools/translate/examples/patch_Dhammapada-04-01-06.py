# 4.1편 6쪽 연꽃 위 영어를 글자 모양대로만 지워 fix/Dhammapada/patch/04-01-06.png 만들기 (render.py 'patch' 상자용)
import cv2,numpy as np
im=cv2.imread('/home/claude/rev/Dhammapada/04-01/06.jpg')
S=3; big=cv2.resize(im,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC); g=cv2.cvtColor(big,cv2.COLOR_BGR2GRAY).astype(int)
segL=[(60,284,225,320),(562,284,740,320),(60,321,235,360),(370,321,740,360),(64,358,736,396),(256,393,544,430)]
segD=[(222,284,565,320),(230,322,374,358)]
def el(n): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
g8=g.astype(np.uint8)
# 글자 속 = 밝은 크림색 가는 획, 테두리 = 가는 어두운 선
th=cv2.morphologyEx(g8,cv2.MORPH_TOPHAT,el(15)); bh=cv2.morphologyEx(g8,cv2.MORPH_BLACKHAT,el(9))
m=np.zeros_like(g8)
for r in segL:
    x0,y0,x1,y1=[v*S for v in r]; s=slice(y0,y1),slice(x0,x1)
    m[s]=np.where(((th[s]>38)&(g8[s]>165))|(bh[s]>30),255,0)
n,l,s_,_=cv2.connectedComponentsWithStats(m,8)
ok=np.isin(l,[q for q in range(1,n) if s_[q,4]>=60]); m=np.where(ok,255,0).astype(np.uint8)
m=cv2.dilate(m,el(7))
for r in segD:
    x0,y0,x1,y1=[v*S for v in r]; s=slice(y0,y1),slice(x0,x1); d=cv2.dilate(((g8[s]<120)&(cv2.morphologyEx(g8,cv2.MORPH_BLACKHAT,el(25))[s]>45)).astype(np.uint8)*255,el(11)); m[s]=np.maximum(m[s],d)
m0=m.copy(); m=cv2.dilate(m0,el(9)); mo=cv2.dilate(m0,el(27))
o=cv2.inpaint(big,m,9,cv2.INPAINT_TELEA); o2=cv2.GaussianBlur(o,(9,9),0); w=cv2.GaussianBlur((m>0).astype(np.float32),(9,9),0)[...,None]; o=o*(1-w)+o2*w
# 바깥 쪽(꽃 아닌 물감 바탕)은 넓게 흐려 고르게
m=mo
v=(m==0).astype(np.float32); k=(121,121)
num=cv2.GaussianBlur(big.astype(np.float32)*v[...,None],k,0); den=cv2.GaussianBlur(v,k,0)[...,None]; sm=num/np.maximum(den,1e-3)
fl=np.zeros(g8.shape,np.float32); cv2.fillPoly(fl,[np.array([[268,340],[300,285],[345,262],[420,250],[505,268],[508,300],[500,350],[500,392],[470,415],[440,450],[330,450],[335,415],[290,385]])*S],1); fl=cv2.GaussianBlur(fl,(41,41),0)[...,None]
mm=cv2.GaussianBlur((m>0).astype(np.float32),(15,15),0)[...,None]; mm=np.maximum(mm,(m>0)[...,None])
bgd=big*(1-mm)+sm*mm
# 옆 바탕: 글자 띠 전체를 넓게 흐려 네모 자국 없앰 + 종이 결
r=np.zeros(g8.shape,np.float32); r[290*S:424*S,66*S:734*S]=1; r=cv2.GaussianBlur(r,(0,0),7*S)[...,None]
soft=cv2.GaussianBlur(cv2.resize(bgd.astype(np.float32),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(0,0),16*S/4)
soft=cv2.resize(soft,(big.shape[1],big.shape[0]),interpolation=cv2.INTER_CUBIC)
rng=np.random.default_rng(1); nz=cv2.GaussianBlur(rng.normal(0,1,g8.shape).astype(np.float32),(0,0),1.6); nz*=1.6/nz.std()
soft=soft+nz[...,None]
bgd=bgd*(1-r)+soft*r
o=o*fl+bgd*(1-fl)
o=np.clip(o,0,255).astype(np.uint8); cv2.imwrite('/tmp/x/c6big.png',o)
np.save('/tmp/x/c6m.npy',mo)
C=lambda a:cv2.resize(a[270*S:450*S,50*S:750*S],(1260,324),interpolation=cv2.INTER_AREA)
cv2.imwrite('/tmp/x/c6.jpg',np.vstack([C(cv2.cvtColor(m,cv2.COLOR_GRAY2BGR)),C(o),C(big)]))

# 글이 잘 읽히게 가운데 빛을 글 자리까지 부드럽게 넓힘
q=np.zeros(g8.shape,np.float32); q[312*S:408*S,135*S:665*S]=1; q=cv2.resize(cv2.GaussianBlur(cv2.resize(q,None,fx=.25,fy=.25),(0,0),20*S/4),(big.shape[1],big.shape[0]))[...,None]
al=q*(0.62*(1-fl)+0.42*fl); o=np.clip(o*(1-al)+np.array([205,238,252],np.float32)*al,0,255).astype(np.uint8)
cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/04-01-06.png',o[276*S:436*S,44*S:756*S])
