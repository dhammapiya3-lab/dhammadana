"""지운 뒤에도 남은 글자 획 찾기: 지우는 네모 둘레(줄 양옆 포함)에서 원본 그대로 남은 진한 획"""
import sys; sys.path.insert(0,'/home/claude'); from conv2 import *
import cv2,numpy as np
from multiprocessing import Pool
def go(a):
    sid,n,p=a; o=cv2.resize(cv2.imread(F+os.path.basename(p['img'])),(1600,900),interpolation=cv2.INTER_AREA)
    c=np.asarray(render(F+os.path.basename(p['img']),[dict(b,ko=' ') for b in copy.deepcopy(p['boxes'])]).convert('RGB').resize((1600,900),Image.LANCZOS))[:,:,::-1]
    go_=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(int); gc=cv2.cvtColor(c.copy(),cv2.COLOR_BGR2GRAY).astype(int); out=[]
    er=[e for b in p['boxes'] for e in b.get('erase',[]) if len(e)<5]
    for e in er:
        lh=(e[3]-e[1])*2; x0,y0,x1,y1=int(e[0]*2-lh*1.2),int(e[1]*2),int(e[2]*2+lh*1.2),int(e[3]*2); x0=max(0,x0);x1=min(1600,x1);y0=max(0,y0);y1=min(900,y1)
        if y1-y0<10: continue
        bk=cv2.medianBlur(np.clip(gc[max(0,y0-20):y1+20,x0:x1],0,255).astype(np.uint8),max(9,int(lh*.9)|1))[min(20,y0):][:y1-y0].astype(int)
        A=go_[y0:y1,x0:x1]; Cc=gc[y0:y1,x0:x1]; chg=np.abs(A-Cc)>25
        if chg.sum()<20: continue
        ink=np.median(o[y0:y1,x0:x1][chg],0)
        m=((np.abs(Cc-bk)>50)&(np.abs(A-Cc)<15)&(np.abs(o[y0:y1,x0:x1].astype(int)-ink).max(2)<38)).astype(np.uint8)
        k,l,s,_=cv2.connectedComponentsWithStats(m,8)
        for q in range(1,k):
            x,y,w,h,ar=s[q]
            if ar>=7 and 3<=h<0.45*lh and 3<=w<0.6*lh and ar>0.55*w*h and y>0 and y+h<y1-y0: out.append((round((x+x0)/2),round((y+y0)/2),round(w/2),round(h/2),int(ar)))
    return f'{sid[:2]}-{n:02d}',sorted(set(out))
if __name__=='__main__':
    J=[(os.path.basename(f)[:-5],n,p) for f in sorted(glob.glob(f'{SB}/ko/{B}/*.json')) for n,p in enumerate(json.load(open(f)),1)]
    with Pool(2) as P:
        for k,o in P.imap(go,J,chunksize=3):
            if o: print(k,o[:9])
