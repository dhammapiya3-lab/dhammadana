import json,cv2,html,glob,os,numpy as np,sys
from pr import P as P1
from pr2 import P as P2
from base import site,geo
B='/home/claude/dhammadana/new/New-Jataka/';O='prev/'
T={'026-Mahilamukha':'마힐라무카','027-Abhinha':'아빈하','028-Nandivisala':'난디위살라','029-Kanha':'깐하','030-Munika':'무니까'}
NM={1:'아빤나까',2:'완누빠타',3:'세리와니자',4:'쭐라셋티',6:'데와담마',7:'깟타하리',8:'가마니',9:'마가데와',10:'수카위하리',12:'니그로다미가',13:'깐디',14:'와따미가',18:'마따까밧따',19:'아야찌따밧따',26:'마힐라무카',27:'아빈하',28:'난디위살라',29:'깐하',30:'무니까'}
G={**P1,**P2};done=[k for k in sorted(G) if os.path.exists(f'new/{k}.png')];wait=[k for k in sorted(G) if k not in done]
def why(k):
  t=G[k]
  if k=='001_23':return '셔츠를 없애고, 22장과 겹치던 구도를 바꿨습니다.'
  if k in('002_08','002_10','002_11'):return '유리 등불을 작은 토기 등잔으로 바꿨습니다.'
  if 'BOWL-STAND' in t:return '바닥에 놓인 발우 밑에 받침을 넣었습니다.'
  a=[]
  if 'European galleons' in t:a.append('서양식 범선을 옛 인도 배로')
  if 'metal helmets' in t:a.append('쇠 갑옷과 투구를 터번과 천으로')
  if 'UMBRELLA' in t:a.append('요즘 우산을 야자잎 해가리개로')
  if 'ribbon' in t or 'tied with ribbon' in t:a.append('리본 묶은 상자를 바구니로')
  if 'glass lamp' in t:a.append('유리 등잔을 놋쇠 등잔으로')
  if 'METAL BUCKET' in t:a.append('쇠 양동이를 항아리로')
  if 'RED turban wears' in t:a.append('상단 아들의 단추 달린 셔츠를 어깨에 걸친 천으로')
  elif 'shirt' in t or 'vest' in t:a.append('요즘 셔츠를 어깨에 걸친 천으로')
  return ', '.join(a)+' 바꿨습니다.'
