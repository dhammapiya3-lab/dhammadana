"""x3.json 의 네모를 ko 에 지우개 상자로 더함(테두리·그늘에 붙은 글자도 네모에서 잘라 지움)"""
import json,glob,os
X=json.load(open('/tmp/w/x3.json'))
for f in glob.glob('/home/claude/sb/ko/Vinaya-Stories/*.json'):
    s=os.path.basename(f)[:2]
    if s in('31','39'): continue
    d=json.load(open(f))
    for n,p in enumerate(d,1):
        p['boxes']=[b for b in p['boxes'] if not b.get('x3')]; q=X.get(f'{s}-{n}')
        dk=any(b.get('dark') for b in p['boxes']) and all(b.get('dark') for b in p['boxes'] if b['ko'].strip())
        if q:
            e={'rect':q[0],'ko':' ','align':'center','em':12,'shape':'box','manual':True,'wipe':q,'wcut':True,'wcore':38,'wthr':18,'x3':1}
            if dk: e['dark']=True
            p['boxes'].insert(0,e)
    json.dump(d,open(f,'w'),ensure_ascii=False,indent=1)
