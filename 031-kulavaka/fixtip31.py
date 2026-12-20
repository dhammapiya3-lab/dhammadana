# 31번: 4·6장 부처님 정수리 꼭지·이마 점 지우기 (proc.py 4 6 뒤에 실행)
import cv2,numpy as np,sys
sys.path.insert(0,'/home/claude/jataka_new/015-kharadiya'); import dots
F={4:(620,646,330,372),6:(704,732,125,168)}
D={4:[665,446],6:[773,307]}
for n,(x0,x1,ya,yb) in F.items():
    im=cv2.imread('scene_%02d.png'%n); dots.dot(im,*D[n],r=16)
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype(int); dk=g<110
    m=np.zeros(im.shape[:2],np.uint8)
    for x in range(x0,x1):
        top=yb
        for y in range(ya,yb-4):
            if all(dk[y+k,x-4:x+5].sum()>=7 for k in range(4)): top=y; break
        m[ya:max(ya,top-1),x]=1
    f=im.astype(float)
    for y in range(ya,yb):
        L=f[y,x0-2];R=f[y,x1+1]
        for x in range(x0,x1):
            if m[y,x]: t=(x-x0+2)/(x1+1-x0+2); f[y,x]=L*(1-t)+R*t
    im2=f.astype(np.uint8); bl=cv2.GaussianBlur(im2,(5,5),0); mm=cv2.erode(m,np.ones((3,3),np.uint8)); im2[mm>0]=bl[mm>0]
    cv2.imwrite('scene_%02d.png'%n,im2); cv2.imwrite('scene_%02d.jpg'%n,im2,[1,92])
# 63장 옅은 이마 점 (proc.py 63 뒤)
im=cv2.imread('scene_63.png'); m=np.zeros(im.shape[:2],np.uint8); cv2.circle(m,(794,428),9,255,-1)
im=cv2.inpaint(im,m,6,cv2.INPAINT_TELEA); cv2.imwrite('scene_63.png',im); cv2.imwrite('scene_63.jpg',im,[1,92])
