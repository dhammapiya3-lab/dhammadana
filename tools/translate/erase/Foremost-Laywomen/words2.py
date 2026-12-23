"""상자(옛 덮개 네모)마다 잘라 글자 인식 → fl.json 에 빠진 낱말을 더함(→ fl2.json)"""
import json,glob,os,re,csv,io,subprocess
from PIL import Image,ImageOps
from multiprocessing import Pool
os.environ['OMP_THREAD_LIMIT']='1'; B='Foremost-Laywomen'; BASE='ee25914'
def go(a):
    k,i,f,r=a; im=Image.open(f).convert('L'); z=im.width/800; x0,y0,x1,y1=[max(0,v) for v in (r[0]-6,r[1]-6,r[2]+6,r[3]+6)]; c=im.crop([int(v*z) for v in (x0,y0,x1,y1)]); s=2.4/z; c=c.resize((int(c.width*s),int(c.height*s)),Image.LANCZOS); W=[]
    for inv in (0,1):
        for psm in ('6','11'):
            p=f'/tmp/w/b{k}_{i}.png'; (ImageOps.invert(c) if inv else c).save(p)
            for t in csv.DictReader(io.StringIO(subprocess.run(['tesseract',p,'-','--psm',psm,'tsv'],capture_output=True,text=True).stdout),delimiter='\t',quoting=csv.QUOTE_NONE):
                w=re.sub('[^A-Za-zā-ṿ]','',t['text'] or '')
                if len(w)>=3 and float(t['conf'])>60 and re.fullmatch('[A-Z]?[a-zā-ṿñ]+|[A-Zā-ṿ]+',w):
                    x,y,W_,h=[int(t[c])/2.4 for c in('left','top','width','height')]
                    if 5<h<34: W.append([x0+x,y0+y,x0+x+W_,y0+y+h,t['text']])
    return k,W
if __name__=='__main__':
    J=[]
    for f in sorted(glob.glob(f'/home/claude/sb/ko/{B}/*.json')):
        sid=os.path.basename(f)[:-5]
        for n,p in enumerate(json.loads(subprocess.check_output(['git','-C','/home/claude/sb','show',f'{BASE}:ko/{B}/{sid}.json'])),1):
            for i,b in enumerate(p['boxes']): J.append((f'{sid[:2]}-{n}',i,f'/home/claude/fl/full/{sid}/{n:02d}.jpg',b['rect']))
    D=json.load(open('/tmp/w/fl.json')); add=0
    with Pool(2) as P:
        for k,W in P.imap(go,J,chunksize=4): D.setdefault(k,[]).extend(W); add+=len(W)
    json.dump(D,open('/tmp/w/fl2.json','w'),ensure_ascii=False); print(add)
