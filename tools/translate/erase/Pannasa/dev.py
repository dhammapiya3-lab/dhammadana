import json,glob,os,sys
from panel import width
IX=json.load(open('/tmp/w/ix.json')); MEAS=json.load(open('/tmp/w/meas.json')); AR=sys.argv[1:]
for f in sorted(glob.glob('base/*.json')):
    s=os.path.basename(f)[:2]; B=json.load(open(f)); K=json.load(open('/home/claude/sb/ko/Pannasa/'+os.path.basename(f)))
    for n,(b,k) in enumerate(zip(B,K),1):
        key=f'{s}-{n}'
        if AR and key not in AR: continue
        for i,x in zip(IX[key],k['boxes']):
            if i is None or not x['ko'].strip(): continue
            r=b['boxes'][i]['rect']; q=x['rect']; L=x['ko'].split('\n'); fs=x['fs']; w=max(width(fs,t) for t in L); h=len(L)*fs*1.25; cx=(q[0]+q[2])/2 if x['align']!='left' else q[0]+3+w/2; cy=(q[1]+q[3])/2
            t=[round(v) for v in (cx-w/2,cy-h/2,cx+w/2,cy+h/2)]; o=[r[0]-t[0],r[1]-t[1],t[2]-r[2],t[3]-r[3]]
            print(key,i,'base',r,'txt',t,'out',[max(0,v) for v in o],'fs',fs,len(L), 'E',[round(v) for v in MEAS.get(f'{key}:{i}',{}).get('E',[])])
