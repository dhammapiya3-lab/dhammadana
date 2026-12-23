import json,os,shutil
from multiprocessing import Pool
from PIL import Image
m=json.load(open('/tmp/map.json')); B='/home/claude/big/'
m['02-Visakha/01.jpg']=B+'02-Visakha-01.jpg'; m['07-Suppiya/13.jpg']=B+'07-Suppiya-13.jpg'
def go(a):
    k,s=a; sid,f=k.split('/'); im=Image.open(s).convert('RGB')
    for r,w in (('/home/claude/rev/Foremost-Laywomen',800),('/home/claude/fl/orig',1600)):
        os.makedirs(f'{r}/{sid}',exist_ok=True); im.resize((w,round(im.height*w/im.width)),Image.LANCZOS).save(f'{r}/{sid}/{f}',quality=95)
    os.makedirs(f'/home/claude/fl/full/{sid}',exist_ok=True); shutil.copy(s,f'/home/claude/fl/full/{sid}/{f}')
if __name__=='__main__':
    with Pool(2) as P: P.map(go,m.items())
    print(len(m))
