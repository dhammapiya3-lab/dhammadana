"""python3 info2.py 편-쪽 … → 상자 번호·자리·크기·글·영어 자리 / 인자 'small 14' → 작은 글 목록"""
import json,glob,os,sys
ix=json.load(open('/tmp/w/ix.json')); D={os.path.basename(f)[:2]:json.load(open(f)) for f in glob.glob('/home/claude/sb/ko/Pannasa/*.json')}
if sys.argv[1]=='small':
    t=float(sys.argv[2]); o={}
    for s in sorted(D):
        for n,p in enumerate(D[s],1):
            z=[f"{i}:{b['fs']}" for i,b in zip(ix[f'{s}-{n}'],p['boxes']) if i is not None and b.get('fs',16)<t and b['ko'].strip()]
            if z: o[f'{s}-{n}']=z
    print(len(o)); print(' | '.join(k+' '+' '.join(v) for k,v in o.items())); sys.exit()
M=json.load(open('/tmp/w/meas.json'))
for k in sys.argv[1:]:
    s,n=k.split('-'); p=D[s][int(n)-1]; print('##',k)
    for i,b in zip(ix[k],p['boxes']):
        if b['ko'].strip(): m=M.get(f'{k}:{i}') or {}; w=b.get('wipe') or [[0]*4]; print(i,[round(v) for v in b['rect']],b.get('fs'),b['align'][0],'D' if b.get('dark') else '',b['ko'].replace('\n','/'),'| E',[round(min(q[0] for q in w)),round(min(q[1] for q in w)),round(max(q[2] for q in w)),round(max(q[3] for q in w))],'P',[round(v) for v in m.get('P',[])])
