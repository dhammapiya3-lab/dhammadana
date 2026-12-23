"""아잔 리 자서전(Ajahn-Lee)용 — common_pf 와 같음(정한 크기 그대로, 글 0.15배 올림). go(SID,T) 로 그림"""
import sys; sys.path.insert(0,'/home/claude/sb/tools/translate/examples')
import common_pf as _p
from common_pf import *
BK=_p.BK='Ajahn-Lee'
def PT(n,r): return dict(patch=f'fix/Ajahn-Lee/patch/{n}.png',patch_rect=r,rect=r,ko=' ',align='center')
# --- 11편부터: 작은 글 카드 키우기(render.py stretch). CARD(원래 카드 네모, 새 네모, 모양) — 800px 좌표. 글은 FR 이나 E(…, t=새 자리)
import numpy as _np, cv2 as _cv
def oval(o,p=2.6,k=60):
    """둥근 모양(잎 테두리 카드): p 가 클수록 네모에 가까움"""
    cx,cy,a,b=(o[0]+o[2])/2,(o[1]+o[3])/2,(o[2]-o[0])/2-1,(o[3]-o[1])/2-1; t=_np.linspace(0,2*_np.pi,k,endpoint=False); f=lambda v:_np.sign(v)*abs(v)**(2/p)
    return [[round(float(cx+a*f(_np.cos(u))),1),round(float(cy+b*f(_np.sin(u))),1)] for u in t]
def shape(sid,n,o,seed=None,tol=9,grow=3,warm=None):
    """카드 바탕색에서 번져 나가 테두리까지의 모양을 저절로 찾음(글자 구멍은 메움). warm=수: 푸른 바탕 위 누런 카드는 (빨강-파랑)>수 로 찾음"""
    from paths import REV
    A=_cv.imread(f'{REV}/{BK}/{sid}/{n:02d}.jpg'); A=_cv.bilateralFilter(A,5,20,3); z=_np.zeros((A.shape[0]+2,A.shape[1]+2),_np.uint8)
    if warm is None: _cv.floodFill(A,z,tuple(seed),0,(tol,)*3,(tol,)*3,4|_cv.FLOODFILL_MASK_ONLY|(255<<8)); m=z[1:-1,1:-1]
    else: m=((A[...,2].astype(int)-A[...,0])>warm).astype(_np.uint8)*255
    K=_np.zeros_like(m); K[o[1]:o[3],o[0]:o[2]]=1; m*=K
    m=_cv.morphologyEx(m,_cv.MORPH_CLOSE,_np.ones((5,5),_np.uint8)); c=max(_cv.findContours(m,_cv.RETR_EXTERNAL,_cv.CHAIN_APPROX_NONE)[0],key=_cv.contourArea); m[:]=0; _cv.drawContours(m,[c],-1,255,-1)
    m=_cv.dilate(m,_cv.getStructuringElement(_cv.MORPH_ELLIPSE,(2*grow+1,)*2)); c=max(_cv.findContours(m,_cv.RETR_EXTERNAL,_cv.CHAIN_APPROX_NONE)[0],key=_cv.contourArea); c=_cv.approxPolyDP(c,0.6,True)[:,0]
    return [[int(x),int(y)] for x,y in c]
def CARD(o,r,poly=None,f=1.0): return dict(stretch=[list(o),list(r)],poly=poly,f=f,rect=list(r),ko=' ',align='center')
def scroll(o,w=17,a=13,b=13):
    """두루마리 모양: 양쪽 막대는 온 높이, 종이는 위 a·아래 b 만큼 안쪽. 새 종이가 옛 막대 끝까지 덮게 새 네모를 위아래로 넉넉히"""
    x0,y0,x1,y1=o; return [[x0,y0],[x0+w,y0],[x0+w,y0+a],[x1-w,y0+a],[x1-w,y0],[x1,y0],[x1,y1],[x1-w,y1],[x1-w,y1-b],[x0+w,y1-b],[x0+w,y1],[x0,y1]]
def INP(*rs,thr=90,grow=2.5,core=1):
    """그림 위에 바로 얹힌 굵고 진한 글자 지우기(render.py inp). core=0 이면 줄표 같은 가는 획도. 글은 뒤에 FR 로"""
    return dict(inp=[list(r) for r in rs],ithr=thr,igrow=grow,icore=core,rect=[min(r[0] for r in rs),min(r[1] for r in rs),max(r[2] for r in rs),max(r[3] for r in rs)],ko=' ',align='center')
