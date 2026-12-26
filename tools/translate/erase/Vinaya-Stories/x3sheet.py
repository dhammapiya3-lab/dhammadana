import json,cv2,glob,numpy as np
X=json.load(open('/tmp/w/x3.json')); C=[]; I=[]
for k,Q in X.items():
    c=cv2.imread(glob.glob(f'/tmp/cl/{k[:2]}-*/{int(k[3:]):02d}.jpg')[0])
    for j,q in enumerate(Q):
        cx,cy=int(q[0]+q[2]),int(q[1]+q[3]); W,H=max(150,int(2*(q[2]-q[0]))+30),max(64,int(2*(q[3]-q[1]))+20); x,y=max(0,min(1600-W,cx-W//2)),max(0,min(c.shape[0]-H,cy-H//2)); s=c[y:y+H,x:x+W].copy()
        cv2.rectangle(s,(int(2*q[0])-x-2,int(2*q[1])-y-2),(int(2*q[2])-x+2,int(2*q[3])-y+2),(255,0,0),1); z=min(150/W,64/H); s=cv2.resize(s,(int(W*z),int(H*z)),interpolation=cv2.INTER_AREA)
        t=np.full((77,154,3),255,np.uint8); t[12:12+s.shape[0],:s.shape[1]]=s; cv2.putText(t,f'{len(I)} {k}',(1,10),0,.38,(0,0,255),1); C.append(t); I.append((k,j))
json.dump(I,open('/tmp/w/x3i.json','w'))
for p in range(0,len(C),240):
    c=C[p:p+240]; c+=[np.full_like(C[0],255)]*(-len(c)%12); cv2.imwrite(f'/tmp/x3_{p//240}.jpg',np.vstack([np.hstack(c[i:i+12]) for i in range(0,len(c),12)]),[1,88])
print(len(C))
