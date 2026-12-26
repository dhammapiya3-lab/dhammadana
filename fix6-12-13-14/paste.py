import cv2,numpy as np
from align import M
SEED={'014_01':17}
def mask(I,W,k):
    d=np.abs(cv2.GaussianBlur(W,(0,0),4).astype(int)-cv2.GaussianBlur(I,(0,0),4)).mean(2)
    h,w=d.shape; d[int(h*.86):,int(w*.92):]=0; b=int(h*.075); d[:b]=0; d[-b:]=0; d[:,:b]=0; d[:,-b:]=0
    lo=(d>11).astype(np.uint8); lo=cv2.morphologyEx(lo,cv2.MORPH_OPEN,np.ones((7,7),np.uint8)); s=SEED.get(k,30)
    n,l,st,_=cv2.connectedComponentsWithStats(lo); z=np.zeros_like(lo); L=[]
    for i in range(1,n):
        c=l==i
        x,y,ww,hh,a=st[i]; sub=d[y:y+hh,x:x+ww][c[y:y+hh,x:x+ww]]
        if (sub>s).sum()>350: z[c]=1; L.append((x,y,ww,hh,a))
    z=cv2.dilate(z,np.ones((9,9),np.uint8)); z=cv2.morphologyEx(z,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(31,31)))
    f=cv2.copyMakeBorder(z,1,1,1,1,cv2.BORDER_CONSTANT,value=0); cv2.floodFill(f,None,(0,0),2); z[f[1:-1,1:-1]==0]=1
    return z,L
if __name__=='__main__':
    for g,k in M.items():
        I=cv2.imread(f'raw/{k}.jpg'); W=cv2.imread(f'gem/w_{k}.png'); z,L=mask(I,W,k)
        ring=(cv2.dilate(z,np.ones((41,41),np.uint8))-cv2.dilate(z,np.ones((7,7),np.uint8)))>0
        off=np.median((I.astype(np.float32)-W)[ring],0); w=cv2.GaussianBlur(z.astype(np.float32),(0,0),2.5)[...,None]
        r=I*(1-w)+(W+off)*w; cv2.imwrite(f'new/{k}.png',np.clip(r,0,255).round().astype(np.uint8))
        print(k,'자리',len(L),L[:8],'색 차',off)
        ys,xs=np.where(z>0); x0,x1,y0,y1=max(xs.min()-60,0),xs.max()+60,max(ys.min()-60,0),ys.max()+60
        N=cv2.imread(f'new/{k}.png')[y0:y1,x0:x1]; s=min(1000/N.shape[1],560/N.shape[0]); N=cv2.resize(N,None,fx=s,fy=s,interpolation=3)
        C=np.full((560,1000,3),255,np.uint8); C[:N.shape[0],:N.shape[1]]=N; cv2.putText(C,k,(5,30),0,1,(0,0,255),2); cv2.imwrite(f'gem/z_{k}.jpg',C)
