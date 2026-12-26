import cv2,numpy as np
B='new/New-Jataka/'; D='/mnt/user-data/uploads/Downloads/Gemini_Generated_Image '
J=[('008-Gamani','25','(38)'),('007-Katthahari','27','(39)'),('008-Gamani','09','(40)')]
def load(k,n,g):
    I=cv2.imread(f'{B}{k}/{n}.jpg'); G=cv2.imread(f'{D}{g}.png'); G=cv2.resize(G,(1920,round(1920*G.shape[0]/G.shape[1])),interpolation=cv2.INTER_AREA); c=I[88:946,88:1832]
    o=cv2.SIFT_create(8000); k1,d1=o.detectAndCompute(cv2.cvtColor(G,6),None); k2,d2=o.detectAndCompute(cv2.cvtColor(c,6),None)
    m=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.75*b.distance]
    P=np.float32([k1[a.queryIdx].pt for a in m]); Q=np.float32([k2[a.trainIdx].pt for a in m])+88
    H,s=cv2.findHomography(P,Q,cv2.RANSAC,2.); r=np.linalg.norm(cv2.perspectiveTransform(P[None],H)[0]-Q,axis=1)[s.ravel()>0]
    print(k,n,G.shape,len(m),int(s.sum()),'오차',r.mean().round(2),'배율',H[0,0].round(3))
    G=cv2.imread(f'{D}{g}.png'); S=np.diag([1920/G.shape[1],1920/G.shape[1],1]); W=cv2.warpPerspective(G,H@S,(1920,1080),flags=cv2.INTER_AREA)
    return I,W
if __name__=='__main__':
    o=[]
    for k,n,g in J:
        I,W=load(k,n,g); np.save(f'W_{k[:3]}_{n}.npy',W)
        d=np.abs(cv2.GaussianBlur(W,(0,0),3).astype(int)-cv2.GaussianBlur(I,(0,0),3)).mean(2)
        d[:88]=0;d[944:]=0;d[:,:88]=0;d[:,1832:]=0; print('중앙 차이',np.median(d[88:944,88:1832]))
        h=np.clip(d*6,0,255).astype(np.uint8); o.append(np.hstack([cv2.resize(cv2.cvtColor(h,8),(960,540)),cv2.resize(W,(960,540))]))
    cv2.imwrite('d.jpg',np.vstack(o))
