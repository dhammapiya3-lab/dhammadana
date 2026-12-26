# 원본에 있던 영어 낱말 자리를 올라간 그림과 견주어 그대로 남은 획 찾기: python3 ov.py 책
import json,glob,os,re,subprocess,csv,io,sys
os.environ['OMP_THREAD_LIMIT']='1'
import cv2,numpy as np; from multiprocessing import Pool
S='/home/claude/sb/'; B=sys.argv[1]
def go(a):
    sid,n=a; o=cv2.imread(f'/home/claude/rev/{B}/{sid}/{n:02d}.jpg'); l=cv2.imread(f'{B}/{sid[:2]}-{n:02d}.jpg')
    if o is None or l is None: return [f'{sid[:2]}-{n} 못 읽음']
    H=round(o.shape[0]*1600/o.shape[1]); o=cv2.cvtColor(cv2.resize(o,(1600,H),interpolation=cv2.INTER_CUBIC),6); l=cv2.cvtColor(cv2.resize(l,(1600,H),interpolation=cv2.INTER_AREA),6)
    try: src=json.load(open(f'{S}data/ocr/{B}/{sid}.json'))[n-1]
    except Exception: src=''
    voc=set(w for w in re.findall('[a-zā-ṿṁ]+',json.dumps(src,ensure_ascii=False).lower())); r=[]; seen=set(); WB=[]
    for nm,im in(('a',o),('b',255-o)):
        p=f'/tmp/w/o{B}{sid[:2]}{n}{nm}.png'; cv2.imwrite(p,im)
        for t in csv.DictReader(io.StringIO(subprocess.run(['tesseract',p,'-','--psm','11','tsv'],capture_output=True,text=True).stdout),delimiter='\t',quoting=csv.QUOTE_NONE):
            w=re.sub('[^A-Za-zā-ṿ]','',t['text'] or '')
            if not w or not(w.lower() in voc or (float(t['conf'])>85 and len(w)>2)): continue
            x,y,a_,h=(int(t[k]) for k in('left','top','width','height'))
            if h<8 or a_<5 or h>200: continue
            A=o[y:y+h,x:x+a_].astype(np.float32); C=l[y:y+h,x:x+a_].astype(np.float32)
            if float(t['conf'])>40 and (len(w)>1 or w in 'aAI'): WB.append((x,y,a_,h))
            # 글자 획의 대비가 새 그림에 얼마나 남았나(왼·가운데·오른쪽 따로)
            best=0; k=max(1,round(a_/(h*1.2)))
            for q in range(k):
                s,e=q*a_//k,(q+1)*a_//k; u=A[:,s:e]; v=C[:,s:e]; u=u-u.mean(); v=v-v.mean(); su,sv=u.std(),v.std()
                if su<6 or sv<4: continue
                best=max(best,float((u*v).mean()/(su*sv))*min(1,sv/su))
            if best>.6 and (w,x//16,y//16) not in seen: seen.add((w,x//16,y//16)); r.append(f"{sid[:2]}-{n} {w} {int(best*100)} {'V' if w.lower() in voc else '-'} @{x//2},{y//2},{a_//2},{h//2}")
        os.remove(p)
    # 꼬리·점: 낱말 자리에서 원본 획과 똑같이 남은 작은 덩이
    M=np.zeros(o.shape,np.uint8)
    for x,y,a_,h in WB:
        if a_*h<200*1600 and h<120: M[max(0,y-4):y+h+int(h*.35)+4,max(0,x-6):x+a_+10]=1
    bg=cv2.medianBlur(o,41); ink=(cv2.absdiff(o,bg)>38); keep=ink&(cv2.absdiff(o,l)<16)
    gone=cv2.boxFilter(((cv2.absdiff(o,l)>38)&ink&(M>0)).astype(np.float32),-1,(81,41),normalize=False)
    N,L,st,ce=cv2.connectedComponentsWithStats(cv2.dilate((keep&(M>0)).astype(np.uint8),np.ones((3,3),np.uint8)))
    full=cv2.connectedComponentsWithStats(keep.astype(np.uint8))
    for k in range(1,N):
        x,y,a_,h,ar=st[k]
        if ar<22 or a_>90 or h>70: continue
        cx,cy=int(ce[k][0]),int(ce[k][1])
        if gone[cy,cx]<120: continue
        ids=np.unique(full[1][y:y+h,x:x+a_][(L[y:y+h,x:x+a_]==k)&(full[1][y:y+h,x:x+a_]>0)])
        if len(ids)==0 or full[2][ids,4].max()>900: continue   # 큰 그림 선의 일부
        area=int(full[2][ids,4].sum())
        if area<10: continue
        r.append(f"{sid[:2]}-{n} ~t{area} 0 T @{x//2},{y//2},{max(1,a_//2)},{max(1,h//2)}")
    return r
if __name__=='__main__':
    ST=[os.path.basename(f)[:-5] for f in sorted(glob.glob(f'{S}ko/{B}/*.json'))]
    J=[(s,n) for s in ST for n in range(1,len(json.load(open(f'{S}ko/{B}/{s}.json')))+1)]
    with Pool(os.cpu_count()) as P:
        for r in P.imap(go,J,chunksize=2):
            for x in r: print(x,flush=True)
    print('끝',len(J),flush=True)
