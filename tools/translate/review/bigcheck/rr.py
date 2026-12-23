# rr.py 나올폴더 blank|full 쪽접두.. : 지금 ko 로 큰 원본에 그림 + 글줄 자리(lay.json)
import sys,json,os,copy; sys.path.insert(0,'/home/claude/sb/pipeline'); os.environ['OMP_THREAD_LIMIT']='1'
import cv2,render; render.check=lambda *a:[]; os.makedirs('/tmp/lay',exist_ok=True); cv2.setNumThreads(1)
from PIL import Image
from multiprocessing import Pool
import numpy as np
out,mode=sys.argv[1:3]; pre=sys.argv[3:]
def blank(bs):
    bs=copy.deepcopy(bs)
    for b in bs:
        if b.get('ko'): b['ko']=' '
        for p in b.get('parts') or []: p['ko']=' '
    return bs
def go(k):
    s,n=k.split('/'); bs=json.load(open(f'/home/claude/sb/ko/Mahasi/{s}.json'))[int(n)-1]['boxes']
    if mode=='blank': bs=blank(bs)
    g=render.render(f'/tmp/orig/{k}.jpg',bs)
    json.dump([dict(size=float(d['size']),lines=[[float(v) for v in l] for l in d.get('lines',[])],texts=d['texts']) for d in render.render.drawn],open(f'/tmp/lay/{s}_{n}.{mode}.json','w'),ensure_ascii=False)
    if isinstance(g,tuple): g=g[0]
    g=g if isinstance(g,Image.Image) else Image.fromarray(np.asarray(g)[...,::-1])
    os.makedirs(f'{out}/{s}',exist_ok=True); g.convert('RGB').save(f'{out}/{k}.jpg',quality=92)
if __name__=='__main__':
    L=[l.strip() for l in open('/tmp/big/list')]; L=[l for l in L if not pre or any(l.startswith(p) for p in pre)]
    with Pool(2) as p: p.map(go,L,chunksize=1)
    print(len(L))
