"""영어 화면(/en/) 검사 — 영어 원서 문단(짝 자료 + content/en-extra 의 빠진 쪽)이 모두 한 번씩, 인쇄 순서(PDF 쪽)대로 있는지, 문장 보기와 문단 보기의 글자가 같은지, 한국어가 빠지지 않았는지.
npm run build 뒤: python3 tools/check_en_site.py"""
import json,re,html,glob,os,sys,collections
N=lambda s:re.sub(r'\s','',s)
def txt(h):
    h=re.sub(r'<sup class="kn">.*?</sup>|<span class="(?:opg|fnl)">.*?</span>|<p class="tr-l">.*?</p>','',h,flags=re.S)
    return html.unescape(re.sub(r'<[^>]+>','\n',h))
clean=lambda t:re.sub(r'\[\^[^\]]*\]','',re.sub(r'^\[\^[^\]]*\]:\s?','',t)).replace('**','')
bad=0
for b in json.load(open('content/en-site.json'))['books']:
    if not b['open']: continue
    i=b['id']; O=json.load(open(f'content/parallel/{i}.en.json'))['orig']
    fs=sorted(glob.glob(f'dist/en/read/{i}/*/index.html'),key=lambda p:int(p.split('/')[-2]))
    X=[];pn=None;bf=''   # 짝 자료에 없던 원서 쪽 (content/en-extra)
    if os.path.exists(f'content/en-extra/{i}.txt'):
        for b0 in re.split(r'\n(?=@@ |=== )|\n{2,}',open(f'content/en-extra/{i}.txt').read()):
            b0=b0.rstrip()
            if not b0.strip() or b0.startswith('=== '): continue
            m=re.match(r'@@ PDF (\d+)(?: \| ([^|]*?))?(?: \| (.*))?$',b0)
            if m: pn=int(m[1]);bf=m[3]; continue
            m=re.match(r'!\[(.*)\]\((\S+)\)$',b0)
            if m and not os.path.exists('dist'+m[2]): print('   그림 없음',m[2]);bad+=1
            X.append((pn,bf,m[1] if m else re.sub(r'^[#%] ','',b0)))
    en='';sent=0;blk=0;diff=0;pk=0;titles=''
    for f in fs:
        h=open(f).read(); a=h[h.index('<article'):h.index('</article>')]
        titles+=N(txt(re.search(r'<h1.*?</h1>',a,re.S)[0]))
        en+=N(txt(re.search(r'<h1.*?</h1>',a,re.S)[0]))
        for m in re.split(r'(?=<div class="blk)',a)[1:]:
            my=re.search(r'<div class="my">(.*?)</div>',m,re.S)[1]; blk+=1
            en+=N(txt(my)) if 'blk tr ' not in m else ''
            pk+=('class="ko"' in m and 'blk tr ' not in m)
            if 'class="sents"' in m:
                sent+=1; s=m[m.index('class="sents"'):]
                ps=''.join(re.findall(r'<(?:p class="(?:sm|fn|en-v)"|h3 class="mh")>.*?</(?:p|h3)>',s,re.S))
                A=collections.Counter(N(txt(my)).replace('❋',''));B=collections.Counter(N(txt(ps)))
                if A!=B: diff+=1; 
                if A!=B and diff<3: print('   보기 다름',i,f.split('/')[-2],(A-B),(B-A))
    miss=[];at=[]
    for n,x in enumerate(O):
        if x.get('k')=='sep': continue
        t=N(clean(x['t']))
        if not t: continue
        q=en.find(t)
        if q<0: miss.append((n,x.get('k'),x['t'][:50])); continue
        # 순서는 본문의 긴 글로만 봄(짧은 글·각주는 여러 곳에 걸림)
        if len(t)>60 and not x['t'].startswith('[^') and en.find(t,q+1)<0: at.append((q,n))
    at.sort(); order=sum(1 for u,v in zip(at,at[1:]) if (O[v[1]].get('pdf') or 0,v[1])<(O[u[1]].get('pdf') or 0,u[1]))
    xm=0
    for pn,bf,t in X:   # 빠진 쪽 글: 있는지, 앞에는 그 쪽까지·뒤에는 그 다음 쪽 글이 있는지
        k=N(clean(t)); q=[m.start() for m in re.finditer(re.escape(k),en)]
        if not q: xm+=1; print('   빠진 쪽 글이 안 보임',i,pn,t[:50]); continue
        if len(k)>60 and len(q)==1:
            pv=[n for a,n in at if a<q[0]]; nx=[n for a,n in at if a>q[0]]
            if (pv and (O[pv[-1]].get('pdf') or 0)>pn) or (nx and not bf and (O[nx[0]].get('pdf') or 999)<pn): xm+=1; print('   빠진 쪽 글 자리 다름',i,pn,t[:50])
    miss_x=xm; bad+=xm
    bad+=len(miss)+diff+order
    print(i,'장',len(fs),'영어 문단',len(O),'빠짐',len(miss),miss[:3],'순서 어긋남',order,'더한 원서 쪽 글',len(X),'(문제',f'{miss_x})','묶음',blk,'문장 보기',f'{sent/max(pk,1):.0%} (짝 있는 묶음 가운데)','두 보기 다름',diff)
# 한국어 번역에만 있는 글(지침 2026-12-28): 한국어 본문 문단이 모두 있는지, 짝 없는 묶음마다 'Only in the Korean translation' 표시(장 제목이나 묶음 첫 줄)가 있는지, 한국어 장이 한국어 책 차례대로 놓였는지
LB=json.load(open('content/en-ui.json'));K=lambda s:re.sub(r'[^가-힣]','',s)
for b in json.load(open('content/en-site.json'))['books']:
    if not b['open']: continue
    i=b['id'];T=json.load(open(f'dist/texts/{i}.json'));ko='';nolab=0;secs=[]
    for f in sorted(glob.glob(f'dist/en/read/{i}/*/index.html'),key=lambda p:int(p.split('/')[-2])):
        h=open(f).read();a=h[h.index('<article'):h.index('</article>')];h1=html.unescape(re.sub(r'<[^>]+>','',re.search(r'<h1.*?</h1>',a,re.S)[0]))
        ko+=K(txt(a));secs+=[html.unescape(x) for x in re.findall(r'<h2 class="tr-sec" lang="ko">(.*?)</h2>',a)]
        for m in re.findall(r'<div class="blk tr tr-ko".*?<div class="ko"',a,re.S): nolab+=not(LB['tr_none'] in m or LB['tr_note'] in m or LB['tr_only_ko'] in h1)
    lost=[]
    for n,pg in enumerate(T['pages'],1):
        for q in re.split(r'\n\s*\n',pg['text']):
            if q.startswith(('![','|')) or '[^' in q or re.match(r'\s*#* *역주\s*$',q): continue
            k=K(q)
            if len(k)>12 and k not in ko: lost.append((n,q[:40]))
    tt=[x['title'].strip() for x in T.get('toc',[]) if not x['title'].startswith(' ')];ps=[tt.index(s) for s in secs if s in tt];back=sum(1 for u,v in zip(ps,ps[1:]) if v<u)
    bad+=nolab+len(lost)
    print(i,'한국어에만 있는 장',len(secs),'표시 없음',nolab,'한국어 문단 빠짐',len(lost),lost[:3],'한국어 차례와 다른 곳(영어 원서가 순서를 달리한 곳)',back)
print('확인할 곳',bad)
