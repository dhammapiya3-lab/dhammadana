"""(가로 110·세로 35 넘는 것만) 지워진 긴 선(테두리) 찾기: 원본과 지운 그림의 차이에서 가늘고 긴 조각"""
import json,glob,os,cv2,numpy as np
from multiprocessing import Pool
B='Vinaya-Stories'
def go(a):
    sid,n=a; f=f'/tmp/cl/{sid}/{n:02d}.jpg'
    if not os.path.exists(f): return []
    o=cv2.imread(f'/home/claude/vs/orig/{sid}/{n:02d}.jpg'); c=cv2.resize(cv2.imread(f),(o.shape[1],o.shape[0])); d=(np.abs(o.astype(int)-c).max(2)>28).astype(np.uint8); R=[]
    for k in ((221,1),(1,71)):
        e=cv2.morphologyEx(cv2.morphologyEx(d,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)),cv2.MORPH_OPEN,np.ones((k[1],k[0]),np.uint8)); q,l,s,_=cv2.connectedComponentsWithStats(e)
        R+=[(f'{sid[:2]}-{n}',[int(v)//2 for v in s[i,:4]]) for i in range(1,q)]
    return R
if __name__=='__main__':
    J=[(os.path.basename(f)[:-5],n+1) for f in sorted(set(glob.glob(f'/home/claude/sb/ko/{B}/*.json'))-set(glob.glob(f'/home/claude/sb/ko/{B}/3[19]*.json'))) for n in range(len(json.load(open(f))))]
    with Pool(2) as P:
        for r in P.imap(go,J):
            for x in r: print(*x)
