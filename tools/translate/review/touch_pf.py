import json,glob,os,sys,cv2,numpy as np; sys.path.insert(0,'/home/claude/sb/pipeline'); cv2.setNumThreads(1)
from render import render
from concurrent.futures import ProcessPoolExecutor
from left_pf import J
def R(o,b): return np.asarray(render(o,b).convert('RGB'))[...,::-1]
def one(a):
    s,n,bs,o=a; out=[]; bl=[]
    for x in bs:
        x=dict(x,ko=' ' if (x.get('wipe') or x.get('cover')) else ''); bl.append(x)
    A=R(o,bl) if any(b['ko'] for b in bl) else cv2.imread(o); B=R(o,bs); z=A.shape[1]/800
    d=cv2.morphologyEx((np.abs(A.astype(int)-B).max(2)>45).astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2)))
    for x in bs:
        if not x.get('ko','').strip(): continue
        r=[int(v*z) for v in x['rect']];p=12; y0,y1,x0,x1=max(0,r[1]-p),r[3]+p,max(0,r[0]-p),r[2]+p; m=d[y0:y1,x0:x1]
        e=np.abs(cv2.morphologyEx(cv2.cvtColor(A[y0:y1,x0:x1].copy(),cv2.COLOR_BGR2GRAY),cv2.MORPH_GRADIENT,np.ones((5,5))))>60
        t=int((cv2.dilate(m,np.ones((13,13))).astype(bool)&e).sum())
        if t>150: out.append((x['ko'][:14].replace('\n','/'),t))
    return s,n,out
if __name__=='__main__':
    with ProcessPoolExecutor(2) as ex:
        for s,n,o in ex.map(one,J):
            if o: print(s[:2],n,o)
