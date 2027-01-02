import cv2,sys,numpy as np
sys.path.insert(0,'/home/claude/jataka_new'); import dewm_nb3
C={'01-01':[.19,.085,.81,.672],'01-05':[.23,.09,.77,.755],'01-06':[.52,.33,.96,.925],'01-07':[.062,.10,.938,.695],'01-09':[.068,.10,.932,.70],'07-01':[.035,.09,.968,.778],'cover':[.036,.10,.966,.775]}
C.update({'02-01':[.05,.09,.95,.90],'02-02':[.063,.12,.937,.88],'02-03':[.063,.12,.937,.88],'02-04':[.035,.065,.965,.93],'02-05':[.063,.12,.937,.88],'02-06':[.063,.12,.937,.88],'02-07':[.06,.15,.94,.812],'02-08':[.05,.33,.95,.94],'02-09':[.03,.055,.57,.94],'02-10':[.03,.055,.97,.94]})
# 글자리(지금 그림을 그대로 둘 곳)
KEEP={'02-01':[[.565,.53,1,1]],'02-02':[[.075,.59,.514,.867]],'02-03':[[.505,.135,.925,.445],[.668,.485,.802,.56]],'02-04':[[.14,.665,.862,1]],'02-05':[[.084,.14,.512,.325],[.084,.32,.46,.43]],'02-06':[[.447,.135,.925,.46]],
'02-10':[[.205,0,.795,.21],[.22,.27,.388,.395],[.602,.27,.795,.395],[.22,.61,.388,.772],[.592,.61,.803,.786]]}
C.update({'03-01':[.012,.115,.94,.838],'03-02':[.02,.07,.98,.79],'03-04':[.014,.06,.986,.98],'03-05':[.04,.10,.96,.735],'03-06':[0,0,0,0],'03-07':[.26,.14,.655,.82],'03-09':[.014,.065,.985,.785],'03-10':[.016,.065,.984,.96],'03-11':[.505,.18,.75,.86]})
KEEP.update({'03-04':[[.325,.095,.678,.445]],'03-05':[[.285,0,.73,.19],[.338,.40,.697,.56]],'03-10':[[0,.742,.508,1]]})
# 네모 여러 개만 바꾸는 쪽
MULTI={'03-06':[[.222,.13,.335,.345],[.662,.13,.778,.345],[.20,.51,.365,.85],[.665,.51,.82,.85],[.148,.195,.236,.51],[.775,.195,.862,.51]]}
def go(p,o,g,r,sig=7):
    n=cv2.imread(g);n,_=dewm_nb3.fix(n);H,W=o.shape[:2]
    n=cv2.resize(n,(W,H),interpolation=cv2.INTER_AREA);s=min(1,1320/W)
    a,b=[cv2.cvtColor(cv2.resize(x,None,fx=s,fy=s),6) for x in(o,n)]
    d=cv2.SIFT_create(6000);k1,d1=d.detectAndCompute(a,None);k2,d2=d.detectAndCompute(b,None)
    m=[x for x,y in cv2.BFMatcher().knnMatch(d2,d1,k=2) if x.distance<.72*y.distance]
    A,inl=cv2.estimateAffine2D(np.float32([k2[x.queryIdx].pt for x in m]),np.float32([k1[x.trainIdx].pt for x in m]),ransacReprojThreshold=2)
    A[:,2]/=s;print(p,int(inl.sum()),len(m),np.round(A,4).tolist())
    n=cv2.warpAffine(n,A,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    M=np.zeros((H,W),np.uint8);x0,y0,x1,y1=[int(v*q) for v,q in zip(r,(W,H,W,H))];M[y0:y1,x0:x1]=255
    for z in MULTI.get(p,[]):
        a0,b0,a1,b1=[int(v*q) for v,q in zip(z,(W,H,W,H))];M[b0:b1,a0:a1]=255
    for z in KEEP.get(p,[]):
        a0,b0,a1,b1=[int(v*q) for v,q in zip(z,(W,H,W,H))];M[b0:b1,a0:a1]=0
    f=cv2.GaussianBlur(M,(0,0),sig).astype(np.float32)[...,None]/255
    out=(n*f+o*(1-f)).astype(np.uint8);cv2.imwrite(f'out/{p}.jpg',out,[1,95]);return out
# 4편: 네모 여러 개(MULTI)만 바꿈
C.update({f'04-{i:02d}':[0,0,0,0] for i in range(1,12)})
MULTI.update({'04-01':[[.30,.135,.70,.725]],'04-02':[[.43,.03,.575,.302],[.43,.36,.575,.622],[.43,.67,.575,.945]],'04-03':[[.318,.03,.50,.86]],'04-04':[[.23,.10,.80,.775]],'04-05':[[.15,.10,.41,.88]],'04-06':[[.41,.31,.60,.60]],'04-07':[[.03,0,.47,.62]],'04-08':[[.20,.28,.48,.72]],'04-09':[[.53,.07,.71,.765]],'04-10':[[.16,.59,.30,.95]],'04-11':[[.04,.45,.40,.765],[.04,.765,.155,.93]]})
KEEP.update({'04-07':[[.205,.045,.60,.24]]})
C.update({f'05-{i:02d}':[0,0,0,0] for i in range(1,11)})
MULTI.update({'05-01':[[.36,.33,.64,.935]],'05-02':[[.04,.10,.965,.735]],'05-03':[[.04,.10,.965,.735]],'05-04':[[.13,.15,.36,.745]],'05-05':[[.15,.11,.385,.60]],'05-06':[[.12,.22,.88,.735]],'05-07':[[.04,.30,.49,.735]],'05-08':[[.30,.38,.72,.75]],'05-09':[[.38,.41,.62,.84]],'05-10':[[.27,.10,.74,.765]]})
C.update({f'06-{i:02d}':[0,0,0,0] for i in range(1,10)})
MULTI.update({'06-01':[[.35,.255,.66,.795]],'06-02':[[.115,.36,.745,.93],[.745,.68,.80,.93]],'06-03':[[.675,.34,.715,.43],[.615,.44,.665,.53],[.335,.65,.375,.74],[.515,.70,.55,.80]],'06-05':[[.505,.185,.985,.865]],'06-06':[[.59,.33,.71,.715]],'06-07':[[.378,.08,.985,.70]],'06-08':[[.165,.175,.375,.42],[.165,.445,.555,.695]],'06-09':[[.40,.475,.61,1.0]]})
# 부분 그림(16:9 로 자른 것) 다시 붙이기: detail(바탕, 부분 그림, (x,y,w,h), [바꿀 네모(부분 안 비율)])
def detail(base,g,xywh,boxes,sig=3):
    x,y,w,h=xywh;o=base[y:y+h,x:x+w].copy();n=cv2.imread(g);n,_=dewm_nb3.fix(n)
    S=1600/w;O=cv2.resize(o,(1600,900));N=cv2.resize(n,(1600,900),interpolation=cv2.INTER_AREA)
    d=cv2.SIFT_create(6000);k1,d1=d.detectAndCompute(cv2.cvtColor(O,6),None);k2,d2=d.detectAndCompute(cv2.cvtColor(N,6),None)
    m=[a for a,b in cv2.BFMatcher().knnMatch(d2,d1,k=2) if a.distance<.72*b.distance]
    A,inl=cv2.estimateAffine2D(np.float32([k2[a.queryIdx].pt for a in m]),np.float32([k1[a.trainIdx].pt for a in m]),ransacReprojThreshold=2)
    print(g,int(inl.sum()),len(m),np.round(A,3).tolist())
    N=cv2.resize(cv2.warpAffine(N,A,(1600,900),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),(w,h),interpolation=cv2.INTER_AREA)
    M=np.zeros((h,w),np.uint8)
    for a,b,c,e in boxes:M[int(b*h):int(e*h),int(a*w):int(c*w)]=255
    f=cv2.GaussianBlur(M,(0,0),sig).astype(np.float32)[...,None]/255
    base[y:y+h,x:x+w]=(N*f+o*(1-f)).astype(np.uint8);return base
C.update({f"07-{i:02d}":[0,0,0,0] for i in (2,3,4,7)})
MULTI.update({"07-02":[[.072,.145,.682,.8925]],"07-03":[[.072,.15,.932,.8795]],"07-04":[[.076,.15,.928,.8795]],"07-07":[[.076,.15,.928,.8795]]})
if __name__=='__main__':
    for p in sys.argv[1:]:
        if p=='cover': go(p,cv2.imread('/mnt/user-data/uploads/1c64b54c-image.jpg'),'g/m0701.jpg',C[p],2)
        else: go(p,cv2.imread(f'k/{p}.jpg'),f'g/m{p.replace("-","")}.jpg',C[p])
