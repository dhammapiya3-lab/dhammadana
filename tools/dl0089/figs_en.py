"""『한여름에 내린 비』(DL-0089) 본문 삽화 69장 — 영어 원서 PDF 의 같은 삽화로 (운영자 요청 2026-12-27).
작업 폴더에서: pdfimages -all <영어 원서.pdf> ep/e ; Real-ESRGAN realesr-animevideov3.pth(BSD-3, github xinntao/Real-ESRGAN v0.2.5.0)를 rv3.pth 로 받아 두고 실행.
영어 원서 PDF 쪽 = 인쇄 쪽 + 12(1~119쪽), + 14(122쪽부터). 종이 바탕을 희게 → 4배 확대 → 연한 빗금은 그냥 확대한 것을 섞어 살림 → new/NNN.png.
torch 없이 numpy 로 돌림. 그다음 webp(품질 85)로 public/uploads/DL-0089-eNNN.webp."""
import zipfile,pickle,numpy as np,cv2,json,glob,sys,collections
z=zipfile.ZipFile('rv3.pth'); root=[n for n in z.namelist() if n.endswith('data.pkl')][0][:-8]
class Un(pickle.Unpickler):
    def find_class(s,m,n):
        if n=='_rebuild_tensor_v2': return lambda st,off,size,stride,*a: np.lib.stride_tricks.as_strided(st[off:],size,[k*st.itemsize for k in stride]).copy()
        if n=='OrderedDict': return collections.OrderedDict
        if n in('FloatStorage','HalfStorage'): return n
        raise Exception((m,n))
    def persistent_load(s,p): return np.frombuffer(z.read(root+'data/'+p[2]),{'FloatStorage':'<f4','HalfStorage':'<f2'}[p[1]]).astype('f4')
d=Un(z.open(root+'data.pkl')).load(); d=d.get('params',d)
ks=sorted({int(k.split('.')[1]) for k in d})
def conv(x,w,b):
    c,h,W=x.shape; p=np.pad(x,((0,0),(1,1),(1,1))); o=np.zeros((w.shape[0],h*W),'f4')
    for i in range(3):
        for j in range(3): o+=w[:,:,i,j]@p[:,i:i+h,j:j+W].reshape(c,-1)
    return (o+b[:,None]).reshape(-1,h,W)
def up(rgb):
    x=x0=rgb.astype('f4').transpose(2,0,1)/255
    for k in ks:
        w=d[f'body.{k}.weight']
        if w.ndim==1: x=np.where(x>0,x,x*w[:,None,None])
        else: x=conv(x,w,d[f'body.{k}.bias'])
    c,h,W=x.shape; x=x.reshape(3,4,4,h,W).transpose(0,3,1,4,2).reshape(3,h*4,W*4)
    return ((x+x0.repeat(4,1).repeat(4,2)).clip(0,1)*255).transpose(1,2,0)

import cv2,numpy as np,json,os,sys
os.makedirs('new',exist_ok=True)
import cv2,glob,numpy as np,json
S={int(f[-7:-4]):cv2.imread(f,0) for f in sorted(glob.glob('/home/claude/dhammadana/public/uploads/DL-0089-[0-9]*.jpg'))}
C={}
for f in sorted(glob.glob('ep/*.jpg')):
    p=int(f[-7:-4])+1
    if p<13 or p>169: continue
    im=cv2.imread(f); H,W=im.shape[:2]; g=im.min(2)
    m=(g<246).astype('uint8'); m[int(H*.45):]=0
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),'uint8'))
    n,l,s,_=cv2.connectedComponentsWithStats(m)
    b=[x for x in s[1:] if x[2]>70 and x[3]>90 and x[2]<220]
    if b: x,y,w,h,_=max(b,key=lambda z:z[4]); C[p]=(im[y:y+h,x:x+w],[int(v) for v in(x,y,w,h)])
print(len(C))
def tr(i):
    d=i.min(2)<150; k=lambda v: 1 if v.sum()>20 else 4
    return i[k(d[1:4]):-k(d[-4:-1]),k(d[:,1:4]):-k(d[:,-4:-1])]
P=lambda n:n+(12 if n<=119 else 14)
i=C[13][0]; g=i.sum(2); FIX={3:[(0,350,0,106)],7:[(0,370,402,522),(425,563,414,522),(385,425,424,522),(494,556,0,296),(552,564,0,326),(540,592,0,236),(575,592,236,326),(574,592,404,522)]}
ink=np.median(i[g<np.percentile(g,2)],0); print('ink BGR',ink)
only=set(map(int,sys.argv[1:]))
for n in S:
    if only and n not in only: continue
    im,_=C[P(n)]
    if n!=1: im=tr(im)
    g=im.astype('f4'); bg=np.stack([cv2.GaussianBlur(cv2.morphologyEx(im[:,:,c],cv2.MORPH_CLOSE,np.ones((19,19),'uint8')),(0,0),5) for c in range(3)],2).astype('f4')
    f=(g/np.maximum(bg,1)).clip(0,1).mean(2); f=((f-.12)/(.945-.12)).clip(0,1)**1.7
    a=np.repeat(np.pad((f*255).astype('uint8'),6,constant_values=255)[:,:,None],3,2)
    u=up(a).mean(2); q=cv2.resize(a[:,:,0],None,fx=4,fy=4,interpolation=cv2.INTER_LANCZOS4).astype('f4')
    # 선은 AI 확대, 연한 빗금은 그냥 확대한 것으로 살림
    o=np.minimum(u,255-(255-q)*.72)*.75+u*.25
    t=((o-15)/(228-15)).clip(0,1)
    if n!=1: t[:20]=1;t[-20:]=1;t[:,:20]=1;t[:,-20:]=1
    ys,xs=np.where(t<.6); m=14; H,W=t.shape; t=t[max(0,ys.min()-m):ys.max()+m,max(0,xs.min()-m):xs.max()+m]
    c=ink*.8*(1-t[:,:,None])+255*t[:,:,None]
    for (a_,b_,c_,d_) in FIX.get(n,[]):
        q_=c[a_:b_,c_:d_]; q_[:]=255
    cv2.imwrite(f'new/{n:03d}.png',c.astype('uint8')); cv2.imwrite(f'new/s{n:03d}.png',im)
if not only or 9 in only: # 영어 PDF 에서 위 테두리 선이 잘린 9쪽: 인쇄본(한국어판)대로 두 줄 테두리를 이음
    c=cv2.imread('new/009.png'); c[:70,:18]=255; c=np.pad(c,((14,0),(0,0),(0,0)),constant_values=255); k=[int(v*.8) for v in ink]
    for a,b in (((22,18),(395,18)),((22,18),(22,42)),((395,18),(395,42)),((41,30),(385,30))): cv2.line(c,a,b,k,3,cv2.LINE_AA)
    cv2.imwrite('new/009.png',c)
