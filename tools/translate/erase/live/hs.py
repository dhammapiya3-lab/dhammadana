# 잡힌 자리를 확대해 모아 봄: python3 hs.py 책 → /tmp/hs/책_K.jpg
import sys,re,cv2,numpy as np,os,glob
B=sys.argv[1]; SK=set(sys.argv[3].split(',')) if len(sys.argv)>3 else set(); os.makedirs('/tmp/hs',exist_ok=True)
for f in glob.glob(f'/tmp/hs/{B}_*'): os.remove(f)
H={}
for l in open(B+'.'+(sys.argv[2] if len(sys.argv)>2 else 'txt')):
    m=re.match(r'(\d+)-(\d+) (\S+) (\S+) (\S) @(\d+),(\d+),(\d+),(\d+)',l)
    if m and f'{m[1]}-{int(m[2])}' not in SK: H.setdefault((m[1],int(m[2])),[]).append((m[3],m[5],*map(int,m.groups()[5:])))
# 가까운 것끼리 묶음
G=[]
for k,v in sorted(H.items()):
    bs=[]
    for w,V,x,y,a,h in v:
        for b in bs:
            if x<b[2]+30 and x+a>b[0]-30 and y<b[3]+20 and y+h>b[1]-20 and max(b[2],x+a)-min(b[0],x)<260:
                b[0]=min(b[0],x);b[1]=min(b[1],y);b[2]=max(b[2],x+a);b[3]=max(b[3],y+h);b[4].append(w);break
        else: bs.append([x,y,x+a,y+h,[w]])
    G+=[(k,b) for b in bs]
W,HH=300,190; cells=[]; cache=(None,None)
for k,b in G:
    if cache[0]!=k: cache=(k,cv2.imread(f'{B}/{k[0]}-{k[1]:02d}.jpg'))
    i=cache[1]; s=i.shape[1]/800; cx,cy=(b[0]+b[2])/2,(b[1]+b[3])/2
    w=max(110,(b[2]-b[0])+50); h=w*(HH-22)/W
    if h<b[3]-b[1]+30: h=b[3]-b[1]+30; w=h*W/(HH-22)
    x0=int(max(0,min(cx-w/2,800-w))); y0=int(max(0,min(cy-h/2,i.shape[0]/s-h)))
    c=i[int(y0*s):int((y0+h)*s),int(x0*s):int((x0+w)*s)]
    c=cv2.resize(c,(W,HH-22),interpolation=cv2.INTER_AREA)
    t=np.full((HH,W,3),255,np.uint8); t[22:]=c
    cv2.putText(t,f"{k[0]}-{k[1]} {' '.join(b[4])[:22]}",(3,16),0,.48,(0,0,200),1,cv2.LINE_AA)
    cells.append(cv2.copyMakeBorder(t,1,1,1,1,cv2.BORDER_CONSTANT,value=(0,0,0)))
n=36
for q in range(0,len(cells),n):
    c=cells[q:q+n]; c+=[np.full_like(cells[0],255)]*(-len(c)%6)
    cv2.imwrite(f'/tmp/hs/{B}_{q//n:02d}.jpg',cv2.vconcat([cv2.hconcat(c[r:r+6]) for r in range(0,len(c),6)]),[1,88])
print(B,len(cells),'자리',-(-len(cells)//n),'장')
