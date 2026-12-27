import cv2,sys,numpy as np
sys.path.insert(0,'/home/claude/jataka_new'); import dewm_nb3
# 비율 좌표: 장면(바꿀 곳), 글판(남길 곳)
C={'09-03':('m0903',[.515,.10,.967,.935],[]),
   '14-12':('m1412',[.054,.10,.946,.897],[[.585,.115,.945,.345]]),
   '08-02':('m0802',[.040,.105,.548,.933],[]),
   '11-06':('m1106',[.090,.088,.905,.70],[[.605,.262,.862,.70]])}
for p,(g,r,keep) in C.items():
    o=cv2.imread(f'k/{p}.jpg');n=cv2.imread(f'g/{g}.jpg');n,_=dewm_nb3.fix(n)
    H,W=o.shape[:2];n=cv2.resize(n,(W,H),interpolation=cv2.INTER_AREA)
    s=.5;a=cv2.cvtColor(cv2.resize(o,None,fx=s,fy=s),6);b=cv2.cvtColor(cv2.resize(n,None,fx=s,fy=s),6)
    d=cv2.SIFT_create(6000);k1,d1=d.detectAndCompute(a,None);k2,d2=d.detectAndCompute(b,None)
    m=[x for x,y in cv2.BFMatcher().knnMatch(d2,d1,k=2) if x.distance<.72*y.distance]
    A,inl=cv2.estimateAffine2D(np.float32([k2[x.queryIdx].pt for x in m]),np.float32([k1[x.trainIdx].pt for x in m]),ransacReprojThreshold=2)
    A[:,2]/=s;print(p,int(inl.sum()),len(m),np.round(A,4).tolist())
    n=cv2.warpAffine(n,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    M=np.zeros((H,W),np.uint8);x0,y0,x1,y1=[int(v*q) for v,q in zip(r,(W,H,W,H))];M[y0:y1,x0:x1]=255
    if p=='11-06': M[int(.69*H):int(.905*H),int(.09*W):int(.60*W)]=255
    for z in keep:
        a0,b0,a1,b1=[int(v*q) for v,q in zip(z,(W,H,W,H))];M[b0:b1,a0:a1]=0
    f=cv2.GaussianBlur(M,(0,0),7).astype(np.float32)[...,None]/255
    out=(n*f+o*(1-f)).astype(np.uint8);cv2.imwrite(f'out/{p}.jpg',out,[1,95])
    cv2.imwrite(f'sh/f_{p}.jpg',cv2.resize(out,(1500,844),interpolation=cv2.INTER_AREA))
