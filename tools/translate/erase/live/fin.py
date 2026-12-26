import json,glob,os,re,subprocess,csv,io,sys,copy
import cv2,numpy as np; from PIL import Image
sys.path.insert(0,'/home/claude/sb/pipeline'); from render import render
S='/home/claude/sb/'; out=[]; os.makedirs('/tmp/fin',exist_ok=True)
for f in subprocess.run(['git','diff','--name-only','--','ko'],cwd=S,capture_output=True,text=True).stdout.split():
    b=f.split('/')[1]; sid=os.path.basename(f)[:-5]; new=json.load(open(S+f)); old=json.loads(subprocess.run(['git','show','HEAD:'+f],cwd=S,capture_output=True,text=True).stdout)
    assert len(new)==len(old)
    for n,(x,y) in enumerate(zip(new,old),1):
        if x==y: continue
        w=lambda p:[q['ko'] for q in p['boxes'] if q['ko'].strip()]; assert w(x)==w(y),(sid,n)
        e=Image.open(f'/home/claude/rev/{b}/{sid}/{n:02d}.jpg').convert('RGB'); e.resize((2645,round(e.height*2645/e.width)),Image.LANCZOS).save('/tmp/u.jpg',quality=95)
        im=np.asarray(render('/tmp/u.jpg',copy.deepcopy(x['boxes'])).convert('RGB'))[...,::-1]; o=cv2.imread('/tmp/u.jpg'); l=cv2.imread(f'{b}/{sid[:2]}-{n:02d}.jpg')
        voc=set(v for v in re.findall('[a-zā-ṿṁ]+',json.dumps(json.load(open(f'{S}data/ocr/{b}/{sid}.json'))[n-1],ensure_ascii=False).lower()) if len(v)>1); hit=[]
        for q in (0,1):
            g=cv2.cvtColor(cv2.resize(im,(1600,900),interpolation=cv2.INTER_AREA),6); cv2.imwrite('/tmp/fin.png',255-g if q else g)
            for t in csv.DictReader(io.StringIO(subprocess.run(['tesseract','/tmp/fin.png','-','--psm','11','tsv'],capture_output=True,text=True).stdout),delimiter='\t',quoting=csv.QUOTE_NONE):
                v=re.sub('[^A-Za-zā-ṿ]','',t['text'] or ''); 
                if v.lower() in voc and (len(v)>2 or float(t['conf'])>70): hit.append(f"{v}@{int(t['left'])//2},{int(t['top'])//2}")
        print(b,sid[:2],n,hit,flush=True); r=cv2.resize(im,(620,349),interpolation=cv2.INTER_AREA); cv2.putText(r,f'{sid[:2]}-{n}',(4,14),0,.5,(0,0,255),2); out.append(r)
out+=[out[0]*0+255]*(-len(out)%3)
for q in range(0,len(out),12): cv2.imwrite(f'/tmp/fin/{q//12}.jpg',cv2.vconcat([cv2.hconcat(out[j:j+3]) for j in range(q,min(q+12,len(out)),3)]),[1,90])
