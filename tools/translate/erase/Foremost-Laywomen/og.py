import sys,cv2,numpy as np,glob
out=[];W=990 if len(sys.argv[3:])<=4 else 760
for a in sys.argv[2:]:
    s,n=a.split('-'); f=glob.glob(f'/home/claude/rev/Foremost-Laywomen/{s}-*/{int(n):02d}.jpg')[0]
    i=cv2.imread(f); i=cv2.resize(i,(W,int(i.shape[0]*W/800)),interpolation=cv2.INTER_CUBIC); z=W/800
    for x in range(0,800,50): cv2.line(i,(int(x*z),0),(int(x*z),6 if x%100 else 12),(255,0,255),1); x%100 or cv2.putText(i,str(x),(int(x*z)+1,20),0,.38,(255,0,255),1)
    for y in range(0,450,50): cv2.line(i,(0,int(y*z)),(6 if y%100 else 12,int(y*z)),(255,0,255),1); cv2.putText(i,str(y),(8,int(y*z)+4),0,.38,(255,0,255),1)
    i=cv2.resize(i,(W,round(W*.5622))); cv2.putText(i,a,(W//2,14),0,.5,(0,0,255),2); out.append(i)
while len(out)%2: out.append(np.full_like(out[0],255))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(out[i:i+2]) for i in range(0,len(out),2)]),[1,88])
