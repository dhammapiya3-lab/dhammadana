"""원본(800px → 1600)에서 영어 낱말 자리 → /tmp/w/fl.json {편-쪽: [[x0,y0,x1,y1,낱말]…]} (800px 기준)"""
import glob,os,re,csv,io,subprocess,json
from PIL import Image
from multiprocessing import Pool
os.environ['OMP_THREAD_LIMIT']='1'; B='Foremost-Laywomen'
def go(f):
    k=f.split('/')[-2][:2]+'-'+str(int(f[-6:-4])); im=Image.open(f).convert('L'); im=im.resize((1600,im.height*2),Image.LANCZOS); p=f'/tmp/w/{k}.png'; im.save(p); R=[]
    sid=f.split('/')[-2]; oc=json.load(open(f'/home/claude/sb/data/ocr/{B}/{sid}.json'))[int(f[-6:-4])-1]; voc=set(re.findall('[a-zā-ṿṁ]+',json.dumps(oc,ensure_ascii=False).lower()))
    for inv in (0,1):
        if inv:
            from PIL import ImageOps; ImageOps.invert(im).save(p)
        for psm in ('11','3'):
            t=subprocess.run(['tesseract',p,'-','--psm',psm,'tsv'],capture_output=True,text=True).stdout
            for r in csv.DictReader(io.StringIO(t),delimiter='\t',quoting=csv.QUOTE_NONE):
                w=re.sub('[^A-Za-zā-ṿ]','',r['text'] or '')
                if w and float(r['conf'])>40:
                    x,y,W,h=[int(r[c])/2 for c in('left','top','width','height')]
                    if 4<h<40 and ((len(w)>=3 and (w.lower() in voc or float(r['conf'])>80)) or (len(w)<3 and float(r['conf'])>85)): R.append([x,y,x+W,y+h,r['text']])
    return k,R
if __name__=='__main__':
    with Pool(2) as P: json.dump(dict(P.imap(go,sorted(glob.glob(f'/home/claude/rev/{B}/*/*.jpg')),chunksize=4)),open('/tmp/w/fl.json','w'),ensure_ascii=False)
