import cv2,json,numpy as np,sys,os
from warp import warp
from erase import erase
from marks import M
B=json.load(open('box.json'));B['2508c']=['025_08',980,740,560,315]
# 고칠 자리(자른 그림 1000칸 기준). 그 안에서 실제로 바뀐 곳만 옮김
J={'2114':[(300,170,530,470)],'2117':[(320,70,640,460)],'2118':[(120,40,560,562)],'2119':[(280,50,780,520)],
'2202a':[(0,90,780,562)],'2202b':[(560,240,740,562)],'2203':[(140,60,500,430)],'2206':[(110,190,400,562)],'2234':[(150,30,370,310)],'2238':[(100,60,350,460),(650,270,800,560)],
'2304':[(80,90,240,340),(790,80,940,340)],'2321':[(80,50,240,410),(860,30,990,430)],'2323':[(60,130,240,320),(610,130,775,320)],'2327b':[(230,300,640,500)],'2329':[(30,330,340,540)],
'2403':[(90,20,480,280),(690,110,800,190)],'2405':[(380,130,560,440)],'2410':[(370,200,760,562)],'2414':[(340,0,720,562)],'2415':[(230,30,660,530)],'2416':[(300,20,680,562)],
'2421':[(190,170,320,330),(470,160,700,540)],'2508':[(330,110,460,480),(480,120,640,520)],'2508c':[(300,120,560,490)],'2515':[(50,60,380,562)],'2516':[(260,240,450,410)],'2518':[(230,240,400,400)],'1211':[(210,70,740,562)],
'2207':[(0,0,1000,562)],'2213':[(0,0,1000,562)],'2225':[(0,0,1000,562)],'2227':[(0,0,1000,562)],'2328':[(0,0,1000,562)]}
only=sys.argv[1:]; cur={}
for k,bx in J.items():
  if not os.path.exists(f'gem/{k}.jpg'): print('없음',k);continue
  f,x,y,w,h=B[k.replace('2327b','2327')]; I=cur[f] if f in cur else cv2.imread(f'raw/{f}.jpg')
  C=cv2.resize(I[y:y+h,x:x+w],(1920,1080),interpolation=cv2.INTER_CUBIC); W,n,s,r=warp(cv2.imread(f'gem/{k}.jpg'),C)
  c=cv2.GaussianBlur(C,(0,0),4).astype(np.float32);g=cv2.GaussianBlur(W,(0,0),4).astype(np.float32)
  off=np.median((c-g).reshape(-1,3),0); d=np.abs(c-g-off).max(2)
  z=np.zeros((1080,1920),np.uint8)
  for b in bx:
    p=[int(v*1.92) for v in b];z[p[1]:min(p[3],1080),p[0]:p[2]]=1
  z[:, :]*=1; z[900:1080,1780:1920]=0 # 제미나이 별 자리
  m=((d>16)&(z>0)).astype(np.uint8)
  m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8));nn,lab,st,_=cv2.connectedComponentsWithStats(m)
  for t in range(1,nn):
    if st[t][4]<900:m[lab==t]=0
  m=cv2.dilate(m,cv2.getStructuringElement(2,(25,25)))*z

  a=cv2.GaussianBlur(m.astype(np.float32),(0,0),5)[...,None]
  W=cv2.resize(np.clip(W+off,0,255).astype(np.uint8),(w,h),interpolation=cv2.INTER_AREA if w<1920 else cv2.INTER_CUBIC).astype(np.float32);a=cv2.resize(a,(w,h))[...,None]
  R=I[y:y+h,x:x+w].astype(np.float32);I[y:y+h,x:x+w]=np.clip(R*(1-a)+W*a,0,255).round().astype(np.uint8);cur[f]=I
  print(k,'색차',off.round(1),'바뀐 넓이 %.1f%%'%(m.mean()*100))
for k in M:
  cur[k]=erase(k,cur[k] if k in cur else cv2.imread(f'raw/{k}.jpg'))
for f,I in cur.items(): cv2.imwrite(f'new/{f}.png',I)
print(len(cur),'장')
