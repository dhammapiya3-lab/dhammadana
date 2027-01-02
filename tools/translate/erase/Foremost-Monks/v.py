"""python3 v.py 이름 편-쪽 … → /tmp/v/이름_N.jpg : 원본|새 그림 세 쪽씩, 800px 눈금(50마다)"""
import sys,cv2,glob,numpy as np,os
os.makedirs('/tmp/v',exist_ok=True); nm=sys.argv[1]; R=[]
def rul(i):
    for x in range(0,800,50): L=12 if x%100==0 else 6; cv2.line(i,(x,0),(x,L),(255,0,255),1); x%100==0 and cv2.putText(i,str(x//100),(x+2,11),0,.35,(255,0,255),1)
    for y in range(0,i.shape[0],50): L=12 if y%100==0 else 6; cv2.line(i,(0,y),(L,y),(255,0,255),1); y%100==0 and y and cv2.putText(i,str(y//100),(1,y+11),0,.35,(255,0,255),1)
    return i
for k in sys.argv[2:]:
    s,n=k.split('-'); f=glob.glob(f'orig/{s}-*/{int(n):02d}.jpg')[0]; o=cv2.imread(f); g=cv2.imread(f.replace('orig/','/tmp/fb/'))
    p=[rul(cv2.resize(i,(800,o.shape[0]//2),interpolation=cv2.INTER_AREA)) for i in (o,g)]; cv2.putText(p[1],k,(20,12),0,.45,(0,0,255),1); R.append(np.hstack(p))
for a in range(0,len(R),3): cv2.imwrite(f'/tmp/v/{nm}_{a//3}.jpg',np.vstack(R[a:a+3]),[1,88])
