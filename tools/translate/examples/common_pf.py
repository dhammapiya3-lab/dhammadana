"""열 가지 바라밀(Perfections)용 — common_mun 과 같되 글을 글씨 크기의 0.15배 올려 가운데로(글꼴이 아래로 처지는 것 바로잡음)"""
import sys; sys.path.insert(0,'/home/claude/sb/tools/translate/examples')
import common_mun as _c
from common_mun import *
BK='Perfections'
def E(r,ko,em=20,t=None,**k):
    b=_c.E(r,ko,em=em,t=t,**k)
    for p in b.get('parts') or []:
        d=round(0.15*b['em']); p['rect']=[p['rect'][0],p['rect'][1]-d,p['rect'][2],p['rect'][3]-d]
    return b
def EL(r,ko,em=20,t=None,**k): return E(r,ko,em=em,t=t,align='left',**k)
def go(SID,T,**k):
    AUTO(T,SID,book=BK,**k)
    for bs in T.values():
        for b in bs:
            if b.get('ko','').strip() and b.get('em') and not b.get('cover'): b['fs']=round(b['em']*1.05,1)   # 정한 크기 그대로(16 아래로도)
    run(SID,T,book=BK)
def FR(r,ko,em,angle=0,dark=False):
    """지우지 않고 글만(크기 그대로, 기울기 angle: + = 왼쪽 아래에서 오른쪽 위로)"""
    d=0 if angle else round(0.15*em)
    c=(r[1]+r[3])/2; h=max(r[3]-r[1],em*1.32*(ko.count('\n')+1)+em*0.4); r=[r[0],c-h/2,r[2],c+h/2]
    return dict(wipe=[],rect=[int(r[0]),int(r[1])-d,int(r[2]),int(r[3])-d],ko=ko,align='center',em=em,fs=round(em*1.05,1),dark=dark,**({'angle':angle} if angle else {}))
def RC(cx,cy,w,h,ko,em,angle,dark=False):
    """기운 글: 몽타주 한 장(1000px) 좌표의 가운데 (cx,cy), 가로 w 세로 h(800px)"""
    if cy>=564: cy-=566
    cx*=0.8; cy*=0.8
    return FR([cx-w/2,cy-h/2,cx+w/2,cy+h/2],ko,em,angle,dark)
def CELL(r,ko,em,cover=[243,240,226]): return [C(list(r),' ',cover=list(cover),whole=True),FR(r,ko,em)]
