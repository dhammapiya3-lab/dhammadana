"""zo.py out 폭 편-쪽[:x0,y0,x1,y1] … 원본을 800 좌표 눈금과 함께"""
import cv2,glob,sys,numpy as np
W=int(sys.argv[2]); R=[]
for a in sys.argv[3:]:
    k,*r=a.split(':'); s,n=k.split('-'); i=cv2.imread(glob.glob(f'orig/{s}-*/{int(n):02d}.jpg')[0]); x0,y0,x1,y1=map(int,r[0].split(',')) if r else (0,0,800,i.shape[0]//2)
    c=i[2*y0:2*y1,2*x0:2*x1]; z=W/(x1-x0); c=cv2.resize(c,(W,int((y1-y0)*z)),interpolation=cv2.INTER_AREA if z<2 else cv2.INTER_CUBIC); st=50 if x1-x0>400 else 20
    for x in range((x0//st+1)*st,x1,st): cv2.line(c,(int((x-x0)*z),0),(int((x-x0)*z),c.shape[0]),(255,80,0),1); cv2.putText(c,str(x),(int((x-x0)*z)+1,9),0,.33,(0,0,255),1)
    for y in range((y0//st+1)*st,y1,st): cv2.line(c,(0,int((y-y0)*z)),(W,int((y-y0)*z)),(255,80,0),1); cv2.putText(c,str(y),(1,int((y-y0)*z)-1),0,.33,(0,0,255),1)
    cv2.putText(c,k,(30,24),0,.6,(0,0,255),2); R.append(c)
H=max(c.shape[0] for c in R); R=[np.vstack([c,np.full((H-c.shape[0],W,3),255,np.uint8)]) for c in R]; R+=[np.full_like(R[0],255)]*(len(R)%2)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]),[1,88])
