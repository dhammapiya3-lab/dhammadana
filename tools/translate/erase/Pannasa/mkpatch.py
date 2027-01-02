"""글자 획만 골라 둘레 색으로 메운 조각 만들기. man.py 의 PL(...) 이 PATCH 에 적은 것을 fix/Pannasa/patch/편-쪽_i.png 로.
python3 mkpatch.py [편-쪽…]   PL(k, [네모나 다각형(800px)…], th=획 기준, s=(가로,세로) 번짐, grow=획 둘레, pol=-1 어두운 획/1 밝은 획/0 둘 다)"""
import sys,cv2,glob,os,json,numpy as np
MAN={}; 
def width(s,t): return 50
exec(open('man.py').read()); AUTOPL()
O='/home/claude/sb/fix/Pannasa/patch'; os.makedirs(O,exist_ok=True)
def go(t):
    k,i,polys,o=t
    s,n=k.split('-'); im=cv2.imread(glob.glob(f'/home/claude/pn/full/{s}-*/{int(n):02d}.jpg')[0]); r=im.shape[1]/800
    P=[np.array([(q[0],q[1]),(q[2],q[1]),(q[2],q[3]),(q[0],q[3])] if not isinstance(q[0],(list,tuple)) else q,float) for q in polys]
    A=np.vstack(P); x0,y0,x1,y1=[int(v*r) for v in (max(0,A[:,0].min()-8),max(0,A[:,1].min()-8),min(800,A[:,0].max()+8),min(im.shape[0]/r,A[:,1].max()+8))]; c=(im if not o.get('mir') else im[:,::-1] if o['mir']=='h' else im[::-1] if o['mir']=='v' else im[::-1,::-1])[y0:y1,x0:x1].astype(np.float32); out=c.copy()
    if o.get('mir'): P=[]
    C0,OUT=c,out
    for p in P:
        pd=int(o.get('s',(6,6))[0]*r*3+20); q=p*r-[x0,y0]; a0,b0=np.maximum(0,np.floor(q.min(0)).astype(int)-pd); a1,b1=np.ceil(q.max(0)).astype(int)+pd; c=C0[b0:b1,a0:a1]; out=OUT[b0:b1,a0:a1]
        m=np.zeros(c.shape[:2],np.uint8); cv2.fillPoly(m,[np.round(q-[a0,b0]).astype(int)],1); lab=cv2.cvtColor(c.astype(np.uint8),cv2.COLOR_BGR2LAB).astype(np.float32); L=lab[...,0] if not o.get('mix') else .5*lab[...,0]+o['mix']*lab[...,2]; th=o.get('th',22); pol=o.get('pol',-1)
        g=lambda a,w,sx,sy: cv2.GaussianBlur(a*(w if a.ndim==2 else w[...,None]),(0,0),sx,sigmaY=sy)/(cv2.GaussianBlur(w,(0,0),sx,sigmaY=sy)+1e-6 if a.ndim==2 else cv2.GaussianBlur(w,(0,0),sx,sigmaY=sy)[...,None]+1e-6)
        w=m.astype(np.float32); sx,sy=[v*r for v in o.get('s',(6,6))]
        for _ in range(4):
            bg=g(L,w,sx,sy); d=(L-bg)*(pol or 1); ink=((np.abs(d) if pol==0 else d)>th)&(m>0); w=m*(1-cv2.dilate(ink.astype(np.uint8),np.ones((3,3),np.uint8))).astype(np.float32)
        if o.get('all'): ink=m>0
        if o.get('cc'):
            hh=o['h'][P.index(p)] if 0 else max(8,(q[:,1].max()-q[:,1].min())/1.3); ks=int(max(9,hh*.55))|1; E=cv2.getStructuringElement(2,(ks,ks)); bl=cv2.morphologyEx(L,cv2.MORPH_CLOSE,E)-L; wh=L-cv2.morphologyEx(L,cv2.MORPH_OPEN,E); T=bl if pol<0 else wh; ok=np.zeros(m.shape,bool)
            for t2 in (th*3,th*2,th*1.3):   # 높은 기준부터: 그림자로 이어 붙은 글자도 따로 잡힘
                nn,lb,st,_=cv2.connectedComponentsWithStats((T>t2).astype(np.uint8),connectivity=8); ins=np.bincount(lb[m>0],minlength=nn); keep=np.zeros(nn,bool)
                for z in range(1,nn):
                    W_,H_=st[z,2],st[z,3]
                    if st[z,4]>=6 and ins[z]>.8*st[z,4] and H_<1.7*hh and not (W_>4*hh and H_<.3*hh) and W_<14*hh: keep[z]=True
                ok|=keep[lb]
            soft=(T>th*.6)&(cv2.dilate(ok.astype(np.uint8),np.ones((3,3),np.uint8),iterations=max(2,int(r)))>0); ink=ok|(soft&(m>0))
            m=cv2.dilate((ink|(m>0)).astype(np.uint8),np.ones((3,3),np.uint8))
        gr=max(1,round(o.get('grow',1.2)*r*(1.7 if o.get('cc') and pol>=0 else 1))); ink=cv2.dilate(ink.astype(np.uint8),cv2.getStructuringElement(2,(2*gr+1,2*gr+1)))*m
        w=(m*(1-ink)).astype(np.float32) if not o.get('all') else cv2.dilate(m,np.ones((9,9),np.uint8)).astype(np.float32)-m
        f=g(c,w,sx,sy); f2=g(c,w,sx*3,sy*3); wt=np.clip(cv2.GaussianBlur(w,(0,0),sx,sigmaY=sy)/.08,0,1)[...,None]; w3=cv2.GaussianBlur(w,(0,0),sx*3,sigmaY=sy*3); ww=w if w.sum()>50 else 1-m.astype(np.float32); f3=(c*ww[...,None]).sum((0,1))/ww.sum(); f2=np.where(w3[...,None]<1e-3,f3,f2); f=f*wt+f2*(1-wt)
        hi=(c-cv2.GaussianBlur(c,(0,0),2))[w>0]; 
        if len(hi): f+=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,c.shape[:2]).astype(np.float32),(0,0),.8)[...,None]*min(6,float(hi.std()))*1.5
        a=cv2.GaussianBlur(ink.astype(np.float32),(0,0),1)[...,None]; a=np.where(m[...,None]>0,a,0); out[:]=out*(1-a)+f*a; OUT[b0:b1,a0:a1]=out
    out=OUT
    cv2.imwrite(f'{O}/{k}_{i}.jpg',np.clip(out,0,255).astype(np.uint8),[1,96]); return print(k,i,[round(x0/r,2),round(y0/r,2),round(x1/r,2),round(y1/r,2)])

if __name__=='__main__':
    from multiprocessing import Pool
    with Pool(2) as P_: P_.map(go,[t for t in PATCH if len(sys.argv)<2 or t[0] in sys.argv[1:]],chunksize=2)
