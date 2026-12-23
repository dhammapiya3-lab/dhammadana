import sys,cv2,numpy as np,glob,itertools
sys.path.insert(0,'/tmp/jt'); import dewm_nb3 as D
fs=sorted(glob.glob('/mnt/user-data/uploads/Downloads/*2026-12-24T014*.png')); F=dict(zip(['g4','g9','g7','g8'],fs))
# g8(고른 크림 바탕)에서 모양·불투명도 맞추기
im=cv2.imread(F['g8']); H,W=im.shape[:2]; c=im[H-240:H,W-240:W,0].astype(np.float32)
yy,xx=np.mgrid[0:240,0:240].astype(np.float32)
def mask(cx,cy,R,P,s): 
    d=(np.abs(xx-cx)/R)**P+(np.abs(yy-cy)/R)**P; return cv2.GaussianBlur((d<=1).astype(np.float32),(0,0),s)
out=mask(128,127,62,.65,1)<.01; A=np.c_[xx[out],yy[out],np.ones(out.sum())]; k=np.linalg.lstsq(A,c[out],rcond=None)[0]; bg=k[0]*xx+k[1]*yy+k[2]
best=(1e9,)
for cx in(127,127.5,128,128.5):
 for cy in(127,127.5,128,128.5):
  for R in(47,48,49,50,51,53):
   for P in(.55,.6,.65,.7,.75):
    m=mask(cx,cy,R,P,1.0); t=m*(255-bg); y=c-bg; a=(t*y).sum()/(t*t).sum(); e=((y-a*t)**2).mean()
    if e<best[0]: best=(e,cx,cy,R,P,a)
print(best); _,cx,cy,R,P,a=best
S=[]
for n in('g9','g7'):
    im=cv2.imread(F[n]); c=im[H-240:H,W-240:W].astype(np.float32); m=mask(cx,cy,R,P,1.0); A=(a*m)[...,None]
    o=np.clip((c-A*255)/(1-A),0,255).astype(np.uint8)
    band=((m>.12)&(m<.88)).astype(np.uint8)*255
    o=cv2.inpaint(o,band,2,cv2.INPAINT_TELEA)
    r=im.copy(); r[H-240:H,W-240:W]=o; cv2.imwrite(f'/home/claude/w/{n}b.png',r)
    S.append(np.hstack([x[H-230:H-10,W-260:W-10] for x in(im,r)]))
cv2.imwrite('/tmp/x/c.png',cv2.resize(np.vstack(S),None,fx=2.4,fy=2.4,interpolation=3))
