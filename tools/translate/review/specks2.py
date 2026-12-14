"""specks.py 에서 원래 그림 그대로인 곳은 빼고 '새로 생긴' 점·얼룩만 (원본 같은 자리도 덮개 색과 다르면 뺌)
python3 tools/translate/review/specks2.py 책  → 이야기 쪽 상자 x y w h 넓이 (800px)"""
import json,glob,os,sys,cv2,numpy as np
from _p import SB,REV
from render import render
book=sys.argv[1]; out=[]
for f in sorted(glob.glob(f'{SB}/ko/{book}/*.json')):
    sid=os.path.basename(f)[:-5]
    for n,pg in enumerate(json.load(open(f)),1):
        bx=[dict(b,ko=' ') if b.get('ko') else b for b in pg['boxes'] if not b.get('parts')]
        src=f'{REV}/{book}/{sid}/{n:02d}.jpg'
        im=np.asarray(render(src,bx).convert('L')).astype(np.int16)
        og=cv2.imread(src,0).astype(np.int16)
        H,W=im.shape; k=W/800
        if og.shape!=im.shape: og=cv2.resize(og.astype(np.uint8),(W,H),interpolation=cv2.INTER_CUBIC).astype(np.int16)
        for i,b in enumerate(pg['boxes']):
            if not b.get('rect') or b.get('ellipse'): continue
            x0,y0,x1,y1=[int(round(v*k)) for v in b['rect']]; m=int(5*k)
            a=im[y0+m:y1-m,x0+m:x1-m]; o=og[y0+m:y1-m,x0+m:x1-m]
            if a.size<100: continue
            med=np.median(a)
            d=((np.abs(a-med)>45)&(np.abs(a-o)>30)).astype(np.uint8)   # 덮개와 다르고 원본과도 다른 곳 = 새로 생긴 것
            nc,lab,st,_=cv2.connectedComponentsWithStats(d)
            for c in range(1,nc):
                x,y,w,h,ar=st[c]
                if 3*k*k<=ar<=400*k*k: out.append((sid[:2],n,i,round((x0+m+x)/k),round((y0+m+y)/k),round(w/k),round(h/k),ar))
for o in out: print(*o)
print('합계',len(out),file=sys.stderr)
