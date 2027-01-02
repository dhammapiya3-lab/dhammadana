"""python3 n.py 이름 편-쪽…  → 새 그림만 네 쪽씩(가로 760*2) /tmp/v/이름_N.jpg"""
import sys,cv2,glob,numpy as np
R=[]
for k in sys.argv[2:]:
    s,n=k.split('-'); i=cv2.resize(cv2.imread(glob.glob(f'/tmp/fb/{s}-*/{int(n):02d}.jpg')[0]),(780,439),interpolation=cv2.INTER_AREA); cv2.rectangle(i,(0,0),(46,13),(0,255,255),-1); cv2.putText(i,k,(1,11),0,.42,(0,0,255),1); R.append(i)
for a in range(0,len(R),8):
    c=R[a:a+8]; c+=[np.full_like(R[0],255)]*(len(c)%2); cv2.imwrite(f'/tmp/v/{sys.argv[1]}_{a//8}.jpg',np.vstack([np.hstack(c[j:j+2]) for j in range(0,len(c),2)]),[1,88])
