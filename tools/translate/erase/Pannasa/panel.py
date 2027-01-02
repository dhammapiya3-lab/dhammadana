"""색 덮개 책: 판 안쪽을 원본에서 재서 rowfill + 뜻 단위 줄바꿈으로 바꿈
python3 panel.py → ko/<책> 을 HEAD 에서 다시 만들고 /tmp/panel.json 에 잰 판"""
import json,glob,os,sys,re,copy,subprocess
import cv2,numpy as np
SB='/home/claude/sb'; sys.path.insert(0,SB+'/pipeline')
from render import Fonts
from PIL import Image,ImageDraw
B='Pannasa'; REV=f'/home/claude/rev/{B}'; BIG='/home/claude/pn/orig'
DR=ImageDraw.Draw(Image.new('RGB',(8,8)))
def inscribed(m):
    """참인 자리 안의 가장 큰 가로세로 네모"""
    H,W=m.shape; h=np.zeros(W,int); best=(0,None)
    for y in range(H):
        h=np.where(m[y],h+1,0); st=[]
        for x in range(W+1):
            c=h[x] if x<W else 0; s=x
            while st and st[-1][1]>=c:
                s,hh=st.pop(); a=hh*(x-s)
                if a>best[0]: best=(a,(s,y-hh+1,x,y+1))
            st.append((s,c))
    return best[1]
def panel(im,r,dark):
    """im 800px, r 지금 네모 → 판 안쪽 네모"""
    x0,y0,x1,y1=[max(0,v) for v in r]; lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int)
    c=lab[y0+4:y1-4,x0+4:x1-4].reshape(-1,3); L=c[:,0]
    sel=c[L<=np.percentile(L,45)] if dark else c[L>=np.percentile(L,45)]; bg=np.median(sel,0)
    d=np.abs(lab-bg); m=((d[...,0]<34)&(d[...,1]<13)&(d[...,2]<20)).astype(np.uint8)
    pad=26; a0,b0,a1,b1=max(0,x0-pad),max(0,y0-pad),min(800,x1+pad),min(im.shape[0],y1+pad); s=m[b0:b1,a0:a1]
    s=cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,l,st,_=cv2.connectedComponentsWithStats(s,4); core=l[y0+6-b0:y1-6-b0,x0+6-a0:x1-6-a0]; cnt=np.bincount(core.ravel(),minlength=n); cnt[0]=0
    # 글줄 사이로 갈라진 조각까지 합침
    z=np.isin(l,[i for i in range(1,n) if cnt[i]>40 and cnt[i]>0.6*st[i,4]]+[int(cnt.argmax())]).astype(np.uint8)
    cs,_=cv2.findContours(z,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); f=np.zeros_like(z); cv2.drawContours(f,cs,-1,1,-1)
    f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((13,17),np.uint8)); q=inscribed(f>0)
    return [q[0]+a0,q[1]+b0,q[2]+a0,q[3]+b0] if q else r
BN='자는 자가 자를 자들이 자도 이는 이가 이를 이도 이들 이들이 이들은 이들의 이들을 이들에게 이에게 이의 이여 곳에서 곳이다. 곳에 곳은 곳으로 내듯 내는 냈습니다. 내고 주십시오. 주십시오.” 주소서. 주리니, 주며 주고 줍니다. 주지 버렸습니다. 버리고 보니 보라. 보라! 갔습니다. 왔습니다. 갑니다. 옵니다. 관한 대한 대해 따른 따르는 눌려 싸여 하여금 의한 의해 위한 위해 위해서 비해 비하면 둘러싸여 찬 가득한 가득했습니다. 젖어 빠진 사는 않은 아니라 아닌 아닙니다. 두지 못하고 못하게 못했고 못했지만 못할 않도록 않았고 않았지만 않으며 않으면 없이 없고 없으며 없다. 없는가? 있기를! 있는가? 있었고 있었지만 있을 있고 있으며 있다. 냥짜리 이를 이는 이가 가운데 부부는 경 두 데서 데에 것을 것은 것이 것입니다. 수 때 때문에 뒤 뒤에 분 분이 명 명의 명과 명을 개 개의 장로 장로는 장로가 존자 부처님 부처님께서 부처님의 부처님께 왕 왕은 왕이 왕의 날 동안 적 적이 줄 채 듯 번 번째 가지 가지를 대 대의 안 안에 앞 앞에 곁 곁에 위 위에 속 속에 아래 아래에 있었습니다. 있습니다. 있는 없는 없었습니다. 했습니다. 하고 하며 됩니다. 되었습니다. 되어 못한 못했습니다. 않고 않는 않았습니다. 않습니다. 주셨습니다. 주었습니다. 장자 장자는 장자가 거사 거사는'.split()
CON=('고','며','서','자','니','면','도록','려고','지만','는데','에게','께서','에서','으로','로','에','께','마다','처럼','뒤','때','동안','까지','부터','라고','라며')
def pen(a,b):
    p0=0
    e=a.rstrip('”’"\')')
    if e[-1:] in '.?!…': return -5 if a[-1:] in '.?!…”’' else 0
    if e[-1:]==':' : return p0+3.5
    if e[-1:] in ',;': return -3.5
    if b[:1] in '“‘': return -1.5
    p=0
    if b.strip('“‘') in BN: p+=5
    if b.strip('“‘') in ('데','싶어','싶은','싶지','싶다','이로','제물로','버린','싶습니다.','때문입니다.'): p+=9
    if len(re.sub('[^가-힣0-9]','',a))<=1: p+=4
    if re.fullmatch(r'[0-9,]+',a): return p+4
    if e.endswith('의'): return p+3
    if e.endswith(CON): return p-1.0
    if e[-1] in '을를': return p+2.2
    if e[-1] in '은는이가도와과만': return p+.6
    return p+3
