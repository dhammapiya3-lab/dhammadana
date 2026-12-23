import cv2,numpy as np
S=8
def shape(cx,cy,R,x0,y0,w,h):
    yy,xx=np.mgrid[0:h*S,0:w*S].astype(np.float32); xx=np.abs((xx+.5)/S+x0-cx); yy=np.abs((yy+.5)/S+y0-cy)
    m=((xx<R)&(yy<R)&(np.hypot(xx-R,yy-R)>R)).astype(np.float32)
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)
def edge(I,cx,cy,R,off):
    # points along 4 arcs, offset off px (positive=outside star)
    P=[]
    for sx in(1,-1):
        for sy in(1,-1):
            t=np.linspace(.12,np.pi/2-.12,60)
            P+=[(cx+sx*(R-(R-off)*np.cos(a)),cy+sy*(R-(R-off)*np.sin(a))) for a in t]
    P=np.array(P,np.float32); return cv2.remap(I,P[:,0]-.5,P[:,1]-.5,cv2.INTER_LINEAR).reshape(-1,3),P
def fit(I,c0,R0,rng=3):
    best=None
    for R in np.arange(R0-3,R0+3.1,.5):
        for cx in np.arange(c0[0]-rng,c0[0]+rng+.1,.5):
            for cy in np.arange(c0[1]-rng,c0[1]+rng+.1,.5):
                a,_=edge(I,cx,cy,R,-1.5); b,_=edge(I,cx,cy,R,1.5)
                s=np.median((a-b).mean(1))+ (a-b).mean()
                if best is None or s>best[0]: best=(s,cx,cy,R)
    return best
if __name__=='__main__':
    for f in('16.jpg','16-en.jpg'):
        I=cv2.imread(f).astype(np.float32)
        b=fit(I,(1744.8,905.2),35);print(f,b)
        i,_=edge(I,*b[1:],-3);o,_=edge(I,*b[1:],3)
        for c in range(3):
            A=np.c_[o[:,c],np.ones(len(o))];w=np.ones(len(o))
            for _ in range(20):
                s=np.linalg.lstsq(A*w[:,None],i[:,c]*w,rcond=None)[0];r=np.abs(A@s-i[:,c]);w=1/np.sqrt(np.maximum(r,2))
            print(c,'slope',s[0],'C',s[1]/(1-s[0]))
