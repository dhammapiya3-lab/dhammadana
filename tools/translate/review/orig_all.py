"""큰 원본(cache/orig/<책>)에 지금 ko 파일을 그려 남은 영어를 찾고(글자 인식) 모아 보기를 만듦: orig_all.py 책 [이야기 번호 ..]
결과: /tmp/ob/<책>/<이야기>/NN.jpg, /tmp/ob/<책>/s_<이야기>_K.jpg (여섯 장씩)"""
import sys,json,os,re,glob,subprocess
sys.path[:0]=['/home/claude/sb/tools/translate','/home/claude/sb/pipeline']
from paths import SB
from render import render
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
bk=sys.argv[1]; only=sys.argv[2:]; cat=json.load(open(SB+'/data/catalog.json'))['books'][bk]['stories']
def one(a):
    sid,n,img=a; bs=json.load(open(f'{SB}/ko/{bk}/{sid}.json'))[n-1]['boxes']; d=f'/tmp/ob/{bk}/{sid}'; os.makedirs(d,exist_ok=True); o=f'{d}/{n:02d}.jpg'
    os.chdir(SB); im=render(f'{SB}/cache/orig/{bk}/{img}',bs).convert('RGB'); im.save(o,quality=88)
    g='/tmp/ob/_%s_%d.png'%(sid,n); im.resize((1600,900)).convert('L').save(g)
    t=subprocess.run(['tesseract',g,'-','-l','eng','--psm','11'],capture_output=True,text=True,env={**os.environ,'OMP_THREAD_LIMIT':'1'}).stdout; os.remove(g)
    W=set(re.findall(r'[a-z]{4,}',' '.join([b['en'] for b in json.load(open(f'{SB}/data/ocr/{bk}/{sid}.json'))[n-1]['boxes']]+json.load(open(f'{SB}/data/ocr/{bk}/{sid}.json'))[n-1]['loose']).lower()))
    return sid,n,[w for w in re.findall(r'[A-Za-z]{4,}',t) if w.lower() in W]
J=[(s.rsplit('.',1)[0],n,i['img']) for s,v in cat.items() for n,i in enumerate([x for x in v['items'] if 'img' in x],1) if not only or s[:2] in only]
with ProcessPoolExecutor(2) as ex:
    for s,n,h in ex.map(one,J):
        if h: print(s,n,h)
for s in sorted({j[0] for j in J}):
    f=sorted(glob.glob(f'/tmp/ob/{bk}/{s}/*.jpg'))
    for k in range(0,len(f),6):
        S=Image.new('RGB',(1610,1370),'white')
        for j,x in enumerate(f[k:k+6]): S.paste(Image.open(x).resize((800,450)),((j%2)*810,(j//2)*458))
        S.save(f'/tmp/ob/{bk}/s_{s[:2]}_{k//6}.jpg',quality=86)
