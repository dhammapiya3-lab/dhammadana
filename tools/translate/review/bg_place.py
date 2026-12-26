import json,os,shutil
b=json.load(open('/home/claude/sb/data/catalog.json'))['books']['Bhante-G']['stories']
seq=[]
for s,v in sorted(b.items()):
    if s.startswith('11-') and not any(x.startswith('10') for x in b): seq+=[('10 Crossing the Ocean to India',i,None) for i in range(1,11)]
    seq+=[(s[:-4],i,x['img']) for i,x in enumerate([x for x in v['items'] if 'img' in x],1)]
assert len(seq)==379
json.dump(seq,open('/home/claude/tr/bg/seq.json','w'))
for n,(s,i,img) in enumerate(seq,1):
    src=f'/home/claude/pdf/raw/i-{n:03d}.jpg'
    d='/home/claude/sb/cache/orig/Bhante-G/'+(img or f'images/10-Crossing-the-Ocean-to-India-{i:02d}-Original.jpg'); os.makedirs(os.path.dirname(d),exist_ok=True); shutil.copy(src,d)
