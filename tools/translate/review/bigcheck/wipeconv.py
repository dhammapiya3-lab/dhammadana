"""ko/Mahasi 01~15: 상자마다 지우던 것을 쪽마다 wipe 한 번으로. wipeconv.py opt.json → ko 를 바로 고침"""
import json,glob,os,sys
opt=json.load(open('/tmp/wopt.json')) if os.path.exists('/tmp/wopt.json') else {}
tot=0
for f in sorted(glob.glob('/home/claude/sb/ko/Mahasi/*.json'))[:15]:
    s=os.path.basename(f)[:-5]; J=json.load(open(f))
    for n,p in enumerate(J,1):
        k=f'{s}/{n:02d}'; o=opt.get(k,{})
        if o.get('skip') or any('wipe' in b for b in p['boxes']): continue
        pre={};txt=[];pad=o.get('pad',4)
        if k=='15-Sri-Lanka/09': p['boxes']=[b for b in p['boxes'] if not (b.get('cover') and not b['ko'].strip())]
        for i,b in enumerate(p['boxes']):
            if b.get('cover') or i in o.get('keepbox',[]): txt.append(b); continue
            if i in o.get('textonly',[]):
                for pt in b.get('parts') or []:
                    if pt['ko'].strip(): txt.append(dict(wipe=[],rect=pt['rect'],ko=pt['ko'],align=pt.get('align','center'),em=b.get('em'),dark=b.get('dark',False),shape='box',manual=True))
                continue
            d=bool(b.get('dark',False)); r=b['rect']
            pre.setdefault(d,[]).append([max(0,r[0]-pad),max(0,r[1]-pad),min(800,r[2]+pad),min(450,r[3]+pad)])
            for pt in b.get('parts') or [dict(rect=b['rect'],ko=b['ko'],align=b.get('align','center'))]:
                if pt['ko'].strip():
                    txt.append(dict(wipe=[],rect=pt['rect'],ko=pt['ko'],align=pt.get('align','center'),em=b.get('em'),dark=b.get('dark',False),shape='box',manual=True))
        p['boxes']=[]
        for d,rs in pre.items():
            rs=o.get('rects',{}).get(str(int(d)),rs)+o.get('add',{}).get(str(int(d)),[])
            p['boxes'].append(dict(wipe=rs,rect=[min(r[0] for r in rs),min(r[1] for r in rs),max(r[2] for r in rs),max(r[3] for r in rs)],ko=' ',dark=d,shape='box',align='center',manual=True,**o.get('w',{})))
        p['boxes']=o.get('patch',[])+[dict(x,rect=[min(r[0] for r in x['wipe']),min(r[1] for r in x['wipe']),max(r[2] for r in x['wipe']),max(r[3] for r in x['wipe'])],ko=' ',shape='box',align='center',manual=True) for x in o.get('sep',[])]+[x for x in p['boxes'] if x['wipe']]+[x for x in txt if x['ko'].strip() or not o.get('dropblank')]; tot+=1
    open(f,'w').write(json.dumps(J,ensure_ascii=False,indent=1))
print(tot)
