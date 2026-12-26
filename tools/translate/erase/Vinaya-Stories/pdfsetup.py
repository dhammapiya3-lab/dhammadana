import json,os,shutil
from multiprocessing import Pool
from PIL import Image
m=json.load(open('/tmp/map.json')); B='/home/claude/big/'
def go(a):
    k,s=a; sid,f=k.split('/'); im=Image.open(s).convert('RGB')
    for r,w in (('/home/claude/rev/Vinaya-Stories',800),('/home/claude/vs/orig',1600)):
        os.makedirs(f'{r}/{sid}',exist_ok=True); im.resize((w,round(im.height*w/im.width)),Image.LANCZOS).save(f'{r}/{sid}/{f}',quality=95)
    os.makedirs(f'/home/claude/vs/full/{sid}',exist_ok=True); shutil.copy(s,f'/home/claude/vs/full/{sid}/{f}')
if __name__=='__main__':
    with Pool(2) as P: P.map(go,m.items())
    print(len(m))
