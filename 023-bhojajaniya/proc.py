import sys,json,cv2,os
sys.path.insert(0,'/home/claude/jataka_new'); sys.path.insert(0,'/home/claude/jataka_new/015-kharadiya')
import dewm15,dots,dotfill
F=json.load(open('fill23.json'))
D=json.load(open('dots23.json'))
ns=[int(a) for a in sys.argv[1:]] or range(1,38)
for n in ns:
    f='raw/r23_%02d'%n if os.path.exists('raw/r23_%02d'%n) else 'raw/s23_%02d'%n
    if not os.path.exists(f): continue
    im=cv2.imread(f)
    k=dewm15.main2(im)
    res=[dots.dot(im,x,y,r=14) for x,y in D.get(str(n),[])]
    [dotfill.fill(im,x,y) for x,y in F.get(str(n),[])]
    cv2.imwrite('scene_%02d.png'%n,im); cv2.imwrite('scene_%02d.jpg'%n,im,[1,92])
    print(n,f,round(float(k),2),res)
