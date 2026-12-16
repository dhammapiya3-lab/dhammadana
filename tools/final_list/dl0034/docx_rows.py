import json,re
base=json.load(open('/tmp/d34/base.json'))['body']
baseC=re.sub(r'°°|\*\*','',base)
f1=json.load(open('/tmp/d34/fl/final.json'))
f2=json.load(open('/home/claude/w/rows2.json'))
def pn(p):
    n=re.sub(r'\D','',p); return int(n) if n else 0
def gk(g):
    m=re.match(r'(\d+)(?:-(\d+)|\((.)\))?',g); return (int(m.group(1)), int(m.group(2) or 0), m.group(3) or '')
r1={};r2={}
for s in f1:
    r1.setdefault(s['cat'],[]).append(dict(k=s['pn'],pg=s['pg'],a=s['bef'],b=s['aft']))
for s in f2:
    pp=s['pages']; a=s['a'] if not s['re'] else s['ex']; why=s['why']
    if not s['re'] and s['a'] not in ('ṃ',' ; ') and s['n'] and s['a'].replace('\\','') not in baseC:
        why=(why+' — ' if why else '')+'인쇄본은 1차 교정 전 꼴(지금 글은 1차에서 이미 한 번 고친 것)'
    if s['re']: why='[같은 꼴 여러 곳 — 첫 곳의 앞뒤 글] '+why
    r2.setdefault(s['g'],[]).append(dict(k=pn(pp[0]) if pp else 0,pg=', '.join(pp),a=a,b=s['b'] if not s['re'] else s['b'].replace('\\1','…'),why=why,n=('' if s.get('note') else s['n'])))
out=dict(r1=[[g,sorted(v,key=lambda x:x['k'])] for g,v in sorted(r1.items(),key=lambda x:gk(x[0]))],
         r2=[[g,sorted(v,key=lambda x:x['k'])] for g,v in sorted(r2.items(),key=lambda x:gk(x[0]))])
json.dump(out,open('/home/claude/w/docx_rows.json','w'),ensure_ascii=False)
print([ (g,len(v)) for g,v in out['r2']]); print([(g,len(v)) for g,v in out['r1']]); print(sum(x['n'] or 0 for g,v in out['r2'] for x in v))
