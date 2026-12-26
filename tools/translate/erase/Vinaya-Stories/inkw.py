"""글자 인식이 놓친 영어를 획으로 찾음: 판(상자) 바탕색에 둘러싸인 먹색 조각 → fl2.json 에 더해 fl3.json (율장 이야기, 2026-12-26)
python3 inkw.py [편-쪽 …] ; 인자가 있으면 /tmp/ink/편-쪽.jpg 에 표시"""
import sys,json; av=sys.argv[1:]; sys.argv=['x']; exec(open('panel.py').read().split("if __name__=='__main__':")[0])
WD=json.load(open('/tmp/w/fl2.json'))
def comps(k,o,lab,b,ws,P,H,og=None):
    """o 1600 그림(그레이), 좌표는 1600"""
    r=b['rect']; w=[q for q in ws if r[0]-8<(q[0]+q[2])/2<r[2]+8 and r[1]-8<(q[1]+q[3])/2<r[3]+8 and q[3]-q[1]<40]
    x0,y0,x1,y1=[int(2*v) for v in P]; dark=light(cv2.resize(cv2.merge([o if og is None else og]*3),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),w) if w else b.get('dark',False)
    g=(255-o if dark else o).astype(int)
    c=g[y0:y1,x0:x1]
    if c.size<400: return []
    bgv=np.percentile(c,65); bl=np.median(lab[y0:y1,x0:x1][np.abs(c-bgv)<14],0) if (np.abs(c-bgv)<14).any() else np.median(lab[y0:y1,x0:x1].reshape(-1,3),0)
    gg=g if og is None else (255-og if dark else og).astype(int)
    ks=[np.percentile(gg[int(2*q[1]):int(2*q[3]),int(2*q[0]):int(2*q[2])],4) for q in w if q[2]-q[0]>12]
    ink=np.median(ks) if ks else bgv-110
    if bgv-ink<45: return []
    m=(g<(ink*.52+bgv*.48)).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(m,8); hm=2*(np.median([q[3]-q[1] for q in w]) if w else 14); C=[]
    X0,Y0,X1,Y1=2*(r[0]-14),2*(r[1]-12),2*(r[2]+14),2*(r[3]+12)
    for i in range(1,n):
        x,y,W,h,A=st[i]
        if A<5 or h>1.9*hm or W>3.4*hm or x+W<X0-300 or x>X1+300 or y+h<min(Y0,y0) or y>max(Y1,y1): continue
        big=h>.36*hm
        q=l[y:y+h,x:x+W]==i
        if big and g[y:y+h,x:x+W][q].min()>ink+.3*(bgv-ink): continue
        e=5; a0,b0,a1,b1=max(0,x-e),max(0,y-e),x+W+e,y+h+e; s=lab[b0:b1,a0:a1].astype(int); lm=l[b0:b1,a0:a1]; ring=np.ones(s.shape[:2],bool); ring[e-2 if y>=e else 0:-(e-2),e-2 if x>=e else 0:-(e-2)]=False; ring&=lm==0
        if ring.sum()<6: continue
        d=np.abs(s[ring]-bl); ok=((d[:,0]<62)&(d[:,1]<13)&(d[:,2]<18)).mean()
        if ok<.86: continue
        C.append([x,y,x+W,y+h,big])
    ins=lambda c:(c[0]>=x0-2 and c[2]<=x1+2 and c[1]>=y0-2 and c[3]<=y1+2) or (c[0]>=X0 and c[2]<=X1 and c[1]>=Y0 and c[3]<=Y1)
    K=[c for c in C if c[4] and ins(c)]; F=[[2*v for v in q[:4]] for q in w]+[c[:4] for c in K]; R=[c for c in C if c not in K]; ch=True
    while ch:
        ch=False
        for c in list(R):
            for f in F:
                fh=max(f[3]-f[1],.7*hm)
                if max(f[0]-c[2],c[0]-f[2])<(.9*hm if c[4] else .5*hm) and min(c[3],f[3]+.15*fh)-max(c[1],f[1]-.25*fh)>.6*(c[3]-c[1]): K.append(c); R.remove(c); F.append(c[:4]) if c[4] else 0; ch=True; break
    # 외톨이 조각(흠집)은 버림: 가로로 이웃이 없고, 이미 찾은 줄에도 없는 것
    G=[]
    for c in K:
        nb=sum(1 for d in K if d is not c and max(d[0]-c[2],c[0]-d[2])<1.3*hm and min(c[3],d[3])-max(c[1],d[1])>.25*min(c[3]-c[1],d[3]-d[1]))+sum(1 for q in w if max(2*q[0]-c[2],c[0]-2*q[2])<1.3*hm and min(c[3],2*q[3])-max(c[1],2*q[1])>.3*(c[3]-c[1]))
        if nb: G.append(c)
    if og is not None: return G
    # 줄로 묶어, 줄마다 한 네모(넓게 떨어진 곳에서만 나눔)
    B_=[c for c in G if c[4]] or G; L=[]
    for c in sorted(B_,key=lambda c:c[1]+c[3]):
        best=None
        for a in L:
            ov=min(c[3],a[3])-max(c[1],a[1])
            if ov>.5*min(c[3]-c[1],a[3]-a[1]) and abs((c[1]+c[3])/2-a[4])<.62*max(hm,c[3]-c[1]): best=a; break
        if best: best[5].append(c); ys=[(q[1]+q[3])/2 for q in best[5]]; best[4]=float(np.median(ys)); best[1]=float(np.percentile([q[1] for q in best[5]],20)); best[3]=float(np.percentile([q[3] for q in best[5]],80))
        else: L.append([c[0],c[1],c[2],c[3],(c[1]+c[3])/2,[c]])
    for c in G:
        if c[4]: continue
        a=min(L,key=lambda a:max(a[1]-c[3],c[1]-a[3],0)+.01*abs(a[4]-(c[1]+c[3])/2),default=None)
        if a: a[5].append(c)
    # 쉼표·점만 모인 줄은 가까운 글줄에 붙이고, 한 조각뿐인 줄(테두리·흠집)은 버림
    ht=lambda a:a[3]-a[1]
    M=[a for a in L if sum(c[4] for c in a[5])>=2]; tall=np.median([ht(a) for a in M]) if M else hm
    Z=[a for a in M if ht(a)>=.55*tall]
    for a in L:
        if a in Z: continue
        for c in a[5]:
            b_=min(Z,key=lambda z:max(z[1]-c[3],c[1]-z[3],0)+.01*abs(z[4]-(c[1]+c[3])/2),default=None)
            if b_ and max(b_[1]-c[3],c[1]-b_[3],0)<.3*hm and max(min(q[0] for q in b_[5])-c[2],c[0]-max(q[2] for q in b_[5]))<1.3*hm and (c[3]-c[1]<.7*hm or c[2]-c[0]<1.6*hm): b_[5].append(c)
    out=[]
    for a in Z:
        cs=[c for c in a[5] if c[2]-c[0]<4*(c[3]-c[1]) or c[2]-c[0]<1.2*hm]; big=[c for c in cs if c[4]]
        if len(big)<2: continue
        s=[]
        for c in sorted(cs):
            if s and c[0]-s[-1][2]<2.4*hm: q=s[-1]; q[:4]=[q[0],min(q[1],c[1]),max(q[2],c[2]),max(q[3],c[3])]; q[4]+=1
            else: s.append(c[:4]+[1])
        s=[q for q in s if q[4]>1 or q[3]-q[1]<.6*hm and q[2]-q[0]<.6*hm]   # 홀로인 것은 글머리 점만
        if not s: continue
        y0_,y1_=min(q[1] for q in s),max(q[3] for q in s); al=y1_-y0_<2.1*hm
        out+=[[q[0],y0_ if al else q[1],q[2],y1_ if al else q[3]] for q in s]
    return out
