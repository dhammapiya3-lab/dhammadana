import sys,json,cv2,numpy as np
sys.path.insert(0,'/home/claude/jataka_new'); sys.path.insert(0,'/home/claude/jataka_new/015-kharadiya')
import dewm15,dots
D=json.load(open('dots19.json'))
ns=[int(a) for a in sys.argv[1:]] or range(1,24)
for n in ns:
    im=cv2.imread('raw/scene_%02d.jpg'%n)
    k=dewm15.main2(im)
    res=[dots.dot(im,x,y,r=16 if n==1 else 22) for x,y in D.get(str(n),[])]
    cv2.imwrite('scene_%02d.png'%n,im); cv2.imwrite('scene_%02d.jpg'%n,im,[1,92])
    print(n,round(float(k),2),res)
