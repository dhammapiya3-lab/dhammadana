import json,re,bisect
import align,sil
from align import *
SK={}
MAN={(38,0):10.0,(87,0):3563.6,(89,2):3746.2,(36,0):None,(36,1):None,(37,0):None}
WD={(89,3):('지금',3748.5),(53,2):('부르는',1174),(55,1):('경행할때도',1299),(60,1):('지금처럼',1668),(61,1):('예를',1721),(62,1):('열의',1804.5),(63,3):('17.',1915),(63,4):('마음에도',1922),(54,1):('수행자는',1240),(48,3):('주',784)}
def make(x,lo,hi):
    align.silences=lambda _:[]
    orig=x
    import shutil
    paras,A,own,B,T,o,_,W=run(x+'2',lo,hi)
    S,_=sil.silences(x)
    print('=====',x,'일치',round(sum(1 for i in range(len(A)) if o[i]>=0 and A[i]==B[o[i]])/len(A),3))
    out=[];skip=[];rows=[]
    for k,(p,s,t) in enumerate(paras):
        idx=[i for i in range(len(A)) if own[i]==k]
        good=[i for i in idx if o[i]>=0 and A[i]==B[o[i]]];r=len(good)/max(1,len(idx))
        head=t.startswith('## ')
        if (p,s)in MAN:
            raw=MAN[(p,s)]
            if raw is None: skip.append((p,s,t));continue
        else:
            if r<.2: skip.append((p,s,t));continue
            f=next(i for i in idx if o[i]>=0);n=0
            # 첫머리 글자가 띄엄띄엄 맞으면 3글자 이어 맞는 첫 자리에서 거꾸로 셈
            for i in idx[:-2]:
                if all(o[i+d]>=0 and A[i+d]==B[o[i+d]] for d in range(3)) and o[i+2]-o[i]==2: f=i;break
            raw=T[max(0,o[f]-(f-idx[0]))][0] if f-idx[0]<=12 else T[o[next(i for i in idx if o[i]>=0)]][0]
        if head and x=='b' and (p,s) not in MAN:
            c=[(e,e-b) for b,e in S if raw-3.6<=e<=raw+.4 and e-b>=.8] or [(e,e-b) for b,e in S if raw-1<=e<=raw+.4];st=min(c)[0] if c else raw
        else:
            c=[(abs(e-raw)-min(e-b,1)*.25,e) for b,e in S if raw-.8<=e<=raw+1.1];st=min(c)[1] if c else raw
        if x=='b' and (p,s) in WD:
            w0,tt=WD[(p,s)];h=[w[0] for l in open('b2.jsonl') for w in json.loads(l)['w'] if w[2].strip().startswith(w0) and tt<=w[0]<tt+8]
            raw=h[0];c=[(abs(e-raw),e) for b,e in S if raw-.6<=e<=raw+1.2];st=min(c)[1] if c else raw
        out.append([round(max(0,st-.15),2),p,s]);rows.append((r,t,raw))
    W=[w for l in open(x+'2.jsonl') for w in json.loads(l)['w']]
    bad=[i for i in range(1,len(out)) if out[i][0]<=out[i-1][0]]
    print('문단',len(paras),'자리',len(out),'순서 어긋남',[(out[i-1],out[i]) for i in bad]);print('읽지 않은 문단');[print('  ',labels[p-1],s,t[:80].replace('\n','/')) for p,s,t in skip]
    print('-- 시작 자리 표')
    for (st,p,s),(r,t,raw) in zip(out,rows):
        i=bisect.bisect_left([w[0]+w[1] for w in W],2*(st+.12))
        print(f"{labels[p-1]}:{s}\t{st}\t{re.sub(r'[*]|\([^)가-힣]*\)','',t)[:22]!r}\t| {''.join(w[2] for w in W[max(0,i-2):i])} ▶{''.join(w[2] for w in W[i:i+6])}")
    return out
if __name__=='__main__':
    r={'a':make('a',1,34),'b':make('b',35,92)};json.dump(r,open('sync.json','w'))
