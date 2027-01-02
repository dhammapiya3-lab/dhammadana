"""지우개가 영어 아닌 그림을 건드린 작은 곳까지 찾음: 원본과 글 뺀 그림이 다른데 영어 낱말(fl3·extra·손으로 적은 네모)에서 떨어진 덩이 → /tmp/w/ak.json, /tmp/ak_N.jpg(원본|지운 뒤)
python3 ak.py [편-쪽…]. 모아 본 뒤 `python3 ak.py apply '영어인 번호 …'` 로 나머지를 keep.json 에 넣으면 panel.py 가 wkeep 으로 되살림"""
import sys,json,glob,os,copy,cv2,numpy as np
sys.path.insert(0,'/home/claude/sb/pipeline'); from multiprocessing import Pool; from render import render
WD=json.load(open('/tmp/w/fl3.json')); EX=json.load(open('extra.json'))
def go(a):
    sid,n,p=a; k=f'{sid[:2]}-{n}'; f=f'orig/{sid}/{n:02d}.jpg'; O=cv2.imread(f)
    C=cv2.cvtColor(np.asarray(render(f,[dict(b,ko=' ') for b in copy.deepcopy(p['boxes'])]).convert('RGB')),cv2.COLOR_RGB2BGR)
    d=(np.abs(cv2.GaussianBlur(O,(3,3),0).astype(int)-cv2.GaussianBlur(C,(3,3),0)).max(2)>16).astype(np.uint8); z=np.zeros_like(d)
    W=[w[:4] for w in WD.get(k,[])]+[w[:4] for w in EX.get(k,[])]
    for b in p['boxes']:
        if b.get('wcut') or b.get('inp'): W+=[r[:4] for r in (b.get('wipe') or [])+(b.get('inp') or [])]
        if b.get('patch'): W.append(b['patch_rect'])
    for w in W:
        x0,y0,x1,y1=[int(2*v) for v in w]; z[max(0,y0-7):y1+8,max(0,x0-7):x1+8]=1
    r=cv2.morphologyEx(d*(1-z),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); q,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(r,np.ones((11,11),np.uint8))); R=[]; T=[]
    for i in range(1,q):
        A=int(r[l==i].sum())
        if A<22: continue
        x,y,w,h=st[i][:4]; R.append([k,A,[x/2,y/2,(x+w)/2,(y+h)/2]]); cx,cy=x+w//2,y+h//2; H=max(70,h+20); V=max(90,w+20); s=[]
        a0,b0=max(0,min(1600-V,cx-V//2)),max(0,min(O.shape[0]-H,cy-H//2))
        for im in (O,C):
            c=im[b0:b0+H,a0:a0+V].copy(); g=min(118/V,92/H); s.append(cv2.copyMakeBorder(cv2.resize(c,(max(1,int(V*g)),max(1,int(H*g)))),12,0,0,0,0,value=(255,255,255)))
        t=np.full((106,242,3),255,np.uint8); u=np.hstack(s); t[:min(106,u.shape[0]),:min(242,u.shape[1])]=u[:106,:242]; T.append(cv2.imencode('.png',t)[1])
    return R,T
if __name__=='__main__':
    if sys.argv[1:2]==['apply']:
        R=json.load(open('/tmp/w/ak.json')); S=set(map(int,' '.join(sys.argv[2:]).split())); K=json.load(open('keep.json')) if os.path.exists('keep.json') else {}
        for i,(k,A,r) in enumerate(R):
            if i not in S: K.setdefault(k,[]).append(r)
        json.dump(K,open('keep.json','w')); print(len(R)-len(S)); print(*sorted({r[0] for i,r in enumerate(R) if i not in S})); sys.exit()
    J=[(os.path.basename(f)[:-5],n,p) for f in sorted(glob.glob('/home/claude/sb/ko/Foremost-Monks/*.json')) for n,p in enumerate(json.load(open(f)),1)]
    if len(sys.argv)>1: J=[j for j in J if f'{j[0][:2]}-{j[1]}' in sys.argv[1:]]
    R=[];T=[]
    with Pool(2) as P:
        for r,t in P.imap(go,J,chunksize=3): R+=r; T+=t
    json.dump(R,open('/tmp/w/ak.json','w')); os.system('rm -f /tmp/ak_*.jpg'); print(len(R)); C=[]
    for i,(r,t) in enumerate(zip(R,T)): c=cv2.imdecode(t,1); cv2.putText(c,f'{i} {r[0]} {r[1]}',(1,10),0,.37,(0,0,255),1); C.append(c)
    for p in range(0,len(C),108):
        c=C[p:p+108]; c+=[np.full_like(C[0],255)]*(-len(c)%6); cv2.imwrite(f'/tmp/ak_{p//108:02d}.jpg',np.vstack([np.hstack(c[i:i+6]) for i in range(0,len(c),6)]),[1,88])
