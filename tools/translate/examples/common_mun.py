"""아잔 만 책(Ajahn-Mun)용 (2026-12-23). common_mh 의 E·EL·EK 와 같되, 정한 줄 바꿈이 저절로 꺾이지 않게
글씨 크기를 글 자리(t)에 맞춰 미리 정함. 15 아래로 내려가면 알려 줌.
E(지우는 네모, 글, em=바라는 크기, t=글 쓰는 네모) / W(글, 네모) = 지우지 않고 글만"""
import sys; sys.path.insert(0,'/home/claude/sb/tools/translate/examples')
from common_mh import *
import common_mh as _mh
import render as _R
from PIL import Image as _I, ImageDraw as _D
_d=_D.Draw(_I.new('RGB',(10,10)))
def _fitem(ko,t,em):
    ls=ko.split('\n'); w=t[2]-t[0]-7; h=t[3]-t[1]-7; K=4
    while em>9:
        s=int(em*1.05*K); f=_R.Fonts(s)
        if all(f.width(_d,l)<=w*K*0.985 for l in ls) and s*1.25*len(ls)<=h*K: break
        em-=0.25
    if em<15: print('작음',em,ko[:20].replace('\n','/'))
    return em
def E(r,ko,em=20,t=None,**k):
    t=list(t or r); need=em*1.05*1.25*(ko.count('\n')+1)+9
    if t[3]-t[1]<need and k.pop('grow_t',True): c=(t[1]+t[3])/2; t[1]=int(c-need/2); t[3]=int(c+need/2+1)
    k.pop('grow_t',None)
    em=_fitem(ko,t,em)
    b=_mh.E(r,ko,em=em,t=t,**k)
    if em<16: b['max']=round(em*1.05,1)
    return b
def EL(r,ko,em=20,t=None,**k): return E(r,ko,em=em,t=t,align='left',**k)
def EM(rs,ko,em=20,t=None,**k):
    """지우는 네모 여럿 + 글 하나 → 목록(*EM(...))"""
    r=[min(a[0] for a in rs),min(a[1] for a in rs),max(a[2] for a in rs),max(a[3] for a in rs)]
    kk={x:y for x,y in k.items() if x not in('align','grow_t')}
    return [E(rs[0],ko,em=em,t=t or r,**k)]+[EK(a,**{x:y for x,y in kk.items()}) for a in rs[1:]]
