import re,json,glob
oc={f.split('/')[-1][:2]:json.load(open(f)) for f in glob.glob('/home/claude/sb/data/ocr/Vinaya-Stories/*.json')}; S=set()
for l in open('/tmp/w/resid.txt'):
    k,rest=l.split(' ',1); m=re.match(r'(.*) ([\d.]+) (\[.*\])$',rest); w,v,r=m[1],float(m[2]),m[3]; s,n=k.split('-')
    voc=set(re.findall(r"[a-zā-ṿ]+",json.dumps(oc[s][int(n)-1],ensure_ascii=False).lower())); q=re.sub('[^A-Za-zā-ṿ]','',w).lower()
    if v>.55 and q in voc: S.add((k,w,v,r))
for x in sorted(S): print(*x)
