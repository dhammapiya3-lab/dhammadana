"""DL-0055 최종 교정 목록 Docs 표 — 같은 고침은 한 줄로 모아 쪽을 함께 적음 (2026-12-06)"""
import json,re,collections,difflib
R=json.load(open('/tmp/d55fin/rows3.json'))
CATS=['띄어쓰기','같은 표기 통일','맞춤법·오자·문장부호·음역','따옴표·괄호','로마자','문장·내용']
def core(b,a):
    x=b.split(' '); y=a.split(' ')
    ops=[o for o in difflib.SequenceMatcher(None,x,y,autojunk=False).get_opcodes() if o[0]!='equal']
    if not ops: return (b,a)
    return (' '.join(x[ops[0][1]:ops[-1][2]]),' '.join(y[ops[0][3]:ops[-1][4]]))
def esc(s):
    s=s.replace('\\','\\\\').replace('|','\\|').replace('⏎',' ⏎ ')
    return re.sub(r'([*_`\[\]<>#~])',r'\\\1',s)
pk=lambda p:int(re.match(r'\d+',p).group()) if re.match(r'\d+',p) else 0
def rd(s):
    return ('처음' if s.startswith('본문') else '1회차' if s=='1회차' else '원서 대조 뒤' if '원서' in s else '2회차 통일' if '통일' in s else '2회차 나' if '‘나’' in s else '2회차 가' if '‘가’' in s else '2회차')
out={}
for c in CATS:
    xs=[x for x in R if x['cat']==c]; g=collections.OrderedDict()
    for x in xs: g.setdefault(core(x['before'],x['after']) if c!='문장·내용' else (x['before'],x['after']),[]).append(x)
    L=[f"## {CATS.index(c)+1}. {c} — {sum(x['n'] for x in xs)}곳",'','| 쪽 | 고치기 전 | 고친 뒤 | 회차 |','| --- | --- | --- | --- |']
    for (cb,ca),ys in sorted(g.items(),key=lambda kv:pk(kv[1][0]['page'])):
        pages=[]; [pages.append(y['page']) for y in ys if y['page'] not in pages]
        pg=', '.join(pages) if len(pages)<=10 else ', '.join(pages[:10])+f' 외 {len(pages)-10}쪽'
        n=sum(y['n'] for y in ys); cnt=f" ({n}곳)" if n>1 else ''
        b,a=(ys[0]['before'],ys[0]['after']) if len(ys)==1 else (cb,ca)
        L.append(f"| {esc(pg)}{cnt} | {esc(b)} | {esc(a)} | {'·'.join(sorted({rd(y['src']) for y in ys}))} |")
    out[c]=re.sub(r'\\\[\^(\w+)\\\]:?',r'(각주 \1)','\n'.join(L)).replace('\\](/uploads/DL-0055-t09-386.png)',''); print(c,len(g),len(out[c]))
json.dump(out,open('/tmp/d55fin/md.json','w'),ensure_ascii=False)
