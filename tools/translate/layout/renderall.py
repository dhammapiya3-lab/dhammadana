import sys,json,glob,os
sys.path.insert(0,'/home/claude/sb/pipeline'); from render import render
book=sys.argv[1]; sts=sys.argv[2:]
qa=[];orph=[]
for f in sorted(glob.glob(f'/home/claude/sb/ko/{book}/*.json')):
    st=os.path.basename(f)[:-5]
    if sts and st[:2] not in sts: continue
    os.makedirs(f'/tmp/pv/{st}',exist_ok=True)
    for i,p in enumerate(json.load(open(f)),1):
        im=render(f'/home/claude/rv/{book}/{st}/{i:02d}.jpg',p['boxes']).convert('RGB'); im.save(f'/tmp/pv/{st}/{i:02d}.jpg',quality=90)
        for q in render.qa: qa.append((st[:2],i)+tuple(q))
        for d in render.drawn:
            t=d.get('texts',[])
            if len(t)>=2:
                last=t[-1].strip(); mx=max(len(x) for x in t)
                if (' ' not in last and len(last)<=6) or len(last)<0.3*mx: orph.append((st[:2],i,round(d['size'],1),' / '.join(t)))
print('qa',len(qa)); [print(*q) for q in qa]
print('외톨이',len(orph)); [print(*o) for o in orph]
