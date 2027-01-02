# look.py 나갈이름 높이 쪽:x:y:w:h ... (줄 바꿈은 /)
import cv2,numpy as np,sys
rows=[[]]
for a in sys.argv[3:]:
  if a=='/':rows.append([]);continue
  p,x,y,w,h=a.split(':');x,y,w,h=map(int,(x,y,w,h));i=cv2.imread(f'out/{p}.jpg')[y:y+h,x:x+w];H=int(sys.argv[2]);rows[-1].append(cv2.resize(i,(int(w*H/h),H),interpolation=3))
r=[np.hstack(q) for q in rows];W=max(q.shape[1] for q in r)
cv2.imwrite(sys.argv[1],np.vstack([np.pad(q,((0,0),(0,W-q.shape[1]),(0,0))) for q in r]))
