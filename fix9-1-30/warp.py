import cv2,numpy as np
def warp(G,I):
  G=cv2.resize(G,(1920,1080),interpolation=cv2.INTER_AREA)
  o=cv2.SIFT_create(9000);a,b=[cv2.cvtColor(x,6) for x in(G,I)];k1,d1=o.detectAndCompute(a,None);k2,d2=o.detectAndCompute(b,None)
  m=[x for x,y in cv2.BFMatcher().knnMatch(d1,d2,k=2) if x.distance<.75*y.distance]
  P=np.float32([k1[x.queryIdx].pt for x in m]);Q=np.float32([k2[x.trainIdx].pt for x in m]);H,S=cv2.findHomography(P,Q,cv2.RANSAC,3.)
  r=np.linalg.norm(cv2.perspectiveTransform(P[None],H)[0]-Q,axis=1)[S.ravel()>0]
  return cv2.warpPerspective(G,H,(1920,1080),flags=2,borderMode=1),len(m),int(S.sum()),float(r.mean())
