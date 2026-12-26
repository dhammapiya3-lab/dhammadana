# 되살릴 자리(wkeep)를 자동으로 재서 ko 에 넣음 + 새로 그림: python3 fx.py 책 [적기=1]
import json,glob,os,re,sys,subprocess,csv,io,copy
os.environ['OMP_THREAD_LIMIT']='1'
import cv2,numpy as np; from PIL import Image
sys.path.insert(0,'/home/claude/sb/pipeline'); from render import render
S='/home/claude/sb/'; B=sys.argv[1]; from fxd import FX
def words(o):
    R=[]; g=cv2.cvtColor(cv2.resize(o,(1600,900),interpolation=cv2.INTER_CUBIC),6)
    for im in (g,255-g):
        for ps in ('11','6'):
            cv2.imwrite('/tmp/w/fx.png',im)
            for t in csv.DictReader(io.StringIO(subprocess.run(['tesseract','/tmp/w/fx.png','-','--psm',ps,'tsv'],capture_output=True,text=True).stdout),delimiter='\t',quoting=csv.QUOTE_NONE):
                w=re.sub('[^A-Za-zā-ṿ]','',t['text'] or '')
                if len(w)>1 and float(t['conf'])>55: x,y,a,h=(int(t[k])/2 for k in('left','top','width','height')); R.append((x,y,x+a,y+h))
    return [r for r in R if r[3]-r[1]<45]
out=[]
for k,v in FX[B].items():
    s,n=k.split('-'); n=int(n); f=glob.glob(f'{S}ko/{B}/{s}*.json')[0]; sid=os.path.basename(f)[:-5]; d=json.load(open(f)); bx=d[n-1]['boxes']
    src=f'/home/claude/rev/{B}/{sid}/{n:02d}.jpg'; o=cv2.imread(src); H0=450
    K=[list(r[1:]) for r in v if r[0]=='K']; au=[r[1:] for r in v if r[0]=='A']
    if au:
        W_=words(o); C=2; M=np.zeros((H0//C,800//C),bool)
        for a in au:
            p=a[4] if len(a)>4 else 12; M[max(0,(a[1]-p)//C):(a[3]+p)//C,max(0,(a[0]-p)//C):(a[2]+p)//C]=1
        for x0,y0,x1,y1 in W_: h=y1-y0; M[max(0,int((y0-3)//C)):int((y1+3+h*.15)//C)+1,max(0,int((x0-4)//C)):int((x1+4)//C)+1]=0
        rows={}  # 가로 띠로 묶음
        act={}
        for y in range(M.shape[0]+1):
            runs=set()
            if y<M.shape[0]:
                x=0
                while x<M.shape[1]:
                    if M[y,x]:
                        e=x
                        while e<M.shape[1] and M[y,e]: e+=1
                        runs.add((x,e)); x=e
                    else: x+=1
            for r in list(act):
                if r not in runs: K.append([r[0]*C,act.pop(r)*C,r[1]*C,y*C])
            for r in runs: act.setdefault(r,y)
    for r in v:
        if r[0]=='W': bx[r[1]]['wipe']=r[2]
    if K:
        i=max(j for j,b in enumerate(bx) if 'wipe' in b and b.get('rect')); bx[i]['wkeep']=K
    e=Image.open(src).convert('RGB'); e.resize((2645,round(e.height*2645/e.width)),Image.LANCZOS).save('/tmp/u.jpg',quality=95)
    im=np.asarray(render('/tmp/u.jpg',copy.deepcopy(bx)).convert('RGB'))[...,::-1]; os.makedirs(f'/tmp/fx/{B}',exist_ok=True); cv2.imwrite(f'/tmp/fx/{B}/{s}-{n:02d}.jpg',im,[1,93])
    raw=open(f).read(); q=[im] ; t=[]
    xs=[r[1:5] for r in v if r[0]in'AKV']; 
    for a in xs:
        w=max(150,a[2]-a[0]+60,(a[3]-a[1]+40)*1.7); h=w/1.7; x0=max(0,min((a[0]+a[2])/2-w/2,800-w)); y0=max(0,min((a[1]+a[3])/2-h/2,450-h)); t=[]
        for z in (o,cv2.imread(f'/home/claude/lv/{B}/{s}-{n:02d}.jpg'),im):
            g=z.shape[1]/800; t.append(cv2.resize(z[int(y0*g):int((y0+h)*g),int(x0*g):int((x0+w)*g)],(330,194),interpolation=cv2.INTER_AREA if w*g>330 else cv2.INTER_CUBIC))
        t=cv2.copyMakeBorder(cv2.hconcat(t),18,2,2,6,cv2.BORDER_CONSTANT,value=(255,255,255)); cv2.putText(t,f'{k} {list(a)}',(4,14),0,.45,(0,0,200),1,cv2.LINE_AA); out.append(t)
    if len(sys.argv)>2:
        ind=re.search(r'\n( +)',raw); json.dump(d,open(f,'w'),ensure_ascii=False,**({'indent':len(ind[1])} if ind else {})); 
        if raw.endswith('\n'): open(f,'a').write('\n')
if len(out)%2: out.append(np.full_like(out[0],255))
for q in range(0,len(out),12): cv2.imwrite(f'/tmp/fx/{B}_{q//12}.jpg',cv2.vconcat([cv2.hconcat(out[j:j+2]) for j in range(q,min(q+12,len(out)),2)]),[1,90])
print(len(out))
