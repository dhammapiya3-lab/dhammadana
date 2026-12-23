# 큰 원본에서 지우는 네모 안에 진한 획이 그대로 남은 곳 찾기: left.py 책 → 원본·지금을 나란히 모은 /tmp/x/ehN.jpg (그림 선도 함께 잡히니 눈으로 글자만 골라 볼 것). 큰 원본은 cache/orig/<책>/images
import sys,json,glob,os,cv2,numpy as np
sys.path.insert(0,'/home/claude/sb/pipeline'); cv2.setNumThreads(1); os.chdir('/home/claude/sb')
from render import render
from concurrent.futures import ProcessPoolExecutor
def one(a):
    s,n,bs,o=a; im=cv2.imread(o); W=im.shape[1]; k=W/800
    B=[{**{x:y for x,y in b.items() if x!='parts'},'ko':' '} for b in bs if b.get('wipe')!=[]]
    g=np.asarray(render(o,B).convert('RGB'))[...,::-1].copy(); out=[]
    for b in B:
        for r in (b.get('wipe') or ([b['rect']] if b.get('rect') else [])):
            x0,y0,x1,y1=[max(0,int((v+d)*k)) for v,d in zip(r,(-3,-3,3,3))]; c=cv2.cvtColor(g[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY); c0=cv2.cvtColor(im[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY)
            if c.size==0: continue
            if b.get('dark'): c=255-c; c0=255-c0
            t0=np.percentile(c0,1.5); bgv=np.percentile(c0,70)
            if bgv-t0<50: continue
            th=t0+0.35*(bgv-t0); m=((c<th)&(c0<th)&(np.abs(c.astype(int)-c0)<25)).astype(np.uint8); m[:12]=0;m[-12:]=0;m[:,:12]=0;m[:,-12:]=0
            N,l,st,_=cv2.connectedComponentsWithStats(m)
            for i in range(1,N):
                x,y,w,h,ar=st[i]
                if ar>90 and h>9 and w>5: out.append((x0+x,y0+y,w,h))
    P=[]
    for x,y,w,h in out[:3]:
        X0=max(0,x-90);Y0=max(0,y-50);p=np.hstack([im[Y0:Y0+130,X0:X0+240],g[Y0:Y0+130,X0:X0+240]]); q=np.full((150,490,3),255,np.uint8); q[18:18+p.shape[0],:p.shape[1]]=p; cv2.putText(q,f'{s[:2]}-{n} {round(x/k)},{round(y/k)}',(2,14),0,.5,(0,0,255),1); P.append(q)
    return s,n,out,P
J=[(os.path.basename(f)[:-5],n,p['boxes'],'cache/orig/'+sys.argv[1]+'/images/'+os.path.basename(p['img'])) for f in sorted(glob.glob('ko/'+sys.argv[1]+'/*.json')) for n,p in enumerate(json.load(open(f)),1)]
A=[]
with ProcessPoolExecutor(2) as ex:
    for s,n,o,P in ex.map(one,J):
        if o: print(s[:2],n,len(o),end=' | ')
        A+=P
print(len(A))
for f in glob.glob('/tmp/x/eh*.jpg'): os.remove(f)
for t in range(0,len(A),36):
    S=np.full((12*150,3*495,3),200,np.uint8)
    for j,q in enumerate(A[t:t+36]): S[(j//3)*150:(j//3)*150+150,(j%3)*495:(j%3)*495+490]=q
    cv2.imwrite(f'/tmp/x/eh{t//36}.jpg',S)
