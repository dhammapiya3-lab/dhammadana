"""지우는 네모(rect) 가장자리에서 원본 그림을 건드린 곳 찾기: edgechk.py 책 [이야기..]
글을 빼고 그린 그림과 원본의 차이가 네모 가장자리 띠(안 3px~밖 6px)에 몰린 곳 → 이야기 쪽 네모 변 넓이. (2026-12-23, 아잔 만)"""
import sys,json,glob,os,cv2,numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
from paths import SB,REV
from render import render
bk=sys.argv[1]; only=sys.argv[2:]; tot=0
for f in sorted(glob.glob(f'{SB}/ko/{bk}/*.json')):
    sid=os.path.basename(f)[:-5]
    if only and sid not in only: continue
    for n,pg in enumerate(json.load(open(f)),1):
        bx=[]
        for b in pg['boxes']:
            b=dict(b,ko=' '); 
            if b.get('parts'): b['parts']=[dict(p,ko=' ') for p in b['parts']]
            bx.append(b)
        p=f'{REV}/{bk}/{sid}/{n:02d}.jpg'; o=cv2.imread(p).astype(np.int16)
        r=np.asarray(render(p,bx).convert('RGB').resize((o.shape[1],o.shape[0])))[:,:,::-1].astype(np.int16)
        d=(np.abs(o-r).max(2)>28).astype(np.uint8); H,W=d.shape
        for b in pg['boxes']:
            if not b.get('rect'): continue
            x0,y0,x1,y1=b['rect']
            for nm,(a,c,e,g) in dict(왼=(x0-6,y0-6,x0+3,y1+6),오=(x1-3,y0-6,x1+6,y1+6),위=(x0-6,y0-6,x1+6,y0+3),아래=(x0-6,y1-3,x1+6,y1+6)).items():
                s=int(d[max(0,c):g,max(0,a):e].sum())
                if s>=10: print(sid,n,b['rect'],nm,s); tot+=1
print('합계',tot)
