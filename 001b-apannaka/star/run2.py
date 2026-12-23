import cv2,numpy as np
from PIL import Image
from clean2 import do,load,GEO
D='/home/claude/storybooks-src/new/New-Jataka/001-Apannaka'
import os; os.makedirs('/tmp/w/out',exist_ok=True)
sh=[];st=[]
for i in range(1,31):
    k0=load(i); e0=load(i,'-en'); k=np.clip(do(i),0,255); 
    # 영어판: 그림 자리가 같으면 한국어판에서 고친 만큼을 그대로, 글 상자가 겹친 화소는 건드리지 않음
    same=cv2.erode((np.abs(k0-e0).max(2)<=16).astype(np.uint8),np.ones((3,3),np.uint8))>0; ch=np.abs(k-k0).max(2)>0
    bad=ch&~same; e=np.where((ch&same)[...,None],k,e0)
    if bad.sum(): print(i,'영어판과 다른 화소',bad.sum(),np.where(bad)[1].min(),np.where(bad)[1].max(),np.where(bad)[0].min(),np.where(bad)[0].max())
    for l,z in(('',k),('-en',e)):
        src=f'/tmp/w/16{l}.jpg' if i==16 else f'{D}{l}/{i:02d}.jpg'
        q=Image.open(src).quantization
        Image.fromarray(z.astype(np.uint8)[:,:,::-1]).save(f'/tmp/w/out/{i:02d}{l}.jpg',qtables=q,subsampling=2)
        d=np.abs(cv2.imread(f'/tmp/w/out/{i:02d}{l}.jpg').astype(int)-load(i,l)).max(2); d[820:996,1640:1836]=0; assert (d>40).sum()<200,(i,l,(d>40).sum())
    r=cv2.imread(f'/tmp/w/out/{i:02d}-en.jpg'); sh.append(cv2.resize(r[765:1005,1500:1840],None,fx=1,fy=1))
cv2.imwrite('/tmp/w/en.png',np.vstack([np.hstack(sh[a*6:a*6+6]) for a in range(5)]))
