"""아잔 차(Ajahn-Chah)용 — common_pf 와 같고 BK 만 다름. DE = 검은 판 위 밝은 글"""
from common_pf import *
import common_pf as _p
BK='Ajahn-Chah'
def DE(r,ko,em=17,t=None,**k): return E(r,ko,em=em,t=t,dark=True,**k)
def go(SID,T,**k): _p.BK=BK; _p.go(SID,T,**k)
from common_mh import _w
def _brk(text,z,W):
    """W = 줄마다 쓸 수 있는 너비(줄 수 = len(W)). 고르게, 되도록 쉼표·마침표·이음말(고·며·서·자·면) 뒤에서 끊고 꾸미는 말 뒤는 피함. '/' = 꼭 끊는 자리"""
    ws=[]; text=text.replace('아잔 ','아잔\u00a0').replace('왓 빠','왓\u00a0빠')   # '아잔 ○'·'왓 빠○'는 줄 끝에서 가르지 않음
    for i,s in enumerate(text.split('/')):
        if i: ws[-1]+='/'
        ws+=[x for x in s.split(' ') if x]
    n=len(ws); N=len(W); best={(0,0):(0,None,'')}
    def pen(q):
        q=q.rstrip('/”’'); c=q[-1]
        if c in '.?!': return -0.12
        if c in ',:': return -0.09
        return -0.02 if c in '고며서자면니' else 0.05 if c in '의한던운된큰' else 0.0
    for i in range(n):
        for k in range(N):
            if (i,k) not in best: continue
            for j in range(i+1,n+1):
                l=' '.join(ws[i:j]).rstrip('/'); L=_w(l,z)
                if L>W[k]: break
                m=max(W); c=best[(i,k)][0]+((W[k]-L)/m)**2*(0.4 if j==n else 1)+(pen(ws[j-1]) if j<n else 0)+(0.15 if j==n and L<0.35*W[k] else 0)
                if (j,k+1) not in best or c<best[(j,k+1)][0]: best[(j,k+1)]=(c,i,l)
                if ws[j-1].endswith('/'): break
    if (n,N) not in best: return None
    c0=best[(n,N)][0]; out=[]; j=n; k=N
    while j: c,i,l=best[(j,k)]; out.append(l); j=i; k-=1
    return c0,'\n'.join(out[::-1]).replace('\u00a0',' ')
def A(r,pn,text,emax=17.5,ch=32,mg=6,mx=8,up=0,**k):
    """r = 영어 지우는 네모, pn = 판 테두리 네모(800px), ch = 판 모서리가 깎인 길이(그 높이에서는 줄을 짧게), mg = 테두리와의 틈.
    줄바꿈 없는 글을 가장 큰 크기로, 모서리에 닿지 않게 앉힘"""
    w=pn[2]-pn[0]-2*mg; h=pn[3]-pn[1]; z=emax; t=None
    while z>9 and not t:
        lh=z*1.31; C=[]
        for n in range(1,mx+20):
            if lh*n+2*mg-lh*0.22>h: break
            W=[]
            for q in range(n):
                y=h/2+(q-(n-1)/2)*lh; d=min(y,h-y)-lh*0.36
                W.append(w-2*max(0,ch-d))
            b=_brk(text,z*1.05,W)
            if b: C.append(b)
        if C: t=min(C)[1]
        else: z-=0.25
    if z<15.5: print('작음',z,t.split('\n')[0])
    c=(pn[1]+pn[3])/2-up+0.10*z; H=z*1.34*(t.count('\n')+1)+8
    b=E(r,t,z,[pn[0]-4,int(c-H/2),pn[2]+4,int(c+H/2)],**k); return b
def DA(r,pn,text,emax=17.5,**k): return A(r,pn,text,emax,dark=True,**k)
def PT(name,r): return dict(patch=f'fix/Ajahn-Chah/patch/{name}.png',patch_rect=list(r),rect=list(r),ko=' ',align='center')
def TB(r,pn,title,body,te=19,emax=17,ch=24,mg=10,o=False,gap=2,up=0,dark=False,zmin=6,mgx=None,**k):
    """제목+본문을 한 판에. r = 영어 전체를 지우는 네모, pn = 판 테두리(800px), te = 제목 크기, ch = 깎인 모서리, o=True = 둥근 판(pn = 원을 감싼 네모)"""
    h=pn[3]-pn[1]; w0=pn[2]-pn[0]-2*(mg+6 if mgx is None else mgx); tn=title.count('\n')+1
    def wid(y):
        if o: R=h/2; return max(0,2*(max(0,R*R-(abs(y-R)+0.0)**2))**.5-2*mg-4)
        return w0-2*max(0,ch-min(y,h-y))
    z=emax; t=None
    while z>zmin and not t:
        lh=z*1.31; th=te*1.29*tn+gap; C=[]
        for n in range(1,14):
            H=th+lh*n
            if H+2*mg-lh*0.25>h: break
            y0=(h-H)/2
            if not all(_w(q,te*1.05)<=wid(y0+te*0.2)+6 for q in title.split('\n')[:1]): continue
            W=[min(wid(y0+th+lh*q+lh*0.1),wid(y0+th+lh*(q+1)-lh*0.1)) for q in range(n)]
            if min(W)<40: continue
            b=_brk(body,z*1.05,W)
            if b: C.append((b[0],b[1],H,th))
        if C: _,t,H,th=min(C)
        else: z-=0.25
    print('제목판',z,title[:12])
    top=pn[1]+(h-H)/2-up; c1=top+te*1.29*tn/2+0.10*te; c2=top+th+(H-th)/2+0.10*z
    a=te*1.34*tn+8; bh=z*1.34*(t.count('\n')+1)+8
    return [E(r,title,te,[pn[0]-6,int(c1-a/2),pn[2]+6,int(c1+a/2)],dark=dark,**k),
            FR([pn[0]-4,int(c2-bh/2),pn[2]+4,int(c2+bh/2)],t,z,dark=dark)]
def DTB(*a,**k): return TB(*a,dark=True,**k)
import zoomplate as _z
def ZT(s,n,r,pn,bx,title,body,sc=1.25,ax=.5,ay=.5,te=19,dark=False,zk={},top=0,side=0,**k):
    """판을 sc 배로 키워 얹고 제목·본문을 앉힘 (zoomplate.py). r = 영어 지우는 네모, pn = 판 테두리, bx = 무늬까지 감싼 네모"""
    f,pr,p=_z.zoom(s,n,pn,bx,[r],sc,ax,ay,dark=dark,**zk)
    p=[p[0]+side,p[1]+top,p[2]-side,p[3]]   # top = 판 위쪽에 남겨 두는 높이(그대로 두는 글자 줄 등), side = 양옆에 비우는 너비(무늬)
    b=TB(p,p,title,body,te=te,dark=dark,**k) if title else [A(p,p,body,dark=dark,**k)]
    x=b[0]; t0=dict(wipe=[],rect=x['parts'][0]['rect'],ko=x['parts'][0]['ko'],align='center',em=x['em'],fs=round(x['em']*1.05,1),dark=dark)
    return [dict(patch=f,patch_rect=pr,rect=pr,ko=' ',align='center'),t0]+b[1:]
def DZT(*a,**k): return ZT(*a,dark=True,**k)
