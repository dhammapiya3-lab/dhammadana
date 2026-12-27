# 원본|지금(또는 새로) 크게: python3 zz2.py out 폴더 '편-쪽:x0,y0,x1,y1' ...
import sys,cv2,glob
C=[]
for a in sys.argv[3:]:
    k,r=a.split(':');x0,y0,x1,y1=map(int,r.split(','));t=[]
    for z in(cv2.imread(glob.glob(f'/home/claude/rev/Foremost-Nuns/{k[:2]}-*/{k[3:]}.jpg')[0]),cv2.imread(f'{sys.argv[2]}/{k}.jpg')):
        q=z.shape[1]/800;c=z[int(y0*q):int(y1*q),int(x0*q):int(x1*q)];t.append(cv2.resize(c,(440,250),interpolation=cv2.INTER_AREA if c.shape[1]>440 else cv2.INTER_CUBIC))
    t=cv2.copyMakeBorder(cv2.hconcat(t),18,3,2,8,cv2.BORDER_CONSTANT,value=(255,255,255));cv2.putText(t,a,(4,14),0,.5,(0,0,200),1,16);C.append(t)
if len(C)%2:C.append(C[0]*0+255)
cv2.imwrite(sys.argv[1],cv2.vconcat([cv2.hconcat(C[i:i+2]) for i in range(0,len(C),2)]),[1,90])
