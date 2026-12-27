import json,cv2,html,glob
B='/home/claude/src/new/New-Jataka/';O='/home/claude/work/prev/'
T={'016-Tipallatthamiga':'띠빨랏타미가','017-Maluta':'말루따','018-Matakabhatta':'마따까밧따','019-Ayacitabhatta':'아야찌따밧따','020-Nalapana':'날라빠나'}
Q=[('이야기 글과 어긋나던 그림',[(16,16,'라훌라가 밖으로 나와 절합니다. 집도 13·15장과 같은 집으로 새로 그렸습니다.'),(16,37,'올가미 줄이 풀려 나무 밑에 놓여 있습니다.'),(18,24,'나무 신이 가부좌하고 허공에 떠 있습니다.')]),
('발우',[(16,8,'발우 두 개를 뺐습니다.'),(18,5,'발우 두 개를 뺐습니다.'),(17,6,'발우를 뺐습니다.'),(17,17,'발우를 뺐습니다.'),(17,3,'발우 밑에 받침을 넣었습니다. 해설 상자에 가려 조금만 보입니다.'),(17,4,'발우 밑에 받침을 넣었습니다.')]),
('얼굴·옷·머리·짐',[(16,6,'앞쪽 두 스님의 얼굴과 살빛을 인도인답게 고쳤습니다.'),(18,3,'두 남자의 요즘 윗옷을 없애고 어깨에 흰 천을 걸쳤습니다.'),(18,23,'단추 달린 셔츠를 없애고, 제자 셋의 머리를 다른 장과 같게 했습니다.'),(18,14,'제자 둘의 머리를 다른 장과 같게 했습니다.'),(18,9,'제자 한 명의 머리를 같게 했습니다. 처음 목록에 없던 장입니다.'),(18,17,'제자 한 명의 머리를 같게 했습니다. 처음 목록에 없던 장입니다.'),(19,5,'쇠장식 궤짝을 천 꾸러미·자루·바구니·항아리로 바꿨습니다.')])]
import os,shutil
NEW='/home/claude/fix7/out_new/'
full={k[:3]:k for k in T}
for k in T:
  for f in glob.glob(B+k+'/*.jpg'):
    g=NEW+k[:3]+'/'+f[-6:]
    if os.path.exists(g):
      cv2.imwrite(O+'img/old_'+k[:3]+'_'+f[-6:],cv2.resize(cv2.imread(f),(960,540),interpolation=cv2.INTER_AREA),[1,80]);f=g
    cv2.imwrite(O+'img/'+k[:3]+'_'+f[-6:],cv2.resize(cv2.imread(f),(960,540),interpolation=cv2.INTER_AREA),[1,80])
e=html.escape
im=lambda n,i:f'<img src="img/{n:03d}_{i:02d}.jpg" width="960" height="540" loading="lazy" alt="{n}번 {i}장 그림">'
h='''<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>자따까 16~20번 그림 해설 미리보기</title>
<meta name="claude:search" content="새로 그린 자따까 16번부터 20번까지의 그림 해설 초안을 그림, 이야기 글과 나란히 놓고 확인하는 미리보기 쪽. 맨 위에는 고친 그림의 앞뒤 비교가 있다. 시각장애인용 단순 화면 그림책 이야기의 해설이다.">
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
.q{display:grid;grid-template-columns:repeat(auto-fill,minmax(100%,1fr));gap:18px}figure{margin:0 0 10px}.ba{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}figcaption{font-size:15px;padding-top:6px}
@media(max-width:700px){article,.ba{grid-template-columns:minmax(0,1fr);gap:10px}h1{font-size:28px}}
</style></head><body><header><h1>자따까 16~20번 그림 해설 미리보기</h1><p>큰 글씨가 새로 쓴 그림 해설이고, 색 바탕의 작은 글이 이미 있는 이야기 글입니다. 듣는 분께는 해설이 먼저 나오고 이야기 글이 이어집니다. 고친 그림 16장을 넣었습니다. 아직 사이트에는 올리지 않았습니다.</p></header>
<nav><a href="#look">고친 그림</a>'''+''.join(f'<a href="#j{int(k[:3])}">{int(k[:3])}번</a>' for k in T)+'</nav><main><section id="look"><h2>고친 그림 <small>'+str(sum(len(b) for a,b in Q))+'장</small></h2><p>왼쪽이 고치기 전, 오른쪽이 고친 뒤입니다(휴대폰에서는 위가 고치기 전). 영어판도 똑같이 고쳤습니다.</p>'
for t,L in Q:
  h+=f'<h3 class="g">{t}</h3><div class="q">'+''.join(f'<figure><div class="ba">{im(n,i).replace('img/','img/old_',1).replace('장 그림','장 고치기 전')}{im(n,i).replace('장 그림','장 고친 뒤')}</div><figcaption><b>{n}번 {i}장</b> {e(x)}</figcaption></figure>' for n,i,x in L)+'</div>'
h+='</section>'
for k,t in T.items():
  n=int(k[:3]);a=json.load(open(f'scene/{k}.json'));c=json.load(open(B+k+'/captions.json'))
  h+=f'<section id="j{n}"><h2>{n}번 {t} 자따까 <small>{len(a)}장</small></h2>'
  for i,x in enumerate(a,1):
    h+=f'<article>{im(n,i)}<div><h3>{i}장</h3><p class="d">{e(x)}</p><p class="s">{e(c[str(i)])}</p></div></article>'
  h+='</section>'
open(O+'index.html','w').write(h+'</main></body></html>')
