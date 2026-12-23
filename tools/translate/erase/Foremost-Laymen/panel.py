"""색 덮개 책: 판 안쪽을 원본에서 재서 rowfill + 뜻 단위 줄바꿈으로 바꿈
python3 panel.py → ko/<책> 을 HEAD 에서 다시 만들고 /tmp/panel.json 에 잰 판"""
import json,glob,os,sys,re,copy,subprocess
import cv2,numpy as np
SB='/home/claude/sb'; sys.path.insert(0,SB+'/pipeline')
from render import Fonts
from PIL import Image,ImageDraw
B='Foremost-Laymen'; REV=f'/home/claude/rev/{B}'; BIG='/home/claude/fl/orig'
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
BN='데 데서 데에 것을 것은 것이 것입니다. 수 때 때문에 뒤 뒤에 분 분이 명 명의 명과 명을 개 개의 장로 장로는 장로가 존자 부처님 부처님께서 부처님의 부처님께 왕 왕은 왕이 왕의 날 동안 적 적이 줄 채 듯 번 번째 가지 가지를 대 대의 안 안에 앞 앞에 곁 곁에 위 위에 속 속에 아래 아래에 있었습니다. 있습니다. 있는 없는 없었습니다. 했습니다. 하고 하며 됩니다. 되었습니다. 되어 못한 못했습니다. 않고 않는 않았습니다. 않습니다. 주셨습니다. 주었습니다. 장자 장자는 장자가 거사 거사는'.split()
CON=('고','며','서','자','니','면','도록','려고','지만','는데','에게','께서','에서','으로','로','에','께','마다','처럼','뒤','때','동안','까지','부터','라고','라며')
def pen(a,b):
    e=a.rstrip('”’"\')')
    if e[-1:] in '.?!…': return -5 if a[-1:] in '.?!…”’' else 0
    if e[-1:] in ',:;': return -3.5
    p=0
    if b.strip('“‘') in BN: p+=5
    if len(re.sub('[^가-힣0-9]','',a))<=1: p+=4
    if re.fullmatch(r'[0-9,]+',a): return p+4
    if e.endswith('의'): return p+3
    if e.endswith(CON): return p-1.2
    if e[-1] in '은는이가을를도와과만': return p+.8
    return p+3
def width(s,t): return Fonts(200).width(DR,t)/200*s
def lay(text,w,h,cap,lo=11.5):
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
                        q=((wl[i][j]-tgt)/mw)**2*(9 if j<n else 5)+(pen(ws[j-1],ws[j]) if j<n else 0)+(3 if j-i==1 and k>1 and wl[i][j]<.35*mw else 0)
                        for c in range(1,k+1):
                            v=T[i][c-1]+q
                            if v<T[j][c]: T[j][c]=v; F[j][c]=i
                if T[n][k]<1e8:
                    L=[];j=n;c=k
                    while j>0: i=F[j][c]; L.append(' '.join(ws[i:j])); j=i;c-=1
                    o[k]=(T[n][k]+.9*k,L[::-1])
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
        c,L=min(cur.values(),key=lambda t:t[0]); s=c+(cap-size)*2.2+max(0,16-size)*1.5
        if best is None or s<best[0]: best=(s,size,'\n'.join(L))
        if size<cap-3.2 and best: break
    return best and best[1:]
