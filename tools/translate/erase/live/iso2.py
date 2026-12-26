# .iso 에서 한글 획의 일부인 것을 뺌
import sys,re,cv2,numpy as np
B=sys.argv[1]; n=0; c0=None; F=open(B+'.is2','w')
for l in open(B+'.iso'):
    m=re.match(r'(\d+)-(\d+) ~t(\d+) 0 T @(\d+),(\d+),(\d+),(\d+)',l); k=(m[1],int(m[2]))
    if c0!=k: i=cv2.imread(f'{B}/{k[0]}-{k[1]:02d}.jpg'); g=cv2.cvtColor(cv2.resize(i,(1600,round(i.shape[0]*1600/i.shape[1])),interpolation=cv2.INTER_AREA),6); c0=k; bg=cv2.medianBlur(g,41); N,L,st,_=cv2.connectedComponentsWithStats((cv2.absdiff(g,bg)>45).astype(np.uint8),connectivity=8)
    x,y,w,h=(int(v)*2 for v in m.groups()[3:]); ids=[q for q in np.unique(L[y:y+h+2,x:x+w+2]) if q]
    if ids and max(st[q,4] for q in ids)<=2.2*int(m[3])+8: F.write(l); n+=1
print(B,n)
