import cv2,numpy as np
I=cv2.imread('cr/c22.png');f=I.shape[1]/960;S=cv2.resize(I,(1920,1080),interpolation=cv2.INTER_CUBIC);q=2
# 과일 오려내기
x0,y0,x1,y1=[v*q for v in(648,332,832,432)];P=S[y0:y1,x0:x1].copy();m=np.full(P.shape[:2],2,np.uint8)
poly=np.array([(660,385),(672,368),(690,362),(692,350),(708,344),(735,348),(752,352),(768,347),(790,350),(802,366),(800,382),(818,398),(815,412),(795,420),(740,426),(700,424),(675,412),(668,400)],np.int32)*q-np.array([x0,y0])
k=np.zeros(P.shape[:2],np.uint8);cv2.fillPoly(k,[poly],1);m[:]=0;m[k>0]=3;m[cv2.erode(k,np.ones((17,17)))>0]=1;m[cv2.dilate(k,np.ones((7,7)))==0]=0
cv2.grabCut(P,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);a=((m==1)|(m==3)).astype(np.uint8);a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
P=P[:,::-1];a=a[:,::-1]
# 상자 지우기: 상자+리본 자리 메우기
b=np.zeros(S.shape[:2],np.uint8);bp=np.array([(318,276),(362,262),(366,238),(400,232),(430,236),(450,246),(448,262),(462,280),(462,318),(440,328),(380,336),(352,328),(318,308)],np.int32)*q;cv2.fillPoly(b,[bp],1)
R=cv2.inpaint(S,b,9,cv2.INPAINT_TELEA)
w,h=int(P.shape[1]*.98),int(P.shape[0]*1.08);P=cv2.resize(P,(w,h),interpolation=2);A=cv2.GaussianBlur(cv2.resize(a,(w,h),interpolation=1).astype(np.float32),(0,0),1.)[...,None]
dx,dy=int(404*q-w/2),int(337*q-h);T=R[dy:dy+h,dx:dx+w].astype(np.float32);R[dy:dy+h,dx:dx+w]=(T*(1-A)+P*A).astype(np.uint8)
# 접시 앞 테두리는 원래대로
r=np.zeros(S.shape[:2],np.uint8);rp=np.array([(352,329),(380,334),(430,330),(470,322),(503,306),(508,325),(470,350),(380,356),(345,345)],np.int32)*q;cv2.fillPoly(r,[rp],1);rA=cv2.GaussianBlur(r.astype(np.float32),(0,0),1.5)[...,None];R=(R*(1-rA)+S*rA).astype(np.uint8)
cv2.imwrite('crg/c22.png',cv2.resize(R,(I.shape[1],I.shape[0]),interpolation=cv2.INTER_AREA));cv2.imwrite('t.jpg',np.hstack([S[380:760,500:1100],R[380:760,500:1100]]))
