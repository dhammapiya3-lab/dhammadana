# 지우는 네모 안에 원본 영어 획이 남은 곳 찾기 (원본 크기)
import sys,json,glob,os,cv2,numpy as np; sys.path.insert(0,'/home/claude/sb/pipeline'); cv2.setNumThreads(1)
from render import render
from concurrent.futures import ProcessPoolExecutor
def one(a):
    s,n,bs,o=a; im=cv2.imread(o); W=im.shape[1]; k=W/800; out=[]
    B=[{**b,'ko':' '} for b in bs if b.get('wipe') or b.get('cover')]
    if not B: return s,n,out
    g=render(o,B); g=np.asarray(g.convert('RGB'))[...,::-1] if not isinstance(g,np.ndarray) else g
    for b in B:
        for r in (b.get('wipe') or [b['rect']]):
            x0,y0,x1,y1=[int(v*k) for v in r]; c=cv2.cvtColor(g[y0:y1,x0:x1].copy(),cv2.COLOR_BGR2GRAY)
            if b.get('dark'): c=255-c
            m=((np.percentile(c,60)-c.astype(int))>60).astype(np.uint8); N,l,st,_=cv2.connectedComponentsWithStats(m)
            for i in range(1,N):
                x,y,w,h,ar=st[i]
                if ar>60 and h>10 and w<260: out.append((round((x0+x)/k),round((y0+y)/k),round(w/k),round(h/k),bool(x==0 or y==0 or x+w>=x1-x0 or y+h>=y1-y0)))
    return s,n,out
J=[]
BOOK=os.environ.get('BOOK','Perfections'); ONLY=os.environ.get('ONLY','').split()   # BOOK=책 이면 원본은 cache/orig/<책>, ONLY='01 02' 로 편을 고름
for f in sorted(glob.glob(f'/home/claude/sb/ko/{BOOK}/*.json')):
    s=os.path.basename(f)[:-5]
    if ONLY and s[:2] not in ONLY: continue
    for n,p in enumerate(json.load(open(f)),1): J.append((s,n,p['boxes'],('/home/claude/orig/' if BOOK=='Perfections' else f'/home/claude/sb/cache/orig/{BOOK}/images/')+os.path.basename(p['img'])))
if __name__=='__main__':
    with ProcessPoolExecutor(2) as ex:
        for s,n,o in ex.map(one,J):
            if o: print(s[:2],n,o[:8],len(o))
