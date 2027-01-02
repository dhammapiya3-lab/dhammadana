"""ocrbox.py 결과(fl5.json)를 글줄로 다듬어 fl3.json 에 합침: 낱말 높이를 줄에 맞추고, 획으로 찾은 것(fl3_old + fl4)은 겹치지 않는 것만 남김"""
import json,glob,os,sys,re,numpy as np
sys.argv=['x']; exec(open('panel.py').read().split("if __name__=='__main__':")[0])
F5=json.load(open('/tmp/w/fl5.json')); F3=json.load(open('/tmp/w/fl4.json')); O={}; N=M=0
for f in sorted(glob.glob('base/*.json')):
    sid=os.path.basename(f)[:-5]
    for n,p in enumerate(json.load(open(f)),1):
        k=f'{sid[:2]}-{n}'; vv=sorted(v for v in vocab(sid,n) if len(v)>3 and v not in('images','original','boxes','bbox','shape','conf','seed','loose','size')); voc=vocab(sid,n); W=[]
        for q in F5.get(k,[]):
            if not any(abs(q[0]-r[0])+abs(q[2]-r[2])<6 and abs(q[1]-r[1])<9 and abs(q[3]-r[3])<9 for r in W): W.append(q)
        L=[]
        for q in sorted(W,key=lambda q:-(q[2]-q[0])):   # 긴 낱말부터 줄을 세움
            c=(q[1]+q[3])/2; h=q[3]-q[1]; d=len(re.sub('[^gjpqyQ]','',q[4]))>0
            for l in L:
                lc,lh=np.median([(t[1]+t[3])/2 for t in l]),np.median([t[3]-t[1] for t in l])
                if l[0][5]==q[5] and abs(lc-c)<.5*max(lh,.0) and h<2.2*lh: l.append(q); break
            else: L.append([q])
        A=[]
        for l in L:
            if not any(inv(t[4],voc) for t in l): continue
            wt=[w for t in l for w in [t]*max(1,int((t[2]-t[0])/8))]; m0,m1=np.median([t[1] for t in wt]),np.median([t[3] for t in wt]); y0=max(np.percentile([t[1] for t in wt],20),m0-.22*(m1-m0)); y1=min(np.percentile([t[3] for t in wt],80),m1+.33*(m1-m0))
            for t in l:
                t=list(t); t[1]=max(t[1],y0-2); t[3]=min(max(t[3],t[1]+4),y1+3); A.append([float(x) for x in t[:4]]+[t[4] if inv(t[4],voc) else vv[0] if vv else 'the']); N+=1
        for q in F3.get(k,[]):
            w,h=q[2]-q[0],q[3]-q[1]; cov=sum(max(0,min(q[2],c[2])-max(q[0],c[0]))*max(0,min(q[3],c[3]+2)-max(q[1],c[1]-2)) for c in A if c[4]!='_')
            near=any(c[3]>q[1] and q[3]>c[1] for c in A)
            if cov<.5*w*h and (w>10 or not A): A.append(list(q)); M+=1
        O[k]=A
json.dump(O,open('/tmp/w/fl3.json','w'),ensure_ascii=False); print(N,'획으로만 찾은 것',M)
