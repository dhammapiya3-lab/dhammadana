"""반떼 지: 원본과 한글판의 다른 곳을 빨갛게 /tmp/dif<편>.jpg — 지우개가 인물 얼굴·손을 건드렸는지 보기 (bg_ren.py 다음에). python3 bg_dif.py 16 17"""
import cv2,glob,sys,numpy as np
R='/home/claude/sb/cache/orig/Bhante-G/images/'
for s in sys.argv[1:]:
    T=[]
    for f in sorted(glob.glob(f'/tmp/k/{s}/*.jpg')):
        n=f[-6:-4]; o=cv2.resize(cv2.imread(glob.glob(f'{R}{s}-*-{n}-Original.jpg')[0]),(1600,900),interpolation=cv2.INTER_AREA); k=cv2.imread(f)
        d=cv2.absdiff(o,k).max(2); d=cv2.morphologyEx((d>22).astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2)))
        v=cv2.cvtColor(cv2.cvtColor(k,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); v[d>0]=(0,0,255); v=cv2.resize(v,(660,371),interpolation=cv2.INTER_AREA); cv2.putText(v,f'{s}-{n}',(5,365),0,.6,(255,0,0),2); T.append(v)
    while len(T)%3: T.append(T[0]*0)
    cv2.imwrite(f'/tmp/dif{s}.jpg',np.vstack([np.hstack(T[i:i+3]) for i in range(0,len(T),3)]))
