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
print('확인할 곳',bad)
