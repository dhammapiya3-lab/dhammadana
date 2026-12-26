import cv2,numpy as np
M={'N1205':'012_05','N1206':'012_06','N1207':'012_07','N1208':'012_08','N1209':'012_09','N1210':'012_10','N1212':'012_12','N1213':'012_13','N1214':'012_14','W1202':'012_02','B1305':'013_05','M1316':'013_16','K1426':'014_26','C1401':'014_01','D1218':'012_18','D1221':'012_21','D1222':'012_22','D1224':'012_24'}
def warp(g,k):
    I=cv2.imread(f'raw/{k}.jpg'); G=cv2.imread(f'gem/{g}.jpg'); h,w=I.shape[:2]
    G=cv2.resize(G,(w,h),interpolation=cv2.INTER_CUBIC) if G.shape!=I.shape else G
    s=.5; a=cv2.resize(cv2.cvtColor(G,6),None,fx=s,fy=s); b=cv2.resize(cv2.cvtColor(I,6),None,fx=s,fy=s)
    o=cv2.SIFT_create(9000); k1,d1=o.detectAndCompute(a,None); k2,d2=o.detectAndCompute(b,None)
    m=[x for x,y in cv2.BFMatcher().knnMatch(d1,d2,k=2) if x.distance<.75*y.distance]
    P=np.float32([k1[x.queryIdx].pt for x in m])/s; Q=np.float32([k2[x.trainIdx].pt for x in m])/s
    H,S=cv2.findHomography(P,Q,cv2.RANSAC,3.); r=np.linalg.norm(cv2.perspectiveTransform(P[None],H)[0]-Q,axis=1)[S.ravel()>0]
    print(g,k,len(m),int(S.sum()),'오차',r.mean().round(2),'이동',H[:2].round(3).tolist())
    return I,cv2.warpPerspective(G,H,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
if __name__=='__main__':
    for g,k in M.items():
        I,W=warp(g,k); cv2.imwrite(f'gem/w_{k}.png',W)
        d=np.abs(cv2.GaussianBlur(W,(0,0),4).astype(int)-cv2.GaussianBlur(I,(0,0),4)).mean(2); print('   중앙 차이',np.median(d).round(1))
        cv2.imwrite(f'gem/d_{k}.jpg',np.hstack([cv2.resize(W,(1000,558),interpolation=3),cv2.resize(cv2.cvtColor(np.clip(d*6,0,255).astype(np.uint8),8),(1000,558),interpolation=3)]))
