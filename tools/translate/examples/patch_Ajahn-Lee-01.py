# 아잔 리 1편 7쪽: 어두운 나뭇잎 위 크림색 영어를 지운 조각 (큰 원본에서 만듦, render.py 'patch' 상자용)
import cv2,numpy as np,os
SB='/home/claude/sb/'; O=SB+'fix/Ajahn-Lee/patch/'; os.makedirs(O,exist_ok=True)
def light(f,r,out,rows,th=26,dil=9,k=41,rad=9):
    """밝은 글자(어두운 바탕): r = 800px 네모, rows = 글자가 있는 네모들(800px)"""
    im=cv2.imread(SB+'cache/orig/Ajahn-Lee/images/'+f); z=im.shape[1]/800
    X0,Y0,X1,Y1=[round(v*z) for v in r]; b=im[Y0:Y1,X0:X1]
    g=cv2.cvtColor(b,cv2.COLOR_BGR2GRAY); th_=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
    pm=np.zeros_like(g)
    for a in rows: cv2.rectangle(pm,(round(a[0]*z)-X0,round(a[1]*z)-Y0),(round(a[2]*z)-X0,round(a[3]*z)-Y0),1,-1)
    m=((th_>th)&(g>105)&(pm>0)).astype(np.uint8); m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(dil,dil)))
    o=cv2.inpaint(b,m*255,rad,cv2.INPAINT_TELEA); w=cv2.GaussianBlur(m.astype(np.float32),(7,7),0)[...,None]
    e=np.clip(b*(1-w)+o*w,0,255).astype(np.uint8); cv2.imwrite(O+out,e); cv2.imwrite('/tmp/x/'+out[:-4]+'.jpg',np.vstack([b,e]))
light('01-Early-Life-07-Original.jpg',(170,48,632,156),'01-07.png',[(264,60,536,86),(180,84,622,146)])
