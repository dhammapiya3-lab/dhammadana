"""글판을 무늬째 키우기 (2026-12-24, 아잔 차): 판이 좁아 한글이 14 아래로 작아지는 쪽에서, 원본의 판을 영어만 지우고 둘레 그림에서 도려내 scale 배로 키워 제자리에 얹음.
zoom('02','02',판 테두리 pn, 무늬까지 감싼 네모 bx, [영어 지우는 네모], 배율, ax,ay) → fix/Ajahn-Chah/patch/02-02z.png, 돌려주는 것 = (조각 네모, 새 판 테두리)
ax,ay = 0~1 붙박이 자리(0 = 왼쪽/위가 그대로, 1 = 오른쪽/아래가 그대로, 0.5 = 가운데). 좌표는 모두 800px. 도려낸 모양은 자동(GrabCut + 좌우 대칭)."""
import sys,cv2,numpy as np,glob,os,json,hashlib
sys.path.insert(0,'/home/claude/sb/pipeline'); import render as R
SB='/home/claude/sb'; K=2645/800; BOOK='Ajahn-Chah'
def zoom(s,n,pn,bx,er,sc,ax=.5,ay=.5,dark=False,sym=True,dx=0,dy=0,oval=False,ev=1,wk={},orn=(26,20),win=None,poly=None,clr=()):
    out=f'fix/{BOOK}/patch/{s}-{n}z.png'; W0=(bx[2]-bx[0])*sc; H0=(bx[3]-bx[1])*sc
    X0=bx[0]-(W0-(bx[2]-bx[0]))*ax+dx; Y0=bx[1]-(H0-(bx[3]-bx[1]))*ay+dy
    f=lambda x,y:(X0+(x-bx[0])*sc,Y0+(y-bx[1])*sc); a,b=f(pn[0],pn[1]); c,d=f(pn[2],pn[3]); np_=[a,b,c,d]
    P=8; pr=[max(0,int(X0-P)),max(0,int(Y0-P)),min(800,int(X0+W0+P)+1),min(450,int(Y0+H0+P)+1)]
    key=hashlib.md5(json.dumps([s,n,pn,bx,er,sc,ax,ay,dark,sym,dx,dy,oval,wk,orn,win,poly,6]+([clr] if clr else [])).encode()).hexdigest(); kf='/tmp/x/zk_'+s+n
    if os.path.exists(SB+'/'+out) and os.path.exists(kf) and open(kf).read()==key: return out,pr,np_
    fn=glob.glob(f'{SB}/cache/orig/{BOOK}/images/{s}-*-{n}-Original.jpg')[0]; im=cv2.imread(fn); H,W=im.shape[:2]
    cl=R.wipe(im.copy(),er,W,dark,**wk); q=lambda r:[int(round(v*K)) for v in r]
    x0,y0,x1,y1=q(bx); m=26; a0,b0,a1,b1=max(0,x0-m),max(0,y0-m),min(W,x1+m),min(H,y1+m); reg=cl[b0:b1,a0:a1]
    sf=0.33; sm=cv2.resize(reg,None,fx=sf,fy=sf,interpolation=cv2.INTER_AREA); M=np.full(sm.shape[:2],cv2.GC_BGD,np.uint8)
    def box(r,v): M[max(0,int((r[1]-b0)*sf)):int((r[3]-b0)*sf),max(0,int((r[0]-a0)*sf)):int((r[2]-a0)*sf)]=v
    box([x0,y0,x1,y1],cv2.GC_PR_BGD); p=q(pn)
    if oval: cv2.ellipse(M,(int(((p[0]+p[2])/2-a0)*sf),int(((p[1]+p[3])/2-b0)*sf)),(int((p[2]-p[0])/2*sf),int((p[3]-p[1])/2*sf)),0,0,360,cv2.GC_FGD,-1)
    else:
        g=int(0.09*(p[3]-p[1])*2); box([p[0]+g,p[1]+4,p[2]-g,p[3]-4],cv2.GC_FGD); box([p[0]+6,p[1]+g,p[2]-6,p[3]-g],cv2.GC_FGD)
        e=int(5*K); ring=np.zeros_like(M); cv2.rectangle(ring,(int((p[0]-e-a0)*sf),int((p[1]-e-b0)*sf)),(int((p[2]+e-a0)*sf),int((p[3]+e-b0)*sf)),1,-1); M[(ring>0)&(M==cv2.GC_PR_BGD)]=cv2.GC_PR_FGD
    # 판 네 변 가운데의 뾰족한 무늬(bx 끝까지)는 판으로 봄
    F=lambda x,y:(int((x*K-a0)*sf),int((y*K-b0)*sf)); mx,my=(pn[0]+pn[2])/2,(pn[1]+pn[3])/2; tr=np.zeros_like(M); tw,th=orn
    for q3 in ([F(mx-tw,pn[1]+3),F(mx,bx[1]),F(mx+tw,pn[1]+3)],[F(mx-tw,pn[3]-3),F(mx,bx[3]),F(mx+tw,pn[3]-3)],[F(pn[0]+3,my-th),F(bx[0],my),F(pn[0]+3,my+th)],[F(pn[2]-3,my-th),F(bx[2],my),F(pn[2]-3,my+th)]): cv2.fillConvexPoly(tr,np.array(q3),1)
    M[(tr>0)&(M!=cv2.GC_FGD)]=cv2.GC_PR_FGD
    bg=np.zeros((1,65)); fg=np.zeros((1,65)); cv2.setRNGSeed(1); cv2.grabCut(sm,M,None,bg,fg,6,cv2.GC_INIT_WITH_MASK)
    A=((M==1)|(M==3)).astype(np.float32)
    if sym:   # 판 가운데를 축으로 좌우 대칭
        cx=((p[0]+p[2])/2-a0)*sf; T=np.float32([[-1,0,2*cx],[0,1,0]]); fl=cv2.warpAffine(A,T,(A.shape[1],A.shape[0])); A=((A+fl)>=ev).astype(np.float32)
    A=cv2.morphologyEx(A.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))); A=cv2.morphologyEx(A,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    N,l,st,_=cv2.connectedComponentsWithStats(A); A=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
    co,_=cv2.findContours(A,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); A[:]=0; cv2.drawContours(A,co,-1,1,-1)
    if poly:   # 자동으로 못 도려내는 판: 왼쪽 절반의 꼭짓점(위 가운데 → 아래 가운데, 800px)을 주면 좌우로 뒤집어 씀
        P_=[F(x,y) for x,y in poly]+[F(2*mx-x,y) for x,y in poly[::-1]]; A[:]=0; cv2.fillPoly(A,[np.array(P_)],1)
    A=cv2.resize(A.astype(np.float32),(reg.shape[1],reg.shape[0]),interpolation=cv2.INTER_LINEAR); A=(cv2.GaussianBlur(A,(0,0),4)>0.55).astype(np.float32); A=cv2.GaussianBlur(A,(0,0),1.3)
    # 원래 판이 있던 자리는 둘레 그림으로 메움(키운 판 밖으로 삐져나온 옛 무늬가 안 보이게)
    B=(cv2.dilate(np.maximum(A,cv2.resize(tr,(A.shape[1],A.shape[0])).astype(np.float32)),np.ones((13,13),np.uint8))>0.05).astype(np.uint8); full=np.zeros((H,W),np.uint8); full[b0:b1,a0:a1]=B
    g=int(110*K); wa,wb,wc,wd=max(0,a0-g),max(0,b0-g),min(W,a1+g),min(H,b1+g)
    if win: u=q(win); wa,wb,wc,wd=max(wa,u[0]),max(wb,u[1]),min(wc,u[2]),min(wd,u[3])
    ss=0.4; small=cv2.resize(im[wb:wd,wa:wc],None,fx=ss,fy=ss,interpolation=cv2.INTER_AREA); ms=(cv2.resize(full[wb:wd,wa:wc],(small.shape[1],small.shape[0]))>0).astype(np.uint8)
    lab=cv2.cvtColor(small,cv2.COLOR_BGR2LAB); o_=np.zeros_like(lab); cv2.setRNGSeed(5); cv2.xphoto.inpaint(lab,(1-ms)*255,o_,cv2.xphoto.INPAINT_SHIFTMAP); o_=cv2.resize(cv2.cvtColor(o_,cv2.COLOR_LAB2BGR),(wc-wa,wd-wb),interpolation=cv2.INTER_CUBIC)
    w_=cv2.GaussianBlur(full[wb:wd,wa:wc].astype(np.float32),(0,0),1.5)[...,None]; im=im.copy(); im[wb:wd,wa:wc]=np.clip(im[wb:wd,wa:wc]*(1-w_)+o_*w_,0,255).astype(np.uint8)
    if clr:   # clr = 옛 판에서 남는 조각을 둘레 색으로 더 지우는 네모들(800px)
        for r_ in clr: u=q(r_); j=20; m_=np.zeros((u[3]-u[1]+2*j,u[2]-u[0]+2*j),np.uint8); m_[j:-j,j:-j]=255; im[u[1]-j:u[3]+j,u[0]-j:u[2]+j]=cv2.inpaint(im[u[1]-j:u[3]+j,u[0]-j:u[2]+j],m_,7,cv2.INPAINT_TELEA)
    # 얹기
    T=np.float32([[sc,0,X0*K+(a0-x0)*sc],[0,sc,Y0*K+(b0-y0)*sc]]); big=cv2.warpAffine(reg,T,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); al=cv2.warpAffine(A,T,(W,H),flags=cv2.INTER_LINEAR)
    sh=cv2.GaussianBlur(al,(0,0),9)*0.35; base=im.astype(np.float32)*(1-sh[...,None]*(1-al[...,None])); al=al[...,None]
    res=np.clip(base*(1-al)+big*al,0,255).astype(np.uint8); u=q(pr); os.makedirs(os.path.dirname(SB+'/'+out),exist_ok=True); cv2.imwrite(SB+'/'+out,res[u[1]:u[3],u[0]:u[2]]); open(kf,'w').write(key)
    return out,pr,np_
