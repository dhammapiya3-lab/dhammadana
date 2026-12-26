"""글 없이 지운 그림(/tmp/cl, resid.py 가 만듦)에 남은 영어: ① 글자 인식 + 그 쪽 영어 낱말표 ② 글줄 높이에 남은 글자 크기의 같은 색 조각 → /tmp/w/left.json, /tmp/left_N.jpg"""
import json,glob,os,re,csv,io,subprocess,sys,cv2,numpy as np
from multiprocessing import Pool
os.environ['OMP_THREAD_LIMIT']='1'; av=sys.argv[1:]; sys.argv=['x']; exec(open('panel.py').read().split("if __name__=='__main__':")[0])
def go(a):
    sid,n,p=a; k=f'{sid[:2]}-{n}'; c=cv2.imread(f'/tmp/cl/{sid}/{n:02d}.jpg'); o=cv2.imread(f'{BIG}/{sid}/{n:02d}.jpg'); c=cv2.resize(c,(o.shape[1],o.shape[0])); voc=vocab(sid,n); out=[]
    same=np.abs(o.astype(int)-c).max(2)<24
    for inv in (0,1):
        f=f'/tmp/w/l{k}.png'; g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY); cv2.imwrite(f,255-g if inv else g)
        for r in csv.DictReader(io.StringIO(subprocess.run(['tesseract',f,'-','--psm','11','tsv'],capture_output=True,text=True).stdout),delimiter='\t',quoting=csv.QUOTE_NONE):
            w=re.sub('[^A-Za-zā-ṿ]','',r['text'] or ''); x,y,W_,h=[int(r[q])/2 for q in('left','top','width','height')]
            if 5<h<45 and (len(w)>=3 and (w.lower() in voc or float(r['conf'])>85) and float(r['conf'])>30 or len(w)==2 and w.lower() in voc and float(r['conf'])>75): out.append(('낱말',k,r['text'],[x,y,x+W_,y+h]))
    # 낱글자: 영어 줄 높이에서 옆으로 170px 안, 원본 그대로인 글자색 조각
    im=cv2.resize(o,(800,o.shape[0]//2),interpolation=cv2.INTER_AREA); lab=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int); sm=cv2.resize(same.astype(np.uint8),(800,o.shape[0]//2),interpolation=cv2.INTER_AREA)
    ws=linesv([w for w in WD[k] if w[3]-w[1]<40],voc)
    for l in lines(ws):
        y0,y1=max(0,int(l[1])),int(l[3]); px=lab[y0:y1,max(0,int(l[0])):int(l[2])].reshape(-1,3)
        if len(px)<50: continue
        bg=np.median(px,0); d=np.abs(px[:,0]-bg[0])
        if not (d>40).any(): continue
        ink=np.median(px[d>max(40,np.percentile(d,97)*.75)],0); x0,x1=max(0,int(l[0])-170),min(800,int(l[2])+170); s=lab[y0:y1,x0:x1]; m=((np.abs(s-ink).sum(2)<48)&(sm[y0:y1,x0:x1]>0)).astype(np.uint8); H=y1-y0
        q,_,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((2,3),np.uint8)))
        for x,y,w,h,A in st[1:]:
            if .3*H<h<=H and 2<w<2.2*H and y>0 and y+h<H and A>14:
                e=s[max(0,y-1):y+h+1,max(0,x-4):x+w+4]; ed=np.concatenate([e[:,:2].reshape(-1,3),e[:,-2:].reshape(-1,3)])
                if (np.abs(ed-ink).sum(1)>70).mean()>.85: out.append(('조각',k,'',[x0+x,y0+y,x0+x+w,y0+y+h]))
    return out
if __name__=='__main__':
    J=[(os.path.basename(f)[:-5],n,p) for f in sorted(set(glob.glob(f'{SB}/ko/{B}/*.json'))-set(glob.glob(f'{SB}/ko/{B}/3[19]*.json'))) for n,p in enumerate(json.load(open(f)),1)]
    if av: J=[j for j in J if f'{j[0][:2]}-{j[1]}' in av]
    with Pool(2) as P: R=[x for r in P.imap(go,J,chunksize=3) for x in r]
    S={}
    for t,k,w,r in R:
        z=S.setdefault(k,[])
        for q in z:
            if q[2][0]<r[2]+14 and r[0]<q[2][2]+14 and q[2][1]<r[3] and r[1]<q[2][3]: q[2]=[min(q[2][0],r[0]),min(q[2][1],r[1]),max(q[2][2],r[2]),max(q[2][3],r[3])]; q[1]+=' '+w; q[0]=t if t=='낱말' else q[0]; break
        else: z.append([t,w,[float(v) for v in r]])
    L=[(k,*q) for k,z in S.items() for q in z]; json.dump(L,open('/tmp/w/left.json','w'),ensure_ascii=False,default=float)
    print(len(L)); C=[]
    for i,(k,t,w,r) in enumerate(L):
        f=glob.glob(f'/tmp/cl/{k[:2]}-*/{int(k[3:]):02d}.jpg')[0]; c=cv2.imread(f); cx,cy=r[0]+r[2],r[1]+r[3]; x,y=int(max(0,cx-110)),int(max(0,cy-34)); q=c[y:y+68,x:x+220]; q=cv2.copyMakeBorder(q,0,68-q.shape[0],0,220-q.shape[1],cv2.BORDER_CONSTANT); q=cv2.copyMakeBorder(q,13,2,0,2,cv2.BORDER_CONSTANT,value=(255,255,255)); cv2.putText(q,f'{i} {k} {int(r[0])},{int(r[1])}',(1,10),0,.38,(0,0,255) if t=='낱말' else (200,0,0),1); C.append(q)
    for p in range(0,len(C),161):
        c=C[p:p+161]; c+=[np.full_like(C[0],255)]*(-len(c)%7); cv2.imwrite(f'/tmp/left_{p//161}.jpg',np.vstack([np.hstack(c[j:j+7]) for j in range(0,len(c),7)]),[1,85])
