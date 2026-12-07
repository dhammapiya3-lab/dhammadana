import cv2,numpy as np,os
A=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'wm_alpha_fit.npy'))
def main(im):
    H,W=im.shape[:2];cx,cy=W-121,H-112;R=A.shape[0]//2;y0,x0=cy-R,cx-R
    reg=im[y0:y0+2*R,x0:x0+2*R].astype(np.float32);a=A[...,None]
    im[y0:y0+2*R,x0:x0+2*R]=np.clip((reg-a*255.0)/np.maximum(1-a,0.05),0,255).astype(np.uint8)
    m=(A>0.03).astype(np.uint8)
    edge=cv2.dilate(m,np.ones((13,13),np.uint8))-cv2.erode(m,np.ones((9,9),np.uint8))
    full=np.zeros(im.shape[:2],np.uint8);full[y0:y0+2*R,x0:x0+2*R]=edge*255
    im[:]=cv2.inpaint(im,full,5,cv2.INPAINT_TELEA)
def ghost(im,dx,dy,sc):
    H,W=im.shape[:2];a=cv2.resize(A,None,fx=sc,fy=sc);R=a.shape[0]//2
    cx,cy=W+dx,H+dy
    m=(a>0.02).astype(np.uint8);m=cv2.dilate(m,np.ones((25,25),np.uint8))
    full=np.zeros(im.shape[:2],np.uint8);full[cy-R:cy+R,cx-R:cx+R]=m*255
    im[:]=cv2.inpaint(im,full,9,cv2.INPAINT_NS)
def run(src,dst,ghosts=()):
    im=cv2.imread(src);main(im)
    for g in ghosts: ghost(im,*g)
    cv2.imwrite(dst,im)
