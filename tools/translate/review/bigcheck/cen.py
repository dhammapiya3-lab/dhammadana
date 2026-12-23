"""글 덩이가 판 가운데보다 아래(또는 위)인지 큰 그림에서 재기. cen.py <글 그림 폴더> [접두] → /tmp/cen.json"""
import sys,json,cv2,numpy as np,re
from PIL import ImageFont
cur=sys.argv[1]; pre=sys.argv[2:]
L=[l.strip() for l in open('/tmp/big/list')]; L=[l for l in L if not pre or any(l.startswith(p) for p in pre)]
nm=lambda t:re.sub(r'\s','',t); R=[]
for k in L:
    s,n=k.split('/'); bs=json.load(open(f'/home/claude/sb/ko/Mahasi/{s}.json'))[int(n)-1]['boxes']
    dr=[d for d in json.load(open(f'/tmp/lay/{s}_{n}.full.json')) if ''.join(d['texts']).strip()]
    T=[]
    for i,b in enumerate(bs):
        for j,p in enumerate(b.get('parts') or [b]):
            if p['ko'].strip(): T.append((i,j if b.get('parts') else -1,p))
    if len(T)!=len(dr): print('개수 다름',k,len(T),len(dr)); continue
    a=cv2.imread(f'/tmp/blank2/{k}.jpg'); c=cv2.imread(f'{cur}/{k}.jpg'); z=a.shape[1]/800
    df=np.abs(a.astype(np.int16)-c).max(2)>45
    A=cv2.resize(a,(800,450),interpolation=cv2.INTER_AREA); A=cv2.GaussianBlur(A,(3,3),0).astype(np.float32)
    it=[]
    for (i,j,p),d in zip(T,dr):
        if nm(''.join(d['texts']))!=nm(p['ko']): print('글 다름',k,p['ko'][:10],d['texts'][:1])
        F=ImageFont.truetype('/home/claude/sb/pipeline/fonts/GowunDodum-Regular.ttf',int(d['size'])); q=.15*1.25*d['size']
        bb=[(l[0],l[1]-q+F.getbbox(t)[1],l[2],l[1]-q+F.getbbox(t)[3]) for l,t in zip(d['lines'],d['texts']) if t.strip()]
        ink=[min(v[0] for v in bb)/z,min(v[1] for v in bb)/z,max(v[2] for v in bb)/z,max(v[3] for v in bb)/z]
        it.append(dict(k=k,i=i,j=j,sz=d['size']/z,ink=[float(v) for v in ink],ko=p['ko'],r=p['rect']))
    # 위·아래로 판 끝까지
    def scan(ink,dir,skip=()):
        x0,y0,x1,y1=ink; cx,hw=(x0+x1)/2,(x1-x0)*.4; xa,xb=int(cx-hw),int(cx+hw)+1
        ref=np.median(A[int(y0):int(y1)+1,xa:xb].reshape(-1,3),0); 
        col=np.median(A[int(y0):int(y1)+1,xa:xb],0) # 칸마다
        y=int(y1)+1 if dir>0 else int(y0)-1; st=y
        while 0<=y<450 and abs(y-st)<90:
            e=np.abs(A[y,xa:xb]-col).max(1)
            if (e>42).mean()>.45: return abs(y-st)
            y+=dir
        return None
    for t in it: t['up'],t['dn']=scan(t['ink'],-1),scan(t['ink'],1)
    # 같은 판 묶기
    g=list(range(len(it)))
    for p in range(len(it)):
        for q in range(len(it)):
            P,Q=it[p]['ink'],it[q]['ink']
            if p!=q and P[3]<=Q[1]+6 and min(P[2],Q[2])-max(P[0],Q[0])>.5*min(P[2]-P[0],Q[2]-Q[0]):
                gap=Q[1]-P[3]
                if gap<60 and (it[p]['dn'] is None or it[p]['dn']>gap-1): 
                    o,nw=g[q],g[p]; g=[nw if v==o else v for v in g]
    for v in set(g):
        m=[t for t,h in zip(it,g) if h==v]; top=min(m,key=lambda t:t['ink'][1]); bot=max(m,key=lambda t:t['ink'][3])
        big=[min(t['ink'][0] for t in m),top['ink'][1],max(t['ink'][2] for t in m),bot['ink'][3]]
        u,d=top['up'],bot['dn']
        R.append(dict(k=k,items=[(t['i'],t['j']) for t in m],up=u,dn=d,off=None if u is None or d is None else (u-d)/2,sz=max(t['sz'] for t in m),bsz=bot['sz'],ink=big,ko=m[0]['ko'][:16].replace('\n','/')))
json.dump(R,open('/tmp/cen.json','w'),ensure_ascii=False)
if __name__=='__main__':
    o=[r['off'] for r in R if r['off'] is not None]; print(len(R),'덩이, 판 못 찾음',len(R)-len(o)); print(np.histogram(o,[-40,-10,-5,-2,-1,1,2,3,4,5,7,10,40]))
