"""글줄 묶음 찾기: 큰 원본 → 800px 좌표. 결과 /home/claude/tr/bg/b/<이야기>.json"""
import cv2,json,sys,os,pytesseract,re
from concurrent.futures import ThreadPoolExecutor
os.environ['OMP_THREAD_LIMIT']='1'
q=json.load(open('/home/claude/tr/bg/seq.json')); os.makedirs('/home/claude/tr/bg/b',exist_ok=True)
def page(n):
    im=cv2.imread(f'/home/claude/pdf/raw/i-{n:03d}.jpg',0); im=cv2.resize(im,(1600,900),interpolation=cv2.INTER_AREA); L=[]
    for inv in(0,1):
        d=pytesseract.image_to_data(255-im if inv else im,config='--psm 11',output_type=pytesseract.Output.DICT); g={}
        for i,t in enumerate(d['text']):
            if float(d['conf'][i])>=45 and re.search('[A-Za-z0-9]',t) and d['height'][i]<110:
                g.setdefault((d['block_num'][i],d['par_num'][i],d['line_num'][i]),[]).append((d['left'][i],d['top'][i],d['left'][i]+d['width'][i],d['top'][i]+d['height'][i],t))
        for w in g.values():
            s=' '.join(x[4] for x in w)
            if len(re.sub('[^A-Za-z]','',s))<3 and not re.search(r'\d{2}',s): continue
            r=[min(x[0] for x in w)/2,min(x[1] for x in w)/2,max(x[2] for x in w)/2,max(x[3] for x in w)/2]
            if any(min(r[2],o[2])-max(r[0],o[0])>.4*(r[2]-r[0]) and min(r[3],o[3])-max(r[1],o[1])>.4*(r[3]-r[1]) for o,_ in L): continue
            L.append((r,s))
    L.sort(key=lambda x:(x[0][1],x[0][0])); B=[]
    for r,s in L:
        h=r[3]-r[1]
        for b in B:
            o=b['ls'][-1][0]; oh=o[3]-o[1]
            if 0-2<=r[1]-o[3]<1.1*max(h,oh) and min(r[2],o[2])-max(r[0],o[0])>.3*min(r[2]-r[0],o[2]-o[0]) and .55<h/oh<1.8: b['ls'].append((r,s)); break
        else: B.append(dict(ls=[(r,s)]))
    for b in B: b['r']=[round(f(l[0][i] for l in b['ls'])) for i,f in enumerate((min,min,max,max))]; b['t']=' / '.join(l[1] for l in b['ls'])
    return B
for sid in sys.argv[1:]:
    ns=[(n,i) for n,(s,i,_) in enumerate(q,1) if s.startswith(sid)]; name=q[ns[0][0]-1][0].replace(' ','-')
    with ThreadPoolExecutor(2) as ex: R=list(ex.map(lambda x:page(x[0]),ns))
    json.dump({i:b for (n,i),b in zip(ns,R)},open(f'/home/claude/tr/bg/b/{name}.json','w'),ensure_ascii=False)
    print('##',name)
    for (n,i),B in zip(ns,R):
        for k,b in enumerate(B): print(i,k,b['r'],b['t'])
