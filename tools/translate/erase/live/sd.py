# 얼룩 후보를 원본|지금 으로: python3 sd.py 책 → /tmp/sd/책_K.jpg
import sys,re,cv2,glob,numpy as np,os
B=sys.argv[1]; os.makedirs('/tmp/sd',exist_ok=True); H={}
for l in open(B+'.dm'):
    m=re.match(r'(\d+)-(\d+) D(\d+) 0 D @(\d+),(\d+),(\d+),(\d+)',l); H.setdefault((m[1],int(m[2])),[]).append([int(v) for v in m.groups()[3:]])
C=[]
for k,v in sorted(H.items()):
    if k in (('03',16),) and B=='Foremost-Laymen': continue
    o=cv2.imread(glob.glob(f'/home/claude/rev/{B}/{k[0]}-*/{k[1]:02d}.jpg')[0]); l=cv2.imread(f'{B}/{k[0]}-{k[1]:02d}.jpg'); G=[]
    for x,y,w,h in v:
        for g in G:
            if x<g[2]+40 and x+w>g[0]-40 and y<g[3]+30 and y+h>g[1]-30 and max(g[2],x+w)-min(g[0],x)<220: g[0]=min(g[0],x);g[1]=min(g[1],y);g[2]=max(g[2],x+w);g[3]=max(g[3],y+h);break
        else: G.append([x,y,x+w,y+h])
    for g in G:
        w=max(110,g[2]-g[0]+50,(g[3]-g[1]+30)*1.7); h=w/1.7; x0=max(0,min((g[0]+g[2])/2-w/2,800-w)); y0=max(0,min((g[1]+g[3])/2-h/2,450-h)); t=[]
        for i in(o,l):
            q=i.shape[1]/800; c=i[int(y0*q):int((y0+h)*q),int(x0*q):int((x0+w)*q)]; t.append(cv2.resize(c,(300,176),interpolation=cv2.INTER_AREA if c.shape[1]>300 else cv2.INTER_CUBIC))
        t=cv2.hconcat(t); t=cv2.copyMakeBorder(t,20,4,2,8,cv2.BORDER_CONSTANT,value=(255,255,255)); cv2.putText(t,f"{k[0]}-{k[1]} {g}",(4,15),0,.45,(0,0,200),1,cv2.LINE_AA); C.append(t)
n=18
for q in range(0,len(C),n):
    c=C[q:q+n]; c+=[np.full_like(C[0],255)]*(-len(c)%3); cv2.imwrite(f'/tmp/sd/{B}_{q//n}.jpg',cv2.vconcat([cv2.hconcat(c[r:r+3]) for r in range(0,len(c),3)]),[1,88])
print(len(C))
