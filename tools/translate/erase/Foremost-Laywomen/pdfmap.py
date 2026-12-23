import cv2,glob,json,os,numpy as np
from multiprocessing import Pool
B='Foremost-Laywomen'
def th(f):
    i=cv2.imread(f,cv2.IMREAD_REDUCED_COLOR_8); return cv2.resize(i,(64,36),interpolation=cv2.INTER_AREA).astype(np.float32)
if __name__=='__main__':
    P=sorted(glob.glob('/home/claude/pdfi/*.jpg')); Q=sorted(glob.glob(f'/home/claude/qa/{B}/*/*.jpg'))
    with Pool(2) as p: a=p.map(th,P); b=p.map(th,Q)
    A=np.stack(a);R={};used={}
    for q,t in zip(Q,b):
        d=np.abs(A-t).mean((1,2,3)); i=int(d.argmin()); s=np.partition(d,1)[:2]; k='/'.join(q.split('/')[-2:]); R[k]=P[i]; used.setdefault(i,[]).append(k)
        if s[0]>16 or s[1]-s[0]<5: print(k,i,s)
    print([v for v in used.values() if len(v)>1],[i for i in range(len(P)) if i not in used]); json.dump(R,open('/tmp/map.json','w'))
    o=list(R.values()); print('차례대로',o==sorted(o))
