"""남은 획: 글 없이 지운 그림(/tmp/cl)과 원본을 견줘, 원본의 영어 낱말 획이 그대로 남은 자리를 찾음 (글자 인식 불필요)"""
import json,glob,os,sys,copy,cv2,numpy as np
sys.path.insert(0,'/home/claude/sb/pipeline'); from multiprocessing import Pool
B='Vinaya-Stories'; WD=json.load(open('/tmp/w/fl3.json'))
def go(a):
    from render import render
    sid,n,p=a; o=f'/home/claude/vs/orig/{sid}/{n:02d}.jpg'; k=f'{sid[:2]}-{n}'; O=cv2.imread(o); r=[]
    c=cv2.cvtColor(np.asarray(render(o,[dict(b,ko=' ') for b in copy.deepcopy(p['boxes'])]).convert('RGB')),cv2.COLOR_RGB2BGR); c=cv2.resize(c,(1600,O.shape[0]),interpolation=cv2.INTER_AREA)
    os.makedirs(f'/tmp/cl/{sid}',exist_ok=True); cv2.imwrite(f'/tmp/cl/{sid}/{n:02d}.jpg',c,[1,92])
    G=cv2.cvtColor(O,cv2.COLOR_BGR2GRAY).astype(int); D=np.abs(O.astype(int)-c).max(2)
    for w in WD.get(k,[]):
        x0,y0,x1,y1=[max(0,int(2*v)) for v in w[:4]]; g=G[y0:y1,x0:x1]
        if g.size<60 or len(w[4])<2: continue
        m=np.median(g); ink=np.abs(g-m)>max(45,.5*np.abs(g-m).max()); 
        if ink.sum()<25: continue
        left=(D[y0:y1,x0:x1][ink]<18).mean()
        if left>.28: r.append((k,w[4],round(float(left),2),[int(v) for v in w[:4]]))
    return r
if __name__=='__main__':
    J=[(os.path.basename(f)[:-5],n,p) for f in sorted(set(glob.glob(f'/home/claude/sb/ko/{B}/*.json'))-set(glob.glob(f'/home/claude/sb/ko/{B}/3[19]*.json'))) for n,p in enumerate(json.load(open(f)),1)]
    if len(sys.argv)>1: J=[j for j in J if f'{j[0][:2]}-{j[1]}' in sys.argv[1:]]
    with Pool(2) as P:
        for r in P.imap(go,J,chunksize=3):
            for x in r: print(*x)
