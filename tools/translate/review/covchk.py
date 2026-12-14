"""덮개(cover 색) 상자의 둘레 색과 차이 재기: 둘레(상자 밖 4~12px)의 중앙값과 덮개 색 차이, 둘레 표준편차
python3 tools/translate/review/covchk.py 책 [이야기..]  → 이야기 쪽 상자 차이 표준편차 (차이 8 넘고 표준편차 15 아래 = 바탕 단순한데 색 다름)"""
import json,glob,os,sys,cv2,numpy as np
from _p import SB,REV
book=sys.argv[1]; want=sys.argv[2:]
for f in sorted(glob.glob(f'{SB}/ko/{book}/*.json')):
    sid=os.path.basename(f)[:-5]
    if want and sid not in want: continue
    for n,pg in enumerate(json.load(open(f)),1):
        im=cv2.imread(f'{REV}/{book}/{sid}/{n:02d}.jpg')[:,:,::-1].astype(np.int16); H,W=im.shape[:2]; k=W/800
        for i,b in enumerate(pg['boxes']):
            c=b.get('cover'); r=b.get('rect')
            if not c or not r or b.get('label'): continue
            x0,y0,x1,y1=[int(v*k) for v in r]; a,e=int(4*k),int(12*k)
            m=np.zeros((H,W),bool); m[max(0,y0-e):y1+e,max(0,x0-e):x1+e]=1; m[max(0,y0-a):y1+a,max(0,x0-a):x1+a]=0
            px=im[m]; med=np.median(px,0); d=float(np.abs(med-np.array(c)).max()); sd=float(px.std(0).max())
            flag='*' if d>8 and sd<15 else ''
            print(sid,n,i,round(d),round(sd),flag)
