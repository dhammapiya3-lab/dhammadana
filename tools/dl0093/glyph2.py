import re,numpy as np,cv2,ov,sys
from lib import *
from PIL import Image,ImageDraw
H=re.compile('[가-힣]')
def wr(c,adv):
    if H.match(c): return (int(adv*.86),int(adv*1.14)+1,adv,1.0)
    if c==' ': return (3,int(adv*2.2),adv*.45,.01)
    if ord(c)>0x2e80: return (int(adv*.7),int(adv*1.25),adv,.3)
    if c in '.,\'"!?;:·’‘': return (3,int(adv*.9),adv*.4,.05)
    return (4,int(adv*1.1),adv*.5,.05)
X=[];lab=[];pos=[];fail=0
for n in ov.P:
    if n in(7,8,175): continue
    G=255-np.array(Image.open(f'p/{n+1:03d}.png').convert('L')).astype(np.float32)
    for l,(a,b) in ov.lines(n):
        if l.startswith('#'): continue
        t=clean(l).strip(); L=G[max(0,a-3):b+4,15:-15]; 
        nh=sum(1 for c in t if H.match(c))
        if nh<3: continue
        small=l.startswith('* ') or n in(126,131,33,9,10,50) and (b-a)<27
        m=L>90; col=m.sum(0).astype(float); c=np.where(col>0)[0]; x0,x1=c[0],c[-1]+1
        g=np.where(np.diff(c)>75)[0]
        if len(g) and (c[g[0]]-x0)>150: x1=c[g[0]]+1
        best=None
        for adv in (26.5,28,29.5) if not small else (23,24.5,26):
            W=x1-x0+6; ink=np.concatenate([[0]*3,col[x0:x1],[0]*4]); INF=1e9
            D=np.full(W+1,INF);D[0:4]=0;BK=[]
            if W<80: continue
            for ch in t:
                lo,hi,mu,k=wr(ch,adv);N=np.full(W+1,INF);bk=np.zeros(W+1,int)
                for w in range(lo,hi+1):
                    v=np.full(W+1,INF);v[w:]=D[:W+1-w]+k*(w-mu)**2*.25
                    if ch==' ':
                        cs=np.cumsum(np.concatenate([[0],ink]));v[w:]+=(cs[w:W+1]-cs[:W+1-w])*3
                    z=v<N;N[z]=v[z];bk[z]=w
                N+=ink[:W+1]*1.5 if len(ink)>=W+1 else 0
                D=N;BK.append(bk)
            e=W-6+int(np.argmin(D[W-6:])) if W>6 else W
            if best is None or D[e]<best[0]: best=(D[e],e,BK)
        if best is None: continue
        v,e,BK=best
        if v>=1e8: fail+=1;continue
        cut=[e]
        for bk in BK[::-1]: cut.append(cut[-1]-bk[cut[-1]])
        cut=cut[::-1]
        for k,ch in enumerate(t):
            if not H.match(ch): continue
            u0=x0-3+cut[k];u1=x0-3+cut[k+1];g=L[:,max(0,u0):u1];m=g>80
            r=np.where(m.any(1))[0];c=np.where(m.any(0))[0]
            if len(r)<6 or len(c)<5: continue
            cx=(c[0]+c[-1])//2;cy=(r[0]+r[-1])//2;q=np.zeros((36,36),np.float32);gg=g[r[0]:r[-1]+1,c[0]:c[-1]+1]
            if gg.shape[0]>36 or gg.shape[1]>36: continue
            oy=(36-gg.shape[0])//2;ox=(36-gg.shape[1])//2;q[oy:oy+gg.shape[0],ox:ox+gg.shape[1]]=gg
            X.append(cv2.GaussianBlur(q,(0,0),1.0));lab.append(ch);pos.append((n,a,max(0,u0)+15,u1+15,b,t[max(0,k-5):k]+'['+ch+']'+t[k+1:k+6],l.startswith('**'),small))
print(len(X),'못 나눔',fail)
def nm(Y): Y=Y.reshape(len(Y),-1);Y=Y-Y.mean(1,keepdims=True);return Y/(np.linalg.norm(Y,axis=1,keepdims=True)+1e-6)
A=np.array(X);L=np.array(lab);V=nm(A)
U=sorted(set(lab));ix={u:i for i,u in enumerate(U)};li=np.array([ix[l] for l in lab])
T=nm(np.array([np.median(A[L==u],0) for u in U]))
S=np.full((len(A),len(U)),-1.,np.float32)
for dy in(-1,0,1):
    for dx in(-1,0,1): S=np.maximum(S,nm(np.roll(A,(dy,dx),(1,2)))@T.T)
own=S[np.arange(len(A)),li];B=S.copy();B[np.arange(len(A)),li]=-1;bi=B.argmax(1);bv=B.max(1)
from collections import Counter
k=Counter(lab);gap=bv-own
print('자기 모양과 닮음 중앙값',np.median(own),'다른 글자가 더 닮음',(gap>0).sum())
c=[i for i in np.argsort(-gap) if gap[i]>-0.01 or own[i]<.72 ]
rare=[i for i in range(len(A)) if k[lab[i]]<=2]
c=list(dict.fromkeys(c));print(len(c),'드문',len(rare))
def sheet(c,fn):
    W=Image.new('RGB',(8*246,(len(c)+7)//8*44),'white');dr=ImageDraw.Draw(W)
    for q,i in enumerate(c):
        n,a,u0,u1,b,ctx,_,_=pos[i];g=Image.open(f'p/{n+1:03d}.png').convert('RGB').crop((u0-34,a-5,u1+34,b+6))
        x=q%8*246;y=q//8*44;W.paste(g,(x,y));dr.text((x+104,y),f'{lab[i]}/{U[bi[i]]}',font=ov.F,fill='red');dr.text((x+190,y+6),str(n),font=ov.G,fill='blue')
    W.save(fn);print(fn,W.size)
for z in range(0,min(len(c),1040),344): sheet(c[z:z+344],f'h{z//344}.png')
sheet(rare[:344],'hr.png')
