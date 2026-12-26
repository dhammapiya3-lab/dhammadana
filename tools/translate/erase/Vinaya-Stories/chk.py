"""글을 뺀 그림에서 ① 글줄 자리(둘레 2px)에 선·그림이 있는 곳 ② 남은 영어(글자 인식) ③ 글이 판 가운데서 벗어남"""
import sys,json,glob,os,copy,re,subprocess,csv,io
sys.path.insert(0,'/home/claude/sb/pipeline'); os.environ['OMP_THREAD_LIMIT']='1'
import cv2,numpy as np; from multiprocessing import Pool; from render import render
B='Vinaya-Stories'
def go(a):
    sid,n,p=a; k=f'{sid[:2]}-{n}'; r=[]
    if not p['boxes']: return r
    o=f'/home/claude/vs/full/{sid}/{n:02d}.jpg'
    render(o,copy.deepcopy(p['boxes'])); dr=render.drawn
    c=cv2.cvtColor(np.asarray(render(o,[dict(b,ko=' ') for b in copy.deepcopy(p['boxes'])]).convert('RGB')),cv2.COLOR_RGB2BGR); z=c.shape[1]/1600; c=cv2.resize(c,(1600,round(c.shape[0]/z)),interpolation=cv2.INTER_AREA)
    os.makedirs(f'/tmp/cl/{sid}',exist_ok=True); cv2.imwrite(f'/tmp/cl/{sid}/{n:02d}.jpg',c,[1,92])
    g=cv2.GaussianBlur(cv2.cvtColor(c,cv2.COLOR_BGR2GRAY),(5,5),0).astype(np.float32); e=np.hypot(cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1))>85
    s=1600/cv2.imread(o).shape[1]
    for i,x in enumerate(dr):
        for t,l in zip(x['texts'],x.get('lines',[])):
            if not t.strip() or p['boxes'][i].get('angle'): continue
            q=[int(v*s) for v in l]; m=e[max(0,q[1]-3):q[3]+4,max(0,q[0]-5):q[2]+6]
            if m.mean()>.012: r.append(f'겹침 {k}:{i} {m.mean():.3f} {t[:24]}')
        if x['overflow']: r.append(f'넘침 {k}:{i}')
    for i,b in enumerate(p['boxes']):
        R=b.get('wipe') or [b['rect']]; x0,y0,x1,y1=[int(2*v) for v in (min(t[0] for t in R)-12,min(t[1] for t in R)-6,max(t[2] for t in R)+12,max(t[3] for t in R)+6)]; x0=max(0,x0);y0=max(0,y0)
        q=cv2.cvtColor(c[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY)
        if b.get('dark'): q=255-q
        f=f'/tmp/w/c{k}_{i}.png'; cv2.imwrite(f,q)
        for w in csv.DictReader(io.StringIO(subprocess.run(['tesseract',f,'-','--psm','11','tsv'],capture_output=True,text=True).stdout),delimiter='\t',quoting=csv.QUOTE_NONE):
            t=re.sub('[^A-Za-z0-9]','',w['text'] or '')
            if t and float(w['conf'])>(35 if len(t)>1 else 60) and 8<int(w['height'])<70: r.append(f"영어 {k}:{i} {t} {w['conf'][:2]} @{(x0+int(w['left']))//2},{(y0+int(w['top']))//2}")
    # 작은 점: 글자색으로 남은 조각
    return r
if __name__=='__main__':
    J=[(os.path.basename(f)[:-5],n,p) for f in sorted(set(glob.glob(f'/home/claude/sb/ko/{B}/*.json'))-set(glob.glob(f'/home/claude/sb/ko/{B}/3[19]*.json'))) for n,p in enumerate(json.load(open(f)),1)]
    if len(sys.argv)>1: J=[j for j in J if f'{j[0][:2]}-{j[1]}' in sys.argv[1:]]
    with Pool(2) as P:
        for r in P.imap(go,J,chunksize=3):
            for x in r: print(x)
