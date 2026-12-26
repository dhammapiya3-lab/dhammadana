"""올린 ko(지금 지우개)로 글 없이 그린 그림에서 원본과 똑같이 남은 먹색 글자 조각 → /tmp/w/x3.json {편-쪽:[네모…]} 에 쌓음. 두세 번 되풀이하면 0에 가까워짐
python3 left3.py [편-쪽…]"""
import sys; av3=sys.argv[1:]; sys.argv=['x']; exec(open('inkw.py').read().split("def go(a):")[0]); import copy
from render import render
WD=json.load(open('/tmp/w/fl3.json'))
def go3(a):
    sid,n,p,base=a; k=f'{sid[:2]}-{n}'; f=f'/home/claude/vs/full/{sid}/{n:02d}.jpg'; O=cv2.imread(f'{BIG}/{sid}/{n:02d}.jpg')
    c=cv2.cvtColor(np.asarray(render(f,[dict(b,ko=' ') for b in copy.deepcopy(p['boxes'])]).convert('RGB')),cv2.COLOR_RGB2BGR); c=cv2.resize(c,(1600,O.shape[0]),interpolation=cv2.INTER_AREA)
    os.makedirs(f'/tmp/cl/{sid}',exist_ok=True); cv2.imwrite(f'/tmp/cl/{sid}/{n:02d}.jpg',c,[1,95])
    im=cv2.imread(f'{REV}/{sid}/{n:02d}.jpg'); same=np.abs(O.astype(int)-c).max(2)<26; g=cv2.cvtColor(c,6); og=cv2.cvtColor(O,6); lab=cv2.cvtColor(O,cv2.COLOR_BGR2LAB); L=[]
    for b in base['boxes']:
        try: G=comps(k,g,lab,b,WD.get(k,[]),panel(im,b['rect'],b.get('dark',False)),O.shape[0],og=og)
        except Exception as e: G=[]
        for q in G:
            x0,y0,x1,y1=q[:4]; s=c[y0:y1,x0:x1]
            if same[y0:y1,x0:x1].mean()>.55 and (y1-y0)*(x1-x0)>40: L.append([x0/2-1.5,y0/2-1.5,x1/2+1.5,y1/2+1.5])
    # 가까운 것끼리 묶음
    M=[]
    for q in sorted(L):
        for r in M:
            if q[0]<r[2]+5 and r[0]<q[2]+5 and q[1]<r[3]+1 and r[1]<q[3]+1: r[:]=[min(r[0],q[0]),min(r[1],q[1]),max(r[2],q[2]),max(r[3],q[3])]; break
        else: M.append(list(q))
    return k,[[round(float(v),1) for v in q] for q in M]
if __name__=='__main__':
    from multiprocessing import Pool
    J=[]
    for f in sorted(glob.glob(f'{SB}/ko/{B}/*.json')):
        s=os.path.basename(f)[:-5]
        if s[:2] in('31','39'): continue
        for n,(p,q) in enumerate(zip(json.load(open(f)),json.load(open(f'/home/claude/vs/base/{s}.json'))),1):
            if not av3 or f'{s[:2]}-{n}' in av3: J.append((s,n,p,q))
    F='/tmp/w/x3.json'; X=json.load(open(F)) if os.path.exists(F) else {}; N=0
    with Pool(2) as P:
        for k,q in P.imap(go3,J,chunksize=3):
            if q: X.setdefault(k,[]).extend(q); N+=len(q); print(k,len(q),end=' ')
    json.dump(X,open(F,'w')); print('\n조각',N)
