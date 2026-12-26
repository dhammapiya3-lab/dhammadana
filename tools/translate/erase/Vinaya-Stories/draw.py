"""python3 draw.py [편-쪽 …] → /tmp/fd/편/NN.jpg (800px) """
import sys,json,glob,os,copy
sys.path.insert(0,'/home/claude/sb/pipeline'); from multiprocessing import Pool
B='Vinaya-Stories'
def go(a):
    from render import render; from PIL import Image
    sid,n,p=a; o=f'/home/claude/vs/orig/{sid}/{n:02d}.jpg'
    if not os.path.exists(o):
        os.makedirs(os.path.dirname(o),exist_ok=True); i=Image.open(f'/home/claude/rev/{B}/{sid}/{n:02d}.jpg'); i.resize((1600,i.height*2),Image.LANCZOS).save(o,quality=95)
    im=render(o,copy.deepcopy(p['boxes'])).convert('RGB'); os.makedirs(f'/tmp/fd/{sid}',exist_ok=True); im.resize((1100,round(im.height*1100/im.width)),Image.LANCZOS).save(f'/tmp/fd/{sid}/{n:02d}.jpg',quality=90)
    return [(f'{sid[:2]}-{n}',x['texts']) for x,b in zip(render.drawn,p['boxes']) if '\n'.join(x['texts'])!=b['ko']]
if __name__=='__main__':
    J=[]
    for f in sorted(set(glob.glob(f'/home/claude/sb/ko/{B}/*.json'))-set(glob.glob(f'/home/claude/sb/ko/{B}/3[19]*.json'))):
        sid=os.path.basename(f)[:-5]
        for n,p in enumerate(json.load(open(f)),1):
            if len(sys.argv)<2 or f'{sid[:2]}-{n}' in sys.argv[1:] or sid[:2] in sys.argv[1:]: J.append((sid,n,p))
    with Pool(2) as P: R=P.map(go,J,chunksize=2)
    for r in R:
        for x in r: print('줄 다름',*x)
    print(len(J))
