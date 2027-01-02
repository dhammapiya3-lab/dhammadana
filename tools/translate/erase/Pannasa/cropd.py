"""python3 cropd.py 편-쪽… → /tmp/cd/NN.jpg : 글 있는 자리만 1.15배로 촘촘히(그림 /tmp/fb)"""
import sys,json,glob,os,cv2,numpy as np
os.system('rm -rf /tmp/cd; mkdir -p /tmp/cd'); C=[]; Z=1.15; A=set(sys.argv[1:])
for f in sorted(glob.glob('/home/claude/sb/ko/Pannasa/*.json')):
    sid=os.path.basename(f)[:-5]; B=json.load(open(f'base/{sid}.json'))
    for n,p in enumerate(json.load(open(f)),1):
        k=f'{sid[:2]}-{n}'
        if k not in A or not p['boxes']: continue
        im=cv2.resize(cv2.imread(f'/tmp/fb/{sid}/{n:02d}.jpg'),(920,round(450*Z)),interpolation=cv2.INTER_AREA); bs=[]
        for b in p['boxes']+B[n-1]['boxes']:
            r=b['rect']; 
            if r[2]>4: bs.append([r[0]-14,r[1]-12,r[2]+14,r[3]+12])
        ch=True
        while ch:
            ch=False
            for i in range(len(bs)):
                for j in range(i+1,len(bs)):
                    a,b=bs[i],bs[j]
                    if a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]: bs[i]=[min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]; bs.pop(j); ch=True; break
                if ch: break
        full=len(bs)>4; bs=[[0,0,800,450]] if full else bs
        for r in sorted(bs):
            q=im[max(0,int(r[1]*Z)):int(r[3]*Z),max(0,int(r[0]*Z)):int(r[2]*Z)].copy(); q=np.vstack([np.full((12,q.shape[1],3),255,np.uint8),q]); cv2.putText(q,f'{k} @{max(0,int(r[0]))},{max(0,int(r[1]))-10}',(1,10),0,.4,(0,0,255),1); q=cv2.resize(q,None,fx=.833,fy=.833,interpolation=cv2.INTER_AREA) if full else q; C.append((k,q))
W,H=1540,1850; pg=0; I=np.full((H,W,3),255,np.uint8)
C.sort(key=lambda t:-t[1].shape[0]) if 0 else None
# 쪽 안에서 높이순 선반 쌓기: 60개씩 묶어 높이로 정렬
out=[]
for a in range(0,len(C),60): out+=sorted(C[a:a+60],key=lambda t:-t[1].shape[0])
x=y=h=0
for k,q in out:
    a,b=q.shape[:2]
    if x+b>W: x=0; y+=h+4; h=0
    if y+a>H: cv2.imwrite(f'/tmp/cd/{pg:02d}.jpg',I,[1,88]); pg+=1; I[:]=255; x=y=h=0
    I[y:y+a,x:x+b]=q[:,:W]; x+=b+5; h=max(h,a)
cv2.imwrite(f'/tmp/cd/{pg:02d}.jpg',I[:y+h],[1,88]); print(len(C),pg+1)
