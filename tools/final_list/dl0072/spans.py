import json,re,difflib,collections
ST=[('c1b0e1a','음역'),('ab27fb8','반떼 교정'),('b4d3ee3','같은 꼴 통일'),('6aac92f','문장부호')]
def pages(b):
    ms=list(re.finditer(r'^===\s*(.*?)\s*===\s*$',b,flags=re.M)); out=[]
    for i,m in enumerate(ms):
        e=ms[i+1].start() if i+1<len(ms) else len(b); out.append((m.group(1),b[m.end():e]))
    return out
B=pages(json.load(open('/tmp/d72fin/55172d9.json'))['body'])
F=pages(json.load(open('content/texts/DL-0072.json'))['body'])
assert [x[0] for x in B]==[x[0] for x in F]
STG=[(lab,pages(json.load(open(f'/tmp/d72fin/{c}.json'))['body'])) for c,lab in ST]
rows=[]
for pi,((pn,a),(_,b)) in enumerate(zip(B,F)):
    if a==b: continue
    sm=difflib.SequenceMatcher(None,a,b,autojunk=False); ops=[o for o in sm.get_opcodes() if o[0]!='equal']
    W=lambda t,i:(len(re.search(r'[^\s]*$',t[:i]).group(0)))
    spans=[]
    for t,i1,i2,j1,j2 in ops:
        i1-=W(a,i1); j1-=W(b,j1)
        i2+=len(re.match(r'[^\s]*',a[i2:]).group(0)); j2+=len(re.match(r'[^\s]*',b[j2:]).group(0))
        if spans and i1-spans[-1][1]<=2 and j1-spans[-1][3]<=2: spans[-1]=[spans[-1][0],max(i2,spans[-1][1]),spans[-1][2],max(j2,spans[-1][3])]
        else: spans.append([i1,i2,j1,j2])
    for i1,i2,j1,j2 in spans:
        bef,aft=a[i1:i2],b[j1:j2]
        if bef==aft: continue
        key=b[max(0,j1-15):j1]+aft+b[j2:j2+15]; src='?'
        for lab,P in STG:
            if key in P[pi][1]: src=lab; break
        rows.append(dict(page=pn or '(쪽 이름 없음)',pi=pi,pos=i1,before=bef,after=aft,src=src))
json.dump(rows,open('/tmp/d72fin/rows.json','w'),ensure_ascii=False,indent=0)
print(len(rows),collections.Counter(x['src'] for x in rows))
for k,x in enumerate(rows): print(k,x['page'],x['src'],'|',x['before'].replace('\n','⏎'),'→',x['after'].replace('\n','⏎'))
