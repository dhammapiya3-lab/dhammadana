import cv2,numpy as np,sys
B='/home/claude/src/new/New-Jataka/'; X,Y=960,500
P4=cv2.imread(B+'002-Vannupatha/04.jpg'); src=P4[Y+66:Y+140,X+2:X+112][:,::-1]     # 옆 덤불을 좌우로 뒤집어 씀
src=cv2.resize(src,None,fx=1.22,fy=1.22,interpolation=cv2.INTER_CUBIC)
def line(I,x):  # 평상 윗선(검은 선)의 위쪽 끝
    c=I[Y+145:Y+182,x].astype(int).max(1); k=np.where(c<95)[0]; return Y+145+int(k[0]) if len(k) else None
def fix(n):
    I=cv2.imread(B+f'002-Vannupatha/{n}.jpg'); J=I.astype(np.float32); h,w=I.shape[:2]
    m=np.zeros((h,w),np.uint8); cv2.ellipse(m,(X+152,Y+110),(27,34),0,0,360,1,-1)
    cv2.fillPoly(m,[np.array([(X+117,Y+176),(X+118,Y+150),(X+124,Y+131),(X+140,Y+122),(X+168,Y+120),(X+184,Y+131),(X+191,Y+168),(X+191,Y+176)])],1)
    ys=[(x,line(I,x)) for x in range(X+104,X+200)]; ys=[(x,y) for x,y in ys if y]; a=np.polyfit([p[0] for p in ys],[p[1] for p in ys],1)
    r=[abs(np.polyval(a,x)-y) for x,y in ys]; ys=[p for p,q in zip(ys,r) if q<4]; a=np.polyfit([p[0] for p in ys],[p[1] for p in ys],1)
    yy,xx=np.mgrid[0:h,0:w]; top=np.polyval(a,xx)-1.0; m[yy>=top]=0
    if n=='02': # 손과 손목은 그대로
        pass
    # 바탕색: 둘레 색을 부드럽게 이음(먹선은 뺌)
    y0,y1,x0,x1=Y+40,Y+185,X+80,X+235; c=I[y0:y1,x0:x1]; mm=m[y0:y1,x0:x1]; g=c.max(2)
    ok=((mm==0)&(g>165)&(yy[y0:y1,x0:x1]<top[y0:y1,x0:x1]-2)&~((c[...,2].astype(int)-c[...,0]>120))).astype(np.float32)
    base=np.zeros(c.shape,np.float32); W=np.zeros(ok.shape,np.float32)
    for s,k in((6,1.),(14,.05),(30,.002)): base+=k*cv2.GaussianBlur(c*ok[...,None],(0,0),s); W+=k*cv2.GaussianBlur(ok,(0,0),s)
    base/=np.maximum(W,1e-6)[...,None]
    # 덤불 무늬(먹선·종이결)를 밝기 비율로 얹음
    f=src.astype(np.float32); q=np.zeros((h,w,3),np.float32)+1; lo=cv2.GaussianBlur(cv2.morphologyEx(src,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)).astype(np.float32),(0,0),5)
    rt=np.clip(f/lo,.25,1.12); oy,ox=Y+79,X+90; q[oy:oy+rt.shape[0],ox:ox+rt.shape[1]]=rt
    # 덤불의 초록 기운도 조금
    tint=np.ones((h,w,3),np.float32); t=lo/lo.reshape(-1,3).mean(0); tint[oy:oy+t.shape[0],ox:ox+t.shape[1]]=1+(t-1)*.8
    v=np.zeros((h,w),np.float32); v[Y+97:]=1; v[:Y+122,X+154:X+210]=0; v=cv2.GaussianBlur(v,(0,0),1.5)[...,None]; q=1+(q-1)*v; tint=1+(tint-1)*cv2.GaussianBlur(v,(0,0),4)[...,None]
    # 나무 밑동 결: 가는 갈색 선 몇 개
    L=np.zeros((h*4,w*4),np.uint8) if 0 else np.zeros((120*8,130*8),np.uint8)
    for p in ([(143,74),(145,84),(144,93)],[(151,73),(154,86),(157,97)],[(161,76),(163,88),(169,99)],[(134,84),(132,94),(127,101)]):
        t=np.linspace(0,1,30); A=np.array(p,float); C=((1-t)**2)[:,None]*A[0]+(2*t*(1-t))[:,None]*A[1]+(t*t)[:,None]*A[2]
        cv2.polylines(L,[np.round((C-[90,60])*8).astype(np.int32)],False,255,7,cv2.LINE_AA)
    L=cv2.GaussianBlur(cv2.resize(L,(130,120),interpolation=cv2.INTER_AREA).astype(np.float32)/255,(0,0),.5); Q=np.zeros((h,w),np.float32); Q[Y+60:Y+180,X+90:X+220]=L; q=q*(1-Q[...,None]*np.array([.62,.55,.45],np.float32))
    n_=cv2.GaussianBlur(np.random.default_rng(2).normal(0,1,(h,w)).astype(np.float32),(0,0),.9)*5; q=q*(1+n_[...,None]/230)
    new=base*q[y0:y1,x0:x1]*cv2.GaussianBlur(tint,(0,0),4)[y0:y1,x0:x1]
    a_=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),1.3); a_[yy>=top]=0; a_=a_[y0:y1,x0:x1,None]
    J[y0:y1,x0:x1]=J[y0:y1,x0:x1]*(1-a_)+new*a_
    # 이마 표시
    z=np.zeros((h,w),np.uint8); z[Y+147:Y+159,X+68:X+76]=1; J=np.clip(J,0,255).astype(np.uint8); K=cv2.inpaint(J,z,3,cv2.INPAINT_TELEA); J=K
    return I,J
if __name__=='__main__':
    o=[]
    for n in('02','04'):
        I,J=fix(n); cv2.imwrite(f'/tmp/w/2_{n}.png',J); f=lambda z:cv2.resize(z[Y:Y+200,X-20:X+260],None,fx=3.4,fy=3.4,interpolation=cv2.INTER_CUBIC); o.append(np.hstack([f(I),f(J)]))
    cv2.imwrite('/tmp/w/2b.png',np.vstack(o))
