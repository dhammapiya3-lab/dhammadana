"""글자가 아닌 그림이 지워진 곳 찾기: 원본과 글 뺀 그림의 차이에서 글자 획(과 그 둘레)을 빼고 남은 덩이 → /tmp/w/dm2.json, /tmp/dmg_N.jpg
python3 dmg.py [편-쪽…]"""
import sys,json,glob,os,copy,cv2,numpy as np
sys.path.insert(0,'/home/claude/sb/pipeline'); from multiprocessing import Pool; from render import render
WD=json.load(open('/tmp/w/fl3.json'))
def go(a):
    sid,n,p=a; k=f'{sid[:2]}-{n}'; f=f'/home/claude/fm/orig/{sid}/{n:02d}.jpg'; O=cv2.imread(f)
    C=cv2.cvtColor(np.asarray(render(f,[dict(b,ko=' ') for b in copy.deepcopy(p['boxes'])]).convert('RGB')),cv2.COLOR_RGB2BGR); os.makedirs(f'/tmp/cl/{sid}',exist_ok=True); cv2.imwrite(f'/tmp/cl/{sid}/{n:02d}.jpg',C,[1,94])
    d=(np.abs(cv2.GaussianBlur(O,(3,3),0).astype(int)-cv2.GaussianBlur(C,(3,3),0)).max(2)>17).astype(np.uint8); g=cv2.cvtColor(O,6)
    z=np.zeros_like(d)
    for w in WD.get(k,[]):
        x0,y0,x1,y1=[int(2*v) for v in w[:4]]; z[max(0,y0-5):y1+7,max(0,x0-9):x1+9]=1
    e=cv2.getStructuringElement(2,(25,25)); s=((cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,e)>34)|(cv2.morphologyEx(g,cv2.MORPH_TOPHAT,e)>34)).astype(np.uint8)
    s=cv2.dilate(s*z,np.ones((9,9),np.uint8)); r=cv2.morphologyEx(d*(1-s),cv2.MORPH_OPEN,np.ones((4,4),np.uint8)); r2=cv2.dilate(r,np.ones((15,15),np.uint8)); q,l,st,_=cv2.connectedComponentsWithStats(r2); R=[]
    for i in range(1,q):
        A=int(r[l==i].sum())
        if A>28: R.append((A,k,[int(v)//2 for v in (st[i,0],st[i,1],st[i,0]+st[i,2],st[i,1]+st[i,3])]))
    return R
if __name__=='__main__':
    J=[(os.path.basename(f)[:-5],n,p) for f in sorted(glob.glob('/home/claude/sb/ko/Foremost-Monks/*.json')) for n,p in enumerate(json.load(open(f)),1)]
    if len(sys.argv)>1: J=[j for j in J if f'{j[0][:2]}-{j[1]}' in sys.argv[1:]]
    with Pool(2) as P: R=[x for r in P.imap(go,J,chunksize=3) for x in r]
    X=json.load(open('extra.json')); ak={}
    json.dump(R,open('/tmp/w/dm2.json','w')); print(len(R)); C=[]
    for j,(A,k,r) in enumerate(R):
        o=cv2.imread(glob.glob(f'orig/{k[:2]}-*/{int(k[3:]):02d}.jpg')[0]); c=cv2.imread(glob.glob(f'/tmp/cl/{k[:2]}-*/{int(k[3:]):02d}.jpg')[0]); cx,cy=r[0]+r[2],r[1]+r[3]; V=max(90,2*(r[2]-r[0])+20); H=max(70,2*(r[3]-r[1])+20); a0,b0=max(0,min(1600-V,cx-V//2)),max(0,min(o.shape[0]-H,cy-H//2)); g=min(118/V,92/H); t=np.full((106,242,3),255,np.uint8)
        u=np.hstack([cv2.resize(i[b0:b0+H,a0:a0+V],(max(1,int(V*g)),max(1,int(H*g)))) for i in (o,c)]); t[12:12+u.shape[0],:u.shape[1]]=u[:94,:242]; cv2.putText(t,f'{j} {k} {A}',(1,10),0,.37,(0,0,255),1); C.append(t)
    for p in range(0,len(C),108):
        c=C[p:p+108]; c+=[np.full_like(C[0],255)]*(-len(c)%6); cv2.imwrite(f'/tmp/dn_{p//108:02d}.jpg',np.vstack([np.hstack(c[i:i+6]) for i in range(0,len(c),6)]),[1,88])
