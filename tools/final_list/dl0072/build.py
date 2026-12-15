import json,re,difflib,collections
def pages(b):
    ms=list(re.finditer(r'^===\s*(.*?)\s*===\s*$',b,flags=re.M)); out=[]
    for i,m in enumerate(ms):
        e=ms[i+1].start() if i+1<len(ms) else len(b); out.append((m.group(1),b[m.end():e]))
    return out
B=pages(json.load(open('/tmp/d72fin/55172d9.json'))['body'])
F=pages(json.load(open('/home/claude/dhammadana/content/texts/DL-0072.json'))['body'])
raw=[]
for pi,((pn,a),(_,b)) in enumerate(zip(B,F)):
    if a==b: continue
    ops=[o for o in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes() if o[0]!='equal']
    W=lambda t,i:(len(re.search(r'[^\s]*$',t[:i]).group(0)))
    spans=[]
    for t,i1,i2,j1,j2 in ops:
        i1-=W(a,i1); j1-=W(b,j1)
        i2+=len(re.match(r'[^\s]*',a[i2:]).group(0)); j2+=len(re.match(r'[^\s]*',b[j2:]).group(0))
        if spans and i1-spans[-1][1]<=2 and j1-spans[-1][3]<=2: spans[-1]=[spans[-1][0],max(i2,spans[-1][1]),spans[-1][2],max(j2,spans[-1][3])]
        else: spans.append([i1,i2,j1,j2])
    for s in spans:
        if a[s[0]:s[1]]!=b[s[2]:s[3]]: raw.append(dict(page=pn,pi=pi,s=s,a=a,b=b))
assert len(raw)==156,len(raw)
# 반떼 번호 (U = 표시 없는 같은 꼴을 그 번호에 맞춤)
M={0:'U79',1:'1',2:'2',3:'3',4:'4',5:'5',6:'6',7:'8',8:'9',9:'10',10:'11',11:'12',12:'13',13:'14',14:'15',15:'16',16:'16',17:'17',18:'18',19:'19',20:'20',21:'21',
 45:'43',46:'44',48:'U60',54:'50',55:'51',56:'52',57:'53',58:'53',59:'54',60:'55',61:'56',62:'57',63:'U63',64:'58',65:'U63',66:'U58',67:'U63',68:'59',69:'60',70:'61',71:'62',72:'63',73:'64',74:'65',75:'66',76:'U65',
 77:'67',78:'68',79:'69',80:'70',81:'70',82:'71',83:'72',84:'73',85:'74',86:'75',87:'76',88:'77',89:'78',90:'79',91:'80',92:'82',93:'81',94:'83',95:'84',96:'85',97:'86',98:'87',99:'88',100:'U60·94',101:'89',102:'90',103:'91',104:'92',105:'93',106:'U94',
 107:'94',108:'95',109:'96',110:'97',111:'98',112:'99',113:'99',114:'100',115:'100',116:'101',117:'101',118:'102',119:'105',120:'106',121:'U106',122:'U106',123:'107',124:'108',125:'109',126:'110',127:'111',128:'112',129:'113',130:'114',131:'115',132:'117',133:'118',
 134:'119',135:'120',136:'121',137:'122',138:'123',139:'124',140:'126',141:'127',142:'128',143:'129',144:'131',145:'132',146:'133',147:'U131',148:'134',149:'U9·11·12',150:'136',151:'137',152:'138',153:'139',154:'140',155:'141'}
for k in range(22,54):
    if k not in M: M[k]='R'
TYPO={2,60,103,118,128,129,143,151,153}
def strip(t): return re.sub(r'\[\^\*?(\w+)\]',r'(각주 \1)',re.sub(r'\*\*|°°','',t)).replace('\n','⏎')
def src(m):
    if m=='R': return '반떼 교정 22~49번(28~32쪽 지붕·벽 설명) · 운영자 결정 — 덥혔고·덮혀있고는 표준어 ‘덮여 있고’로'
    if m.startswith('U'):
        return f"같은 꼴 통일 — 반떼가 고치지 않은 같은 표현을 {m[1:]}번에 맞춤 (운영자 결정)"
    s=f'반떼 교정 {m}번'
    if m=='3': s+=' · 운영자 결정 — 반떼 교정 ‘날 수만큼’ 대신 표준어 ‘날수만큼’'
    if m=='55': s+=' · 운영자 결정 — 인쇄본 꼴 그대로, 음역만'
    return s
JOIN={(15,16),(57,58),(80,81),(112,113),(114,115),(116,117)}
rows=[]; prev=None
for k,x in enumerate(raw):
    m=M[k]; a,b=x['a'],x['b']; i1,i2,j1,j2=x['s']
    if prev and k-1 in prev['ks'] and (k-1,k) in JOIN:
        prev['s']=[prev['s'][0],i2,prev['s'][2],j2]; prev['ks'].append(k); continue
    prev=dict(m=m,pi=x['pi'],page=x['page'],s=[i1,i2,j1,j2],a=a,b=b,ks=[k]); rows.append(prev)
def widen(t,i,j,n):
    L=t[:i]; R=t[j:]
    for _ in range(n):
        mm=re.search(r'\S+\s*$',L[:len(L)]) 
    # 앞뒤 낱말 n 개씩
    lw=re.search(r'((?:\S+[ \t]+){0,%d})$'%n,L).group(1) if n else ''
    rw=re.match(r'((?:[ \t]+\S+){0,%d})'%n,R).group(1) if n else ''
    return lw+t[i:j]+rw
for r in rows:
    i1,i2,j1,j2=r['s']; bef=r['a'][i1:i2]; aft=r['b'][j1:j2]
    n=1 if len(strip(bef))<12 or len(strip(aft))<12 else 0
    r['before']=strip(widen(r['a'],i1,i2,n)).removesuffix(' |'); r['after']=strip(widen(r['b'],j1,j2,n)).removesuffix(' |')
    cb,ca=strip(bef),strip(aft); r['core']=(cb,ca)
    if re.sub(r'\s|⏎','',cb)==re.sub(r'\s|⏎','',ca): c='띄어쓰기'
    elif re.sub(r'[\s“”‘’"\'():,.;]','',cb)==re.sub(r'[\s“”‘’"\'():,.;]','',ca): c='문장부호'
    elif set(r['ks'])&TYPO: c='맞춤법·오자·음역'
    else: c='낱말·문장 다듬기'
    r['cat']=c; r['src']=src(r['m']); r['n']=1
    if r['m']=='R':  # 쪽 안 곳 수는 그대로 한 곳씩
        pass
CATS=['띄어쓰기','문장부호','맞춤법·오자·음역','낱말·문장 다듬기']
pk=lambda p:int(re.match(r'\d+',p).group())
rows.sort(key=lambda r:(CATS.index(r['cat']),pk(r['page']),r['pi'],r['s'][0]))
for r in rows: del r['a'],r['b']
json.dump(rows,open('/tmp/d72fin/rows2.json','w'),ensure_ascii=False,indent=0)
print(len(rows),collections.Counter(r['cat'] for r in rows))
for r in rows: print(r['cat'][:4],r['page'],r['m'],'|',r['before'],'→',r['after'])
