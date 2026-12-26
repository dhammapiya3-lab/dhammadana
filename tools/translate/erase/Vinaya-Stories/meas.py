"""지운 그림(/tmp/cl)과 원본의 차이로 영어가 있던 자리(E)와, 그 가운데를 중심으로 한 판 안쪽 네모(P)를 잼 → /tmp/w/meas.json"""
import json,glob,os,sys,copy,cv2,numpy as np
sys.path.insert(0,'/home/claude/sb/pipeline'); from multiprocessing import Pool
B='Vinaya-Stories'
def go(a):
    from render import render
    sid,n,p=a; o=f'/home/claude/vs/orig/{sid}/{n:02d}.jpg'; k=f'{sid[:2]}-{n}'; R={}
    if not p['boxes']: return R
    c=cv2.cvtColor(np.asarray(render(o,[dict(b,ko=' ') for b in copy.deepcopy(p['boxes'])]).convert('RGB')),cv2.COLOR_RGB2BGR); O=cv2.imread(o); c=cv2.resize(c,(1600,O.shape[0]),interpolation=cv2.INTER_AREA)
    d=(np.abs(O.astype(int)-c).max(2)>45).astype(np.uint8); d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); s=cv2.resize(c,(800,O.shape[0]//2),interpolation=cv2.INTER_AREA); lab=cv2.cvtColor(cv2.medianBlur(s,3),cv2.COLOR_BGR2LAB).astype(int); H=s.shape[0]
    IX=json.load(open('/tmp/w/ix.json')).get(k) or []
    for w_,b in enumerate(p['boxes']):
        i=IX[w_]
        if i is None: continue
        m=np.zeros_like(d)
        for r in b.get('wipe') or []: x0,y0,x1,y1=[max(0,int(2*v)) for v in r]; m[y0:y1,x0:x1]=d[y0:y1,x0:x1]
        for j in range(i):   # 이웃 상자 몫 빼기
            if j<i and k+f':{j}' in R: e=R[k+f':{j}']['E']; m[int(2*e[1])-4:int(2*e[3])+4,int(2*e[0])-4:int(2*e[2])+4]=0
        ys=np.flatnonzero(m.sum(1)>=5); xs=np.flatnonzero(m.sum(0)>=3)
        if len(ys)<8 or len(xs)<8: continue
        E=[xs[0]/2,ys[0]/2,xs[-1]/2+.5,ys[-1]/2+.5]; cx,cy=(E[0]+E[2])/2,(E[1]+E[3])/2
        x0,y0,x1,y1=[int(v) for v in E]; q=lab[y0:y1+1,x0:x1+1].reshape(-1,3); bg=np.median(q,0); D=np.abs(lab-bg); bad=((D[...,0]>48)|(D[...,1]>16)|(D[...,2]>30)).astype(np.uint8)
        g=cv2.cvtColor(s,cv2.COLOR_BGR2GRAY); bad|=(np.abs(cv2.Laplacian(cv2.GaussianBlur(g,(3,3),0),cv2.CV_16S,ksize=3))>60).astype(np.uint8)
        I=cv2.integral(bad); cx_,cy_=round(cx),round(cy); best=(0,None)
        def cnt(hw,hh): a,b_,c_,d_=max(0,cx_-hw),max(0,cy_-hh),min(800,cx_+hw),min(H,cy_+hh); return I[d_,c_]-I[b_,c_]-I[d_,a]+I[b_,a]
        for hh in range(6,230):
            if cy_-hh<0 or cy_+hh>H: break
            lo,hi=0,min(cx_,800-cx_)
            while lo<hi:
                mid=(lo+hi+1)//2
                if cnt(mid,hh)<=max(4,.0012*mid*hh*4): lo=mid
                else: hi=mid-1
            if lo*hh>best[0]: best=(lo*hh,(lo,hh))
        hw,hh=best[1] or (0,0)
        R[k+f':{i}']={'E':[round(float(v),1) for v in E],'P':[cx_-hw,cy_-hh,cx_+hw,cy_+hh],'big':bool(hw>=(E[2]-E[0])/2-4 and hh>=(E[3]-E[1])/2-4)}
    return R
if __name__=='__main__':
    J=[(os.path.basename(f)[:-5],n,p) for f in sorted(set(glob.glob(f'/home/claude/sb/ko/{B}/*.json'))-set(glob.glob(f'/home/claude/sb/ko/{B}/3[19]*.json'))) for n,p in enumerate(json.load(open(f)),1)]; D={}
    with Pool(2) as P:
        for r in P.imap(go,J,chunksize=3): D.update(r)
    json.dump(D,open('/tmp/w/meas.json','w')); print(len(D)); print([(k,v['E'],v['P']) for k,v in D.items() if not v['big']])
