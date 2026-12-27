"""반떼 지 27편 9쪽: 오른쪽 아래 'Gemini Notebook' 표식 자리를, 바퀴 둘레를 따라 위쪽 그림을 돌려 이어 그리고 맨 아래는 종이로 스러지게 한 조각"""
import cv2,numpy as np,glob
SB='/home/claude/sb'; a=cv2.imread(glob.glob(SB+'/cache/orig/Bhante-G/images/27-*-09-Original.jpg')[0]).astype(np.float32); h,w=a.shape[:2]; z=w/800
ox,oy=int(700*z),int(410*z); cx,cy=ox+60,oy+128.; T=oy+77; L=ox+118   # 바퀴 가운데, 표식 위끝·왼끝
Y,X=np.mgrid[T:h,L:w].astype(np.float32); dx,dy=X-cx,Y-cy; r=np.hypot(dx,dy); th=np.arctan2(-dy,dx); t0=np.arcsin(np.clip((cy-(T-2))/r,-1,1)); s=2*t0-th
mx=np.clip(cx+r*np.cos(s),0,w-3); my=np.clip(cy-r*np.sin(s),0,T-2); f=cv2.remap(a,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
g=np.random.default_rng(3); pp=a[T-60:T-2,w-60:w-2]; pap=np.tile(np.hstack([pp,pp[:,::-1]]),(2,3,1))[:h-T,:w-L]
e=cv2.GaussianBlur(g.normal(0,1,(1,w-L)).astype(np.float32),(0,0),9); e/=e.std(); yy=np.arange(h-T)[:,None]
k=np.clip((yy-(h-T-12+e*2.5))/3,0,1)[...,None]; f=f*(1-k)+pap*k
m=np.ones(f.shape[:2],np.float32); m[:3]=np.array([.3,.6,.9])[:,None]; m[:,:8]*=np.linspace(0,1,8); m=m[...,None]
a[T:h,L:w]=a[T:h,L:w]*(1-m)+f*m
x0,y0=round(716*z),round(420*z); o=np.clip(a,0,255).astype(np.uint8); cv2.imwrite(SB+'/fix/Bhante-G/patch/27-09.png',o[y0:h,x0:w])
if __name__=='__main__': cv2.imwrite('/tmp/q.jpg',cv2.resize(o[int(330*z):,int(600*z):],None,fx=1.6,fy=1.6))
