"""덮개 안 남은 점·선 찾기(라사와히니 5회차, 12-11): 글을 빼고 덮개만 그린 뒤, rect 상자 안쪽(가장자리 5px 빼고)에서 덮개 색과 크게 다른 작은 덩어리를 찾음.
실행: cd tools/translate && PYTHONPATH=.:../../pipeline python3 specks.py 책 > 목록.txt  (이야기 쪽 상자번호 x y w h 넓이, 800px 기준)
걸리는 것 대부분은 일부러 그림을 메운 덮개·되살린 테두리 선 → 잘라 보고 판단. 상자 가장자리에 붙은 꼬리 자국은 못 잡으니 눈으로도 봄."""
import json,glob,os,sys,cv2,numpy as np
sys.path.insert(0,'.')
from paths import SB,REV
from render import render
book=sys.argv[1]; out=[]
for f in sorted(glob.glob(f'{SB}/ko/{book}/*.json')):
    sid=os.path.basename(f)[:-5]
    for n,pg in enumerate(json.load(open(f)),1):
        bx=[dict(b,ko=' ') if b.get('ko') else b for b in pg['boxes']]
        bx=[b for b in bx if not b.get('parts')]
        im=np.asarray(render(f'{REV}/{book}/{sid}/{n:02d}.jpg',bx).convert('L')).astype(np.int16)
        H,W=im.shape; k=W/800
        for i,b in enumerate(pg['boxes']):
            if not b.get('rect') or b.get('ellipse'): continue
            x0,y0,x1,y1=[int(round(v*k)) for v in b['rect']]; m=int(5*k)   # 가장자리 5px 빼고 안쪽만
            a=im[y0+m:y1-m, x0+m:x1-m]
            if a.size<100: continue
            med=np.median(a); d=(np.abs(a-med)>45).astype(np.uint8)
            nc,lab,st,_=cv2.connectedComponentsWithStats(d)
            for c in range(1,nc):
                x,y,w,h,ar=st[c]
                if 3<=ar<=400: out.append((sid,n,i,round((x0+m+x)/k),round((y0+m+y)/k),w,h,ar))
for o in out: print(*o)
print('합계',len(out),file=sys.stderr)
