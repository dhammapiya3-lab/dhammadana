# 아잔 만 18편 34쪽 어두운 하늘 위 영어 끝, 13쪽 먹 그림 위 손글씨 두 줄 지운 조각 (render.py 'patch' 상자용)
import cv2,numpy as np
R='/home/claude/rev/Ajahn-Mun/18-Final-Battle/'; O='/home/claude/sb/fix/Ajahn-Mun/patch/'
def go(f,r,rows,out,th,dil,k=15,extra=0):
    x0,y0,x1,y1=r; im=cv2.imread(R+f)[y0:y1,x0:x1]; S=3; b=cv2.resize(im,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
    g=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY); bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k*S//2*2+1,)*2))
    pm=np.zeros_like(g)
    for a in rows: cv2.rectangle(pm,((a[0]-x0)*S,(a[1]-y0)*S),((a[2]-x0)*S,(a[3]-y0)*S),1,-1)
    m=((bh>th)&(pm>0)).astype(np.uint8); m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(dil,dil)))
    o=cv2.inpaint(b,m*255,7,cv2.INPAINT_TELEA); w=cv2.GaussianBlur(m.astype(np.float32),(5,5),0)[...,None]
    if extra:
        o=cv2.GaussianBlur(o,(61,31),0); w=cv2.GaussianBlur(cv2.dilate(m,np.ones((25,25),np.uint8)).astype(np.float32),(21,21),0)[...,None]
    n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,3,g.shape),(3,3),0)[...,None]
    e=np.clip(b*(1-w)+(cv2.GaussianBlur(o,(9,9),0)+n)*w,0,255).astype(np.uint8); cv2.imwrite(O+out,e); cv2.imwrite('/tmp/x/'+out,np.vstack([b,cv2.cvtColor(m*255,cv2.COLOR_GRAY2BGR),e]))
go('34.jpg',(246,40,756,204),[(248,44,750,198)],'18-34.png',48,7,9,1)
go('13.jpg',(26,18,390,56),[(30,20,387,38),(30,38,131,53)],'18-13.png',24,5,7)
