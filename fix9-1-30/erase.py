import cv2,numpy as np
from marks import M
def erase(k,I):
  s,tx,ty=(1.44868,-14.78,-14.23) if I.shape[1]==2752 else (1.43259,-15.27,-7.94)
  I=I.copy()
  for m in M.get(k,[]):
    x,y,hw,hh=m[:4];w=m[4] if len(m)>4 else 'r'
    X=int(x*s+tx);Y=int(y*s+ty);a,b=(int(hw*s),int(hh*s)) if w=='f' else (int(hw*s*1.35)+2,int(hh*s*1.3)+2);q=14
    R=I[Y-b-q:Y+b+q,X-a-q:X+a+q];L=cv2.cvtColor(R,cv2.COLOR_BGR2LAB).astype(int)
    H,W=R.shape[:2];yy,xx=np.mgrid[:H,:W];E=(((xx-W/2)/(a))**2+((yy-H/2)/(b))**2)<=1.15
    lit=E&(L[...,0]>90)&(L[...,2]>136)
    lo=np.percentile(L[...,1][lit],45); ref=np.median(L[lit&(L[...,1]<=lo+2)],0)
    dk=(L[...,0]<ref[0]*.66)&(L[...,1]<ref[1]+5)
    if w=='w': c=(L[...,0]>ref[0]+8)&(L[...,2]<ref[2]+2)&E
    elif w=='f': c=E&~dk
    else:
      e=L[...,1]-ref[1]; c=(e>max(3.5,.2*np.percentile(e[E&~dk],98)))&E&~dk
      n,lab,st,_=cv2.connectedComponentsWithStats(c.astype(np.uint8)); 
      for t in range(1,n):
        if st[t][4]<6: c[lab==t]=0
    c=cv2.dilate(c.astype(np.uint8),cv2.getStructuringElement(2,(5,5) if w=='f' else (9,9)))*(~cv2.dilate(dk.astype(np.uint8),np.ones((2,2),np.uint8)).astype(bool) if w=='r' else 1)
    c=c.astype(np.uint8)
    if c.sum()==0: print('못 찾음',k,m);continue
    ok=((np.abs(L[...,1]-ref[1])<9)&(np.abs(L[...,2]-ref[2])<16)&(L[...,0]>ref[0]*.72)&(L[...,0]<ref[0]*1.3)&(c==0)).astype(np.float32)
    num=np.zeros_like(R,np.float32);den=np.zeros((H,W),np.float32)
    for sg,wt in((3,1),(7,.05),(16,.002)):
      num+=wt*cv2.GaussianBlur(R.astype(np.float32)*ok[...,None],(0,0),sg);den+=wt*cv2.GaussianBlur(ok,(0,0),sg)
    f=num/np.maximum(den,1e-6)[...,None]
    g=np.random.default_rng(1).normal(0,2.2,(H,W));g=cv2.GaussianBlur(g,(0,0),.8)[...,None]*1.6
    al=cv2.GaussianBlur(c.astype(np.float32),(0,0),1.0)[...,None]
    R[:]=np.clip(R*(1-al)+(f+g)*al,0,255).astype(np.uint8)
  return I
if __name__=='__main__':
  T=[]
  for k in M:
    O=cv2.imread(f'raw/{k}.jpg');N=erase(k,O);s,tx,ty=1.43259,-15.27,-7.94
    for m in M[k]:
      X=int(m[0]*s+tx);Y=int(m[1]*s+ty);r=max(42,int(m[3]*s*2.6));y0=max(0,Y-r);x0=max(0,X-r)
      c=[cv2.resize(J[y0:y0+2*r,x0:x0+2*r],(160,160),interpolation=3) for J in(O,N)];cv2.putText(c[0],k[1:],(2,12),0,.42,(255,0,0),1);T.append(np.hstack(c))
  while len(T)%6:T.append(T[0]*0)
  cv2.imwrite('er.jpg',np.vstack([np.hstack(T[j:j+6]) for j in range(0,len(T),6)]),[1,92])
