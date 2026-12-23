import json,cv2,sys,numpy as np,glob
# wsheet.py out 접두... : 지우는 자리마다 원본|옛 지움|새 지움
D=sys.argv[1].split(','); out=sys.argv[2]; pre=sys.argv[3:]
cells=[]
for k in [l.strip() for l in open('/tmp/big/list')]:
    if not any(k.startswith(p) for p in pre): continue
    s,n=k.split('/'); bs=json.load(open(f'/home/claude/sb/ko/Mahasi/{s}.json'))[int(n)-1]['boxes']
    rs=[r for b in bs for r in (b.get('wipe') or [])]
    m=np.zeros((450,800),np.uint8)
    for r in rs: m[max(0,int(r[1])-9):int(r[3])+9,max(0,int(r[0])-9):int(r[2])+9]=1
    nn,_,st,_=cv2.connectedComponentsWithStats(m); im=[cv2.imread(f'/tmp/{d}/{k}.jpg') for d in D]; z=im[0].shape[1]/800
    for i in sorted(range(1,nn),key=lambda i:(st[i][1],st[i][0])):
        x,y,w,h=st[i][:4]; x0,y0,x1,y1=[int(v*z) for v in(max(0,x-6),max(0,y-6),min(800,x+w+6),min(450,y+h+6))]
        c=[a[y0:y1,x0:x1] for a in im]; H,W=c[0].shape[:2]; f=min(1.3,1860/len(D)/W,300/H)
        c=np.hstack([cv2.resize(a,None,fx=f,fy=f,interpolation=cv2.INTER_AREA) for a in c])
        q=np.full((c.shape[0]+16,c.shape[1],3),60,np.uint8); q[16:]=c; cv2.putText(q,k[:2]+k[-3:],(4,12),0,.42,(0,255,255),1); cells.append(q)
rows=[];cur=[];w=0
for q in sorted(cells,key=lambda q:0):
    if cur and w+q.shape[1]>1868: rows.append(cur);cur=[];w=0
    cur.append(q);w+=q.shape[1]+8
if cur: rows.append(cur)
R=[]
for r in rows:
    a=np.full((max(q.shape[0] for q in r),1868,3),30,np.uint8);x=0
    for q in r: a[:q.shape[0],x:x+q.shape[1]]=q[:,:1868-x];x+=q.shape[1]+8
    R.append(a)
pg=[];h=0;n=0
for a in R+[None]:
    if a is None or h+a.shape[0]>1850:
        if pg: cv2.imwrite(f'{out}_{n}.jpg',np.vstack(pg),[1,88]);n+=1
        pg=[];h=0
    if a is not None: pg.append(a);h+=a.shape[0]
print(out,n)
