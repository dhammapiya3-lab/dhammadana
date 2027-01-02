import cv2,glob,sys,numpy as np
R=[]
for k in sys.argv[2:]:
    s,n=k.split('-'); i=cv2.resize(cv2.imread(glob.glob(f'/tmp/cl/{s}-*/{int(n):02d}.jpg')[0]),(634,357),interpolation=cv2.INTER_AREA); cv2.putText(i,k,(1,11),0,.42,(0,0,255),1); R.append(i)
R+=[np.full_like(R[0],255)]*(-len(R)%3); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+3]) for i in range(0,len(R),3)]),[1,88])
