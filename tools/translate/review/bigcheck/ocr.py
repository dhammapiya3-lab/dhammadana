import subprocess,json,re,cv2
from multiprocessing import Pool
L=[l.strip() for l in open('/tmp/big/list')]
def go(k):
    s,n=k.split('/'); en=json.dumps(json.load(open(f'/home/claude/sb/data/ocr/Mahasi/{s}.json'))).lower(); W=set(re.findall(r'[a-z]{3,}',en)); o=[]
    for psm in('11','6'):
        t=subprocess.run(['tesseract',f'/tmp/blank2/{k}.jpg','-','--psm',psm,'-l','eng','tsv'],capture_output=True,text=True).stdout
        for l in t.splitlines()[1:]:
            c=l.split('\t')
            if len(c)>11 and float(c[10])>50:
                w=re.sub('[^A-Za-z]','',c[11])
                if len(w)>=3 and w.lower() in W: o.append((w,int(float(c[10])),round(int(c[6])/3.306),round(int(c[7])/3.306)))
    return k,o
with Pool(2) as p:
    for k,o in p.imap(go,L):
        if o: print(k,o)
