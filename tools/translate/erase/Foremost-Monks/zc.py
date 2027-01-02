"""python3 zc.py out 편-쪽:x0,y0,x1,y1 … 원본|새 그림, 진짜 큰 원본(full)에서, 한 칸 380 폭 네 칸, 네모 둘레 눈금 10마다"""
import sys,cv2,glob,numpy as np,json,copy
sys.path.insert(0,'/home/claude/sb/pipeline'); from render import render
R=[]; G={}
for a in sys.argv[2:]:
    k,r=a.split(':'); s,n=k.split('-'); f=glob.glob(f'full/{s}-*/{int(n):02d}.jpg')[0]
    if k not in G:
        p=json.load(open(glob.glob(f'/home/claude/sb/ko/Foremost-Monks/{s}-*.json')[0]))[int(n)-1]
        G[k]=(cv2.imread(f),cv2.cvtColor(np.asarray(render(f,copy.deepcopy(p['boxes'])).convert('RGB')),cv2.COLOR_RGB2BGR))
    v=[float(t) for t in r.split(',')]; q=G[k][0].shape[1]/800; P=[]
    for i in G[k]:
        c=i[int(v[1]*q):int(v[3]*q),int(v[0]*q):int(v[2]*q)]; z=380/(v[2]-v[0]); c=cv2.resize(c,(380,int((v[3]-v[1])*z)),interpolation=cv2.INTER_AREA if c.shape[1]>380 else cv2.INTER_CUBIC)
        for x in range(int(v[0]//10+1)*10,int(v[2]),10): cv2.line(c,(int((x-v[0])*z),0),(int((x-v[0])*z),8 if x%50==0 else 3),(255,0,255),1)
        for y in range(int(v[1]//10+1)*10,int(v[3]),10): cv2.line(c,(0,int((y-v[1])*z)),(8 if y%50==0 else 3,int((y-v[1])*z)),(255,0,255),1)
        P.append(c)
    p=cv2.copyMakeBorder(np.hstack([P[0],np.full((P[0].shape[0],3,3),255,np.uint8),P[1]]),13,3,0,8,0,value=(255,255,255)); cv2.putText(p,a,(1,10),0,.4,(0,0,255),1); R.append(p)
c=[[],[]]; h=[0,0]
for p in R: j=h[0]>h[1]; c[j].append(p); h[j]+=p.shape[0]
H=max(h); cv2.imwrite(sys.argv[1],np.hstack([np.vstack(q+[np.full((H-t,R[0].shape[1],3),255,np.uint8)]) for q,t in zip(c,h)]),[1,90])
