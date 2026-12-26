import cv2,glob,json,os,numpy as np
B='Foremost-Laywomen'
def th(f):
    i=cv2.imread(f,cv2.IMREAD_REDUCED_COLOR_8); return cv2.resize(i,(64,36),interpolation=cv2.INTER_AREA).astype(np.float32)
P=sorted(glob.glob('/home/claude/pdfi/*.jpg')); A=np.stack([th(p) for p in P]); n=0
ST={os.path.basename(f)[:2]:os.path.basename(f)[:-5] for f in glob.glob(f'/home/claude/sb/ko/{B}/*.json')}
for q in sorted(glob.glob(B+'/*.jpg')):
    d=np.abs(A-th(q)).mean((1,2,3)); i=int(d.argmin()); s=np.sort(d)[:2]; k=os.path.basename(q)
    if s[0]>16 or s[1]-s[0]<5: print(k,i,s); 
    if s[0]>30: continue
    im=cv2.imread(P[i]); o=f'/home/claude/rev/{B}/{ST[k[:2]]}'; os.makedirs(o,exist_ok=True)
    cv2.imwrite(f'{o}/{k[3:5]}.jpg',cv2.resize(im,(1600,round(im.shape[0]*1600/im.shape[1])),interpolation=cv2.INTER_AREA),[1,95]); n+=1
print(n)
