import cv2,numpy as np
from rev import load,rv
X0,Y0,N,S=1695,855,100,6
yy,xx=np.mgrid[0:N*S,0:N*S].astype(np.float32); yy=(yy+.5)/S; xx=(xx+.5)/S
def M(x,y,R,p,s=.5):
    m=((np.abs(xx-x)/R)**p+(np.abs(yy-y)/R)**p<1).astype(np.float32)
    return cv2.GaussianBlur(cv2.resize(m,(N,N),interpolation=cv2.INTER_AREA),(0,0),s)
def grad(a): return np.stack([cv2.Sobel(a,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(a,cv2.CV_32F,0,1,ksize=3)])
def geo(i,c0=(49.5,49.8)):
    c=load(i)[Y0:Y0+N,X0:X0+N]; lim=60 if i==16 else 120
    g=np.clip(grad(cv2.GaussianBlur(c[:,:,0],(0,0),.5)),-lim*4,lim*4)/4; b=(-1,c0[0],c0[1],35,.64)
    for st,sr,sp in((1,1,.04),(.5,.5,.02),(.25,.25,.01)):
        for _ in range(2):
            _,x,y,R,p=b
            for dx in(-1,0,1):
                for dy in(-1,0,1):
                    for dr in(-1,0,1):
                        for dp in(-1,0,1):
                            q=(x+dx*st,y+dy*st,R+dr*sr,p+dp*sp)
                            if abs(q[0]-c0[0])>1.6 or abs(q[1]-c0[1])>1.6 or not 31<=q[2]<=38: continue
                            h=grad(M(*q)); v=float((g*h).sum()/np.sqrt((h*h).sum()))
                            if v>b[0]: b=(v,)+q
    return c,b
if __name__=='__main__':
    rows=[]
    for i in(6,8,17,16):
        c,b=geo(i); print(i,[round(float(z),2) for z in b],flush=True); m=M(*b[1:])
        rows.append(np.hstack([c]+[np.clip(rv(c,np.float32(a)*m),0,255) for a in((.34,.37,.40) if i==16 else (.38,.42,.46))]))
    cv2.imwrite('/tmp/w/q.png',cv2.resize(np.vstack(rows).astype(np.uint8),None,fx=5,fy=5,interpolation=cv2.INTER_CUBIC))
