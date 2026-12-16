import json,re,collections
o=json.load(open('/tmp/d34/fl/spots.json'))
LAT=re.compile(r'[A-Za-zāīūṭḍṇṅñṃṁḷĀĪŪṬḌṆṄÑṂṀḶ]')
QB=set('‘’“”"\'()[]（）［］「」『』<>')
FW=re.compile(r'[．０-９（）：，？！；［］‧]')
def cat(s):
    dA,dB=s['dA'],s['dB']; e=set(s['ent'])
    if s['src']=='?': s['src']='1차 교정 목록 (2026-11-18)'
    if e & (set(range(128,152))|{247}|set(range(253,282))): return '7. 한글 음역·이름 표기'
    if e & set(range(249,253)) or 284 in e: return '1. 빠알리어 로마자'
    if re.fullmatch(r'\s*',dA) and re.fullmatch(r'\s*',dB): return '3. 띄어쓰기'
    if LAT.search(dA+dB): return '1. 빠알리어 로마자'
    ch=set(re.sub(r'\s','',dA+dB))
    if ch and ch<=QB: return '5. 따옴표·괄호'
    if FW.search(dA+dB) or (ch and all(not ('가'<=c<='힣') for c in ch)): return '4. 맞춤법·문장부호'
    return '4. 맞춤법·문장부호'
for s in o:
    s['cat']=cat(s)
    if s['pg']=='앞쪽' and '속표지' in s['aft']: pass
# 속표지 설명 (2026-11-17 운영자 요청, 교정 목록 밖에서 고침)
o.insert(0,dict(pg='앞쪽',bef='## 속표지설명',aft='## 속표지 설명',dA='',dB=' ',ent=[],src='운영자 요청 (속표지 설명, 2026-11-17)',cat='3. 띄어쓰기'))
for s in o:
    s['bef']=s['bef'].replace('## ','').strip(); s['aft']=s['aft'].replace('## ','').strip()
    n=re.sub(r'\D','',s['pg']); s['pn']=int(n) if n else 0
    s['pdf']=str(int(n)+34) if n else ''
o.sort(key=lambda s:(s['pn'],))
json.dump(o,open('/tmp/d34/fl/final.json','w'),ensure_ascii=False,indent=0)
c=collections.Counter(s['cat'] for s in o); print(len(o),c)
