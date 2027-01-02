import cv2,numpy as np,sys,glob
n=sys.argv[1];t=[cv2.resize(cv2.imread(p),(1000,563),interpolation=3) for p in sorted(glob.glob(f'out/{n}-*.jpg'))]
if len(t)%2:t.append(t[0]*0+255)
cv2.imwrite(sys.argv[2],np.vstack([np.hstack(t[i:i+2]) for i in range(0,len(t),2)]),[1,90])
