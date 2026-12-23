"""큰 원본으로 그림: python3 full.py [편-쪽 | 편 ...] → /tmp/f/편/NN.jpg (1600px)"""
import sys,json,glob,os,copy
sys.path.insert(0,'/home/claude/sb/pipeline')
from multiprocessing import Pool
B='The-Great-Emancipation'; F=f'/home/claude/pw/cache/orig/{B}/images/'
def go(a):
    from render import render
    from PIL import Image
    sid,n,p=a; im=render(F+os.path.basename(p['img']),copy.deepcopy(p['boxes'])).convert('RGB').resize((1600,900),Image.LANCZOS)
    os.makedirs(f'/tmp/f/{sid}',exist_ok=True); im.save(f'/tmp/f/{sid}/{n:02d}.jpg',quality=92)
    return [(sid[:2],n,round(x['size']*800/2645,1),len(x['texts']),x['texts'][0]) for x in render.drawn]
if __name__=='__main__':
    w=sys.argv[1:]; J=[]
    for f in sorted(glob.glob(f'/home/claude/sb/ko/{B}/*.json')):
        sid=os.path.basename(f)[:-5]
        for n,p in enumerate(json.load(open(f)),1):
            if not w or sid[:2] in w or f'{sid[:2]}-{n}' in w or f'{sid[:2]}-{n:02d}' in w: J.append((sid,n,p))
    with Pool(2) as P: R=P.map(go,J,chunksize=2)
    for r in R:
        for x in r:
            if x[2]<14: print(*x)
    print(len(J))
    import subprocess,pickle
    pickle.dump({(x[0],x[1],i):x for r in R for i,x in enumerate(r)},open('/tmp/new.pkl','wb'))
