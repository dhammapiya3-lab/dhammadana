"""22편 10쪽: 징 위 둥근 영어를 같은 반지름의 이웃 색으로 메움(극좌표) → fix/…/patch/22-10.jpg"""
import cv2,numpy as np,glob
F=cv2.imread(glob.glob('full/22-*/10.jpg')[0]); q=F.shape[1]/800; G=F.copy()
def ring(cx,cy,r0,r1,th,spans):
    global G
    R=int(110*q); N=3600; P=cv2.warpPolar(F,(R,N),(cx*q,cy*q),R,cv2.WARP_POLAR_LINEAR+cv2.INTER_LINEAR); g=cv2.cvtColor(P,6)
    M=np.zeros_like(g); a,b=int(r0*q),int(r1*q)
    for s0,s1 in spans: M[int(s0*10):int(s1*10),a:b]=1
    m=(g<th).astype(np.uint8)&M; m=cv2.dilate(m,np.ones((25,15),np.uint8))&M; Q=P.astype(np.float32).copy(); ang=np.arange(N); S=cv2.GaussianBlur(P,(1,15),0).astype(np.float32)
    for i in range(a,b):
        k=m[:,i]>0
        if k.any():
            kk=~cv2.dilate(m[:,i:i+1],np.ones((9,1),np.uint8)).ravel().astype(bool); e=np.concatenate([ang[kk]-N,ang[kk],ang[kk]+N])
            for ch in range(3): Q[k,i,ch]=np.interp(ang[k],e,np.tile(S[kk,i,ch],3))
    n=cv2.GaussianBlur(np.random.default_rng(2).normal(0,1,g.shape).astype(np.float32),(0,0),1.5); Q+=(n/n.std()*3)[...,None]*m[...,None]
    f=cv2.WARP_POLAR_LINEAR+cv2.WARP_INVERSE_MAP+cv2.INTER_LINEAR+cv2.WARP_FILL_OUTLIERS; z=(F.shape[1],F.shape[0]); c=(cx*q,cy*q); bk=cv2.warpPolar(Q,z,c,R,f); mb=cv2.warpPolar(m*255,z,c,R,f).astype(np.float32)/255
    w=cv2.GaussianBlur(mb,(0,0),1.3)[...,None]; G=np.clip(G*(1-w)+bk*w,0,255).astype(np.uint8)
ring(237.6,258.8,31,62,110,[(185,358),(15,165)]); ring(559,259,37,61,110,[(210,318)])
cv2.imwrite('/home/claude/sb/fix/Foremost-Monks/patch/22-10.jpg',G[round(180*q):round(345*q),round(170*q):round(630*q)],[1,94])
