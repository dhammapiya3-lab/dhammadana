import sys,json,glob,os,re,subprocess,cv2,numpy as np; sys.path.insert(0,'/home/claude/sb/pipeline'); cv2.setNumThreads(1)
from render import render
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
def one(a):
    s,n,bs,o=a; g=render(o,bs); g=g if isinstance(g,Image.Image) else Image.fromarray(np.asarray(g)[...,::-1]); g=g.convert('RGB')
    f=f'/tmp/full/{s}-{n:02d}.jpg'; g.save(f,quality=92)
    q=f'/tmp/full/q{s}-{n:02d}.png'; g.resize((1700,956)).convert('L').save(q)
    t=subprocess.run(['tesseract',q,'-','-l','eng','--psm','11'],capture_output=True,text=True,env={**os.environ,'OMP_THREAD_LIMIT':'1'}).stdout; os.remove(q)
    ko=re.sub(r'[^a-z]','',__import__('unicodedata').normalize('NFD',' '.join(b.get('ko','') for b in bs)).encode('ascii','ignore').decode().lower())
    return s,n,[w for w in re.findall(r'[A-Za-z]{3,}',t) if w.lower() not in ko]
if __name__=='__main__':
    os.makedirs('/tmp/full',exist_ok=True); J=[]
    for f in sorted(glob.glob('/home/claude/sb/ko/Perfections/*.json')):
        s=os.path.basename(f)[:-5]
        if len(sys.argv)>1 and s[:2] not in sys.argv[1:]: continue
        for n,p in enumerate(json.load(open(f)),1): J.append((s,n,p['boxes'],'/home/claude/orig/'+os.path.basename(p['img'])))
    W=set('the and with that for are his not all from this one into two through who they their was without true truth'.split())
    with ProcessPoolExecutor(2) as ex:
        for s,n,w in ex.map(one,J):
            if w: print(s[:2],n,w)
    print('끝',len(J))