S=lambda im,f,w=960:cv2.imwrite(O+'img/'+f,cv2.resize(im,(w,w*9//16),interpolation=cv2.INTER_AREA),[1,80])
nw=lambda k:cv2.imread(f'out_new/{k[:3]}/{k[4:]}.jpg') if os.path.exists(f'out_new/{k[:3]}/{k[4:]}.jpg') else site(k)
for k in done:S(site(k),f'old_{k}.jpg',800);S(nw(k),f'{k}.jpg',960 if k[:3]>'025' else 800)
for k in T:
  for f in glob.glob(B+k+'/*.jpg'):
    q=k[:3]+'_'+f[-6:-4];S(nw(q),q+'.jpg')
# 이마 표시: 이야기마다 앞뒤 확대 묶음
from ell import M
from ell2 import C
L=[(k,x,y,max(a,b),0) for k,x,y,a,b,i in M]+[(k,x,y,6,1) for k,x,y in [C[i] for i in range(43) if i not in(5,8,9,10,12,27,36,39)]]
from PIL import Image,ImageDraw,ImageFont
F=ImageFont.truetype('/home/claude/jataka_new/fonts/GowunDodum-Regular.ttf',20);SH={}
seen={}
for k,x,y,r,typ in L:
  A=cv2.imread(f'raw/{k}.jpg' if not typ else f'raw2/{k}.jpg');Z=cv2.imread(f'er/{k}.png');W=A.shape[1];H=A.shape[0]
  if typ: c,s,t=geo(W,H);X=(x-86)/s+c;Y=(y-86+t)/s+c;f=W/1920
  else: f=W/1920;X=x*f;Y=y*f
  if any(k==p and abs(X-u)<30*f and abs(Y-v)<30*f for p,u,v in seen.get(k,[])):continue
  seen.setdefault(k,[]).append((k,X,Y))
  q=int(max(34,r*3.4)*f);X=int(min(max(X,q),W-q));Y=int(min(max(Y,q),H-q))
  p=np.hstack([cv2.resize(J[Y-q:Y+q,X-q:X+q],(150,150),interpolation=2 if q<75 else 3) for J in(A,Z)]);p=np.vstack([np.full((30,300,3),255,np.uint8),p]);p=cv2.copyMakeBorder(p,0,10,5,5,cv2.BORDER_CONSTANT,value=(255,255,255))
  SH.setdefault(int(k[:3]),[]).append((k,p))
cnt=0;MKP=[]
for n,V in sorted(SH.items()):
  V.sort(key=lambda v:v[0]);cnt+=len({v[0] for v in V});t=[]
  for k,p in V:
    im=Image.fromarray(p[:,:,::-1]);ImageDraw.Draw(im).text((8,3),f'{int(k[4:])}장',font=F,fill=(107,32,24));t.append(np.array(im)[:,:,::-1])
  while len(t)%4:t.append(np.full_like(t[0],255))
  s=np.vstack([np.hstack(t[i:i+4]) for i in range(0,len(t),4)]);cv2.imwrite(O+f'img/mark_{n:03d}.jpg',s,[1,86]);MKP.append((n,s.shape,sorted({int(v[0][4:]) for v in V})))
cntall=len({v[0] for V in SH.values() for v in V}|{m[0] for m in json.load(open('marks2.json'))})
e=html.escape
def im(f,alt,w=960,h=540):return f'<img src="img/{f}" width="{w}" height="{h}" loading="lazy" alt="{e(alt)}">'
h='''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>자따까 그림 고침과 26~30번 해설 미리보기</title>
<meta name="claude:search" content="새로 그린 자따까 그림을 고친 것의 앞뒤 비교와, 26번부터 30번까지 그림 해설 초안을 그림·이야기 글과 나란히 놓고 확인하는 미리보기 쪽. 시각장애인용 단순 화면 그림책 이야기에 쓴다.">
<meta name="viewport" content="width=device-width,initial-scale=1"><style>
:root{color-scheme:light dark;--bg:light-dark(#fff,#17110f);--ink:light-dark(#241512,#f1e7e0);--red:light-dark(#6b2018,#e9a08f);--soft:light-dark(#f4ebe6,#2a1d19)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}html{scroll-padding-top:70px}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.7 "Noto Sans KR","Malgun Gothic",sans-serif;word-break:keep-all;overflow-wrap:anywhere}
header{background:#6b2018;color:#fff;padding:32px 16px}header>*,main{max-width:1160px;margin-inline:auto}h1{font-size:34px;line-height:1.2;margin:0 auto 10px}header p{margin-block:0}
nav{position:sticky;top:0;background:var(--bg);border-bottom:2px solid var(--red);display:flex;flex-wrap:wrap;justify-content:center;z-index:2}nav a{padding:10px 12px;color:var(--red);font-weight:700}
main{padding:0 16px 60px}h2{font-size:28px;color:var(--red);margin:48px 0 8px}h2 small{font-size:16px}h3{margin:0;font-size:16px;color:var(--red)}.g{font-size:20px;margin:26px 0 10px}
article{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px;padding:20px 0;border-top:1px solid var(--soft)}img{width:100%;height:auto;display:block}
.d{font-size:19px;margin:4px 0 12px}.s{background:var(--soft);padding:10px 14px;margin:0;font-size:15px}.s::before{content:"이야기 글";display:block;font-weight:700;font-size:13px}
figure{margin:0 0 22px}.ba{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}figcaption{font-size:15px;padding-top:6px}.m{background:#fff}
@media(max-width:700px){article,.ba{grid-template-columns:minmax(0,1fr);gap:10px}h1{font-size:28px}}
</style></head><body>'''
h+=f'<header><h1>자따까 그림 고침과 26~30번 해설 미리보기</h1><p>새로 그려 고친 그림 {len(done)}장, 이마 표시를 지운 그림 {cntall}장, 26~30번 그림 해설 146장입니다. 아직 사이트에는 올리지 않았습니다.'+(f' 새로 그려 고칠 그림이 {len(wait)}장 더 남아 있고, 되는 대로 이 쪽에 더합니다.' if wait else '')+'</p></header>'
h+='<nav><a href="#look">고친 그림</a><a href="#mark">이마 표시</a>'+''.join(f'<a href="#j{int(k[:3])}">{int(k[:3])}번</a>' for k in T)+'</nav><main>'
h+=f'<section id="look"><h2>새로 그려 고친 그림 <small>{len(done)}장</small></h2><p>왼쪽이 고치기 전, 오른쪽이 고친 뒤입니다(휴대폰에서는 위가 고치기 전). 영어판도 똑같이 고쳤습니다.</p>'
for n in sorted({int(k[:3]) for k in done}):
  h+=f'<h3 class="g">{n}번 {NM[n]}</h3>'
  for k in done:
    if int(k[:3])==n:
      i=int(k[4:]);h+=f'<figure><div class="ba">{im("old_"+k+".jpg",f"{n}번 {i}장 고치기 전")}{im(k+".jpg",f"{n}번 {i}장 고친 뒤")}</div><figcaption><b>{i}장</b> {why(k)}</figcaption></figure>'
if '001_23' in done:h+='<p><b>1번 23장은 구도가 바뀌어 그림 해설도 바꿨습니다.</b> “'+e(json.load(open('/home/claude/scene/old/001-Apannaka.json'))[22])+'”</p>'
if wait:
  h+='<h3 class="g">아직 남은 그림</h3><p>'+'<br>'.join(f'{n}번: '+', '.join(str(int(k[4:])) for k in wait if int(k[:3])==n)+'장' for n in sorted({int(k[:3]) for k in wait}))+'</p>'
h+=f'</section><section id="mark"><h2>이마 표시를 지운 그림 <small>{cnt}장</small></h2><p>얼굴만 크게 본 것입니다. 둘씩 짝지어 왼쪽이 고치기 전, 오른쪽이 지운 뒤입니다.</p>'
for n,s,L in MKP:h+=f'<h3 class="g">{n}번 {NM[n]}</h3>'+im(f'mark_{n:03d}.jpg',f'{n}번 {", ".join(map(str,L))}장 이마 표시를 지우기 전과 뒤',s[1],s[0]).replace('<img','<img class="m"')
M2=json.load(open('marks2.json'));K2=sorted({m[0] for m in M2})
h+=f'<h3 class="g">2027년 1월 2일에 더 찾아 지운 곳 <small>{len(K2)}장</small></h3><p>얼굴을 하나씩 찾아 다시 훑어 보니 작은 표시가 더 남아 있었습니다. 이름표 001_30은 1번 30장입니다.</p>'
for j in(0,1):
  a=cv2.imread(f'aq{j}.jpg');cv2.imwrite(O+f'img/mark2_{j}.jpg',a,[1,86]);h+=im(f'mark2_{j}.jpg','더 찾은 이마 표시를 지우기 전과 뒤',a.shape[1],a.shape[0]).replace('<img','<img class="m"')
h+='</section>'
for k,t in T.items():
  n=int(k[:3]);a=json.load(open(f'/home/claude/scene/{k}.json'));c=json.load(open(f'/home/claude/jataka_new/captions_{k[:3]}.json'))
  h+=f'<section id="j{n}"><h2>{n}번 {t} 자따까 그림 해설 <small>{len(a)}장</small></h2><p>큰 글씨가 새로 쓴 그림 해설이고, 색 바탕의 작은 글이 이미 있는 이야기 글입니다.</p>'
  for i,x in enumerate(a,1):h+=f'<article>{im(f"{k[:3]}_{i:02d}.jpg",f"{n}번 {i}장 그림")}<div><h3>{i}장</h3><p class="d">{e(x)}</p><p class="s">{e(c[str(i)])}</p></div></article>'
  h+='</section>'

import re
FR=[];
def fr(m):
  f,al=m[1],m[2];FR.append(f);i=len(FR)-1;return f'<div class="p" role="img" aria-label="{al}" data-i="{i}"></div>'
h=re.sub(r'<img src="img/((?:old_)?\d{3}_\d\d\.jpg)" width="\d+" height="\d+" loading="lazy" alt="([^"]*)">',fr,h)
for f in glob.glob(O+'st*.jpg'):os.remove(f)
N=20;css=''
for a in range(0,len(FR),N):
  g=[cv2.resize(cv2.imread(O+'img/'+f),(880,495),interpolation=3) for f in FR[a:a+N]]
  while len(g)<N:g.append(np.full_like(g[0],255))
  cv2.imwrite(O+f'st{a//N:02d}.jpg',np.vstack(g),[1,78])
h=re.sub(r'data-i="(\d+)"',lambda m:f'style="background-image:url(st{int(m[1])//N:02d}.jpg);background-position:0 {int(m[1])%N*100/(N-1):.4f}%"',h)
h=h.replace('</style>','.p{aspect-ratio:16/9;background-size:100% 2000%;background-repeat:no-repeat}</style>').replace('src="img/mark','src="mark')
for f in glob.glob(O+'img/mark*.jpg'):os.replace(f,O+os.path.basename(f))
open(O+'index.html','w').write(h+'</main></body></html>');print(len(done),len(wait),cnt)
