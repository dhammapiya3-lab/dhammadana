"""over.json 에서 기준을 넘는 상자 → 진짜 영어 글줄 네모 안의 획만 메우는 조각(PL). autopl.json. 고친 쪽 번호를 찍음. python3 autopl.py 기준"""
import json,glob,os,sys,re,numpy as np
O=json.load(open('over.json')); TH=float(sys.argv[1]) if len(sys.argv)>1 else 85
WD=json.load(open('/tmp/w/fl2.json')); W3=json.load(open('/tmp/w/fl3.json')); IX=json.load(open('/tmp/w/ix.json')); F={os.path.basename(f)[:2]:f for f in glob.glob('/home/claude/sb/ko/Pannasa/*.json')}; D={s:json.load(open(f)) for s,f in F.items()}
def voc(s,n,c={}):
    if s not in c: c[s]=json.load(open(glob.glob(f'/home/claude/sb/data/ocr/Pannasa/{s}-*.json')[0]))
    return set(re.findall('[a-zā-ṿṁñ]+',json.dumps(c[s][n-1],ensure_ascii=False).lower()))
def ok(t,V):
    return bool(re.fullmatch(r'[\[(]?[\d,.]{2,}[\])]?',t)) or any(len(z)>1 and z in V for z in re.findall('[a-zā-ṿṁñ]+',t.lower()))
def tl(k,W):
    A=tl_(k,W,WD,1); B=tl_(k,W,W3,0); 
    for b in B:
        if not any(min(a[3],b[3])-max(a[1],b[1])>.3*min(a[3]-a[1],b[3]-b[1]) for a in A): A.append(b)
    o=[]
    for a in A:
        w=[r for r in W if r[1]-3<(a[1]+a[3])/2<r[3]+3]
        if w and not any(c is not a and min(a[3],c[3])-max(a[1],c[1])>.5*(a[3]-a[1]) for c in A): a=[min(a[0],min(r[0] for r in w)),a[1],max(a[2],max(r[2] for r in w)),a[3]]
        o.append(a)
    return o
def tl_(k,W,WD,strict):
    s,n=k.split('-'); V=voc(s,int(n)); ws=[w for w in WD.get(k,[]) if any(r[0]-4<(w[0]+w[2])/2<r[2]+4 and r[1]-4<(w[1]+w[3])/2<r[3]+4 for r in W)]; g=[w for w in ws if ok(w[4],V)] or ([] if strict else ws); L=[]
    for w in sorted(g,key=lambda w:w[1]+w[3]):
        c=(w[1]+w[3])/2; h=w[3]-w[1]
        for l in L:
            if abs(l['c']-c)<.5*max(l['h'],h)*.9: l['w'].append(w); break
        else: L.append(dict(c=c,h=h,w=[w]))
    R=[]
    for l in L:
        q=l['w']; h=float(np.median([w[3]-w[1] for w in q])); c=float(np.median([(w[1]+w[3])/2 for w in q])); x0,x1=min(w[0] for w in q),max(w[2] for w in q); ch=True
        while ch:
            ch=False
            for w in ws:
                if abs((w[1]+w[3])/2-c)<.35*h and .35*h<w[3]-w[1]<1.6*h and (w[0]<x0 or w[2]>x1) and w[0]<x1+1.3*h and w[2]>x0-1.3*h: x0,x1=min(x0,w[0]),max(x1,w[2]); ch=True
        y0,y1=min(c-h*.62,np.percentile([w[1] for w in q],20)-1.5),max(c+h*.62,np.percentile([w[3] for w in q],80)+1.5); R.append([float(round(v,1)) for v in (x0-3.5,y0,x1+3.5,y1)])
    return R
if __name__=='__main__':
    AP=json.load(open('autopl.json')); K=[]
    for q,v in O.items():
        k,i=q.split(':'); i=int(i)
        if v<=TH or q in AP: continue
        s,n=k.split('-'); b=next(b for j,b in zip(IX[k],D[s][int(n)-1]['boxes']) if j==i); W=b.get('wipe') or []
        R=tl(k,W or [b['rect']])
        if R: AP[q]={'R':R,'pol':1 if b.get('dark') else -1}; K.append(k)
    json.dump(AP,open('autopl.json','w')); print(*sorted(set(K)))
