# 올라간 큰 그림에서 남은 영어 찾기: python3 live4.py 책 [낱말 최소 길이]
import json,glob,os,re,subprocess,csv,io,time,sys
os.environ['OMP_THREAD_LIMIT']='1'
import cv2; from multiprocessing import Pool
S='/home/claude/sb/'; B=sys.argv[1]; o=f'/home/claude/lv/{B}'; os.makedirs(o,exist_ok=True)
def go(a):
    sid,n=a; f=f'{B}/{sid[:2]}-{n:02d}.jpg'; g=cv2.imread(f,0)
    if g is None: return [f'{sid[:2]}-{n} 못 읽음']
    g=cv2.resize(g,(2645,1488),interpolation=cv2.INTER_AREA); voc=set(w for w in re.findall('[a-zā-ṿṁ]+',json.dumps(json.load(open(f'{S}data/ocr/{B}/{sid}.json'))[n-1],ensure_ascii=False).lower()) if len(w)>2); r=[]
    for ty in (0,1):
        for tx in (0,1):
            y0,x0=ty*700,tx*1250; p=f'/tmp/w/t{sid[:2]}{n}.png'; cv2.imwrite(p,g[y0:y0+788,x0:x0+1395])
            for t in csv.DictReader(io.StringIO(subprocess.run(['tesseract',p,'-','--psm','12','tsv'],capture_output=True,text=True).stdout),delimiter='\t',quoting=csv.QUOTE_NONE):
                w=re.sub('[^A-Za-zā-ṿ]','',t['text'] or '')
                if len(w)>2 and w.lower() in voc or len(w)>3 and float(t['conf'])>85: k=2645/800; r.append(f"{sid[:2]}-{n} {w} {t['conf'][:2]} V @{int((x0+int(t['left']))/k)},{int((y0+int(t['top']))/k)},{int(int(t['width'])/k)},{int(int(t['height'])/k)}")
            os.remove(p)
    return r
def go_(a):
    sid,n=a; f=f'{o}/{sid[:2]}-{n:02d}.jpg'
    for k in range(3):
        if os.path.exists(f) and cv2.imread(f) is not None: break
        subprocess.run(['curl','-sf','-m','90','-o',f,f'https://files.dhammadana.kr/storybooks/{B}/{sid}/big/{n:02d}.jpg?v={int(time.time())}'])
    i=cv2.imread(f) if os.path.exists(f) else None
    if i is None: return [f'{sid[:2]}-{n} 못 받음']
    try: src=json.load(open(f'{S}data/ocr/{B}/{sid}.json'))[n-1]
    except Exception: src=''
    voc=set(w for w in re.findall('[a-zā-ṿṁ]+',json.dumps(src,ensure_ascii=False).lower()) if len(w)>2); r=[]
    i=cv2.resize(i,(1600,round(i.shape[0]*1600/i.shape[1])),interpolation=cv2.INTER_AREA); g=cv2.cvtColor(i,6)
    seen=set()
    for nm,im in(('a',g),('b',255-g)):
        p=f'/tmp/w/v{B}{sid[:2]}{n}{nm}.png'; cv2.imwrite(p,im)
        for t in csv.DictReader(io.StringIO(subprocess.run(['tesseract',p,'-','--psm','11','tsv'],capture_output=True,text=True).stdout),delimiter='\t',quoting=csv.QUOTE_NONE):
            w=re.sub('[^A-Za-zā-ṿ]','',t['text'] or '')
            if len(w)>2 and (w.lower() in voc or float(t['conf'])>80):
                x,y=int(t['left'])//2,int(t['top'])//2
                if (w,x//8,y//8) in seen: continue
                seen.add((w,x//8,y//8)); r.append(f"{sid[:2]}-{n} {w} {t['conf'][:2]} {'V' if w.lower() in voc else '-'} @{x},{y},{int(t['width'])//2},{int(t['height'])//2}")
        os.remove(p)
    return r
if __name__=='__main__':
    ST=[os.path.basename(f)[:-5] for f in sorted(glob.glob(f'{S}ko/{B}/*.json'))]
    J=[(s,n) for s in ST for n in range(1,len(json.load(open(f'{S}ko/{B}/{s}.json')))+1)]
    with Pool(os.cpu_count()) as P:
        for r in P.imap(go,J,chunksize=2):
            for x in r: print(x,flush=True)
    print('끝',len(J),flush=True)
