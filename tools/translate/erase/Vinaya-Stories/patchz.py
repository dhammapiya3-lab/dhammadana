"""글자 획만 골라 메운 조각(그늘·테두리·그림이 살아 있음) → fix/Vinaya-Stories/patch/편-쪽.jpg, patchz.json {편-쪽:[네모]}
python3 patchz.py 편-쪽 …"""
import sys; av=sys.argv[1:]; sys.argv=['x']; exec(open('panel.py').read().split("if __name__=='__main__':")[0])
D='/home/claude/sb/fix/Vinaya-Stories/patch/'; WD=json.load(open('/tmp/w/fl3.json')); exec(open('zopt.py').read())
def zone(k,ws,base,H,o):
    """영어가 있을 수 있는 자리(1600 좌표 가면): 줄 높이마다 상자 폭 전체 + 빠진 줄"""
    z=np.zeros((H,1600),np.uint8); hs=[]
    for bi,b in enumerate(base):
        if 'bx' in o and bi not in o['bx']: continue
        r=b['rect']; w=[q for q in ws if r[0]-14<(q[0]+q[2])/2<r[2]+14 and r[1]-12<(q[1]+q[3])/2<r[3]+12]
        if not w: continue
        L=[]
        for q in sorted(w,key=lambda q:q[1]+q[3]):
            c=(q[1]+q[3])/2
            if L and abs(L[-1][2]-c)<.5*(q[3]-q[1]): a=L[-1]; a[0]=min(a[0],q[1]); a[1]=max(a[1],q[3]); a[3]=min(a[3],q[0]); a[4]=max(a[4],q[2])
            else: L.append([q[1],q[3],c,q[0],q[2]])
        x0=min(min(l[3] for l in L)-10,r[0]-o.get('ex',14)); x1=max(max(l[4] for l in L)+10,r[2]+o.get('ex',14)); hm=np.median([l[1]-l[0] for l in L]); hs+=[l[1]-l[0] for l in L]
        y=[l[:2] for l in L]
        for a,c in zip(L,L[1:]):
            if c[0]-a[1]>.8*hm: y.append([a[1],c[0]])
        for a,c in y: z[max(0,int(2*a)-5):int(2*c)+6,max(0,int(2*x0)):int(2*x1)]=1
    for r in o.get('z',[]): z[int(2*r[1]):int(2*r[3]),int(2*r[0]):int(2*r[2])]=1; hs.append(o.get('hm',16))
    pz=np.zeros_like(z)
    for q in o.get('poly',[]): cv2.fillPoly(pz,[np.round(np.array(q,float)*2).astype(int)],1)
    z|=pz; o['_pz']=pz; hs+=[o['ph']] if 'ph' in o else []
    z0=z.copy()
    for r in o.get('no',[]): z[int(2*r[1]):int(2*r[3]),int(2*r[0]):int(2*r[2])]=0
    for r in o.get('y',[]): s_=(slice(int(2*r[1]),int(2*r[3])),slice(int(2*r[0]),int(2*r[2]))); z[s_]=1
    return z,2*(np.median(hs) if hs else 16),2*(max(hs) if hs else 16)
