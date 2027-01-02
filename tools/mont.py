import cv2,numpy as np,sys
n,*L=sys.argv[1:];t=[cv2.resize(cv2.imread(f'out/{p}.jpg'),(1280,720),interpolation=3) for p in L]
while len(t)%2:t.append(t[0]*0)
cv2.imwrite(n,np.vstack([np.hstack(t[i:i+2]) for i in range(0,len(t),2)]))
