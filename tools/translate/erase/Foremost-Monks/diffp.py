import json,glob,os,sys
a,b=sys.argv[1:3]; R=[]
for f in sorted(glob.glob(f'snap/{a}/*.json')):
    x,y=json.load(open(f)),json.load(open(f.replace(f'snap/{a}',f'snap/{b}')))
    for n,(p,q) in enumerate(zip(x,y),1):
        g=lambda p:[(c['ko'],c.get('fs'),[round(v/4) for v in c['rect']]) for c in p['boxes'] if c['ko'].strip()]
        w=lambda p:[c.get('wipe') for c in p['boxes']]
        if len(g(p))!=len(g(q)) or any(u[0]!=v[0] or u[1]!=v[1] or max(abs(s-t) for s,t in zip(u[2],v[2]))>1 for u,v in zip(g(p),g(q))) or (w(p)!=w(q) and len(sys.argv)>3): R.append(f'{os.path.basename(f)[:2]}-{n}')
print(' '.join(R))
