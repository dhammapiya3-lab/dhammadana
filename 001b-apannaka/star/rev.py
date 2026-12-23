import cv2,numpy as np,glob,sys
D='/home/claude/storybooks-src/new/New-Jataka/001-Apannaka'
T=np.load('/home/claude/jt/wm_alpha_fit.npy').astype(np.float32); T/=T.max()
def load(i,l=''):
    return cv2.imread(f'/tmp/w/16{l}.jpg' if i==16 else f'{D}{l}/{i:02d}.jpg').astype(np.float32)
def star(w,h,cx,cy,sc):
    M=np.array([[sc,0,cx-86.5*sc],[0,sc,cy-79.5*sc]],np.float32)
    k=max(1/sc,1); t=cv2.GaussianBlur(T,(0,0),.35*k) if k>1 else T
    return cv2.warpAffine(t,M,(w,h),flags=cv2.INTER_LINEAR)
def rv(c,a): return (c-a[...,None]*255)/(1-a[...,None])
def rough(c,a):  # 고정 구역 안 이웃 화소 차이(총변동) — 별 윤곽이 사라질수록 작음
    r=np.clip(rv(c,a),0,255); r=r[18:102,18:102].mean(2)
    return np.minimum(np.abs(np.diff(r,axis=0)),40).sum()+np.minimum(np.abs(np.diff(r,axis=1)),40).sum()
def fit(i,c0):
    x0,y0=int(c0[0])-60,int(c0[1])-60; I=load(i); c=I[y0:y0+120,x0:x0+120]; best=(1e9,)
    cx,cy,s,A=60.,60.,.6,.51
    for step,ss in((2,.04),(1,.02),(.5,.01),(.25,.005),(.1,.003)):
        for _ in range(3):
            for dx in(-2,-1,0,1,2):
                for dy in(-2,-1,0,1,2):
                    for ds in(-2,-1,0,1,2):
                        p=(cx+dx*step,cy+dy*step,s+ds*ss); 
                        if not .5<p[2]<.72: continue
                        v=rough(c,A*star(120,120,*p))
                        if v<best[0]: best=(v,)+p
            cx,cy,s=best[1:]
    for A2 in np.arange(.44,.56,.01):
        v=rough(c,np.float32(A2)*star(120,120,cx,cy,s)); 
        if v<best[0]: best=(v,cx,cy,s);A=A2
    return best[0],rough(c,star(120,120,60,60,.6)*0),cx+x0,cy+y0,s,A
if __name__=='__main__':
    for i,c0 in((5,(1746,905)),(6,(1746,905)),(8,(1746,905)),(17,(1746,905)),(16,(1745,905))): print(i,fit(i,c0),flush=True)
