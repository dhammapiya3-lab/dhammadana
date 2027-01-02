# 9편 3쪽·7편 1쪽 젊은 얼굴 견본 (alt/ 에만 저장)
import cv2,numpy as np;from comp2 import detail
D='/home/claude/mr/done/';t=[]
for p,n,r,b,s in [('09-03','d0903y',(1212,140,1280,720),[.33,.06,.67,.68],6),('07-01','d0701y',(1087,150,480,270),[.34,.10,.66,.80],5)]:
    a=cv2.imread(D+p+'.jpg');o=a.copy();a=detail(a,f'g/{n}.jpg',r,[b],s);cv2.imwrite(f'alt/{p}.jpg',a,[1,95]);x,y,w,h=r
    t.append(np.hstack([cv2.resize(i[y:y+h,x:x+w],(1000,563),interpolation=3) for i in(o,a)]))
cv2.imwrite('compare.jpg',np.vstack(t),[1,92])
