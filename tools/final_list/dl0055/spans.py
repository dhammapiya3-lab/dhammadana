import json,re,difflib,collections
ST=[('ee2c825','1회차'),('71599f7','1회차'),('a6678f4','2회차 앞선 결정'),('83a6c22','2회차 앞선 결정'),('24bf442','2회차 쪽마다 읽기 ‘가’'),('d75b00e','2회차 쪽마다 읽기 ‘나’'),('3efd0aa','2회차 쪽마다 읽기 ‘나’'),('cb5033f','2회차 표기 통일 (Mahā- 이름)'),('6c16efe','2회차 표기 통일 (음역 뒤 로마자 괄호 없이)'),('8573bbe','원서 대조 뒤 결정'),('830d6b5','원서 대조 뒤 결정')]
def pages(b):
    ms=list(re.finditer(r'^===\s*(.*?)\s*===\s*$',b,flags=re.M)); out=[]
    for i,m in enumerate(ms):
        e=ms[i+1].start() if i+1<len(ms) else len(b); out.append((m.group(1),b[m.end():e]))
    return out
B=pages(json.load(open('/tmp/d55fin/ef2c1cc.json'))['body'])
F=pages(json.load(open('content/texts/DL-0055.json'))['body'])
assert [x[0] for x in B]==[x[0] for x in F]
STG=[(lab,pages(json.load(open(f'/tmp/d55fin/{c}.json'))['body'])) for c,lab in ST]
pl=lambda x:re.sub(r'(?m)^(\^\^|::|>>|## |\+\+ |%% |\|\| )','',re.sub(r'\*\*|°°|@@|§§',' ',x)).replace('\n','⏎')
rows=[]
for pi,((pn,a),(_,b)) in enumerate(zip(B,F)):
    if a==b: continue
    sm=difflib.SequenceMatcher(None,a,b,autojunk=False); ops=[o for o in sm.get_opcodes() if o[0]!='equal']
    # 낱말 경계로 넓히고 가까운 것 합침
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
        # 회차: 마지막 글(aft 와 앞뒤 글)이 처음 나타난 단계
        L=b[max(0,j1-15):j1]; R=b[j2:j2+15]; key=L+aft+R; src='처음 본문'
        prev=a[max(0,i1-15):i1]+bef+a[i2:i2+15]
        for lab,P in STG:
            if key in P[pi][1]: src=lab; break
        rows.append(dict(page=pn or '(쪽 이름 없음)',pi=pi,pos=i1,before=bef,after=aft,src=src))
def cat(x):
    b,a=x['before'],x['after']
    if re.sub(r'\s','',b)==re.sub(r'\s','',a): return '띄어쓰기'
    if re.sub(r'[“”‘’"\'()\[\]]','',b)==re.sub(r'[“”‘’"\'()\[\]]','',a): return '따옴표·괄호'
    if '괄호 없이' in x['src'] or 'Mahā-' in x['src']: return '같은 표기 통일'
    if re.sub(r'[^A-Za-zāīūṭḍṇṅñṃṁḷ]','',b)!=re.sub(r'[^A-Za-zāīūṭḍṇṅñṃṁḷ]','',a) and re.sub(r'[A-Za-zāīūṭḍṇṅñṃṁḷ\s-]','',b)==re.sub(r'[A-Za-zāīūṭḍṇṅñṃṁḷ\s-]','',a): return '로마자'
    if '원서 대조' in x['src'] or len(b)+len(a)>40: return '문장·내용'
    return '맞춤법·오자·문장부호·음역'
for x in rows: x['cat']=cat(x); x['before']=pl(x['before']); x['after']=pl(x['after'])
json.dump(rows,open('/tmp/d55fin/rows.json','w'),ensure_ascii=False,indent=0)
print(len(rows),collections.Counter(x['cat'] for x in rows),collections.Counter(x['src'] for x in rows))
