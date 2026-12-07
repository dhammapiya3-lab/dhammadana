import cv2,numpy as np,os
A=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'wm_alpha_fit.npy'))
def main(im,dil=11,ero=5):
    H,W=im.shape[:2];cx,cy=W-121,H-112;R=A.shape[0]//2;y0,x0=cy-R,cx-R
    reg=im[y0:y0+2*R,x0:x0+2*R].astype(np.float32);a=A[...,None]
    im[y0:y0+2*R,x0:x0+2*R]=np.clip((reg-a*255.0)/np.maximum(1-a,0.05),0,255).astype(np.uint8)
    m=(A>0.05).astype(np.uint8)
    edge=cv2.dilate(m,np.ones((dil,dil),np.uint8))-cv2.erode(m,np.ones((ero,ero),np.uint8))
    full=np.zeros(im.shape[:2],np.uint8);full[y0:y0+2*R,x0:x0+2*R]=edge*255
    im[:]=cv2.inpaint(im,full,4,cv2.INPAINT_TELEA)
def ghost(im,dx,dy,sc,shift=(-150,0)):
    """replace drawn ghost star with feathered patch copied from offset"""
    H,W=im.shape[:2];a=cv2.resize(A,None,fx=sc,fy=sc);R=a.shape[0]//2
    cx,cy=W+dx,H+dy
    m=np.zeros(im.shape[:2],np.float32);m[cy-R:cy+R,cx-R:cx+R]=(a>0.02)
    m=cv2.dilate(m,np.ones((21,21),np.uint8));w=np.clip(cv2.GaussianBlur(m,(0,0),7)*1.4,0,1)[...,None]
    sx,sy=shift;src=np.roll(im,(-sy,-sx),axis=(0,1))
    im[:]=(im*(1-w)+src*w).astype(np.uint8)
def run(src,dst,ghosts=()):
    im=cv2.imread(src)
    for g in ghosts: ghost(im,*g)
    main(im)
    cv2.imwrite(dst,im)

def corner_fix(im):
    H,W=im.shape[:2]; c=im[H-300:H,W-400:W]; o=c.copy()
    g=cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(int)
    row=g[40:110].mean(0); col=g[:,120:200].mean(1)
    xe=max(x for x in range(250,390) if row[x]<120)+1   # first paper column after frame
    ye=max(y for y in range(160,295) if col[y]<120)+1
    cx,cy=400-121,300-112;R=80
    m=np.zeros(c.shape[:2],np.float32); m[cy-R:cy+R,cx-R:cx+R]=(A>0.02)
    m=cv2.dilate(m,np.ones((17,17),np.uint8)); w=np.clip(cv2.GaussianBlur(m,(0,0),6)*1.5,0,1)[...,None]
    src=o.copy(); src[:,100:]=o[:,:-100]
    idx=np.clip(np.arange(300)-100,0,None)
    src[:ye,xe-8:xe]=o[idx][:ye,xe-8:xe]
    paper=np.zeros(c.shape[:2],bool); paper[:,xe:]=True; paper[ye:,:]=True
    cream=np.median(o[min(ye+15,290):,xe+10:xe+40].reshape(-1,3),0)
    tmp=o.copy(); tmp[:ye,:xe]=cream
    pm=(paper&(m>0)).astype(np.uint8)*255
    fill=cv2.inpaint(tmp,pm,5,cv2.INPAINT_TELEA)
    src[paper]=fill[paper]
    c[:]=(o*(1-w)+src*w).astype(np.uint8)
    return xe,ye