def width(s,t): return Fonts(200).width(DR,t)/200*s
def lay(text,w,h,cap,lo=11.5,eh=None,fw=3.2):
    """(크기, 줄바꿈 넣은 글)"""
    W1=Fonts(200); wd=lambda t:W1.width(DR,t)/200
    paras=text.split('\n'); best=None
    for size in np.arange(cap,lo-.01,-.4):
        mw=w/size; mx=int(h/(size*1.25)+1e-6); tot=0; out=[]; ok=True
        opts=[]
        for P in paras:
            ws=P.split(' '); n=len(ws); C={}
            wl=[[0]*(n+1) for _ in range(n)]
            for i in range(n):
                for j in range(i+1,n+1): wl[i][j]=wd(' '.join(ws[i:j]))
            o={}
            for k in range(1,mx+1):
                tgt=max(wl[0][n]/k, .62*mw if k>1 else 0); T=[[1e9]*(k+1) for _ in range(n+1)]; F=[[0]*(k+1) for _ in range(n+1)]; T[0][0]=0
                for j in range(1,n+1):
                    for i in range(j):
                        if wl[i][j]>mw: continue
                        q=((wl[i][j]-tgt)/mw)**2*(15 if j<n else 9)+(pen(ws[j-1],ws[j]) if j<n else 0)+(3 if j-i==1 and k>1 and wl[i][j]<.35*mw else 0)+(3 if j==n and i>0 and wl[i][j]<.42*tgt and j-i<=2 else 0)
                        for c in range(1,k+1):
                            v=T[i][c-1]+q
                            if v<T[j][c]: T[j][c]=v; F[j][c]=i
                if T[n][k]<1e8:
                    L=[];j=n;c=k
                    while j>0: i=F[j][c]; L.append(' '.join(ws[i:j])); j=i;c-=1
                    o[k]=(T[n][k]+1.6*k,L[::-1])
            opts.append(o)
        if any(not o for o in opts): continue
        # 문단마다 줄 수 고르기(합이 mx 이하)
        cur={0:(0,[])}
        for o in opts:
            nx={}
            for u,(c0,L0) in cur.items():
                for k,(c1,L1) in o.items():
                    if u+k<=mx and (u+k not in nx or c0+c1<nx[u+k][0]): nx[u+k]=(c0+c1,L0+L1)
            cur=nx
        if not cur: continue
        xl=(eh/(size*1.25)+.5) if eh else 99; c,L=min(((c+2.6*max(0,u-xl),L) for u,(c,L) in cur.items()),key=lambda t:t[0]); s=c+(cap-size)*2.2+max(0,16-size)*fw
        if best is None or s<best[0]: best=(s,size,'\n'.join(L))
        if size<cap-(4.2 if fw<4 else 1e9 if not best else best[1]*0+cap-best[1]+1.3) and best: break
    return best and best[1:]
WD=json.load(open('/tmp/w/fl3.json'))
def lines(ws):
    L=[]
    for q in sorted(ws,key=lambda q:q[1]+q[3]):
        c=(q[1]+q[3])/2; h=q[3]-q[1]
        for l in L:
            if abs(l[4]-c)<.45*max(l[5],h): l[:4]=[min(l[0],q[0]),min(l[1],q[1]),max(l[2],q[2]),max(l[3],q[3])]; break
        else: L.append([*q[:4],c,h])
    return [[l[0]-3,l[1]-2.5,l[2]+4,l[3]+3] for l in L]
def light(im,ws):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(int); u=v=0
    for q in ws:
        c=g[max(0,int(q[1])):int(q[3])+1,max(0,int(q[0])):int(q[2])+1]
        if c.size<20: continue
        m=np.median(c); u+=(c>m+45).sum(); v+=(c<m-45).sum()
    return u>v
