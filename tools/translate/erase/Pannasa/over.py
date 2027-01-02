"""지우개가 영어 글자 자리 밖까지 지운 상자 찾기 → over.json {k:i: 바뀐 넓이(800px²)}"""
import sys,json,glob,os,copy,cv2,numpy as np
sys.path.insert(0,'/home/claude/sb/pipeline'); from multiprocessing import Pool
WD=json.load(open('/tmp/w/fl3.json')); IX=json.load(open('/tmp/w/ix.json'))
def go(a):
    from render import render
    sid,n,p=a; k=f'{sid[:2]}-{n}'; o=f'/home/claude/pn/orig/{sid}/{n:02d}.jpg'; im=cv2.imread(o); H=im.shape[0]; r=im.shape[1]/800
    bx=[dict(b,ko=' ') for b in copy.deepcopy(p['boxes'])]; t=cv2.cvtColor(np.asarray(render(o,bx).convert('RGB')),cv2.COLOR_RGB2BGR); d=(np.abs(im.astype(int)-t).max(2)>26).astype(np.uint8)
    for w in WD.get(k,[]): cv2.rectangle(d,(int((w[0]-5)*r),int((w[1]-4)*r)),(int((w[2]+5)*r),int((w[3]+4)*r)),0,-1)
    d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); out={}
    for i,b in zip(IX[k],p['boxes']):
        if i is None or not b.get('wipe'): continue
        w=b['wipe']; x0,y0,x1,y1=[int(v*r) for v in (max(0,min(q[0] for q in w)-4),max(0,min(q[1] for q in w)-4),max(q[2] for q in w)+4,max(q[3] for q in w)+4)]; out[f'{k}:{i}']=round(float(d[y0:y1,x0:x1].sum())/r/r)
    return out
if __name__=='__main__':
    J=[]
    for f in sorted(glob.glob('/home/claude/sb/ko/Pannasa/*.json')):
        s=os.path.basename(f)[:-5]
        for n,p in enumerate(json.load(open(f)),1):
            if len(sys.argv)<2 or f'{s[:2]}-{n}' in sys.argv[1:]: J.append((s,n,p))
    R={}
    with Pool(2) as P:
        for o in P.imap_unordered(go,J,chunksize=4): R.update(o)
    json.dump(R,open('over.json','w')); v=sorted(R.items(),key=lambda t:-t[1]); print(len(v),[sum(1 for _,x in v if x>t) for t in (20,40,80,150,300,600)]); print(' '.join(f'{k}={x}' for k,x in v[:260]))
