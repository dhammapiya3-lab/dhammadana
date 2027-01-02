"""python3 p1.py 편-쪽 … → 그 쪽만 panel 을 다시 돌려 ko 에 넣고 그림(drawb)까지. meas 는 있는 것을 씀"""
import sys,json,glob,os,subprocess
import panel as P
K=sys.argv[1:]; D={}; w=json.load(open('/tmp/w/ix.json'))
for k in K:
    s,n=k.split('-'); n=int(n); sid=os.path.basename(glob.glob(f'base/{s}-*.json')[0])[:-5]
    r=P.one((sid,n,json.load(open(f'base/{sid}.json'))[n-1])); f=f'{P.SB}/ko/{P.B}/{sid}.json'
    d=D.setdefault(f,json.load(open(f))); d[n-1]={'img':r[2],'boxes':[x[0] for x in r[3]]}; w[k]=r[4]
    for i,b in zip(r[4],d[n-1]['boxes']):
        if i is not None: print(k,i,b['rect'],b.get('fs'),b['ko'].replace('\n','/'))
for f,d in D.items(): json.dump(d,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=1,default=float)
json.dump(w,open('/tmp/w/ix.json','w'))
if K: subprocess.run(['python3','drawb.py',*K])
