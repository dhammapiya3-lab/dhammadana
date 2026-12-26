import cv2,numpy as np
def mask(shape,z):
    import re; t=open('/home/claude/vs/patchv.py').read(); ns={}; exec('R=lambda'+t.split('R=lambda')[1].split('WK=')[0],ns); A=ns['P']['16-9'][0]
    O=cv2.imread('/home/claude/vs/full/16-Sick/09.jpg'); g=cv2.cvtColor(O,6); m=np.zeros(shape[:2],np.uint8)
    for a in A: cv2.fillPoly(m,[np.round(np.array(a,float)*z).astype(int)],1)
    m=cv2.dilate(m,cv2.getStructuringElement(2,(int(7*z)|1,)*2))
    k=(g<104).astype(np.uint8)*m; n,l,st,_=cv2.connectedComponentsWithStats(k,8)
    for i in range(1,n):
        if st[i,4]<30: k[l==i]=0
    return cv2.dilate(k,cv2.getStructuringElement(2,(17,17)))
