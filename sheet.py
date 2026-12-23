import cv2,sys,numpy as np
src,out,cols=sys.argv[1],sys.argv[2],int(sys.argv[3]); ns=[int(x) for x in sys.argv[4:]]
T=[]
for n in ns:
    im=cv2.resize(cv2.imread(src%n),(960,540),interpolation=cv2.INTER_AREA); cv2.rectangle(im,(0,0),(70,40),(255,255,255),-1); cv2.putText(im,str(n),(8,32),0,1.1,(0,0,200),3); T.append(im)
while len(T)%cols: T.append(np.full((540,960,3),255,np.uint8))
cv2.imwrite(out,np.vstack([np.hstack(T[i:i+cols]) for i in range(0,len(T),cols)]),[1,88])
