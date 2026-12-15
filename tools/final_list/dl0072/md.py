import json,re,collections,difflib
R=json.load(open('/tmp/d72fin/rows2.json'))
CATS=['띄어쓰기','문장부호','맞춤법·오자·음역','낱말·문장 다듬기']
def esc(s):
    s=s.replace('\\','\\\\').replace('|','\\|').replace('⏎',' ⏎ ')
    return re.sub(r'([*_`\[\]<>#~])',r'\\\1',s)
pk=lambda p:int(re.match(r'\d+',p).group())
def rs(r):
    m=r['m']
    if m=='R': return '반떼 22~49번 · 덮여 있고(운영자)'
    if m.startswith('U'): return f'같은 꼴 통일 ({m[1:]}번에 맞춤)'
    return f"반떼 {m}번"+(' · 날수만큼(운영자)' if m=='3' else ' · 음역만(운영자)' if m=='55' else '')
out={}; lines={}
for c in CATS:
    xs=[x for x in R if x['cat']==c]; g=collections.OrderedDict()
    for x in xs:
        key=x['core'] if c=='띄어쓰기' and x['m'].startswith('U') or c=='띄어쓰기' and len(x['core'][0])<12 else (x['before'],x['after'])
        g.setdefault(tuple(key),[]).append(x)
    L=[f"## {CATS.index(c)+1}. {c} — {len(xs)}곳",'','| 쪽 | 고치기 전 | 고친 뒤 | 근거 |','| --- | --- | --- | --- |']
    for (cb,ca),ys in sorted(g.items(),key=lambda kv:(pk(kv[1][0]['page']),kv[1][0]['pi'])):
        pages=[]; [pages.append(y['page']) for y in ys if y['page'] not in pages]
        n=len(ys); cnt=f" ({n}곳)" if n>1 else ''
        b,a=(ys[0]['before'],ys[0]['after']) if n==1 else (cb,ca)
        srcs=[]; [srcs.append(rs(y)) for y in ys if rs(y) not in srcs]
        L.append(f"| {', '.join(pages)}{cnt} | {esc(b)} | {esc(a)} | {esc('; '.join(srcs))} |")
    out[c]='\n'.join(L); lines[c]=len(L)-4
    print(c,len(xs),'곳',lines[c],'줄')
json.dump(out,open('/tmp/d72fin/md.json','w'),ensure_ascii=False)
print('Docs 줄 합계',sum(lines.values()))
