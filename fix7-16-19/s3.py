import cv2,numpy as np
S='/home/claude/src/new/New-Jataka/018-Matakabhatta';K=cv2.imread(S+'/03.jpg');E=cv2.imread(S+'-en/03.jpg');N=cv2.imread('new/018_03site.png')
d=np.abs(N.astype(int)-K).max(2)>0;ys,xs=np.where(d);print(xs.min(),xs.max(),ys.min(),ys.max(),'한영 그림 차이',np.abs(K.astype(int)-E)[80:800].mean())
z=np.zeros(d.shape,np.float32);z[ys.min():ys.max()+1,xs.min():xs.max()+1]=1
cv2.imwrite('out_new/018/03.jpg',N,[1,92]);O=E.copy();O[d]=N[d];cv2.imwrite('out_new/018-en/03.jpg',O,[1,92])
