import json,glob,os,re,subprocess,csv,io,time
os.environ['OMP_THREAD_LIMIT']='1'
import cv2; from multiprocessing import Pool
S='/home/claude/sb/'; o='/tmp/live'; os.makedirs(o,exist_ok=True)
def go(a):
    sid,n=a; f=f'{o}/{sid[:2]}-{n:02d}.jpg'
    subprocess.run(['curl','-s','-m','90','-o',f,f'https://files.dhammadana.kr/storybooks/Vinaya-Stories/{sid}/big/{n:02d}.jpg?v={int(time.time())}'])
    voc=set(w for w in re.findall('[a-zā-ṿṁ]+',json.dumps(json.load(open(f'{S}data/ocr/Vinaya-Stories/{sid}.json'))[n-1],ensure_ascii=False).lower()) if len(w)>2); i=cv2.imread(f); r=[]
    if i is None: return [f'{sid[:2]}-{n} 못 받음']
    i=cv2.resize(i,(1600,round(i.shape[0]*1600/i.shape[1])),interpolation=cv2.INTER_AREA); p=f'/tmp/w/v{sid[:2]}{n}.png'; cv2.imwrite(p,cv2.cvtColor(i,6))
    for t in csv.DictReader(io.StringIO(subprocess.run(['tesseract',p,'-','--psm','11','tsv'],capture_output=True,text=True).stdout),delimiter='\t',quoting=csv.QUOTE_NONE):
        w=re.sub('[^A-Za-zā-ṿ]','',t['text'] or '')
        if len(w)>2 and (w.lower() in voc or float(t['conf'])>80): r.append(f"{sid[:2]}-{n} {w} {t['conf'][:2]} @{int(t['left'])//2},{int(t['top'])//2}")
    return r
if __name__=='__main__':
    J=[(s,n) for s,k in (('31-Seniority',11),('39-Second-Council',39)) for n in range(1,k+1)]
    with Pool(2) as P:
        for r in P.imap(go,J):
            for x in r: print(x)
