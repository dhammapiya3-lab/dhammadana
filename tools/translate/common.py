import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import SB, REV
from build import build
C=lambda r,ko=None,**k: dict({'rect':r,'ko':ko,'cover':'S','align':'center',**k})
L=lambda r,ko=None,**k: C(r,ko,**{'align':'left',**k})
import numpy as np
from PIL import Image
def samp(book,SID,n,r):
    a=np.array(Image.open(f'{REV}/{book}/{SID}/{n:02d}.jpg').convert('RGB'))[r[1]+5:r[3]-5,r[0]+5:r[2]-5].reshape(-1,3); L=a.sum(1)
    return np.median(a[L>np.percentile(L,50)],0).astype(int).tolist()
def sampd(book,SID,n,r):
    a=np.array(Image.open(f'{REV}/{book}/{SID}/{n:02d}.jpg').convert('RGB'))[r[1]+5:r[3]-5,r[0]+5:r[2]-5].reshape(-1,3); L=a.sum(1)
    return np.median(a[L<np.percentile(L,50)],0).astype(int).tolist()
def run(SID,T,book='After-Awakening'):
    for n,bs in T.items():
        for b in bs:
            if b.get('cover')=='S': b['cover']=samp(book,SID,n,b['rect'])
            if b.get('cover')=='D': b['cover']=sampd(book,SID,n,b['rect']); b.setdefault('dark',True)
    o=json.load(open(f'{SB}/data/ocr/{book}/{SID}.json')); POST={}
    for n,p in enumerate(o,1):
        items=T.get(n,[])
        base=[None]*len(p['boxes']); rest=[]
        for b in items:
            b=dict(b)
            if '_seed' in b: i=b.pop('_seed'); base[i]=b.pop('ko'); POST[(n,i)]=b
            else: rest.append(b)
        T[n]=base+rest
    build(SID,T,book=book)
    pth=f'{SB}/ko/{book}/{SID}.json'; d=json.load(open(pth))
    for (n,i),kw in POST.items():
        k=sum(1 for j in range(i) if T[n][j]); d[n-1]['boxes'][k].update(kw)
    json.dump(d,open(pth,'w'),ensure_ascii=False,indent=1)

def H(r,title,body,em=16,hem=None,h=None,cover=None,align='center',**k):
    """제목을 큰 글씨로 따로 두는 글 판: r 위쪽에 제목, 아래에 본문"""
    hem=hem or round(em*1.6); h=h or round(hem*1.5)
    x0,y0,x1,y1=r
    return [C([x0,y0,x1,y0+h],title,em=hem,cover=cover,align=align,**k),
            C([x0,y0+h+2,x1,y1],body,em=em,cover=cover,align=align,**k)]

S=lambda r,ko,em=17,**k: C(r,ko,cover='S',whole=True,em=em,**k)            # 밝은 덮개, 가운데
SL=lambda r,ko,em=17,**k: C(r,ko,cover='S',whole=True,em=em,align='left',**k)  # 밝은 덮개, 왼쪽 맞춤
D=lambda r,ko,em=16,**k: C(r,ko,cover='D',whole=True,em=em,**k)            # 어두운 덮개(밝은 글)
X=lambda r,**k: C(r,' ',cover='S',whole=True,**k)                            # 글 없이 덮기만(남은 영어 지우기)

def M(x0,y0,x1,y1):
    """몽타주(1000px, 두 장 562+4) 좌표 → 800px 그림 좌표"""
    if y0>=564: y0-=566; y1-=566
    return [round(v*0.8) for v in (x0,y0,x1,y1)]
