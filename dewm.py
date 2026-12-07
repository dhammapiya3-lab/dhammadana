# Remove Gemini's visible sparkle watermark: reverse alpha blending + small inpaint on the star outline.
import cv2,numpy as np,sys,os
A=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),'wm_alpha_fit.npy'))
def unblend(im,cx,cy,alpha=A):
    R=alpha.shape[0]//2;y0,x0=cy-R,cx-R
    reg=im[y0:y0+2*R,x0:x0+2*R].astype(np.float32);a=alpha[...,None]
    im[y0:y0+2*R,x0:x0+2*R]=np.clip((reg-a*255.0)/np.maximum(1-a,0.05),0,255).astype(np.uint8)
    m=(alpha>0.05).astype(np.uint8)
    edge=cv2.dilate(m,np.ones((7,7),np.uint8))-cv2.erode(m,np.ones((7,7),np.uint8))
    full=np.zeros(im.shape[:2],np.uint8);full[y0:y0+2*R,x0:x0+2*R]=edge*255
    im[:]=cv2.inpaint(im,full,4,cv2.INPAINT_TELEA)
def dewm(src,dst,extra=()):
    im=cv2.imread(src);H,W=im.shape[:2]
    unblend(im,W-121,H-112)
    for ex,ey,sc in extra:
        a=cv2.resize(A,None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR);unblend(im,W+ex,H+ey,a)
    cv2.imwrite(dst,im);return 'ok'
if __name__=='__main__':
    for p in sys.argv[1:]: print(p,dewm(p,p))