def go(a):
    sid,n,p=a; k=f'{sid[:2]}-{n}'; O=cv2.imread(f'{BIG}/{sid}/{n:02d}.jpg'); im=cv2.imread(f'{REV}/{sid}/{n:02d}.jpg'); g=cv2.cvtColor(O,6); lab=cv2.cvtColor(O,cv2.COLOR_BGR2LAB); VO=vocab(sid,n); ws=[q for q in WD.get(k,[]) if inv(q[4],VO)]; voc=sorted(v for v in vocab(sid,n) if len(v)>3 and v not in('images','original','boxes','bbox','shape','conf','seed','loose','size')); out=[]
    for b in p['boxes']:
        P=panel(im,b['rect'],b.get('dark',False))
        for c in comps(k,g,lab,b,ws,P,O.shape[0]): out.append([c[0]/2,c[1]/2,c[2]/2,c[3]/2,voc[0] if voc else 'the'])
    if av:
        os.makedirs('/tmp/ink',exist_ok=True)
        for q in ws: cv2.rectangle(O,(int(2*q[0]),int(2*q[1])),(int(2*q[2]),int(2*q[3])),(0,200,0),1)
        for q in out: cv2.rectangle(O,(int(2*q[0]),int(2*q[1])),(int(2*q[2]),int(2*q[3])),(0,0,255),2)
        cv2.imwrite(f'/tmp/ink/{k}.jpg',cv2.resize(O,(800,450),interpolation=cv2.INTER_AREA))
    return k,out
if __name__=='__main__':
    from multiprocessing import Pool
    J=[(s,n,p) for f in sorted(glob.glob('/home/claude/vs/base/*.json')) for s in [os.path.basename(f)[:-5]] if s[:2] not in('31','39') for n,p in enumerate(json.load(open(f)),1)]
    if av: J=[j for j in J if f'{j[0][:2]}-{j[1]}' in av]
    with Pool(2) as P: R=P.map(go,J,chunksize=4)
    N=0
    BB={f'{s[:2]}-{n}':(s,n,p) for s,n,p in J}
    for k,o in R:
        s,n,p=BB[k]; v=vocab(s,n); keep=[]
        for q in WD.get(k,[]):
            cx,cy=(q[0]+q[2])/2,(q[1]+q[3])/2
            if not inv(q[4],v) or not any(b['rect'][0]-10<cx<b['rect'][2]+10 and b['rect'][1]-10<cy<b['rect'][3]+10 for b in p['boxes']): continue
            ar=(q[2]-q[0])*(q[3]-q[1]); cov=sum(max(0,min(q[2],c[2])-max(q[0],c[0]))*max(0,min(q[3],c[3])-max(q[1],c[1])) for c in o)
            if cov>.3*ar or o and not .5*np.median([c[3]-c[1] for c in o])<q[3]-q[1]<1.7*max(c[3]-c[1] for c in o): continue
            keep.append(q)
        WD[k]=keep+o; N+=len(o)
    print(N,sum(1 for _,o in R if o))
    if not av: json.dump(WD,open('/tmp/w/fl3.json','w'),ensure_ascii=False,default=float)
