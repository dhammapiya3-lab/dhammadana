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
if __name__=='__main__':
    for p in sys.argv[1:]:
        if p=='cover': go(p,cv2.imread('/mnt/user-data/uploads/1c64b54c-image.jpg'),'g/m0701.jpg',C[p],2)
        else: go(p,cv2.imread(f'k/{p}.jpg'),f'g/m{p.replace("-","")}.jpg',C[p])
