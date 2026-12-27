import cv2,sys,numpy as np
t=[]
for k in sys.argv[1:]:
  I=cv2.imread(f'/mnt/user-data/uploads/Downloads/fix7_{k}.jpg');o=cv2.resize(I,(1000,562),interpolation=3);cv2.putText(o,k,(10,40),0,1.2,(0,0,255),3);t.append(o)
while len(t)%2:t.append(t[-1]*0+255)
cv2.imwrite('look.jpg',np.vstack([np.hstack(t[i:i+2]) for i in range(0,len(t),2)]))
