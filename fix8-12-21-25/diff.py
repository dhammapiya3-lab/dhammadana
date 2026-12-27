# 사이트 그림과 비교: 고친 자리 밖은 그대로인지, 영어판 글이 같은지
import cv2,glob,numpy as np
S='/home/claude/dhammadana/new/New-Jataka/'
for d in sorted(glob.glob('out_new/*')):
  no=d.split('/')[-1];en=no.endswith('-en');D=[g for g in glob.glob(S+no[:3]+'-*') if g.endswith('-en')==en][0];r=[]
  for f in sorted(glob.glob(d+'/*.jpg')):
    b=cv2.imread(D+'/'+f[-6:])
    if b is None: r.append(f[-6:-4]+':없음');continue
    e=cv2.absdiff(cv2.imread(f),b).max(2);r.append(f"{f[-6:-4]}:{(e>40).mean()*100:.1f}")
  print(no,' '.join(r))