def art(im,r,e,eb=()):
    """네모 r 안에서 (영어 자리는 빼고) 그림 선이 차지하는 비율"""
    x0,y0,x1,y1=max(0,int(r[0])),max(0,int(r[1])),min(800,int(r[2])),min(im.shape[0],int(r[3]))
    if x1-x0<3 or y1-y0<3: return 0
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); m=(np.abs(cv2.Laplacian(cv2.GaussianBlur(g,(3,3),0),cv2.CV_16S,ksize=3))>34).astype(np.uint8)
    for q in [e,*eb]: m[max(0,int(q[1])-3):int(q[3])+4,max(0,int(q[0])-4):int(q[2])+5]=0
    return float(m[y0:y1,x0:x1].mean())
def grow(im,L,r,ws):
    """글자 인식이 놓친 낱말: 옛 덮개 네모 안에서 글자색·글자 높이인 조각을 찾아 줄 네모를 더함"""
    lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int); H=im.shape[0]
    hs=sorted(l[3]-l[1]-5.5 for l in L); hm=hs[len(hs)//2]
    x0,y0,x1,y1=[int(v) for v in (max(0,min(r[0],L[0][0])-12),max(0,r[1]-8),min(800,r[2]+12),min(H,r[3]+8))]
    px=np.concatenate([lab[max(0,int(l[1])):int(l[3]),max(0,int(l[0])):int(l[2])].reshape(-1,3) for l in L]); bg=np.median(px,0); d=np.abs(px[:,0]-bg[0]); ink=np.median(px[d>max(35,np.percentile(d,97)*.75)],0) if (d>35).any() else None
    if ink is None: return []
    cl=[(l[1],l[3]) for l in L if l[2]-l[0]>40] or [(l[1],l[3]) for l in L]; x0,x1=max(0,x0-110),min(800,x1+110)
    s=lab[y0:y1,x0:x1]; a=s-bg; v=ink-bg; t=(a*v).sum(2)/max(1,(v*v).sum()); off=np.sqrt(((a-t[...,None]*v)**2).sum(2)); m=((t>.42)&(t<1.5)&(off<16)).astype(np.uint8)
    for l in L: m[max(0,int(l[1])-1-y0):max(0,int(l[3])+1-y0),max(0,int(l[0])-1-x0):max(0,int(l[2])+1-x0)]=0
    k=max(5,int(hm*.55)); z=cv2.dilate(m,np.ones((2,k),np.uint8)); n,_,st,_=cv2.connectedComponentsWithStats(z); o=[]
    for x,y,w,h,_ in st[1:]:
        c=m[y:y+h,x:x+w]; yy,xx=np.nonzero(c)
        if len(yy)<8: continue
        X0,X1,Y0,Y1=x+xx.min(),x+xx.max()+1,y+yy.min(),y+yy.max()+1; h=Y1-Y0
        if not .38*hm<h<1.75*hm or X1-X0<2: continue
        e=3; q=a[max(0,Y0-e):Y1+e,max(0,X0-e):X1+e]; ring=np.ones(q.shape[:2],bool); ring[min(Y0,e):min(Y0,e)+h,min(X0,e):min(X0,e)+X1-X0]=False
        rg=np.abs(q[ring]); 
        if (rg.sum(1)>42).mean()>.12: continue
        o.append([float(t) for t in (x0+X0-3,y0+Y0-2.5,x0+X1+4,y0+Y1+3)])
    # 줄 높이에 맞고, 이미 찾은 줄에서 이어지는 것만
    K=[]; ch=True; F=[list(l) for l in L]
    while ch:
        ch=False
        for q in list(o):
            for l in F:
                hl=l[3]-l[1]
                if min(q[3],l[3])-max(q[1],l[1])>.55*(q[3]-q[1]) and max(l[0]-q[2],q[0]-l[2])<max(9,.75*hl): K.append(q); F.append([q[0],l[1],q[2],l[3]]); o.remove(q); ch=True; break
    # 옛 덮개 안의 글자줄(인식이 통째로 놓친 줄): 여러 조각이 나란한 것만
    I=[q for q in o if q[0]>r[0]-6 and q[2]<r[2]+6 and q[1]>r[1]-4 and q[3]<r[3]+4]
    for q in I:
        if sum(1 for p in I if abs((p[1]+p[3])-(q[1]+q[3]))<.5*hm and abs(p[0]-q[0])<90)>=4: K.append(q)
    return K
def one(a):
    sid,n,p=a; im=cv2.imread(f'{REV}/{sid}/{n:02d}.jpg'); out=[]; bx=p['boxes']; mm=[MAN.get((sid[:2],n,i),{}) for i in range(len(bx))]
    Q=[list(map(int,m.get('p') or panel(im,b['rect'],b.get('dark',False)))) for m,b in zip(mm,bx)]
    P0=[panel(im,b['rect'],b.get('dark',False)) if not m.get('p') else None for m,b in zip(mm,bx)]
    W=[[] for _ in bx]
    for w in WD[f'{sid[:2]}-{n}']:
        cx,cy=(w[0]+w[2])/2,(w[1]+w[3])/2; o=[(max(b['rect'][0]-cx,cx-b['rect'][2],0)+max(b['rect'][1]-cy,cy-b['rect'][3],0),i) for i,b in enumerate(bx)]; o=min(o,default=(99,0))
        if o[0]<18 and w[3]-w[1]<62: W[o[1]].append(w)
    voc=vocab(sid,n); inv_=lambda q:inv(q[4],voc)
    for i,w in enumerate(W):
        if not w: continue
        r=bx[i]['rect']; hs=sorted(h for q in w for h in [q[3]-q[1]]*max(1,int((q[2]-q[0])/12))); hm=hs[len(hs)//2]
        W[i]=[q for q in w if q[3]-q[1]<2.1*hm and q[1]>r[1]-3 and q[3]<r[3]+4 and q[0]>r[0]-5 and q[2]<r[2]+6 or inv_(q) and .5*hm<q[3]-q[1]<1.75*hm and q[1]>r[1]-22 and q[3]<r[3]+22 and q[2]>r[0]-30 and q[0]<r[2]+30]
    # 제목+본문이 이어진 상자: 글자 높이로 영어 줄을 제목/본문으로 다시 나눔
    AW=WD[f'{sid[:2]}-{n}']
    for i in range(len(bx)-1):
        j=i+1; A,C=bx[i]['rect'],bx[j]['rect']
        if bx[i].get('em',18)<bx[j].get('em',18)+3 or C[1]-A[3]>14 or C[1]<A[1] or min(A[2],C[2])-max(A[0],C[0])<.5*min(A[2]-A[0],C[2]-C[0]) or mm[i].get('p') or mm[j].get('p') or mm[i].get('nosp'): continue
        x0,y0,x1,y1=min(A[0],C[0])-14,A[1]-14,max(A[2],C[2])+14,C[3]+16
        w=[q for q in AW if q[0]>x0 and q[2]<x1 and q[1]>y0 and q[3]<y1 and 4<q[3]-q[1]<62 and len(re.sub('[^A-Za-z]','',q[4]))>1]
        L=[]
        for q in sorted(w,key=lambda q:q[1]+q[3]):
            c=(q[1]+q[3])/2
            for l in L:
                if abs(l[0]-c)<.42*max(l[1],q[3]-q[1]): l[2].append(q); break
            else: L.append([c,q[3]-q[1],[q]])
        if len(L)<2: continue
        cw=[np.median([(q[2]-q[0])/len(q[4]) for q in l[2]]) for l in L]; md=np.median(cw[1:] if len(cw)<4 else cw[2:]); k=mm[i].get('nl') or (2 if len(L)>3 and cw[1]>1.17*md and cw[0]>1.17*md else 1)
        W[i]=[q for l in L[:k] for q in l[2]]; W[j]=[q for l in L[k:] for q in l[2]]
    W=[linesv(w,voc) or w for w in W]
    LN=[lines(w) for w in W]; LT=[b.get('dark')is True or (light(im,w) if w else False) for w,b in zip(W,bx)]
    for i in range(len(bx)):
        if LN[i] and not mm[i].get('R') and mm[i].get('grow'):
            o=grow(im,LN[i],bx[i]['rect'],W[i]); oth=[l for j in range(len(bx)) if j!=i for l in LN[j]]
            o=[q for q in o if not any(q[0]<l[2] and l[0]<q[2] and q[1]+3<l[3] and l[1]<q[3]-3 for l in oth)]
            if o: GR.append((f'{sid[:2]}-{n}:{i}',[[round(v) for v in q] for q in o])); LN[i]=LN[i]+o
    for i,m in enumerate(mm):
        if LN[i] and not m.get('p') and not m.get('keep'): Q[i]=[int(min(Q[i][0],*[l[0] for l in LN[i]])),int(min(Q[i][1],*[l[1] for l in LN[i]])),int(max(Q[i][2],*[l[2] for l in LN[i]])),int(max(Q[i][3],*[l[3] for l in LN[i]]))]
    for i,m in enumerate(mm):
        if m.get('lab'):
            if m.get('c'): a=m['c']; x0,y0,x1,y1=a[0]-a[2],a[1]-a[3],a[0]+a[2],a[1]+a[3]
            elif not LN[i]: print('영어 자리 없음',sid[:2],n,i,bx[i]['rect']); x0,y0,x1,y1=bx[i]['rect']
            else: x0,y0,x1,y1=min(l[0] for l in LN[i]),min(l[1] for l in LN[i]),max(l[2] for l in LN[i]),max(l[3] for l in LN[i])
            cx,cy=(x0+x1)/2+m.get('dx',0),(y0+y1)/2+m.get('dy',0); z=m['lab']; ko=m.get('ko',bx[i]['ko']); nl=ko.count('\n')+1; w=max(width(z,t) for t in ko.split('\n'))/2+9; h=nl*z*.625+6
            m.update(p=[int(cx-w),int(cy-h),int(cx+w),int(cy+h)],raw=1,cap=z,align='center'); m.setdefault('R',[[x0-4,y0-3,x1+4,y1+3]]); Q[i]=list(m['p'])
    Q=[[max(0,q[0]),max(0,q[1]),min(800,q[2]),min(im.shape[0],q[3])] for q in Q]; P=[list(q) for q in Q]
    # 한 판을 나눠 쓰는 상자(제목+본문): 판 전체를 위아래로 나눔
    done=set()
    for i in range(len(bx)):
        if i in done or mm[i].get('p') or mm[i].get('keep'): continue
        g=[i]
        for j in range(len(bx)):
            if j==i or j in done or mm[j].get('p') or mm[j].get('keep'): continue
            A,C=Q[i],Q[j]; ov=max(0,min(A[2],C[2])-max(A[0],C[0]))*max(0,min(A[3],C[3])-max(A[1],C[1])); ar=lambda r:(r[2]-r[0])*(r[3]-r[1])
            if ov>.3*min(ar(A),ar(C)): g.append(j)
        done|=set(g)
        if len(g)<2: continue
        big=[min(Q[j][0] for j in g),min(Q[j][1] for j in g),max(Q[j][2] for j in g),max(Q[j][3] for j in g)]; g.sort(key=lambda j:bx[j]['rect'][1]); cut=[big[1]]
        for u,v in zip(g,g[1:]): cut.append(int((max(l[3] for l in LN[u])+min(l[1] for l in LN[v]))/2) if LN[u] and LN[v] and max(l[3] for l in LN[u])<=min(l[1] for l in LN[v])+6 else (bx[u]['rect'][3]+bx[v]['rect'][1])//2)
        cut.append(big[3])
        for k,j in enumerate(g): Q[j]=[big[0],cut[k],big[2],cut[k+1]]; P[j]=list(Q[j])
    EB=[]
    for i in range(len(bx)):
        me=MEAS.get(f'{sid[:2]}-{n}:{i}'); l=LN[i]
        EB.append([min(t[0] for t in l)+3,min(t[1] for t in l)+2.5,max(t[2] for t in l)-4,max(t[3] for t in l)-3] if l else (me['E'] if me else list(bx[i]['rect'])))
    def okp(i):
        q=P0[i]; e=(MEAS.get(f'{sid[:2]}-{n}:{i}') or {}).get('E') or EB[i]
        return bool(q) and not os.environ.get('OLD') and not mm[i].get('nop0') and q!=list(bx[i]['rect']) and e[0]>q[0]-6 and e[1]>q[1]-6 and e[2]<q[2]+6 and e[3]<q[3]+6
    OK0=[okp(i) for i in range(len(bx))]
    EW=[e[2]-e[0] for e in EB]; EH=[e[3]-e[1] for e in EB]; xh={}; NB={}; TP=[]; KI={}
    for i in range(len(bx)-1):
        j=i+1
        if mm[i].get('p') or mm[j].get('p') or mm[i].get('keep') or mm[j].get('keep') or mm[i].get('nost'): continue
        a,c=EB[i],EB[j]
        if bx[i].get('em',18)>=bx[j].get('em',18)+3 and c[1]>a[1]+8 and -14<c[1]-a[3]<75 and min(a[2],c[2])-max(a[0],c[0])>.45*min(EW[i],EW[j]): TP.append((i,j)); xh[i]=99; xh[j]=max(EH[j]+4,min(im.shape[0]-9,max(c[3]+2,min((MEAS.get(f'{sid[:2]}-{n}:{j}') or {'P':[0,0,0,0]})['P'][3]-4,c[3]+30)))-a[3]-2)
    for i,b in enumerate(bx):
        m=mm[i]; q=Q[i]; r0=b['rect']; bl=len(re.findall('^•',b['ko'],re.M))>1 and 'align' not in m; m=dict(m,align='left') if bl else m; ky=f'{sid[:2]}-{n}'+(f':{i}' if i else ''); ko=m.get('ko') or join(ky,b['ko']); ko=ko.replace('/','\n') if m.get('br') else ko
        if m.get('ko') and re.sub(r'\s','',m['ko'])!=re.sub(r'\s','',b['ko']): print('낱말 다름!!',ky)
        if m.get('keep'): c=copy.deepcopy(b); c['ko']=ko; c.update(m.get('b',{})); [c.pop(z) for z in [z for z,t in c.items() if t is None]]; out.append((c,r0,b.get('em',18))); KI[id(c)]=i; continue
        me=MEAS.get(f'{sid[:2]}-{n}:{i}')
        if me and not m.get('p'):
            E,q0=me['E'],me['P']; w2=max((q0[2]-q0[0])/2,(E[2]-E[0])/2+3); h2=max((q0[3]-q0[1])/2,(E[3]-E[1])/2+3); cx,cy=(E[0]+E[2])/2,(E[1]+E[3])/2; q=[int(cx-w2),int(cy-h2),int(cx+w2),int(cy+h2)]
            if m.get('align',b['align'])=='left': q[0]=int(E[0])-3
        elif LN[i] and not m.get('p') and not m.get('nocen'):
            l0,l1,l2,l3=min(l[0] for l in LN[i])+3,min(l[1] for l in LN[i])+2.5,max(l[2] for l in LN[i])-4,max(l[3] for l in LN[i])-3; cx,cy=(l0+l2)/2,(l1+l3)/2
            hh=max(min(cy-q[1],q[3]-cy),(l3-l1)/2+3); q=[q[0],int(cy-hh),q[2],int(cy+hh)]
            if m.get('align',b['align'])=='left': q[0]=int(l0)-3
            else: hw=max(min(cx-q[0],q[2]-cx),(l2-l0)/2+4); q=[int(cx-hw),q[1],int(cx+hw),q[3]]
        cap=m.get('cap',max(16.6,min(b.get('em',18),30))); v=None
        for e,vv in ([(m.get('m',10),m.get('v',3))]+([] if 'm' in m or 'v' in m else [(7,1),(4,0)])):
            w,h=q[2]-q[0]-2*e-6.4,q[3]-q[1]-3-2*vv; w=max(w,min(EW[i]-4,q[2]-q[0]-6)); h=max(h,xh[i]) if xh.get(i,0)==99 else xh.get(i,h); t=lay(ko,w,h,cap,eh=EH[i],fw=m.get('fw',3.2)) if not m.get('raw') else (cap,ko)
            if t and (v is None or t[0]>v[0]+.3): v=t; use=(e,vv)
            if v and v[0]>=15.8: break
        intp=any(i in t for t in TP)
        if OK0[i] and not m.get('raw') and not m.get('p') and not intp:
            z=P0[i]; cx,cy=(q[0]+q[2])/2,(q[1]+q[3])/2; best=None
            for mg,(x0_,x1_) in ((8,(max(q[0],z[0]),min(q[2],z[2]))),(8,(z[0],z[2])),(4,(z[0],z[2]))):
                w,h=x1_-x0_-2*mg-6,z[3]-z[1]-(8 if mg==8 else 3); t=lay(ko,w,h,cap,eh=EH[i]) if w>30 and h>14 else None
                if t and (best is None or t[0]>best[0][0]+.5): best=(t,x0_,x1_,mg)
                if best and best[0][0]>=15.4: break
            if best and (best[0][0]>=(v[0] if v else 0)-.5 or (q[1]<z[1] or q[3]>z[3])):
                v,x0_,x1_,mg=best; H_=(v[1].count('\n')+1)*v[0]*1.25+4; W_=max(width(v[0],t) for t in v[1].split('\n'))+16
                if m.get('align',b['align'])!='left': cx=min(max(cx,z[0]+W_/2-3),z[2]-W_/2+3); q=[int(cx-W_/2),q[1],int(cx+W_/2)+1,q[3]]
                else: q=[max(q[0],z[0]+2),q[1],z[2],q[3]]
                cy=min(max(cy,z[1]+H_/2+1),z[3]-H_/2-1); q=[q[0],int(cy-H_/2),q[2],int(cy+H_/2)+1]; use=(0,0)
        ex=max(0,-use[1]) if v else 0
        up=round(.16*(v[0] if v else 12)); nb={'rect':[q[0],max(0,q[1]-ex-up),q[2],q[3]+ex-up],'ko':v[1] if v else ko,'align':m.get('align',b['align']),'em':b.get('em',18),'shape':'box','manual':True,'fs':round(float(v[0]),1) if v else 11}
        R=[[max(0,t) for t in r] for r in (m.get('R') or [[P[i][0]+1,P[i][1]+1,P[i][2]-1,P[i][3]-1]])]
        if m.get('tight',1) and LN[i] and not m.get('R'): R=[[max(0,l[0]-5),max(0,l[1]-1.5),min(800,l[2]+5),min(im.shape[0],l[3]+2)] for l in LN[i] if l[3]>l[1]]
        R=[r for r in R if r[2]-r[0]>3 and r[3]-r[1]>3] or [[max(0,t) for t in r0]]
        if m.get('dark',LT[i]): nb['dark']=True
        if m.get('light',LT[i]): nb['wipe']=R   # 어두운 판의 밝은 영어
        else: nb['wipe']=R
        if m.get('wide'): r_=m['wide']; R=R+[[r_[0]+2,r_[1]+2,r_[2]-2,r_[3]-2]]; nb['wipe']=R
        if AC.get(f'{sid[:2]}-{n}:{i}') and ('wide' in m or not m.get('b') or set(m['b'])=={'em'}): nb.update(AC[f'{sid[:2]}-{n}:{i}'])
        nb.update(m.get('b',{}))
        for z in [z for z,t in nb.items() if t is None]: nb.pop(z)
        for e in m.get('pre',[]): out.append((e,r0,99))
        if m.get('split'):
            L=ko.split('\n'); nb.update(rect=[48,66,366,98],ko=L[0],fs=16.6,em=18,align='center',wipe=[[64,66,352,99],[66,112,348,214]]); out.append((nb,r0,18)); out.append((TX([52,100,360,223],'\n'.join(L[1:]),14.6),r0,99)); continue
        out.append((nb,r0,b.get('em',18))); NB[i]=nb; KI[id(nb)]=i
        for e in m.get('post',[]): out.append((e,r0,99))
    for r in EXTRA.get(f'{sid[:2]}-{n}',[]):
        g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)[max(0,int(r[1])):int(r[3])+1,max(0,int(r[0])):int(r[2])+1].astype(int); md=np.median(g); dk=bool((g>md+45).sum()>(g<md-45).sum())
        q=[max(0,r[0]-5),max(0,r[1]-3),min(800,r[2]+5),min(im.shape[0],r[3]+4)]; e={'rect':q,'ko':' ','align':'center','em':12,'shape':'box','manual':True,'wipe':[q],'dark':dk}
        if len(r)>4: e.update(wcut=True,wcore=60,wthr=30)
        out.append((e,q,99))
    if KEEPS.get(f'{sid[:2]}-{n}'): out.append(({'rect':[0,0,2,2],'ko':' ','align':'center','em':12,'shape':'box','manual':True,'wipe':[],'wkeep':KEEPS[f'{sid[:2]}-{n}']},[0,0,2,2],99))
    for i,j in TP:
        a,c=NB[i],NB[j]; hh=lambda b:(b['ko'].count('\n')+1)*b['fs']*1.25; ea,ec=EB[i],EB[j]; me=MEAS.get(f'{sid[:2]}-{n}:{j}'); P1=(P0[j][3]+2) if OK0[j] else (me['P'][3] if me else ec[3]); TT=(P0[i][1]+3 if OK0[i] else 8)
        if a['align']=='center' and c['align']=='center':
            cx=mm[j].get('cx') or (min(ea[0],ec[0])+max(ea[2],ec[2]))/2; wa=max(width(a['fs'],t) for t in a['ko'].split('\n')); wc=max(width(c['fs'],t) for t in c['ko'].split('\n')); xa=xc=cx
        else: xa=xc=None
        ha,hc=hh(a),hh(c); ya,yc=(ea[1]+ea[3])/2,(ec[1]+ec[3])/2; g=7+.25*a['fs']-2; s=ha/2+hc/2+g-(yc-ya)
        yc=max(yc,ec[1]+hc/2-2) if hc>EH[j] else yc
        s=ha/2+hc/2+g-(yc-ya)
        if s>0:
            lim=min(im.shape[0]-7,max(ec[3]+2,min(P1-4,ec[3]+(60 if OK0[j] else 30)))); r=min(s,max(0,lim-(yc+hc/2))); yc+=r; s-=r
        if s>0: r=min(s,12,max(0,ya-ha/2-TT)); ya-=r; s-=r
        ov=yc+hc/2-(im.shape[0]-6)
        if ov>0: yc-=ov; r=min(ov,16,max(0,ya-ha/2-TT)); ya-=r; s+=ov-r
        if s>3: print('겹침',f'{sid[:2]}-{n}',i,j,round(s),c['fs'],a['fs'])
        if xa is not None and not mm[i].get('ct'):
            own=(ea[0]+ea[2])/2; t=lambda x:art(im,[x-wa/2,ya-ha/2+3,x+wa/2,ya+ha/2-3],ea)
            if abs(own-xa)>6 and t(xa)>.03 and t(xa)>1.5*t(own): xa=own; print('제목 제자리',f'{sid[:2]}-{n}',i)
        elif xa is not None: xa=(ea[0]+ea[2])/2+mm[i].get('dx',0)
        for b,x,y,h,w in ((a,xa,ya,ha,0),(c,xc,yc,hc,0)):
            w=max(width(b['fs'],t) for t in b['ko'].split('\n'))/2+9; up=round(.16*b['fs']); r=b['rect']
            if x is not None: x=min(max(x,w-4),804-w); r=[int(x-w),0,int(x+w),0]
            b['rect']=[r[0],max(0,int(y-h/2-5-up)),r[2],int(y+h/2+5-up)]
    for i,b in NB.items():
        r=b['rect']; up=round(.16*b['fs']); L=b['ko'].split('\n'); lh=b['fs']*1.25; y=(r[1]+r[3])/2+up-len(L)*lh/2; m=0
        for t in L:
            w=width(b['fs'],t); x=(r[0]+r[2]-w)/2 if b['align']=='center' else r[0]+3
            if t.strip(): m=max(m,art(im,[x-3,y+2,x+w+3,y+lh-2],EB[i],EB))
            y+=lh
        if m>.05 or y>im.shape[0]-3: print('그림에 닿음',f'{sid[:2]}-{n}:{i}',round(m,2),'아래로 넘침' if y>im.shape[0]-3 else '')
    return sid,n,p['img'],out,[KI.get(id(x[0])) for x in out]
GR=[]
def inv(t,voc):
    return any(len(z)>1 and z in voc for z in [re.sub('[^A-Za-zā-ṿṁ]','',t).lower()]+[re.sub('[^a-zā-ṿṁ]','',s) for s in re.split('[-—–/’]',t.lower())])
def vocab(sid,n,c={}):
    if sid not in c: c[sid]=json.load(open(f'{SB}/data/ocr/{B}/{sid}.json'))
    t=json.dumps(c[sid][n-1],ensure_ascii=False).lower(); return set(re.findall('[a-zā-ṿṁ]+',t))
def linesv(ws,voc):
    """진짜 영어 낱말이 든 줄만 — 장식 무늬를 글자로 잘못 읽은 줄을 버림"""
    G=[]
    for q in sorted(ws,key=lambda q:q[1]+q[3]):
        c=(q[1]+q[3])/2; h=q[3]-q[1]
        for g in G:
            if abs(g[0]-c)<.45*max(g[1],h): g[2].append(q); break
        else: G.append([c,h,[q]])
    out=[]
    for c,h,w in G:
        good=[q for q in w if inv(q[4],voc)]
        if not good: continue
        x0,x1=min(q[0] for q in good),max(q[2] for q in good); hs=np.median([q[3]-q[1] for q in good])
        good=[q for q in good if q[3]-q[1]<1.55*hs] or good; w=[q for q in w if q in good or (x0-60<q[0] and q[2]<x1+60 and .4*hs<q[3]-q[1]<1.5*hs)]
        out+=w
    return out
JOIN=set()
TITLE=set()
def join(k,t):
    L=t.split('\n')
    if k in JOIN: return ' '.join(L)
    if k in TITLE: return L[0]+'\n'+' '.join(L[1:])
    return t
MAN={}
AC=json.load(open('/home/claude/pn/autocut.json')) if os.path.exists('/home/claude/pn/autocut.json') else {}
EXTRA=json.load(open('/home/claude/pn/extra.json')) if os.path.exists('/home/claude/pn/extra.json') else {}
KEEPS=json.load(open('/home/claude/pn/keep.json')) if os.path.exists('/home/claude/pn/keep.json') else {}
MEAS=json.load(open('/tmp/w/meas.json')) if os.path.exists('/tmp/w/meas.json') else {}
if os.path.exists('/home/claude/pn/man.py'): 
    exec(open('/home/claude/pn/man.py').read())
    for _k,_v in (json.load(open('/home/claude/pn/refit.json')) if os.path.exists('/home/claude/pn/refit.json') else {}).items():
        _p,_i=_k.split(':'); _i=int(_i); _m=MAN.get((_p[:2],int(_p[3:]),_i),{})
        _b=dict(_m.get('b',{}))
        if not any(z in _m for z in ('p','keep','lab','ko')): (CL(_p,_i,_v['x0'],_v['c'][1],_v['ko'].replace('\n','/'),_v['fs']) if _v['al']=='left' else C(_p,_i,*_v['c'],_v['ko'].replace('\n','/'),_v['fs']))
        if _b and (_p[:2],int(_p[3:]),_i) in MAN: MAN[(_p[:2],int(_p[3:]),_i)].setdefault('b',{}).update(_b)
        if _v.get('wide') and 'R' not in _m and _b.get('wipe')!=[]: MAN[(_p[:2],int(_p[3:]),_i)]['wide']=_v['r']
    AUTOPL()
if __name__=='__main__':
    from multiprocessing import Pool
    J=[]
    for f in sorted(glob.glob(f'{SB}/ko/{B}/*.json')):
        sid=os.path.basename(f)[:-5]; d=json.load(open(f'/home/claude/pn/base/{sid}.json'))
        J+=[(sid,n,p) for n,p in enumerate(d,1)]
    with Pool(2) as P: R=P.map(one,J,chunksize=4)
    D={}; rep=[]
    IX={f'{r[0][:2]}-{r[1]}':r[4] for r in R}; json.dump(IX,open('/tmp/w/ix.json','w'))
    for sid,n,img,o,_ in R:
        D.setdefault(sid,[]).append({'img':img,'boxes':[x[0] for x in o]})
        for i,(b,r0,em) in enumerate(o):
            q=b['rect']; f=[]
            if (q[2]-q[0])*(q[3]-q[1])<.55*(r0[2]-r0[0])*(r0[3]-r0[1]): f.append('작아짐')
            if b.get('fs',16)<14: f.append(f'글씨{b["fs"]}')
            if f: rep.append(f'{sid[:2]}-{n}:{i} {r0}→{q} {" ".join(f)} (전 {em})')
    for sid in D: json.dump(D[sid],open(f'{SB}/ko/{B}/{sid}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1,default=float)
    print('\n'.join(rep)); print(len(rep))
