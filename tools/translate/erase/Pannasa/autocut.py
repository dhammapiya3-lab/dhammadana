"""상자마다 지우개가 실제로 글자를 지웠는지 재고, 덜 지웠으면 다른 지우기 값(테두리에서 잘라 지움·약한 획까지·밝기 뒤집기)을 시험해 가장 깨끗한 것을
autocut.json {편-쪽:상자: 값} 에 적음 → panel.py 가 읽음. python3 autocut.py [편-쪽…] (panel.py 뒤)"""
import json,glob,os,sys,copy,cv2,numpy as np
sys.path.insert(0,'/home/claude/sb/pipeline'); from multiprocessing import Pool
S=[dict(wcut=True,wcore=80,wthr=36),dict(wcut=True,wcore=105,wthr=45),dict(wcut=True,wcore=60,wthr=30),dict(wcut=True,wcore=36,wthr=16),dict(wcut=True,wcore=24,wthr=11),dict(wcut=True,wcore=36,wthr=16,wgrow=3.2)]
def en(g,R):
    t=n=0
    for r in R:
        x0,y0,x1,y1=[max(0,int(2*v)) for v in r]; q=g[y0+5:y1-4,x0+8:x1-8]
        if q.size<60: continue
        t+=np.abs(cv2.Laplacian(cv2.GaussianBlur(q,(3,3),0),cv2.CV_32F)).clip(6)[...].sum()-6*q.size; n+=q.size
    return float(t/max(1,n))
def go(a):
    from render import render
    sid,n,p=a; k=f'{sid[:2]}-{n}'; f=f'full/{sid}/{n:02d}.jpg'; og=cv2.imread(f'orig/{sid}/{n:02d}.jpg',0); IX=json.load(open('/tmp/w/ix.json')).get(k) or []; out={}; rep=[]
    for j,b in enumerate(p['boxes']):
        i=IX[j] if j<len(IX) else None
        if i is None or not b.get('wipe'): continue
        R=b['wipe']; e0=en(og,R)
        if e0<1: continue
        x0,y0,x1,y1=[int(2*v) for v in (min(r[0] for r in R),min(r[1] for r in R),max(r[2] for r in R),max(r[3] for r in R))]
        def ev(d):
            c=dict(copy.deepcopy(b),ko=' '); [c.pop(z,None) for z in ('wcut','wcore','wthr','wgrow')]; c.update({z:v for z,v in d.items() if v is not None}); 
            if 'dark' in d and not d['dark']: c.pop('dark',None)
            g=cv2.cvtColor(np.asarray(render(f,[c]).convert('RGB')),cv2.COLOR_RGB2GRAY); g=cv2.resize(g,(og.shape[1],og.shape[0]),interpolation=cv2.INTER_AREA) if g.shape!=og.shape else g
            return en(g,R)/e0
        r0=ev({}); best=(r0,None)
        if r0>.22:
            for fl in (0,1):
                for s in S:
                    d=dict(s)
                    if fl: d['dark']=not b.get('dark',False)
                    v=ev(d)
                    if v<best[0]-(.05 if best[1] is None else .03)-(.06 if fl else 0): best=(float(v),d)
                if best[0]<.2: break
            if best[1]: out[f'{k}:{i}']=best[1]
            rep.append((round(r0,2),round(best[0],2),f'{k}:{i}',best[1]))
    return out,rep
if __name__=='__main__':
    av=sys.argv[1:]; J=[(os.path.basename(f)[:-5],n,p) for f in sorted(glob.glob('/home/claude/sb/ko/Pannasa/*.json')) for n,p in enumerate(json.load(open(f)),1)]
    if av: J=[j for j in J if f'{j[0][:2]}-{j[1]}' in av]
    A=json.load(open('autocut.json')) if os.path.exists('autocut.json') else {}; Q=[]
    with Pool(2) as P:
        for o,r in P.imap(go,J,chunksize=2): A.update(o); Q+=r
    json.dump(A,open('autocut.json','w')); Q.sort(key=lambda r:-r[1]); json.dump(Q,open('/tmp/w/ac.json','w'))
    print(len(Q),len(A)); [print(*q) for q in Q[:60]]
