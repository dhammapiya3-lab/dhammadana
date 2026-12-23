# 디빠 마 04편 5쪽(굽은 띠를 따라 휜 영어)·9쪽(나무 간판 BAKERY) 지운 조각(render.py 'patch' 상자용). 큰 원본에서 만듦
import cv2,numpy as np,glob
O='/home/claude/sb/fix/Dipa-Ma/patch/'; D='/home/claude/sb/cache/orig/Dipa-Ma/images/'
el=lambda d:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(d,d))
def load(n): return cv2.imread(glob.glob(D+f'04-*-{n:02d}-Original.jpg')[0])
def save(im,r,name):
    k=im.shape[1]/800; x0,y0,x1,y1=[round(v*k) for v in r]; cv2.imwrite(O+name,im[y0:y1,x0:x1]); cv2.imwrite('/tmp/x/'+name,im[y0:y1,x0:x1])
im=load(5); g=im.mean(2); pm=np.zeros(g.shape,np.uint8)
E1=[(50,226),(200,253),(300,246),(400,232),(500,205),(600,176),(700,158),(800,133),(900,113),(1000,101),(1100,103),(1200,109),(1300,142),(1400,192),(1450,250)]
E2=[(180,510),(300,478),(400,457),(500,438),(600,428),(800,418),(1000,392)]
E3=[(385,750),(500,738),(600,718),(700,693),(800,678),(900,658),(1000,648),(1100,651),(1200,677),(1300,730),(1395,796)]
U1=[(1500,270),(1505,200),(1400,105),(1300,55),(1150,28),(1000,28),(900,36),(800,53),(700,68),(600,83),(500,116),(400,148),(300,163),(200,163),(50,148)]
U2=[(1000,318),(850,322),(700,338),(600,355),(450,368),(300,403),(160,443)]
U3=[(1420,805),(1465,800),(1475,752),(1400,708),(1300,638),(1150,578),(1050,574),(950,574),(800,593),(600,643),(500,668),(375,678)]
for p in (E1+U1,E2+U2,E3+U3): cv2.fillPoly(pm,[np.array(p)+[600,280]],1)
m=((g<175)&(pm>0)).astype(np.uint8); m=cv2.dilate(m,el(19))&cv2.dilate(pm,el(3))
o=cv2.inpaint(im,m*255,5,cv2.INPAINT_TELEA)
t=im[545:605,1580:1760].astype(np.float32); t=t-cv2.GaussianBlur(t,(0,0),12)
t=np.vstack([t,t[::-1]]); t=np.hstack([t,t[:,::-1]]); H,W=g.shape; t=np.tile(t,(H//t.shape[0]+1,W//t.shape[1]+1,1))[:H,:W]
w=cv2.GaussianBlur(m.astype(np.float32),(5,5),0)[...,None]
save(np.clip(im*(1-w)+(cv2.GaussianBlur(o,(0,0),3)+t*.8)*w,0,255).astype(np.uint8),(180,84,646,342),'04-05.png')
im=load(9); k=im.shape[1]/800; x0,y0,x1,y1=[round(v*k) for v in (146,283,242,303)]; c=im[y0:y1,x0:x1]
gg=cv2.GaussianBlur(cv2.cvtColor(c,cv2.COLOR_BGR2GRAY),(3,3),0); bh=cv2.morphologyEx(gg,cv2.MORPH_BLACKHAT,el(31))
core=(bh>45).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(core); core=np.isin(l,[i for i in range(1,n) if s[i,4]>70]).astype(np.uint8); m=cv2.dilate(core,el(9))
o=cv2.inpaint(c,m*255,5,cv2.INPAINT_TELEA); o=cv2.GaussianBlur(o,(25,3),0); hi=c.astype(np.float32)-cv2.GaussianBlur(c.astype(np.float32),(25,3),0); hi[m>0]=0
rng=np.random.default_rng(2); nz=cv2.GaussianBlur(rng.normal(0,1,c.shape[:2]).astype(np.float32),(31,3),0)*45
w=cv2.GaussianBlur(m.astype(np.float32),(5,5),0)[...,None]; im[y0:y1,x0:x1]=np.clip(c*(1-w)+(o+nz[...,None])*w,0,255).astype(np.uint8)
save(im,(140,278,250,309),'04-09.png')