WD=json.load(open('/tmp/w/fl.json'))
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
def one(a):
    sid,n,p=a; im=cv2.imread(f'{REV}/{sid}/{n:02d}.jpg'); out=[]; bx=p['boxes']; mm=[MAN.get((sid[:2],n,i),{}) for i in range(len(bx))]
    Q=[list(map(int,m.get('p') or panel(im,b['rect'],b['dark']))) for m,b in zip(mm,bx)]
    W=[[] for _ in bx]
    for w in WD[f'{sid[:2]}-{n}']:
        cx,cy=(w[0]+w[2])/2,(w[1]+w[3])/2; o=[(max(b['rect'][0]-cx,cx-b['rect'][2],0)+max(b['rect'][1]-cy,cy-b['rect'][3],0),i) for i,b in enumerate(bx)]; o=min(o,default=(99,0))
        if o[0]<10 and w[3]-w[1]<36: W[o[1]].append(w)
    LN=[lines(w) for w in W]; LT=[light(im,w) if w else b['dark'] for w,b in zip(W,bx)]
    for i,m in enumerate(mm):
        if LN[i] and not m.get('p') and not m.get('keep'): Q[i]=[int(min(Q[i][0],*[l[0] for l in LN[i]])),int(min(Q[i][1],*[l[1] for l in LN[i]])),int(max(Q[i][2],*[l[2] for l in LN[i]])),int(max(Q[i][3],*[l[3] for l in LN[i]]))]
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
        for u,v in zip(g,g[1:]): cut.append((bx[u]['rect'][3]+bx[v]['rect'][1])//2)
        cut.append(big[3])
        for k,j in enumerate(g): Q[j]=[big[0],cut[k],big[2],cut[k+1]]; P[j]=list(big) if k==0 else Q[j]
    for i,b in enumerate(bx):
        m=mm[i]; q=Q[i]; r0=b['rect']; ko=m.get('ko',b['ko'])
        if m.get('keep'): c=copy.deepcopy(b); c['ko']=ko; c.update(m.get('b',{})); [c.pop(z) for z in [z for z,t in c.items() if t is None]]; out.append((c,r0,b['em'])); continue
        cap=m.get('cap',max(16.6,min(b['em'],30))); v=None
        for e,vv in ([(m.get('m',5),m.get('v',2))]+([] if 'm' in m or 'v' in m else [(3,0)])):
            w,h=q[2]-q[0]-2*e-6.4,q[3]-q[1]-7-2*vv; t=lay(ko,w,h,cap) if not m.get('raw') else (cap,ko)
            if t and (v is None or t[0]>v[0]+.3): v=t; use=(e,vv)
            if v and v[0]>=14: break
        ex=max(0,-use[1]) if v else 0
        nb={'rect':[q[0],max(0,q[1]-ex),q[2],q[3]+ex],'ko':v[1] if v else ko,'align':m.get('align',b['align']),'em':b['em'],'shape':'box','manual':True,'fs':round(float(v[0]),1) if v else 11}
        R=[[max(0,t) for t in r] for r in (m.get('R') or [[P[i][0]+1,P[i][1]+1,P[i][2]-1,P[i][3]-1]])]
        if m.get('tight') and LN[i]: R=[[max(P[i][0],min(l[0] for l in LN[i])-7),max(P[i][1],min(l[1] for l in LN[i])-1),min(P[i][2],max(l[2] for l in LN[i])+7),min(P[i][3],max(l[3] for l in LN[i])+2)]]
        if m.get('dark',LT[i]): nb['dark']=True
        if m.get('light',LT[i]): nb['wipe']=R   # 어두운 판의 밝은 영어
        else: nb['wipe']=R
        nb.update(m.get('b',{}))
        for z in [z for z,t in nb.items() if t is None]: nb.pop(z)
        out.append((nb,r0,b['em']))
    return sid,n,p['img'],out
MAN={}
if os.path.exists('/home/claude/fl/man.py'): exec(open('/home/claude/fl/man.py').read())
if __name__=='__main__':
    from multiprocessing import Pool
    J=[]
    for f in sorted(glob.glob(f'{SB}/ko/{B}/*.json')):
        sid=os.path.basename(f)[:-5]; d=json.loads(subprocess.check_output(['git','-C',SB,'show',f'{BASE if "BASE" in globals() else "58d114c"}:ko/{B}/{sid}.json']))
        J+=[(sid,n,p) for n,p in enumerate(d,1)]
    with Pool(2) as P: R=P.map(one,J,chunksize=4)
    D={}; rep=[]
    for sid,n,img,o in R:
        D.setdefault(sid,[]).append({'img':img,'boxes':[x[0] for x in o]})
        for i,(b,r0,em) in enumerate(o):
            q=b['rect']; f=[]
            if (q[2]-q[0])*(q[3]-q[1])<.55*(r0[2]-r0[0])*(r0[3]-r0[1]): f.append('작아짐')
            if b.get('fs',16)<14: f.append(f'글씨{b["fs"]}')
            if f: rep.append(f'{sid[:2]}-{n}:{i} {r0}→{q} {" ".join(f)} (전 {em})')
    for sid in D: json.dump(D[sid],open(f'{SB}/ko/{B}/{sid}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('\n'.join(rep)); print(len(rep))
