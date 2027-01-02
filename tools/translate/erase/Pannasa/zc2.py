"""python3 zc2.py 나올.jpg [o|]편-쪽:x0,y0,x1,y1[:배율] … (800px 좌표) 세로로 쌓음, 50px 눈금"""
import sys,cv2,glob,numpy as np
R=[]
for a in sys.argv[2:]:
    p=a.split(':'); k=p[0]; z=float(p[2]) if len(p)>2 else 2; o=k[0]=='o'; s,n=k.lstrip('o').split('-'); i=cv2.imread(glob.glob(('/home/claude/pn/full' if o else '/tmp/fb')+f'/{s}-*/{int(n):02d}.jpg')[0]); r=i.shape[1]/800; x0,y0,x1,y1=map(float,p[1].split(','))
    c=i[int(y0*r):int(y1*r),int(x0*r):int(x1*r)]; c=cv2.resize(c,(int((x1-x0)*z),int((y1-y0)*z)),interpolation=cv2.INTER_AREA)
    for x in range(int(x0//50+1)*50,int(x1),50): cv2.line(c,(int((x-x0)*z),0),(int((x-x0)*z),6),(0,0,255),1); cv2.putText(c,str(x),(int((x-x0)*z)+2,10),0,.35,(0,0,255),1)
    for y in range(int(y0//20+1)*20,int(y1),20): cv2.line(c,(0,int((y-y0)*z)),(6,int((y-y0)*z)),(0,0,255),1); cv2.putText(c,str(y),(8,int((y-y0)*z)+4),0,.35,(0,0,255),1)
    cv2.putText(c,k,(c.shape[1]-60,12),0,.4,(255,0,255),1); R.append(c)
W=max(c.shape[1] for c in R); cv2.imwrite(sys.argv[1],np.vstack([cv2.copyMakeBorder(c,0,4,0,W-c.shape[1],cv2.BORDER_CONSTANT,value=(255,255,255)) for c in R]),[1,88])
