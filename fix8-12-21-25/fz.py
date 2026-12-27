import cv2,glob,sys,numpy as np
# 인자: 장:x:y (사이트 그림 1920 좌표), 사이트 그림에서 자르고 눈금도 같은 좌표
def crop(a):
  f,x,y,*r=a.split(':');x=int(x);y=int(y);r=int(r[0]) if r else 55
  d=[g for g in glob.glob(f'/home/claude/dhammadana/new/New-Jataka/{f[:3]}-*') if not g.endswith('-en')][0]
  im=cv2.imread(f'{d}/{f[4:]}.jpg');x0=max(0,x-r);y0=max(0,y-r);c=cv2.resize(im[y0:y0+2*r,x0:x0+2*r],(320,320),interpolation=2);s=160/r
  for v in range(0,2*r,10):
    p=int(v*s);b=(x0+v)%50==0
    cv2.line(c,(int(((x0+v)//10*10-x0)*s),312 if not b else 304),(int(((x0+v)//10*10-x0)*s),320),(255,255,255),1);cv2.line(c,(312,int(((y0+v)//10*10-y0)*s)),(320,int(((y0+v)//10*10-y0)*s)),(255,255,255),1)
  cv2.putText(c,f'{f[1:]} {x0},{y0}',(3,16),0,.5,(0,0,255),2);return c
T=[crop(a) for a in sys.argv[1:]]
while len(T)%6:T.append(T[0]*0)
cv2.imwrite('fz.jpg',np.vstack([np.hstack(T[j:j+6]) for j in range(0,len(T),6)]),[1,90])
