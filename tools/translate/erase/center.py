"""지운 그림에서 글 둘레의 빈 판 크기를 재어 글이 가운데서 벗어난 상자 찾기"""
import sys; sys.path.insert(0,'/home/claude'); from conv4 import *; import render as R
from multiprocessing import Pool
def go(a):
    sid,n,p=a; src=f'{RV}/{B}/{sid}/{n:02d}.jpg'; bx=copy.deepcopy(p['boxes']); R.render(src,bx); d=R.render.drawn
    c=np.asarray(R.render(src,[dict(b,ko=' ') for b in copy.deepcopy(p['boxes'])]).convert('RGB').resize((800,450)))[:,:,::-1].copy(); out=[]
    for i,(b,q) in enumerate(zip(p['boxes'],d)):
        if not b['ko'].strip() or not q.get('lines'): continue
        L=q['lines']; T=[min(l[0] for l in L),min(l[1] for l in L),max(l[2] for l in L),max(l[3] for l in L)]
        r=room(c,T); lim=(T[0]-150,T[1]-70,T[2]+150,T[3]+70)
        v=(r[1]+r[3])/2-(T[1]+T[3])/2 if r[1]>lim[1]+1 and r[3]<lim[3]-1 else 0; h=(r[0]+r[2])/2-(T[0]+T[2])/2 if r[0]>lim[0]+1 and r[2]<lim[2]-1 and b.get('align')!='left' else 0
        gap=[round(T[0]-r[0]),round(T[1]-r[1]),round(r[2]-T[2]),round(r[3]-T[3])]
        if abs(v)>6 or abs(h)>9 or min(gap)<=1: out.append(f'{sid[:2]}-{n} {i} 세로{v:+.0f} 가로{h:+.0f} 여백{gap} 글{[int(t) for t in T]} {b["ko"][:10]!r}')
    return out
if __name__=='__main__':
    J=[(os.path.basename(f)[:-5],n,p) for f in sorted(glob.glob(f'{SB}/ko/{B}/*.json')) for n,p in enumerate(json.load(open(f)),1)]
    with Pool(2) as P:
        for o in P.imap(go,J,chunksize=3):
            for x in o: print(x)
