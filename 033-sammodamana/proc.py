import sys,json,cv2,os
import numpy as np
sys.path.insert(0,'/home/claude/jataka_new'); sys.path.insert(0,'/home/claude/jataka_new/015-kharadiya')
import dewm15,dots,dewm_nb3
D=json.load(open('dots33.json')) if os.path.exists('dots33.json') else {}
ns=[int(a) for a in sys.argv[1:]] or range(1,39)
for n in ns:
    f='raw/r%02d.jpg'%n if os.path.exists('raw/r%02d.jpg'%n) else 'raw/j33_%02d.jpg'%n
    im=cv2.imread(f)
    if im.shape[1]==2688:  # Nano Banana 3 (2026-12-19~)
        im,k=dewm_nb3.fix(im)
    else:
        k=dewm15.main2(im)
    res=[dots.dot(im,p[0],p[1],r=p[2]) for p in D.get(str(n),[])]
    if n==8:  # 귓불이 금귀고리처럼 노랗게 나와 살색으로
        for x0,x1,y0,y1 in ((1300,1313,292,322),(1375,1386,292,322)):
            p=im[y0:y1,x0:x1]; h=cv2.cvtColor(p,cv2.COLOR_BGR2HSV)
            m=((h[...,0]>=16)&(h[...,0]<=32)&(h[...,1]>75)&(h[...,2]>110))
            v=h[...,2].astype(float)/225; skin=np.array([112,160,215.])
            q=np.clip(skin*np.minimum(v,1.08)[...,None],0,255); p[m]=q[m].astype(np.uint8)
    cv2.imwrite('scene_%02d.png'%n,im); cv2.imwrite('scene_%02d.jpg'%n,im,[1,92])
    print(n,f,round(float(k),2),res)
