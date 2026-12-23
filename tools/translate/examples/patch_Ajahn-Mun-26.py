# 큰 원본에서 지운 조각 만들기(render.py 'patch' 상자용): 26편 1쪽 간판, 26편 10쪽 칼 위 기운 글자, 25편 5쪽 그림 속 'e.g.'
import cv2,numpy as np
O='/home/claude/sb/cache/orig/Ajahn-Mun/images/'; D='/home/claude/sb/fix/Ajahn-Mun/patch/'; K=2645/800
def go(f,r,polys,thr,dil,out,ker,kb=41,nz=5):
    im=cv2.imread(O+f); x0,y0,x1,y1=[int(v*K) for v in r]; b=im[y0:y1,x0:x1].copy(); g=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY)
    pm=np.zeros(g.shape,np.uint8)
    for p in polys: cv2.fillPoly(pm,[((np.array(p)-[r[0],r[1]])*K).astype(int)],1)
    bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(kb,kb)))
    m=((bh>thr)&(pm>0)).astype(np.uint8); m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(dil,dil)))
    o=cv2.inpaint(b,m*255,5,cv2.INPAINT_TELEA); s=cv2.GaussianBlur(o,ker,0); w=cv2.GaussianBlur(m.astype(np.float32),(5,5),0)[...,None]
    n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,nz,g.shape),(3,3),0)[...,None]
    q=np.clip(b*(1-w)+(s+n)*w,0,255).astype(np.uint8); cv2.imwrite(D+out,q); cv2.imwrite('/tmp/x/'+out,np.vstack([b,q]))
go('26-Hungry-Ghosts-10-Original.jpg',(424,170,570,240),[[(440,208),(470,200),(512,189),(526,189),(534,183),(547,179),(551.5,185),(551.5,191.5),(518,203),(500,208),(478,216),(468,221),(444,225)]],16,7,'26-10.png',(7,7))
bx=lambda a,b,c,d:[(a,b),(c,b),(c,d),(a,d)]
go('25-Unfinished-Stupa-05-Original.jpg',(422,150,502,226),[bx(434,162,455.5,192),bx(452,181,459,191),bx(456,192,463,201),[(459,173),(475.5,173),(474,191),(467,202),(456,216),(449,215),(464,197),(459,191)],bx(475,181.5,481.5,190.5)],5,7,'25-05.png',(9,9),kb=31,nz=4)
# 간판: 나뭇결이 가로이므로 글자 오른쪽 판 색을 줄마다 이어 칠함
im=cv2.imread(O+'26-Hungry-Ghosts-01-Original.jpg').astype(np.float32); r=(440,204,500,242); x0,y0,x1,y1=[int(v*K) for v in r]; b=im[y0:y1,x0:x1].copy(); q=b.copy()
X=lambda v:int((v-440)*K); Y=lambda v:int((v-204)*K)
a0,a1,c0,c1=X(451.2),X(488),Y(217.2),Y(230.4); row=np.median(b[c0:c1,X(487.6):X(489.2)],axis=1); row=cv2.GaussianBlur(row.reshape(-1,1,3),(1,3),0)
n=cv2.GaussianBlur(np.random.default_rng(2).normal(0,9,(c1-c0,a1-a0)),(9,1),0)[...,None]; m=np.zeros(b.shape[:2],np.float32); m[c0:c1,a0:a1]=1; q[c0:c1,a0:a1]=row+n; m=cv2.GaussianBlur(m,(5,3),0)[...,None]
q=np.clip(b*(1-m)+q*m,0,255).astype(np.uint8); cv2.imwrite(D+'26-01.png',q); cv2.imwrite('/tmp/x/26-01.png',np.vstack([b.astype(np.uint8),q]))
