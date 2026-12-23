"""쪽마다 영어 줄의 자리(800px)와 글: python3 lines.py 이야기 [책]"""
import sys,glob,subprocess,csv,io,collections
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
sid=sys.argv[1]; bk=sys.argv[2] if len(sys.argv)>2 else 'Ajahn-Mun'
def one(f):
    im=Image.open(f); im=im.resize((im.width*3,im.height*3),Image.LANCZOS).convert('L'); p=f'/tmp/ln_{sid}_{f[-6:-4]}.png'; im.save(p)
    o=[]
    for psm in ('11','3'):
        t=subprocess.run(['tesseract',p,'-','-l','eng','--psm',psm,'tsv'],capture_output=True,text=True,env={'OMP_THREAD_LIMIT':'1','PATH':'/usr/local/bin:/usr/bin:/bin'}).stdout
        L=collections.OrderedDict()
        for r in csv.DictReader(io.StringIO(t),delimiter='\t',quoting=csv.QUOTE_NONE):
            if r['text'] and r['text'].strip() and float(r['conf'])>45 and sum(c.isalpha() for c in r['text'])>=1:
                k=(r['block_num'],r['par_num'],r['line_num']); x,y,w,h=[int(r[a])//3 for a in('left','top','width','height')]
                L.setdefault(k,[]).append((x,y,x+w,y+h,r['text']))
        for ws in L.values():
            s=' '.join(w[4] for w in ws)
            if sum(c.isalpha() for c in s)<3: continue
            b=[min(w[0] for w in ws),min(w[1] for w in ws),max(w[2] for w in ws),max(w[3] for w in ws)]
            if any(min(b[2],q[2])-max(b[0],q[0])>0.5*(b[2]-b[0]) and min(b[3],q[3])-max(b[1],q[1])>0.5*(b[3]-b[1]) for q,_ in o): continue
            o.append((b,s))
    return sorted(o,key=lambda a:(a[0][1],a[0][0]))
fs=sorted(glob.glob(f'/home/claude/rev/{bk}/{sid}/*.jpg'))
with ThreadPoolExecutor(2) as ex:
    for f,o in zip(fs,ex.map(one,fs)):
        print('#',int(f[-6:-4]))
        for b,s in o: print(b,s)
