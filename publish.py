# 올리기 공용 도구: python3 publish.py story_NNN.json  (이야기마다 새로 쓰지 말 것)
# storybooks-src → /home/claude/dhammadana, storybooks → /home/claude/site 에 받아 둔 상태에서 파일만 넣고 커밋(push 는 따로)
import json,sys,os,re,shutil,glob,subprocess
T='/home/claude/jataka_new/'; m=json.load(open(sys.argv[1])); no='%03d'%m['no']; f=m['name']+'.htm'
N=len(json.load(open(f'{T}captions_{no}.json')))
# 1 그림
D='/home/claude/dhammadana/new/New-Jataka/'
for suf,out,cap in (('','out',f'captions_{no}.json'),('-en','out_en',f'en/captions_{no}_en.json')):
    d=D+m['name']+suf; os.makedirs(d,exist_ok=True)
    js=sorted(glob.glob(f"{T}{m['dir']}/{out}/[0-9][0-9].jpg")); assert len(js)==N,(len(js),N)
    for j in js: shutil.copy(j,d)
    shutil.copy(T+cap,d+'/captions.json')
S='/home/claude/site/storybooks/data/'
# 2 목록
p=S+'own_books.json'; raw=open(p).read(); o=json.loads(raw); b=o['New-Jataka']
if f not in b['stories']: b['toc'].append({'story':f,'label':m['label']})
b['stories'][f]={'file':f,'title':m['label'],'summary':'','intro':'','items':[{'img':f"images/{m['name']}-{i:02d}.jpg"} for i in range(1,N+1)]}
open(p,'w').write(json.dumps(o,indent=1,ensure_ascii=False)+('\n' if raw.endswith('\n') else ''))
# 3 제목·소개(문자열로 끼워 넣기)
p=S+'ko.json'; t=open(p).read(); st=json.loads(t)['book_detail']['New-Jataka']['stories']
if f not in st:
    prev=list(st)[-1]; i=t.index(f'"{prev}": {{',t.index('"New-Jataka": {',t.index('"book_detail"'))); e=t.index('\n        }',i)+len('\n        }')
    blk=',\n        '+json.dumps(f)+': {\n'+',\n'.join('          '+json.dumps(k)+': '+json.dumps(m[k],ensure_ascii=False) for k in ('title','intro','title_en','intro_en'))+'\n        }'
    t=t[:e]+blk+t[e:]; assert f in json.loads(t)['book_detail']['New-Jataka']['stories']; open(p,'w').write(t)
# 4 만든 방법: 새 덩어리만 끼워 넣기
mk=T+'make_making.py'; s=open(mk).read()
if m['dir'] not in s:
    lines=s.split('\n'); k=max(i for i,l in enumerate(lines) if "/scenes.json'" in l and 'captions_' in l)
    lines.insert(k+1,f"    ({m['making_title']!r}, {m['making_pali']!r}, J + '{m['dir']}/scenes.json', J + 'captions_{no}.json', J + 'en/captions_{no}_en.json'),"); open(mk,'w').write('\n'.join(lines))
subprocess.run(['python3',mk,'/tmp/making.html'],check=True,cwd=T)
g=open('/tmp/making.html').read(); end='<p class="muted">그림: Google Gemini'
c=g[g.index(f"<h3>{m['no']:02d} "):g.rindex(end)]
p=S+'making/New-Jataka.html'; h=open(p).read()
if f"<h3>{m['no']:02d} " not in h: i=h.rindex(end); open(p,'w').write(h[:i]+c+h[i:])
print('준비됨',m['name'],N)
