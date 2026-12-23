"""영어 줄마다 지울 자리(erase)를 재고, 글 자리(rect)는 영어 덩어리 가운데로. 처음 ko(HEAD)에서 시작"""
import sys,json,glob,os,re,subprocess
sys.path.insert(0,'/home/claude'); from conv2 import *
import cv2,numpy as np
from PIL import ImageDraw
import render as R
def lines_of(img,rect,ws):
    g=cv2.cvtColor(cv2.resize(cv2.imread(F+os.path.basename(img)),(1600,900),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY)
    ws=sorted(ws,key=lambda q:(q[1]+q[3])/2); L=[]
    for q in ws:  # 줄로 묶기
        c=(q[1]+q[3])/2
        for l in L:
            if abs(l['c']-c)<0.45*max(l['h'],q[3]-q[1]): l['w'].append(q); l['c']=np.mean([(a[1]+a[3])/2 for a in l['w']]); l['h']=np.median([a[3]-a[1] for a in l['w']]); break
        else: L.append(dict(c=c,h=q[3]-q[1],w=[q]))
    out=[]
    for l in L:
        x0,y0,x1,y1=min(a[0] for a in l['w']),l['c']-l['h']*.75,max(a[2] for a in l['w']),l['c']+l['h']*.8
        y0=min(y0,min(a[1] for a in l['w'])-1); y1=max(y1,max(a[3] for a in l['w'])+1)
        X0,X1=max(0,int(rect[0]*2-40)),min(1600,int(rect[2]*2+40)); Y0,Y1=max(0,int(y0*2)),min(900,int(y1*2))
        reg=g[Y0:Y1,X0:X1]; core=g[Y0:Y1,int(x0*2):int(x1*2)]; bg=np.median(core); dark=bg<110
        m=((reg>bg+50) if dark else (reg<bg-50)).astype(np.uint8)
        n,_,st,_=cv2.connectedComponentsWithStats(m,8); lh=(Y1-Y0)
        cs=[(s[0]+X0,s[0]+s[2]+X0) for s in st[1:] if s[4]>=6 and s[2]<lh*2.2 and s[3]>=3 and s[3]<lh*0.98]
        a0,a1=x0*2,x1*2; gap=l['h']*2*0.75; ch=True   # 낱말 사이 간격 안에 있는 글자 조각을 잇따라 붙임
        while ch:
            ch=False
            for u,v in cs:
                if u<a0 and v>a0-gap: a0=u; ch=True
                if v>a1 and u<a1+gap: a1=v; ch=True
        out.append([max(0,a0/2-3),max(0,y0-1),min(800,a1/2+3),min(450,y1+1),l['h']])
    return sorted(out,key=lambda r:r[1])
def crop_words(a):
    img,r=a; k=2645/800; im=Image.open(F+os.path.basename(img)).convert('L'); m=10
    x0,y0,x1,y1=[int(max(0,v)*k) for v in (r[0]-m,r[1]-m,r[2]+m,r[3]+m)]; x1=min(x1,2645); y1=min(y1,1488)
    c='/tmp/w/'+os.path.basename(img)+'_'+'_'.join(map(str,r))+'.json'
    if os.path.exists(c): return json.load(open(c))
    p=c[:-5]+'.png'; im.crop((x0,y0,x1,y1)).save(p); R_=[]
    for psm in ('6','11'):
        t=subprocess.run(['tesseract',p,'-','--psm',psm,'tsv'],capture_output=True,text=True).stdout
        for q in csv.DictReader(io.StringIO(t),delimiter='\t',quoting=csv.QUOTE_NONE):
            t_=re.sub('[^A-Za-zā-ṿ]','',q['text'] or '')
            if not t_: continue
            x,y,w,h=[int(q[z])/k for z in('left','top','width','height')]
            if 5<h<48 and w<330 and ((float(q['conf'])>70 and len(t_)>=3) or (float(q['conf'])>85 and len(t_)==2)): R_.append([x+x0/k,y+y0/k,x+w+x0/k,y+h+y0/k,q['text']])
    json.dump(R_,open(c,'w')); return R_
if __name__=='__main__':
    only=sys.argv[1:]; dr=ImageDraw.Draw(Image.new('RGB',(8,8))); rep=[]
    subprocess.run(['git','-C',SB,'checkout','-q',f'ko/{B}'],check=True)
    A=[(p['img'],b['rect']) for f in sorted(glob.glob(f'{SB}/ko/{B}/*.json')) for p in json.load(open(f)) for b in p['boxes'] if b.get('cover')]
    with ThreadPoolExecutor(2) as ex: CW={(a[0],tuple(a[1])):v for a,v in zip(A,ex.map(crop_words,A))}
    for f in sorted(glob.glob(f'{SB}/ko/{B}/*.json')):
        sid=os.path.basename(f)[:-5]; D=json.load(open(f)); oc=json.load(open(f'{SB}/data/ocr/{B}/{sid}.json'))
        for n,p in enumerate(D,1):
            voc=set(re.findall('[a-zā-ṿ]+',json.dumps(oc[n-1],ensure_ascii=False).lower()))
            w=[q for q in words(p['img']) if any(len(t)>=3 and t in voc for t in re.findall('[a-zā-ṿ]+',q[4].lower())) and q[3]-q[1]<48]
            for b_ in p['boxes']:
                if b_.get('cover'): w+=CW[(p['img'],tuple(b_['rect']))]
            src=f'{RV}/{B}/{sid}/{n:02d}.jpg'; R.render(src,copy.deepcopy(p['boxes'])); d0=R.render.drawn
            G=[[] for _ in p['boxes']]
            for q in w:
                best=(0,None)
                for i,b in enumerate(p['boxes']):
                    r=b['rect']; ov=max(0,min(q[2],r[2]+3)-max(q[0],r[0]-3))*max(0,min(q[3],r[3]+12)-max(q[1],r[1]-12))
                    if ov>best[0]: best=(ov,i)
                if best[1] is not None: G[best[1]].append(q)
            for i,b in enumerate(p['boxes']):
                k=f'{sid[:2]}-{n:02d} {i}'
                if not b.get('cover'): rep.append(f'건너뜀 {k}'); continue
                if not G[i]:
                    b.update(cover=None,whole=True,thr=60,grow=3,nobig=True); rep.append(f'영어못찾음 {k} {b["rect"]} {b["ko"][:20]!r}'); continue
                L=lines_of(p['img'],b['rect'],G[i]); E=[min(l[0] for l in L)+3,min(l[1] for l in L)+2,max(l[2] for l in L)-3,max(l[3] for l in L)-2]
                size=d0[i]['size']; tw=d0[i]['tw']; th=size*1.25*len(d0[i]['texts']); need=(tw+9,th+8)
                w0,h0=E[2]-E[0],E[3]-E[1]; cx,cy=(E[0]+E[2])/2,(E[1]+E[3])/2
                nw,nh=max(w0,need[0]),max(h0,need[1])
                if b.get('align')=='left': r=[E[0]-4,cy-nh/2,E[0]-4+nw,cy+nh/2]
                else: r=[cx-nw/2,cy-nh/2,cx+nw/2,cy+nh/2]
                r=[int(max(1,r[0])),int(max(1,r[1])),int(min(799,r[2]+1)),int(min(449,r[3]+1))]
                if nw-w0>10 or nh-h0>14: rep.append(f'넘을수 {k} 폭+{nw-w0:.0f} 높이+{nh-h0:.0f} 크기{size:.1f} {b["ko"][:16]!r}')
                b['rect']=r; b['erase']=[[int(l[0]),int(l[1]),int(l[2]+1),int(l[3]+1)] for l in L]
                b.pop('ellipse',None); b.pop('nobig',None); b.update(cover=None,whole=True,thr=60,grow=3)
        json.dump(D,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print('\n'.join(rep))
