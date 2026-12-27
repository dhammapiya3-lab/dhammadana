import cv2,glob,json,numpy as np
def m(k):
  d=[g for g in glob.glob(f'/home/claude/dhammadana/new/New-Jataka/{k[:3]}-*') if not g.endswith('-en')][0]
  a=cv2.imread(f'{d}/{k[4:]}.jpg',0);b=cv2.imread(f'raw/{k}.jpg',0);o=cv2.SIFT_create(4000)
  k1,d1=o.detectAndCompute(a,None);k2,d2=o.detectAndCompute(cv2.resize(b,None,fx=.7,fy=.7,interpolation=3),None)
  g=[x for x,y in cv2.BFMatcher().knnMatch(d1,d2,k=2) if x.distance<.7*y.distance]
  M,_=cv2.estimateAffinePartial2D(np.float32([k1[x.queryIdx].pt for x in g]),np.float32([k2[x.trainIdx].pt for x in g])/.7);return M
print(m('022_06'),m('025_26'),m('012_11'))
