import cv2,numpy as np
def paste(base,patch,x0,y0,w,h,box,sig=5):
    p=cv2.resize(patch,(w,h),interpolation=cv2.INTER_AREA);b=base[y0:y0+h,x0:x0+w]
    M=np.zeros((h,w),np.uint8);a,c,d,e=box;M[int(c*h):int(e*h),int(a*w):int(d*w)]=255
    f=cv2.GaussianBlur(M,(0,0),sig).astype(np.float32)[...,None]/255
    base[y0:y0+h,x0:x0+w]=(p*f+b*(1-f)).astype(np.uint8)
a=cv2.imread('out/03-05.jpg');paste(a,cv2.imread('g/c0305.jpg'),1490,490,960,540,(.29,.02,.78,.93));k=cv2.imread('k/03-05.jpg');cv2.imwrite('out/03-05.jpg',a,[1,95])
a=cv2.imread('out/03-06.jpg');paste(a,cv2.imread('g/c0306.jpg'),1545,790,800,450,(.27,.06,.62,.97),3);cv2.imwrite('out/03-06.jpg',a,[1,95])
# 10쪽
lap=cv2.imread('old1/m0310_lap.jpg');new=cv2.imread('old1/m0310_hand.jpg')
M=np.zeros(lap.shape[:2],np.uint8);cv2.fillPoly(M,[np.int32([[1600+x,440+y] for x,y in((330,96),(275,120),(274,200),(300,226),(322,236),(368,206),(388,180),(388,140),(365,108))])],255)
f=cv2.GaussianBlur(M,(0,0),3).astype(np.float32)[...,None]/255
m=(new*f+lap*(1-f)).astype(np.uint8);cv2.imwrite('g/m0310.jpg',m,[1,96])
# 2편 8쪽 귀밑 곡선: 옆의 나무껍질을 옮겨 덮음
a=cv2.imread('out/02-08.jpg');s=320/700;X,Y=1162,569
for poly,dx in (([(228,446),(256,446),(258,462),(266,484),(236,488),(226,470)],-46),([(468,446),(442,446),(440,462),(433,484),(462,488),(472,470)],46)):
    M=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(M,[np.int32([[X+x*s,Y+y*s] for x,y in poly])],255)
    f=cv2.GaussianBlur(M,(0,0),1.2).astype(np.float32)[...,None]/255
    src=np.roll(a,-int(dx*s),1);a=(src*f+a*(1-f)).astype(np.uint8)
cv2.imwrite('out/02-08.jpg',a,[1,95])
a=cv2.imread('out/03-06.jpg')
paste(a,cv2.imread('g/c0306L.jpg'),300,330,800,450,(.10,.12,.40,.80),3)
paste(a,cv2.imread('g/c0306R.jpg'),1650,190,800,450,(.14,.03,.42,.71),3)
paste(a,cv2.imread('g/c0306R.jpg'),1650,190,800,450,(.42,.38,.72,.99),3)
cv2.imwrite('out/03-06.jpg',a,[1,95])
a=cv2.imread('out/03-06.jpg');M=np.zeros(a.shape[:2],np.uint8)
cv2.fillPoly(M,[np.int32([[1950+x/5,600+y/5] for x,y in((150,165),(200,150),(312,158),(312,215),(290,275),(262,290),(240,328),(205,325),(165,290),(142,235))])],255)
b=cv2.inpaint(a,M,6,cv2.INPAINT_TELEA);col=np.median(a[640:655,2025:2050].reshape(-1,3),0);yy=np.arange(a.shape[0])[:,None,None];s=np.clip(col*(1.04-0.006*np.clip(yy-632,0,40)),0,255)*np.ones((1,a.shape[1],1));f=cv2.GaussianBlur(cv2.dilate(M,np.ones((3,3),np.uint8)),(0,0),1.6).astype(np.float32)[...,None]/255
a=(s*f+b*(1-f)).astype(np.uint8);cv2.imwrite('out/03-06.jpg',a,[1,95])
