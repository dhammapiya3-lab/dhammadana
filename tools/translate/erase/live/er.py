# 글 없이 지운 그림을 원본과 대조: python3 er.py 책 → 책.er (글자 밖에서 그림이 바뀐 곳 L=지워짐/바뀜, N=새 얼룩)
import json,glob,os,re,sys,subprocess,csv,io,copy,pickle
os.environ['OMP_THREAD_LIMIT']='1'
import cv2,numpy as np; from PIL import Image; from multiprocessing import Pool
sys.path.insert(0,'/home/claude/sb/pipeline'); from render import render
S='/home/claude/sb/'; B=sys.argv[1]; os.makedirs(f'er/{B}',exist_ok=True)
def words(o):
    R=[]; g=cv2.cvtColor(o,6)
    for im in (g,255-g):
        for ps in ('11','6'):
            p=f'/tmp/w/er{os.getpid()}.png'; cv2.imwrite(p,im)
            for t in csv.DictReader(io.StringIO(subprocess.run(['tesseract',p,'-','--psm',ps,'tsv'],capture_output=True,text=True).stdout),delimiter='\t',quoting=csv.QUOTE_NONE):
                w=re.sub('[^A-Za-zā-ṿ0-9]','',t['text'] or '')
                if w and float(t['conf'])>30: x,y,a,h=(int(t[k]) for k in('left','top','width','height')); R.append((x,y,x+a,y+h)) if h<110 else 0
    return R
def go(a):
    f,n=a; sid=os.path.basename(f)[:-5]; k=f'{sid[:2]}-{n:02d}'; bx=copy.deepcopy(json.load(open(f))[n-1]['boxes'])
    o=cv2.imread(f'/home/claude/rev/{B}/{sid}/{n:02d}.jpg')
    if not any(b.get('wipe') for b in bx): return []
    for b in bx: b['ko']=' '
    c_=f'er/{B}/{k}'
    if os.path.exists(c_+'.pk') and os.path.getsize(c_+'.pk'): return cmp_(k,o,cv2.imread(c_+'.jpg'),pickle.load(open(c_+'.pk','rb')))
    e=np.asarray(render(f'/home/claude/rev/{B}/{sid}/{n:02d}.jpg',bx).convert('RGB'))[...,::-1]; e=cv2.resize(e,(o.shape[1],o.shape[0]),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'er/{B}/{k}.jpg',e,[1,95]); W_=words(o); pickle.dump(W_,open(f'er/{B}/{k}.pk','wb')); return cmp_(k,o,e,W_)
def cmp_(k,o,e,W_):
    d=cv2.absdiff(cv2.GaussianBlur(o,(3,3),0),cv2.GaussianBlur(e,(3,3),0)).max(2); m=(d>30).astype(np.uint8)
    for x0,y0,x1,y1 in W_: h=y1-y0; m[max(0,int(y0-6)):int(y1+6+.25*h),max(0,x0-8):x1+8]=0
    r=[]; fl=lambda q:cv2.morphologyEx(cv2.cvtColor(q,6),cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8)).astype(int)
    nw=((fl(e)-fl(o))>30).astype(np.uint8)
    for t,q,mn in(('L',m,40),('N',nw,18)):
        N,L,st,_=cv2.connectedComponentsWithStats(cv2.dilate(q,np.ones((7,7),np.uint8)))
        for i in range(1,N):
            x,y,w,h,_a=st[i]; c=int(q[y:y+h,x:x+w][L[y:y+h,x:x+w]==i].sum())
            if c>=mn: r.append((k,t,c,int(x)//2,int(y)//2,int(w)//2+1,int(h)//2+1))
    return r
if __name__=='__main__':
    J=[(f,n) for f in sorted(glob.glob(f'{S}ko/{B}/*.json')) for n in range(1,len(json.load(open(f)))+1)]
    with Pool(os.cpu_count()) as P: R=[x for r in P.imap(go,J) for x in r]
    json.dump(R,open(B+'.er','w'))
    for t in'LN': print(t,sum(x[1]==t for x in R),len({x[0] for x in R if x[1]==t}))
