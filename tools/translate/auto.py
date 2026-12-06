"""A(rect,ko): 원본 글 상자의 대략 자리(800px). 상자 바탕을 flood 로 찾으면 seed, 못 찾으면 안쪽으로 줄인 rect."""
import paths
import cv2, numpy as np
from boxes import flood
_cache={}
def resolve(img_path, T):
    im=cv2.imread(img_path)
    out=[]
    for x in T:
        if isinstance(x,dict) and x.get('_auto'):
            x0,y0,x1,y1=x['_auto']; ko=x['ko']; ra=(x1-x0)*(y1-y0); hit=None
            for sx,sy in [(x0+5,y0+5),(x1-5,y0+5),(x0+5,y1-5),(x1-5,y1-5),((x0+x1)//2,y0+4),((x0+x1)//2,y1-4)]:
                fl,full=flood(im,[sx,sy]); ys,xs=np.where(full>0)
                if len(xs) and 0.7*ra<len(xs)<1.35*ra and abs(xs.min()-x0)<25 and abs(xs.max()-x1)<25: hit=[sx,sy]; break
            d={k:v for k,v in x.items() if k not in('_auto',)}
            if hit: d['seed']=hit
            else:
                p=6; d['rect']=[x0+p,y0+p,x1-p,y1-p]
            d.setdefault('align','center'); out.append(d)
        else: out.append(x)
    return out
def A(r,ko,**k): return dict(_auto=r,ko=ko,**k)
