import cv2,json,numpy as np,shutil
B=json.load(open('box.json')); UP='/mnt/user-data/uploads/Downloads/fix7_'
J=[('B1637','B1637b',[(510,75,850,410)]),('C1824','C1824',[(240,290,715,480),(430,440,640,562)]),
('D1608','D1608',[(345,295,580,495)]),('D1608b','D1608b',[(282,232,425,390)]),('E1606','E1606',[(12,45,988,505)]),
('F1823','F1823',[(88,72,388,250),(572,42,742,430)]),('G1814','G1814',[(172,62,302,216),(362,48,486,200)]),
('H1809','H1809r',[(298,45,512,235)]),('H1817','H1809',[(232,92,348,215)]),
('I1905','I1905',[(55,62,484,236),(625,115,818,195),(862,122,978,186)]),('J1803','J1803',[(45,90,240,425),(415,118,602,485)]),
('K1805','K1805',[(50,78,265,265)]),('K1805b','K1805b',[(595,250,945,545)]),('L1703','L1703',[(195,212,595,522)]),('L1704','L1704',[(432,178,856,482)]),
('M1706','M1706',[(80,185,550,552)]),('M1717','M1717',[(390,188,880,525)])]
def warp(G,I):
  G=cv2.resize(G,(1920,1080),interpolation=cv2.INTER_AREA)
  o=cv2.SIFT_create(9000);a,b=[cv2.cvtColor(x,6) for x in(G,I)];k1,d1=o.detectAndCompute(a,None);k2,d2=o.detectAndCompute(b,None)
  m=[x for x,y in cv2.BFMatcher().knnMatch(d1,d2,k=2) if x.distance<.75*y.distance]
  P=np.float32([k1[x.queryIdx].pt for x in m]);Q=np.float32([k2[x.trainIdx].pt for x in m]);H,S=cv2.findHomography(P,Q,cv2.RANSAC,3.)
  r=np.linalg.norm(cv2.perspectiveTransform(P[None],H)[0]-Q,axis=1)[S.ravel()>0]
  # 남은 어긋남은 흐름으로 부드럽게 맞춤
  return cv2.warpPerspective(G,H,(1920,1080),flags=2,borderMode=1),len(m),int(S.sum()),r.mean()
cur={}
for k,g,bx in J:
  f,x,y,w,h=B[k]; I=cur.get(f); I=cv2.imread(f) if I is None else I
  C=cv2.resize(I[y:y+h,x:x+w],(1920,1080),interpolation=cv2.INTER_CUBIC); W,n,s,r=warp(cv2.imread(UP+g+'.jpg'),C); print(k,n,s,'오차',round(float(r),2))
  W=cv2.resize(W,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32); out=I.astype(np.float32); R=out[y:y+h,x:x+w]
  for b in bx:
    x0,y0,x1,y1=[int(v*w/1000) for v in b]; x1=min(x1,w);y1=min(y1,h); fe=10
    z=np.zeros((h,w),np.float32); z[y0+fe:(y1-fe if y1<h else h),x0+fe:x1-fe]=1; m=cv2.GaussianBlur(z,(0,0),fe/2.2)[...,None]
    e=np.zeros((h,w),bool);e[y0:y1,x0:x1]=1;e[y0+18:y1-18,x0+18:x1-18]=0; off=np.median((R-W)[e],0); R[:]=R*(1-m)+(W+off)*m; print('  색차',off.round(1))
  cur[f]=np.clip(out,0,255).round().astype(np.uint8)
for f,I in cur.items(): cv2.imwrite('new/'+('018_03site' if 'src' in f else f[4:10])+'.png',I)
