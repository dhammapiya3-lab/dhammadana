import json,collections
D=collections.defaultdict(dict)
for r in json.load(open('/tmp/cen.json')):
    o,sz,up,dn=r['off'],r['sz'],r['up'],r['dn']
    if o is not None and o<=0.7: continue
    d=min(o,0.35*r['bsz']) if o is not None and o<=12.5 else 0.17*r['bsz']
    if up is not None: d=min(d,max(0,up-4))
    d=round(d,1)
    if d<0.6: continue
    for i,j in r['items']: D[r['k']][(i,j)]=d
tot=0
for k,m in D.items():
    s,n=k.split('/'); f=f'ko/Mahasi/{s}.json'; J=json.load(open(f)); bs=J[int(n)-1]['boxes']
    for (i,j),d in m.items():
        p=bs[i]['parts'][j] if j>=0 else bs[i]
        assert j>=0 or 'wipe' in bs[i],(k,i)
        p['rect']=[p['rect'][0],round(p['rect'][1]-d,1),p['rect'][2],round(p['rect'][3]-d,1)]; tot+=1
    open(f,'w').write(json.dumps(J,ensure_ascii=False,indent=1))
print(len(D),'쪽',tot,'글')
