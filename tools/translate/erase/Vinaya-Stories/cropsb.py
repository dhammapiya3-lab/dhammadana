"""python3 crops.py [편-쪽…] → /tmp/cb/N.jpg : 다 그린 그림(/tmp/fd)에서 글판만 크게"""
import sys,json,glob,os,cv2,numpy as np
os.system('rm -rf /tmp/cb; mkdir -p /tmp/cb'); C=[]
for f in sorted(set(glob.glob('/home/claude/sb/ko/Vinaya-Stories/*.json'))-set(glob.glob('/home/claude/sb/ko/Vinaya-Stories/3[19]*.json'))):
    sid=os.path.basename(f)[:-5]
    for n,p in enumerate(json.load(open(f)),1):
        if len(sys.argv)>1 and f'{sid[:2]}-{n}' not in sys.argv[1:]: continue
        if not p['boxes']: continue
        im=cv2.imread(f'/tmp/fb/{sid}/{n:02d}.jpg'); z=im.shape[1]/800; bs=[]
        for b in p['boxes']:
            R=(b.get('wipe') or [])+[b['rect']]; bs.append([min(t[0] for t in R)-16,min(t[1] for t in R)-14,max(t[2] for t in R)+16,max(t[3] for t in R)+14])
        ch=True
        while ch:
            ch=False
            for i in range(len(bs)):
                for j in range(i+1,len(bs)):
                    a,b=bs[i],bs[j]
                    if a[0]<b[2] and b[0]<a[2] and a[1]<b[3] and b[1]<a[3]: bs[i]=[min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]; bs.pop(j); ch=True; break
                if ch: break
        for r in bs:
            q=im[max(0,int(r[1]*z)):int(r[3]*z),max(0,int(r[0]*z)):int(r[2]*z)]; k=min(1.0,756/q.shape[1]); q=cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) if k<1 else q.copy()
            cv2.rectangle(q,(0,0),(46,12),(0,255,255),-1); cv2.putText(q,f'{sid[:2]}-{n}',(1,10),0,.4,(0,0,255),1); C.append(q)
C.sort(key=lambda q:q.shape[1]<380); pg=0; H=[0]; 
def new(): return np.full((1900,1524,3),255,np.uint8)
I=new(); cols=[[0,0],[766,0]]; row=None
for q in C:
    h,w=q.shape[:2]
    if w<376 and row and row[1]+w<=row[3] and h<=row[2]+40:
        I[row[0]:row[0]+min(h,1900-row[0]),row[4]+row[1]:row[4]+row[1]+w]=q[:1900-row[0]]; row[1]+=w+6
        c=[c for c in cols if c[0]==row[4]][0]; c[1]=max(c[1],row[0]+h+5); continue
    c=min(cols,key=lambda c:c[1])
    if c[1]+h>1900: cv2.imwrite(f'/tmp/cb/{pg:02d}.jpg',I,[1,87]); pg+=1; I=new(); cols=[[0,0],[766,0]]; c=cols[0]
    I[c[1]:c[1]+h,c[0]:c[0]+w]=q; row=[c[1],w+6,h,758,c[0]] if w<376 else None; c[1]+=h+5
cv2.imwrite(f'/tmp/cb/{pg:02d}.jpg',I[:max(c[1] for c in cols)],[1,87]); print(len(C),pg+1)
