import sys,json,cv2,os
import numpy as np
sys.path.insert(0,'/home/claude/jataka_new'); sys.path.insert(0,'/home/claude/jataka_new/015-kharadiya')
import dewm15,dots
D=json.load(open('dots24.json'))
ns=[int(a) for a in sys.argv[1:]] or range(1,29)
for n in ns:
    f='raw/r24_%02d'%n if os.path.exists('raw/r24_%02d'%n) else 'raw/j24_%02d'%n
    if not os.path.exists(f): continue
    im=cv2.imread(f)
    k=dewm15.main2(im)
    res=[dots.dot(im,x,y,r=14) for x,y in D.get(str(n),[])]
    if n==28:  # 눈썹과 가까워 작은 마스크로(TELEA)
        x,y,r=1709,442,10; reg=im[y-r:y+r,x-r:x+r]; g=cv2.cvtColor(reg,cv2.COLOR_BGR2GRAY).astype(int)
        m=(g<np.median(g)-30).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
        cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); cv2.drawContours(m,cs,-1,1,-1)
        m=cv2.dilate(m,np.ones((5,5),np.uint8)); full=np.zeros(im.shape[:2],np.uint8); full[y-r:y+r,x-r:x+r]=m*255
        im=cv2.inpaint(im,full,3,cv2.INPAINT_TELEA)
    cv2.imwrite('scene_%02d.png'%n,im); cv2.imwrite('scene_%02d.jpg'%n,im,[1,92])
    print(n,f,round(float(k),2),res)
