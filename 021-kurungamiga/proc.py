import sys,json,cv2,os
sys.path.insert(0,'/home/claude/jataka_new'); sys.path.insert(0,'/home/claude/jataka_new/015-kharadiya')
import dewm15,dots
D=json.load(open('dots21.json'))
RED={3,6,11,16}
ns=[int(a) for a in sys.argv[1:]] or range(1,21)
for n in ns:
    f='raw/r%02d.png'%n if n in RED and os.path.exists('raw/r%02d.png'%n) else 'raw/s%02d.png'%n
    im=cv2.imread(f)
    k=dewm15.main2(im)
    res=[dots.dot(im,x,y,r=14) for x,y in D.get(str(n),[])]
    cv2.imwrite('scene_%02d.png'%n,im); cv2.imwrite('scene_%02d.jpg'%n,im,[1,92])
    print(n,f,round(float(k),2),res)
