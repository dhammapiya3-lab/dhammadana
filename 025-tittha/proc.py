import sys,json,cv2,os
import numpy as np
sys.path.insert(0,'/home/claude/jataka_new'); sys.path.insert(0,'/home/claude/jataka_new/015-kharadiya')
import dewm15,dots
D=json.load(open('dots25.json')) if os.path.exists('dots25.json') else {}
ns=[int(a) for a in sys.argv[1:]] or range(1,34)
for n in ns:
    f='raw/r%02d.jpg'%n if os.path.exists('raw/r%02d.jpg'%n) else 'raw/s%02d.jpg'%n
    im=cv2.imread(f)
    k=dewm15.main2(im)
    res=[dots.dot(im,p[0],p[1],r=p[2]) for p in D.get(str(n),[])]
    cv2.imwrite('scene_%02d.png'%n,im); cv2.imwrite('scene_%02d.jpg'%n,im,[1,92])
    print(n,f,round(float(k),2),res)
