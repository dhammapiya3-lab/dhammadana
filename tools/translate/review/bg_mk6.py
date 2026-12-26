import cv2,sys,numpy as np,glob
f=sys.argv[1]; o=sys.argv[2]; fs=sorted(glob.glob(f+'/*.jpg')); c=2; w=780
for k in range(0,len(fs),6):
    t=[cv2.resize(cv2.imread(x),(w,439),interpolation=cv2.INTER_AREA) for x in fs[k:k+6]]
    while len(t)%2: t.append(np.full_like(t[0],255))
    cv2.imwrite(f'{o}_{k//6+1}.jpg',np.vstack([np.hstack(t[i:i+2]) for i in range(0,len(t),2)]),[1,88])
