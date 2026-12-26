# 원본(왼) | 지금(오른): python3 c2.py 책 out 편-쪽:x0,y0,x1,y1 …
import sys,cv2,glob,numpy as np
B=sys.argv[1]; r=[]
for a in sys.argv[3:]:
    k,b=a.split(':'); s,n=k.split('-'); x0,y0,x1,y1=map(int,b.split(','))
    o=cv2.imread(glob.glob(f'/home/claude/rev/{B}/{s}-*/{int(n):02d}.jpg')[0]); l=cv2.imread(f'{B}/{s}-{int(n):02d}.jpg'); t=[]
    for i in (o,l):
        q=i.shape[1]/800; c=i[int(y0*q):int(y1*q),int(x0*q):int(x1*q)]; t.append(cv2.resize(c,(800,round(800*(y1-y0)/(x1-x0))),interpolation=cv2.INTER_AREA if q>2 else cv2.INTER_CUBIC))
    r.append(cv2.copyMakeBorder(cv2.hconcat(t),0,6,0,0,cv2.BORDER_CONSTANT,value=(0,0,255)))
cv2.imwrite(sys.argv[2],cv2.vconcat(r))
