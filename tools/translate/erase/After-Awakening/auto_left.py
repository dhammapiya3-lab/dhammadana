"""덮개 없이 지운 뒤(기본 방식) 영어 글자색 그대로 남은 획을 찾아, 그 자리만 작은 네모(…,1)로 더 지움. 테두리·그림은 글자색과 달라 안 잡힘. 결과 /tmp/base2"""
import sys,json,glob,os,copy
sys.path.insert(0,'/home/claude/sb/pipeline'); from render import render
import cv2,numpy as np
from multiprocessing import Pool
B='After-Awakening'; F=f'/home/claude/pw/cache/orig/{B}/images/'
def go(a):
    sid,n,p=a; o=cv2.resize(cv2.imread(F+os.path.basename(p['img'])),(1600,900),interpolation=cv2.INTER_AREA); cnt=0
    for it in range(3):
        c=cv2.cvtColor(np.asarray(render(F+os.path.basename(p['img']),[dict(b,ko=' ') for b in copy.deepcopy(p['boxes'])]).convert('RGB').resize((1600,900))),cv2.COLOR_RGB2BGR); add=0
        for b in p['boxes']:
            L=[e for e in b.get('erase',[]) if len(e)<5]
            if not L: continue
            x0,y0,x1,y1=[int(v*2) for v in (min(e[0] for e in L),min(e[1] for e in L),max(e[2] for e in L),max(e[3] for e in L))]
            ch=np.abs(o[y0:y1,x0:x1].astype(int)-c[y0:y1,x0:x1]).max(2)>60
            if ch.sum()<30: continue
            q=o[y0:y1,x0:x1][ch]; g=q.mean(1); dk=np.median(c[y0:y1,x0:x1])>np.median(g); ink=np.median(q[g<=np.percentile(g,40)] if dk else q[g>=np.percentile(g,60)],0)
            for e in L:
                h=(e[3]-e[1])*2; m=int(1.3*h); X0,X1=max(0,int(e[0]*2-0.35*h)),min(1600,int(e[2]*2+0.35*h)); Y0,Y1=max(0,int(e[1]*2)-1),min(900,int(e[3]*2)+4)
                A0,A1,B0,B1=max(0,X0-m),min(1600,X1+m),max(0,Y0-m),min(900,Y1+m)
                d=c[B0:B1,A0:A1].astype(int); bg=np.median(c[Y0:Y1,X0:X1].reshape(-1,3),axis=0).mean()
                M=((np.abs(d-ink).max(2)<48)&(np.abs(d.mean(2)-bg)>55)).astype(np.uint8)
                k,l,s,_=cv2.connectedComponentsWithStats(M,8); ins=np.bincount(l[Y0-B0:Y1-B0,X0-A0:X1-A0].ravel(),minlength=k)
                for z in range(1,k):
                    x,y,w,H,A=s[z]
                    if A<10 or ins[z]<0.93*A or H>1.05*h or w>7*h or (w>1.2*h and H<0.35*h): continue
                    x+=A0; y+=B0
                    b['erase'].append([round(x/2-1.2,1),round(y/2-1.2,1),round((x+w)/2+1.2,1),round((y+H)/2+1.2,1),1]); add+=1
        cnt+=add
        if not add: break
    return sid,n,p,cnt
if __name__=='__main__':
    os.makedirs('/tmp/base2',exist_ok=True); D={}; J=[]
    for f in sorted(glob.glob('/tmp/base/*.json')):
        sid=os.path.basename(f)[:-5]; D[sid]=json.load(open(f)); J+=[(sid,n,p) for n,p in enumerate(D[sid],1)]
    with Pool(2) as P: R=P.map(go,J,chunksize=3)
    for sid,n,p,c in R:
        D[sid][n-1]=p
        if c: print(f'{sid[:2]}-{n}:{c}',end=' ')
    for s in D: json.dump(D[s],open(f'/tmp/base2/{s}.json','w'),ensure_ascii=False)
