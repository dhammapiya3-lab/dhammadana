# ~t 가운데 맨바탕에 홀로 남은 점·꼬리만: python3 iso.py 책
import sys,re,cv2,numpy as np
B=sys.argv[1]; H={}; out=open(B+'.iso','w'); n=0
for l in open(B+'.ov'):
    m=re.match(r'(\d+)-(\d+) (~t\d+) 0 T @(\d+),(\d+),(\d+),(\d+)',l)
    if m: H.setdefault((m[1],int(m[2])),[]).append((l,*map(int,m.groups()[3:])))
for k,v in sorted(H.items()):
    if (B,)+k in (('Foremost-Laymen','08',15),('Foremost-Laymen','08',14),('Foremost-Laywomen','07',13)): continue
    i=cv2.imread(f'{B}/{k[0]}-{k[1]:02d}.jpg'); g=cv2.cvtColor(cv2.resize(i,(1600,round(i.shape[0]*1600/i.shape[1])),interpolation=cv2.INTER_AREA),6).astype(np.int16)
    for l,x,y,w,h in v:
        x0,y0,x1,y1=max(0,2*x-4),max(0,2*y-4),2*(x+w)+5,2*(y+h)+5; c=g[y0:y1,x0:x1]
        r=np.concatenate([c[0],c[-1],c[:,0],c[:,-1]]); md=np.median(r)
        if (np.abs(r-md)>22).mean()<.06 and (np.abs(c-md)>30).sum()>8: out.write(l); n+=1
print(n)
