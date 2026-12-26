# 글자 자리가 아닌데 원본과 달라진 곳: python3 dm.py 책 → 책.dm
import json,glob,os,sys,cv2,numpy as np
from multiprocessing import Pool
S='/home/claude/sb/'; B=sys.argv[1]
def go(f):
    sid=os.path.basename(f)[:-5]; r=[]
    for n,p in enumerate(json.load(open(f)),1):
        o=cv2.imread(f'/home/claude/rev/{B}/{sid}/{n:02d}.jpg'); l=cv2.imread(f'{B}/{sid[:2]}-{n:02d}.jpg')
        if o is None or l is None: continue
        W=800; H=round(o.shape[0]*W/o.shape[1]); o=cv2.resize(o,(W,H),interpolation=cv2.INTER_AREA); l=cv2.resize(l,(W,H),interpolation=cv2.INTER_AREA)
        if 0 and sid[:2] in('02','03'):
            a,b_=(cv2.cvtColor(q,6).astype(np.float32) for q in(l,o)); M=np.eye(2,3,dtype=np.float32)
            try: _,M=cv2.findTransformECC(a,b_,M,cv2.MOTION_AFFINE,(3,60,1e-5),None,5); o=cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
            except cv2.error: r.append(f"{sid[:2]}-{n} D맞춤실패 0 D @0,0,10,10"); continue
        d=cv2.absdiff(cv2.GaussianBlur(o,(3,3),0),cv2.GaussianBlur(l,(3,3),0)).max(2); m=(d>32).astype(np.uint8)
        # 새 그림에서 얼룩이 둘레보다 튀는 곳: 원본은 민바탕인데 지금은 아님(획이 새로 생김)
        og=cv2.cvtColor(o,6); lg=cv2.cvtColor(l,6)
        flat=lambda g:cv2.morphologyEx(g,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8))
        new=((flat(lg).astype(int)-flat(og))>28).astype(np.uint8)&cv2.dilate(m,np.ones((3,3),np.uint8))
        for b in p['boxes']:
            if b.get('rect') and b.get('ko'):
                x0,y0,x1,y1=map(int,b['rect']); new[max(0,y0-2):y1+3,max(0,x0-2):x1+3]=0
        N,L,st,_=cv2.connectedComponentsWithStats(cv2.dilate(new,np.ones((5,5),np.uint8)))
        for k in range(1,N):
            x,y,w,h,a=st[k]; c=int(new[y:y+h,x:x+w][L[y:y+h,x:x+w]==k].sum())
            if c>=9 and x>6 and y>6 and x+w<W-6 and y+h<H-6 and w<250 and h<200: r.append(f"{sid[:2]}-{n} D{c} 0 D @{x},{y},{w},{h}")
    return r
if __name__=='__main__':
    with Pool(2) as P, open(B+'.dm','w') as F:
        for r in P.imap(go,sorted(glob.glob(f'{S}ko/{B}/*.json'))):
            for x in r: F.write(x+'\n')
    print(sum(1 for _ in open(B+'.dm')))
