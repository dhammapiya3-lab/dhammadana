import sys,cv2,glob,numpy as np
T=[]
for a in sys.argv[2:]:
    k,x,y,w=a.split(':');x,y,w=int(x),int(y),int(w)
    d=[q for q in glob.glob(f'/home/claude/dhammadana/new/New-Jataka/{k[:3]}-*') if not q.endswith('-en')][0]
    p=cv2.imread(f'{d}/{k[4:]}.jpg')[y:y+w*9//16,x:x+w];p=cv2.resize(p,(853,480),interpolation=2);cv2.putText(p,a,(5,28),0,.9,(0,0,255),2);T.append(p)
while len(T)%3:T.append(T[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+3]) for i in range(0,len(T),3)]),[1,87])