def go(k):
    o=OPT.get(k,{}); f=glob.glob(f'/home/claude/vs/orig/{k[:2]}-*/{int(k[3:]):02d}.jpg')[0]; F=cv2.imread(f.replace('/orig/','/full/')); O=cv2.imread(f); base=json.load(open(glob.glob(f'base/{k[:2]}-*.json')[0]))[int(k[3:])-1]['boxes']; ws=WD[k]
    z,hm,hM=zone(k,ws,base,O.shape[0],o); lt=o.get('light',False); g=cv2.cvtColor(O,6); g=255-g if lt else g
    s=cv2.resize(g,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); kb=min(99,int(max(19,hM*.25*2.2)))|1; bg=cv2.resize(cv2.GaussianBlur(cv2.medianBlur(s,kb),(0,0),3),(g.shape[1],g.shape[0]),interpolation=cv2.INTER_CUBIC).astype(int)
    d=bg-g.astype(int); inw=np.zeros_like(z)
    for q in ws: inw[int(2*q[1]):int(2*q[3]),int(2*q[0]):int(2*q[2])]=1
    v=d[(inw>0)&(z>0)]; ink=np.percentile(v[v>20],70) if (v>20).any() else 60; T=max(16,o.get('t',.42)*ink)
    core=((d>T)&(g<o.get('abs',999))).astype(np.uint8); cz=core*z; n,l,st,_=cv2.connectedComponentsWithStats(cz,8); N,lf,sf,_=cv2.connectedComponentsWithStats(core,8); m=np.zeros_like(z)
    for i in range(1,n):
        x,y,w,h,A=st[i]
        if A<o.get('amin',4): continue
        if h>2.4*hM or w>9*hM or (w>2.6*hm and h<.28*hm): continue
        c=l[y:y+h,x:x+w]==i; j=lf[y:y+h,x:x+w][c][0]
        inp=o['_pz'][y:y+h,x:x+w][c].mean()>.5
        if not inp and not o.get('all') and sf[j,4]>A*1.6 and (sf[j,2]>3*hm or sf[j,3]>2.2*hm) and not (inw[y:y+h,x:x+w][c].mean()>.8): continue   # 바깥 그림에 이어진 것
        if not inp and not o.get('all') and h>.3*hm and np.percentile(d[y:y+h,x:x+w][c],85)<.62*ink and inw[y:y+h,x:x+w][c].mean()<.5: continue
        m[y:y+h,x:x+w][c]=1
    e=cv2.getStructuringElement(2,(3,3)); weak=(d>max(7,o.get('wk',.13)*ink)).astype(np.uint8); w_=m.copy()
    for _ in range(o.get('it',3)): w_=cv2.dilate(w_,e)&(weak|m)
    for q_ in o.get('f',[]): w_[int(2*q_[1]):int(2*q_[3]),int(2*q_[0]):int(2*q_[2])]=1
    r=int(round(2*o.get('gr',1.3))); w_=cv2.dilate(w_,cv2.getStructuringElement(2,(2*r+1,)*2))
    if o.get('sh'): w_|=cv2.warpAffine(w_,np.float32([[1,0,o['sh'][0]*2],[0,1,o['sh'][1]*2]]),(w_.shape[1],w_.shape[0]))
    ys,xs=np.nonzero(w_); x0,y0,x1,y1=max(0,xs.min()-24),max(0,ys.min()-24),min(1600,xs.max()+25),min(O.shape[0],ys.max()+25); x0-=x0%2;y0-=y0%2;x1+=x1%2;y1+=y1%2; y1=min(y1,O.shape[0]-O.shape[0]%2)
    c=O[y0:y1,x0:x1]; mm=w_[y0:y1,x0:x1]; f_=cv2.inpaint(c,mm,5,cv2.INPAINT_TELEA).astype(np.float32); hi=c.astype(np.float32)-cv2.GaussianBlur(c.astype(np.float32),(0,0),1.6); far=cv2.dilate(mm,np.ones((7,7),np.uint8))==0; zz=z[y0:y1,x0:x1]>0
    sd=min(5,float(np.median(np.abs(hi[far&zz]))*1.48)) if (far&zz).sum()>50 else 2
    f_=cv2.GaussianBlur(f_,(0,0),1.3); ns=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,mm.shape).astype(np.float32),(0,0),.9); f_+= (ns/(ns.std()+1e-6)*sd)[...,None]
    q=F.shape[1]/1600; X0,Y0,X1,Y1=[int(round(t*q)) for t in (x0,y0,x1,y1)]; C=F[Y0:Y1,X0:X1].astype(np.float32); S=(C.shape[1],C.shape[0]); W=cv2.GaussianBlur(cv2.resize(mm.astype(np.float32),S),(0,0),1.2)[...,None]; R=np.clip(C*(1-W)+cv2.resize(f_,S,interpolation=cv2.INTER_CUBIC)*W,0,255).astype(np.uint8)
    cv2.imwrite(f'{D}{k}.jpg',R,[1,93]); A=O.copy(); A[y0:y1,x0:x1]=cv2.resize(R,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); cv2.imwrite(f'/tmp/pz/{k}.jpg',A,[1,92]); return k,[x0//2,y0//2,x1//2,y1//2]
if __name__=='__main__':
    from multiprocessing import Pool
    os.makedirs('/tmp/pz',exist_ok=True); PZ=json.load(open('patchz.json')) if os.path.exists('patchz.json') else {}
    with Pool(2) as P: PZ.update({k:[int(t) for t in r] for k,r in P.map(go,av)})
    json.dump(PZ,open('patchz.json','w')); R=[]
    for k in av:
        o=cv2.resize(cv2.imread(glob.glob(f'orig/{k[:2]}-*/{int(k[3:]):02d}.jpg')[0]),(480,270),interpolation=cv2.INTER_AREA); c=cv2.resize(cv2.imread(f'/tmp/pz/{k}.jpg'),(960,540),interpolation=cv2.INTER_AREA); cv2.putText(c,k,(3,14),0,.5,(0,0,255),1); R.append(c)
    for p in range(0,len(R),12):
        c=R[p:p+12]; c+=[np.full_like(R[0],255)]*(len(c)%2); cv2.imwrite(f'/tmp/pz_{p//12}.jpg',np.vstack([np.hstack(c[i:i+2]) for i in range(0,len(c),2)]),[1,86])
