import cv2,sys,glob,numpy as np
R=[];
for a in sys.argv[2:]:
    k,c=a.split(':');x0,y0,x1,y1=[int(float(v)*3.306) for v in c.split(',')]; f=glob.glob(f'/tmp/cur/{k[:2]}-*/{k[3:]}.jpg')[0]
    p=[cv2.imread(g)[y0:y1,x0:x1] for g in(f.replace('/cur/','/orig/'),f)]; s=min(925/p[0].shape[1],330/p[0].shape[0])
    p=[cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_AREA) for i in p]; r=np.hstack(p); q=np.zeros((r.shape[0]+6,1868,3),np.uint8); q[:r.shape[0],:r.shape[1]]=r; R.append(q)
cv2.imwrite(sys.argv[1],np.vstack(R),[1,90])
