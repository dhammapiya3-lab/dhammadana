"""반떼 지 자서전(Bhante-G)용 (2026-12-26). 좌표는 모두 800px 그림 그대로.
P(지우는 네모, 글 쓰는 네모, 글, em=가장 큰 크기, a='l'|'c'|'r', dark) — 글은 줄바꿈 없이 적고 \\n 은 문단 나눔. 들어가는 가장 큰 글씨와 고른 줄바꿈(쉼표·마침표 뒤를 좋아함)을 저절로 정함.
TT(지우는 네모, 글 쓰는 네모, 글, em) — 줄바꿈을 내가 정하는 제목·짧은 글. go(SID,T) 로 그림"""
import sys; sys.path.insert(0,'/home/claude/sb/tools/translate/examples')
import common_pf as _p
from common_pf import *
from common_mun import _d,_R
BK=_p.BK='Bhante-G'
_A={'l':'left','c':'center','r':'right'}
def _w(s,em,_c={}):
    k=round(em*4.2)
    if k not in _c: _c[k]=_R.Fonts(k)
    return _c[k].width(_d,s)/4
def wrap(par,em,w):
    """한 문단을 폭 w 안에서 고르게 끊기(마지막 줄은 짧아도 됨, 낱말 하나만 남지 않게)"""
    v=par.split(' '); n=len(v); B=[(0,None)]+[(1e18,None)]*n
    for j in range(1,n+1):
        for i in range(j-1,-1,-1):
            x=_w(' '.join(v[i:j]).replace('_',' '),em)
            if x>w: break
            g=(w-x)/w; c=B[i][0]+((0 if g<.55 else (g-.5)**2*3) if j==n else g*g*4)+.04
            if j<n and v[j-1][-1] in ',.!?”’': c-=.10
            if j<n and j-i>1 and v[j-2][-1] in '.!?”': c+=.35   # 새 문장 첫 낱말 하나만 줄 끝에 남지 않게
            if c<B[j][0]: B[j]=(c,i)
    if B[n][1] is None: return None
    o=[]; j=n
    while j: i=B[j][1]; o.append(' '.join(v[i:j]).replace('_',' ')); j=i
    return o[::-1]
def P(r,t,ko,em=21,a='l',dark=False,gap=.45,**k):
    w=t[2]-t[0]-8; h=t[3]-t[1]-4; ps=ko.split('\n')
    while em>11:
        L=[wrap(p,em,w*.985) for p in ps]
        if all(L) and em*1.05*1.25*sum(map(len,L))+(len(ps)-1)*em*gap<=h: break
        em-=.25
    if em<16: print('작음',em,ko[:20])
    H=em*1.05*1.25*sum(map(len,L))+(len(ps)-1)*em*gap; y=(t[1]+t[3])/2-H/2; rs=[] if not r else r if isinstance(r[0],(list,tuple)) else [r]
    out=[EK(list(q),dark=dark,**k) for q in rs]
    for l in L:
        hh=em*1.05*1.25*len(l); f=FR([t[0],y,t[2],y+hh],'\n'.join(l),em,dark=dark); f['align']=_A[a]; out.append(f); y+=hh+em*gap
    return out
def TT(r,t,ko,em,a='c',dark=False,**k):
    f=FR(list(t),ko,em,dark=dark); f['align']=_A[a]; return [EK(list(r),dark=dark,**k),f]
def go(SID,T,**k): _p.go(SID,{n:[b for x in v for b in (x if isinstance(x,list) else [x])] for n,v in T.items()},**k)
def PB(sid,n,R):
    """patch_bg.py 로 만든 조각을 덧댐(영어는 조각 안에서 이미 지워짐). R=조각 자리"""
    return dict(patch=f'fix/Bhante-G/patch/{sid}-{n:02d}.png',patch_rect=list(R),rect=list(R),ko=' ',align='center')
def PT(t,ko,em=18,**k): return P([],t,ko,em,**k)
def LB(r,ko,em=13,cover=(250,246,232)):
    """그림에 그려 넣은 영어 간판 곁의 작은 한글 이름표(영어는 지우지 않음)"""
    return C(list(r),ko,cover=list(cover),whole=True,em=em,label=True,dark=False)
