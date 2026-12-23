"""덮개 상자를 '영어만 지우기'로 (위대한 해탈). 원본 영어 낱말 자리(tesseract)를 재서 상자가 모두 품게 넓힘"""
import sys,json,glob,os,re,copy,subprocess,csv,io
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,'/home/claude/sb/pipeline'); os.environ['OMP_THREAD_LIMIT']='1'
from render import render
from PIL import Image
B='The-Great-Emancipation'; SB='/home/claude/sb'; RV='/home/claude/rev'; F=f'/home/claude/pw/cache/orig/{B}/images/'
def words(img):
    c=f'/tmp/w/{os.path.basename(img)}.json'
    if os.path.exists(c): return json.load(open(c))
    os.makedirs('/tmp/w',exist_ok=True); im=Image.open(F+os.path.basename(img)).convert('L').resize((1600,900),Image.LANCZOS); p=c[:-5]+'.png'; im.save(p); R=[]
    for psm in ('11','3'):
        t=subprocess.run(['tesseract',p,'-','--psm',psm,'tsv'],capture_output=True,text=True).stdout
        for r in csv.DictReader(io.StringIO(t),delimiter='\t',quoting=csv.QUOTE_NONE):
            if r['text'] and float(r['conf'])>45 and len(re.findall('[A-Za-zā-ṿ]',r['text']))>=2:
                x,y,w,h=[int(r[k])/2 for k in('left','top','width','height')]
                if 4<h<45: R.append([x,y,x+w,y+h,r['text']])
    json.dump(R,open(c,'w')); return R
if __name__=='__main__':
    fs=sorted(glob.glob(f'{SB}/ko/{B}/*.json')); D={f:json.load(open(f)) for f in fs}
    allp=[p for f in fs for p in D[f]]
    with ThreadPoolExecutor(2) as ex: W=list(ex.map(lambda p:words(p['img']),allp))
    for p,w in zip(allp,W): p['_w']=w
    out=[]
    for f in fs:
        sid=os.path.basename(f)[:-5]
        oc=json.load(open(f'{SB}/data/ocr/{B}/{sid}.json'))
        for n,p in enumerate(D[f],1):
            voc=set(re.findall('[a-zā-ṿ]+',json.dumps(oc[n-1],ensure_ascii=False).lower()))
            w=[q for q in p.pop('_w') if any(len(t)>=3 and t in voc for t in re.findall('[a-zā-ṿ]+',q[4].lower())) and q[3]-q[1]<30]
            src=f'{RV}/{B}/{sid}/{n:02d}.jpg'
            sig=lambda bx:(render(src,copy.deepcopy(bx)),[(round(x['size'],1),len(x['texts'])) for x in render.drawn])[1]
            s0=sig(p['boxes']); left=[]
            for b in p['boxes']:
                b.update(cover=None,whole=True,thr=60,grow=3,nobig=True)
            for q in w:
                x0,y0,x1,y1,t=q; best=None
                for i,b in enumerate(p['boxes']):
                    r=b['rect']; ov=max(0,min(x1,r[2])-max(x0,r[0]))*max(0,min(y1,r[3])-max(y0,r[1]))
                    if ov>0.25*(x1-x0)*(y1-y0) and (best is None or ov>best[0]): best=(ov,i)
                if best is None: left.append(t); continue
                b=p['boxes'][best[1]]; r=b['rect']
                nr=[min(r[0],int(x0-2)),min(r[1],int(y0-2)),max(r[2],int(x1+3)),max(r[3],int(y1+3))]
                nr=[max(1,nr[0]),max(1,nr[1]),min(799,nr[2]),min(449,nr[3])]
                if nr!=r: out.append(f'넓힘 {sid[:2]}-{n:02d} {best[1]} {r}→{nr} {t}'); b['rect']=nr
            s1=sig(p['boxes'])
            if s0!=s1: out.append(f'크기 {sid[:2]}-{n:02d} {s0}→{s1}')
            if left: out.append(f'밖 {sid[:2]}-{n:02d} {" ".join(left)}')
        json.dump(D[f],open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    open('/tmp/conv2.txt','w').write('\n'.join(out))
