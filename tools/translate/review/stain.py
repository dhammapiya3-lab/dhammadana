"""글 둘레에 원본에 없던 얼룩(바탕색 바뀜) 찾기 — 글자 획을 없앤 바탕끼리 비교
python3 stain.py 책 원본폴더 한글폴더 [기준=9]  → 목록 + /tmp/stain_책_N.jpg (원본|한글|차이)"""
import cv2,glob,sys,numpy as np
from multiprocessing import Pool
B,O,K=sys.argv[1:4]; T=float(sys.argv[4]) if len(sys.argv)>4 else 9
k1=cv2.getStructuringElement(cv2.MORPH_RECT,(27,27))
def bg(i,op): return cv2.GaussianBlur(cv2.morphologyEx(cv2.GaussianBlur(i,(0,0),1.6),op,k1),(0,0),5)
def go(f):
    s='/'.join(f.split('/')[-2:]); a=cv2.imread(f'{O}/{s}'); b=cv2.imread(f)
    if a is None: return s,0,None
    b=cv2.resize(b,(a.shape[1],a.shape[0])) if a.shape!=b.shape else b
    d=[np.abs(bg(a,o).astype(np.float32)-bg(b,o)).max(2) for o in (cv2.MORPH_DILATE,cv2.MORPH_ERODE)]
    g=cv2.GaussianBlur(cv2.cvtColor(b,6),(0,0),14); m=np.where(g>120,d[0],d[1]); return s,float((m>T).sum()),(a,b,m)
if __name__=='__main__':
    with Pool(2) as p: R=p.map(go,sorted(glob.glob(f'{K}/*/*.jpg')))
    R=sorted([r for r in R if r[1]>500],key=lambda r:-r[1]); print(len(R),' '.join(f"{r[0][:2]}-{int(r[0][-6:-4])}:{int(r[1])}" for r in R))
    L=[]
    for s,n,(a,b,m) in R[:72]:
        r=[cv2.resize(x,(540,302)) for x in (a,b,cv2.applyColorMap(np.clip(m*6,0,255).astype(np.uint8),2))]
        c=np.hstack(r); cv2.putText(c,f'{s[:2]}-{int(s[-6:-4])}',(2,14),0,.5,(0,0,255),2); L.append(c)
    for i in range(0,len(L),6): cv2.imwrite(f'/tmp/stain_{B}_{i//6}.jpg',np.vstack(L[i:i+6]),[1,85])
