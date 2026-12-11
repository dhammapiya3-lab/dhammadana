"""외톨이 줄 고치기: 문단마다 지금 줄 수 그대로, 줄 길이를 고르게 + 문장/쉼표 뒤에서 끊기. 낱말은 그대로.
python3 /tmp/balance.py 책 [-w]  → 제안 목록(전/후), -w 면 ko 에 씀"""
import sys,json,glob,os,re
sys.path.insert(0,'/home/claude/sb/pipeline'); from render import render
from PIL import ImageFont
book=sys.argv[1]; W='-w' in sys.argv; only=[a for a in sys.argv[2:] if a!='-w']
def wlen(s): return sum(1.0 if '가'<=c<='힣' else (0.35 if c==' ' else 0.6) for c in s)
def orphan(t):
    if len(t)<2: return False
    last=t[-1].strip(); mx=max(wlen(x) for x in t)
    return (' ' not in last and len(last)<=6) or wlen(last)<0.3*mx
def best(words,k):
    n=len(words); import functools
    L=[wlen(w) for w in words]
    tot=sum(L)+0.35*(n-1); target=tot/k
    @functools.lru_cache(None)
    def f(i,k):
        if k==1:
            l=sum(L[i:])+0.35*(n-i-1); return ((l-target)**2*(3 if l<0.6*target else 1),[n])
        bestv=None
        for j in range(i+1,n-k+2):
            l=sum(L[i:j])+0.35*(j-i-1)
            c=(l-target)**2
            w=words[j-1]
            if w.endswith(('.', '.”', '?', '!', '다.')): c-=target*0.8
            elif w.endswith((',', '·', ':')): c-=target*0.4
            if j-i==1: c+=50
            sub=f(j,k-1); v=c+sub[0]
            if bestv is None or v<bestv[0]: bestv=(v,[j]+sub[1])
        return bestv
    cuts=f(0,k)[1]; out=[]; s=0
    for c in cuts: out.append(' '.join(words[s:c])); s=c
    return out
for fn in sorted(glob.glob(f'/home/claude/sb/ko/{book}/*.json')):
    st=os.path.basename(fn)[:-5]
    if only and st[:2] not in only: continue
    pages=json.load(open(fn)); changed=False
    for pi,p in enumerate(pages,1):
        src=f'/home/claude/rv/{book}/{st}/{pi:02d}.jpg'
        render(src,p['boxes']); dr=render.drawn; qa=render.QA
        for q in qa:
            if q['li']>=len(dr): continue
            d=dr[q['li']]; t=d.get('texts',[])
            if not orphan(t): continue
            bi=[i for i,b in enumerate(p['boxes']) if b.get('ko')==q['ko']]
            if not bi: continue
            b=p['boxes'][bi[0]]; ko=b['ko']
            paras=ko.split('\n'); lines=list(t); new=[]; li=0; ok=True
            for para in paras:
                words=para.split()
                if not words: new.append(para); li+=1; continue
                got=[];cnt=0
                while li<len(lines) and cnt<len(words):
                    got.append(lines[li]); cnt+=len(lines[li].split()); li+=1
                k=len(got)
                if k>=2 and len(words)>=5 and not re.match(r'^\s*(•|\d+\.)',para): new.append('\n'.join(best(words,k)))
                else: new.append(para)
            nko='\n'.join(new)
            if nko==ko: print('X',st[:2],pi,'못 고침:',' / '.join(t)); continue
            b2=dict(b,ko=nko); bs=list(p['boxes']); bs[bi[0]]=b2
            render(src,bs); d2=[x for x in render.drawn if x.get('texts') and ' '.join(x['texts']).split()==nko.split()]
            if not d2: print('X?',st[:2],pi); continue
            d2=d2[0]; good=d2['size']>=d['size']-0.6 and not orphan(d2['texts']) and len(d2['texts'])==len(t)
            print('OK' if good else 'NO',st[:2],pi,d['size'],'->',d2['size'],'\n  전:',' / '.join(t),'\n  후:',' / '.join(d2['texts']))
            if good and W: p['boxes'][bi[0]]['ko']=nko; changed=True
    if changed and W: json.dump(pages,open(fn,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
