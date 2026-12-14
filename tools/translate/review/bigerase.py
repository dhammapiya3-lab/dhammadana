"""상자가 함께 지우는 큰 그림 덩어리 찾기: nobig 을 켰을 때 그림이 달라지는 상자 (이미 nobig·cover 인 것은 뺌)
python3 tools/translate/review/bigerase.py 책 [이야기..]  → 이야기 쪽 상자 rect 달라진넓이(800px)"""
import json,glob,os,sys,numpy as np
from _p import SB,REV
from render import render
book=sys.argv[1]; want=sys.argv[2:]
for f in sorted(glob.glob(f'{SB}/ko/{book}/*.json')):
    sid=os.path.basename(f)[:-5]
    if want and not any(sid.startswith(w) for w in want): continue
    for n,pg in enumerate(json.load(open(f)),1):
        src=f'{REV}/{book}/{sid}/{n:02d}.jpg'
        for i,b in enumerate(pg['boxes']):
            if not b.get('rect') or b.get('nobig') or b.get('cover') or b.get('parts'): continue
            e=dict(b,ko=' ')
            a=np.asarray(render(src,[e]).convert('L')).astype(np.int16); c=np.asarray(render(src,[dict(e,nobig=True)]).convert('L')).astype(np.int16)
            k=(a.shape[1]/800)**2; d=int((np.abs(a-c)>30).sum()/k)
            if d>150: print(sid[:2],n,i,b['rect'],d)
