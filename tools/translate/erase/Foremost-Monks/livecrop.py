# 잡힌 자리를 모아 봄: crop.py 목록 접두어 → /tmp/x/<접두어>N.jpg
import sys,re,cv2,numpy as np
T=[]
for l in open(sys.argv[1]):
    m=re.match(r'(\d\d)-(\d+) (\S+) \d+ @(\d+),(\d+)',l)
    if not m: continue
    s,n,w,x,y=m.groups(); i=cv2.imread(f'/tmp/live/{s}-{int(n):02d}.jpg'); z=i.shape[1]/800; x,y=int(x),int(y); a=max(0,x-35); b=max(0,y-22)
    c=i[int(b*z):int((b+60)*z),int(a*z):int((a+150)*z)]; c=cv2.resize(c,None,fx=300/(150*z),fy=300/(150*z),interpolation=cv2.INTER_AREA); t=np.full((136,304,3),255,np.uint8); t[14:14+c.shape[0],:c.shape[1]]=c[:122]; cv2.putText(t,f'{s}-{n} {w[:22]}',(2,11),0,.4,(0,0,255),1); T.append(t)
for a in range(0,len(T),48):
    q=T[a:a+48]; q+=[np.full_like(T[0],255)]*(-len(q)%6); cv2.imwrite(f'/tmp/x/{sys.argv[2]}{a//48}.jpg',np.vstack([np.hstack(q[i:i+6]) for i in range(0,len(q),6)]),[1,85])
print(len(T))
