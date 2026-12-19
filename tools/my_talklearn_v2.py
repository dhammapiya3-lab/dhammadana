# 옛 꼴(잠언 끝 단어장·문법) 해설을 문장마다 꼴로 바꾸는 도구 — 2026-12-19 DL-0005 에 한 번 씀.
# 쓰는 법: python3 tools/my_talklearn_v2.py <옛 해설 JSON> → tools/out/my-talklearn/DL-0005.v2.json (책마다 GF·VF 손 고침은 새로).
# 새 책은 처음부터 문장마다 꼴로 쓰고, 로마자는 tools/ko_rom.py, 낱말 꼴·풀이 초안은 이 파일의 form_of·mgloss 를 씀.
import json,re,sys,collections
sys.path.insert(0,'tools')
from ko_rom import rom
from kiwipiepy import Kiwi
K=Kiwi()
P=sys.argv[1]  # 옛 꼴 해설 JSON
D=json.load(open(P)); U=D['units']
UX=json.load(open('tools/out/my-talklearn/DL-0005.units.json'))
# ---- 구어체 바꾸기
M=r'(?![\u102B-\u103F\u1056-\u1059])'
REPL=[('ပါသည်','ပါတယ်'),('သည်။','တယ်။'),('ဖြစ်သည်','ဖြစ်တယ်'),('ရသည်','ရတယ်'),('၏','ရဲ့'),('၌','မှာ'),('တွင်','မှာ'),('နှင့်','နဲ့'),('ဖြင့်','နဲ့'),('သော်လည်း','ပေမဲ့'),('သော','တဲ့'),('၍','ပြီး'),('ဤ','ဒီ'),('ထို','အဲဒီ'),('ရန်','ဖို့'),('မည်','မယ်'),('လျှင်','ရင်'),('သို့မဟုတ်','ဒါမှမဟုတ်'),('ကဲ့သို့','လို'),('သကဲ့သို့','သလို'),('ကြောင်း','ကြောင်း'),('အဲဒီသို့','အဲဒီလို'),('ဒီသို့','ဒီလို'),('သို့သော်','ဒါပေမဲ့'),(' ဟု ',' လို့ '),('» ဟု','» လို့'),('» မှ «','» ကနေ «'),('ထို့ကြောင့်','ဒါကြောင့်'),('ထို့နောက်','ပြီးတော့')]
def coll(s):
  if not s: return s
  s=s.replace('(သို့)','(ဒါမှမဟုတ်)').replace('သည့်','တဲ့')
  s=re.sub(r'သည်'+M+r'(?=\s*(ကို|မှာ|အတွက်|နှင့်|နဲ့|ထက်|အထိ|ဟု|လို့|ကိုလည်း|ကြောင့်))','တာ',s)
  for a,b in REPL:
    s=re.sub(re.escape(a)+M,b,s)
  s=s.replace('မည့်','မယ့်')
  s=re.sub(r'(?<=["»)])(\s*)သည်'+M,r'\1က',s)          # «…» သည် → က (주제)
  s=re.sub(r'သည်'+M+r'(?=\s*[။၊"»)«(]|\s*$)','တယ်',s)  # 끝맺음
  s=re.sub(r'သည်'+M,'က',s)
  for a in ('ရင်','နဲ့','တဲ့'):
    s=s.replace(f'…{a}၊ …{a}',f'…{a}').replace(f'…{a}/…{a}',f'…{a}')
  return s
# ---- 형태소 풀이 (낱말 카드 풀이 칸)
ENDN={'JKS':'ကတ္တားကို ပြတဲ့ ဝိဘတ် («…က»)','JKO':'ကံကို ပြတဲ့ ဝိဘတ် («…ကို»)','JKG':'ပိုင်ဆိုင်မှု ဝိဘတ် («…ရဲ့»)','JKB':'နေရာ၊ အချိန်၊ ဦးတည်ရာ စတာတွေကို ပြတဲ့ ဝိဘတ်','JX':'အကြောင်းအရာကို ထင်ရှားစေတဲ့ ဝိဘတ်','JC':'နာမ်တွေကို ဆက်ပေးတဲ့ ဝိဘတ် («…နဲ့»)','JKV':'ခေါ်တဲ့ ဝိဘတ်','JKQ':'ကိုးကားခြင်း ဝိဘတ်','ETM':'နာမ်ကို ပုံဖော်တဲ့ နောက်ဆက် («…တဲ့»)','ETN':'ကြိယာကို နာမ်ဖြစ်စေတဲ့ နောက်ဆက်','EC':'ဝါကျ အပိုင်းကို ဆက်ပေးတဲ့ နောက်ဆက်','EF':'ဝါကျ အဆုံးသတ်','EP':'ရိုသေမှု ဒါမှမဟုတ် အချိန်ကို ပြတဲ့ နောက်ဆက်','XSN':'နာမ်နောက်ဆက်','XSV':'ကြိယာ ဖြစ်စေတဲ့ နောက်ဆက်','XSA':'နာမဝိသေသန ဖြစ်စေတဲ့ နောက်ဆက်'}
SPEC={'은':'«…ကတော့» — အကြောင်းအရာ ဝိဘတ်','는:JX':'«…ကတော့» — အကြောင်းအရာ ဝိဘတ်','도':'«…လည်း»','만':'«…သာ၊ …ပဲ»','에':'«…မှာ၊ …ကို» — နေရာ၊ အချိန်၊ ဦးတည်ရာ','에서':'«…မှာ၊ …က» — လုပ်ဆောင်ရာ နေရာ','으로':'«…နဲ့၊ …အဖြစ်၊ …ဆီ»','로':'«…နဲ့၊ …အဖြစ်၊ …ဆီ»','와':'«…နဲ့»','과':'«…နဲ့»','의':'«…ရဲ့»','고':'«…ပြီး၊ …ပြီးတော့»','게':'«…အောင်၊ …စွာ» — ကြိယာဝိသေသန ဖြစ်စေတယ်','면':'«…ရင်»','으면':'«…ရင်»','지만':'«…ပေမဲ့»','도록':'«…အောင်»','기':'ကြိယာကို နာမ်ဖြစ်စေတယ် («…ခြင်း»)','ㅁ':'ကြိယာကို နာမ်ဖြစ်စေတယ် («…ခြင်း»)','음':'ကြိယာကို နာမ်ဖြစ်စေတယ် («…ခြင်း»)','시':'ရိုသေမှု နောက်ဆက်','었':'အတိတ်ကာလ','았':'အတိတ်ကာလ','겠':'ခန့်မှန်းခြင်း၊ ဆန္ဒ','ㅂ니다':'ယဉ်ကျေးတဲ့ ဝါကျ အဆုံးသတ်','습니다':'ယဉ်ကျေးတဲ့ ဝါကျ အဆုံးသတ်','ㅂ시오':'ယဉ်ကျေးစွာ တိုက်တွန်းခြင်း («…ပါ»)','십시오':'ယဉ်ကျေးစွာ တိုက်တွန်းခြင်း («…ပါ»)','어야':'«…မှ» — -아야/어야 하다 «…ရမယ်»','아야':'«…မှ» — -아야/어야 하다 «…ရမယ်»','여야':'«…မှ» — -아야/어야 하다 «…ရမယ်»','어서':'«…ပြီး၊ …လို့»','아서':'«…ပြီး၊ …လို့»','여서':'«…ပြီး၊ …လို့»','어':'ကြိယာ နှစ်ခု ဆက်ပေးတဲ့ နောက်ဆက်','아':'ကြိယာ နှစ်ခု ဆက်ပေးတဲ့ နောက်ဆက်','다고':'ကိုးကားခြင်း («…လို့»)','라고':'ကိုးကားခြင်း («…လို့»)','는:ETM':'«…တဲ့» (ပစ္စုပ္ပန်)','은:ETM':'«…တဲ့» (အတိတ် ဒါမှမဟုတ် နာမဝိသေသန)','ㄴ':'«…တဲ့» (အတိတ် ဒါမှမဟုတ် နာမဝိသေသန)','ㄹ':'«…မယ့်» (အနာဂတ်)','을:ETM':'«…မယ့်» (အနာဂတ်)','지':'-지 않다/못하다 နဲ့ ငြင်းခြင်း','다':'ဝါကျ အဆုံးသတ် (ရိုးရိုး)','들':'အများကိန်း («…တွေ»)','까지':'«…အထိ»','부터':'«…ကစပြီး»','보다':'«…ထက်»','처럼':'«…လို»','마다':'«…တိုင်း»','이다':'«…ဖြစ်တယ်»','이':'','가':'','을':'','를':'','는':'','니까':'«…လို့၊ …တော့»','으니까':'«…လို့၊ …တော့»','려고':'«…ဖို့»','으려고':'«…ဖို့»','지요':'«…ပါတယ်နော်»','요':'ယဉ်ကျေးမှု ဝိဘတ်','ㄹ수록':'«…လေ …လေ»','을수록':'«…လေ …လေ»','면서':'«…ရင်း၊ …ပေမဲ့»','으면서':'«…ရင်း၊ …ပေမဲ့»','고서':'«…ပြီးမှ»','거나':'«…ဒါမှမဟုတ်»','는데':'«…ပေမဲ့၊ …တော့» — နောက်ခံ အကြောင်းကို ပြတယ်','은데':'«…ပေမဲ့၊ …တော့»','ㄴ데':'«…ပေမဲ့၊ …တော့»','려면':'«…ချင်ရင်»','으려면':'«…ချင်ရင်»','다면':'«…ဆိုရင်»','듯이':'«…သလို»','듯':'«…သလို»','자':'«…ကြစို့»','며':'«…ပြီး၊ …ရင်း»','으며':'«…ပြီး၊ …ရင်း»','이나':'«…ဒါမှမဟုတ်»','나':'«…ဒါမှမဟုတ်»','라도':'«…တောင်»','이라도':'«…တောင်»','조차':'«…တောင်»','밖에':'«…ကလွဲလို့» (ငြင်းခြင်းနဲ့)','에게':'«…ကို၊ …ဆီ» (လူ)','한테':'«…ကို၊ …ဆီ» (လူ)','께':'«…ကို» (ရိုသေ)','으로서':'«…အနေနဲ့»','로서':'«…အနေနဲ့»','으로써':'«…နဲ့၊ …ဖြင့်»','로써':'«…နဲ့၊ …ဖြင့်»','어도':'«…ပေမဲ့၊ …လည်း»','아도':'«…ပေမဲ့၊ …လည်း»','여도':'«…ပေမဲ့၊ …လည်း»','이다:VCP':'«…ဖြစ်တယ်»'}
def nj(x): return x.replace('ᆸ','ㅂ').replace('ᆫ','ㄴ').replace('ᆯ','ㄹ').replace('ᆷ','ㅁ')
def mgloss(t):
  f=nj(t.form); tag=t.tag
  if tag.startswith('E') or tag.startswith('J') or tag in('XSN',):
    g=SPEC.get(f+':'+tag[:3]) or SPEC.get(f+':'+tag) or SPEC.get(f)
    if g=='' or g is None: g=ENDN.get(tag,'')
    return f,g
  return None
def ending(t): return ('-' if t.tag.startswith('E') else '')+nj(t.form)
# ---- 낱말 찾기
def eoj_spans(text):
  return [(m.start(),m.end()) for m in re.finditer(r'\S+',text)]
def find_word(base,toks,text):
  stem=base[:-1] if base.endswith('다') else base
  hits=[]
  for i,t in enumerate(toks):
    lem=getattr(t,'lemma',t.form)
    if lem==base or t.form==base or (base.endswith('하다') and t.form==base[:-2]) or (t.form==stem and t.tag[0] in 'VN'):
      hits.append(t.start)
  if not hits:
    for m in re.finditer(re.escape(stem[:max(1,len(stem))]),text): hits.append(m.start())
  if not hits and len(stem)>=3:
    for m in re.finditer(re.escape(stem[:-1]),text): hits.append(m.start())
  return hits
def form_of(pos,text,toks,base):
  for a,b in eoj_spans(text):
    if a<=pos<b:
      e=text[a:b].strip('.,!?“”"‘’()…·「」『』')
      ts=[t for t in toks if a<=t.start<b and t.tag not in('SF','SP','SS','SE','SO','SW')]
      rest=[]; gl=[]
      seen=False
      ts2=[t for t in ts if t.start>=pos]
      lastV=max([j for j,t in enumerate(ts2) if t.tag[0]=='V' and t.tag!='VCP' or t.tag in('XSV','XSA')] or [0])
      for j,t in enumerate(ts2):
        if j==0: continue
        if j<lastV: continue
        if t.tag=='VCP': rest.append('이다'); gl.append('이다 : «…ဖြစ်တယ်»'); continue
        if t.tag.startswith('E') or t.tag.startswith('J'):
          rest.append(ending(t)); g=mgloss(t)
          if g and g[1]: gl.append(f'{ending(t)} : {g[1]}')
      f=e if not rest or e==base else f'{e} = {base} + '+' + '.join(rest)
      if not rest or e==base: gl=[]
      return e,f,gl
  return None,base,[]
miss=[];gmiss=[]
def kos(s): return ''.join(x[0] for x in s['nis'])
for k,u in U.items():
  if k=='o8': continue
  ss=u['sents']; texts=[' '.join(x[0] for x in s['nis']) for s in ss]
  toks=[K.tokenize(t) for t in texts]
  for s in ss: s['vocab']=[]; s['grammar']=[]
  for v in u.get('vocab',[]):
    base,mean,pos=v[0],v[1],v[2]
    got=None
    for i,t in enumerate(texts):
      h=find_word(base,toks[i],t)
      if h: got=(i,h); break
    if not got: miss.append((k,base)); i=0; forms=[base]; gl=[]
    else:
      i,h=got; forms=[];gl=[]
      for p in h[:3]:
        e,f,g=form_of(p,texts[i],toks[i],base)
        if f not in forms: forms.append(f); gl+= [x for x in g if x not in gl]
    note=' · '.join(gl)
    ss[i]['vocab'].append([base,mean,pos,' · '.join(forms),note,rom(base)])
  for g in u.get('grammar',[]):
    g=dict(g); g['my']=coll(g.get('my','')); g['ex']=g.get('ex','')
    exs=[re.sub(r'\(.*?\)','',x).split('→')[-1].strip() for x in re.split(r'[·/]',g['ex'])]
    keys=[x for x in exs if re.search('[가-힣]',x)]
    pick=None
    for x in keys:
      x2=re.sub(r'\s','',x)
      for i,t in enumerate(texts):
        if x2 and x2 in re.sub(r'\s','',t): pick=i;break
      if pick is not None: break
    if pick is None:
      frag=[f for f in re.findall(r'[가-힣]+',g['pt']) if f not in('명사','동사','형용사','부사','대명사','의존명사')]
      for f in sorted(frag,key=len,reverse=True):
        for i,t in enumerate(texts):
          if f in t: pick=i;break
        if pick is not None: break
    if pick is None: pick=0; gmiss.append((k,g['pt']))
    ss[pick]['grammar'].append(g)
  for i,s in enumerate(ss):
    s['rom']=rom(texts[i].replace(' \n','\n'))
    if s.get('note'): s['note']=coll(s['note'])
    s['nis']=[[a,coll(b)] for a,b in s['nis']]
    if not s['vocab']: del s['vocab']
    if not s['grammar']: del s['grammar']
  u.pop('vocab',None); u.pop('grammar',None)
print('miss',len(miss),miss[:40]); print('gmiss',[(k,p) for k,p in gmiss if len(U[k]['sents'])>1])
json.dump(D,open('tools/out/my-talklearn/DL-0005.v2.json','w'),ensure_ascii=False,indent=1)
# ---- 손으로 고칠 곳
GF={'o9':('아야',1),'o10':('주다',1),'o16':('지다',0),'o78':('받다',0),'o182':('어하다',0),'o241':('아지다',2),'o256':('아지다',0),'o266':('동사',0),'o276':('아지다',3),'o277':('뜨리',6),'o278':('시키',2)}
for k,(pt,i) in GF.items():
  ss=U[k]['sents']
  for s in ss:
    for g in list(s.get('grammar',[])):
      if pt in g['pt'] and s is ss[0] and i!=0:
        s['grammar'].remove(g); ss[i].setdefault('grammar',[]).append(g)
  for s in ss:
    if 'grammar' in s and not s['grammar']: del s['grammar']
VF={('title','주다'):(0,'드립니다 → 주다 (ရိုသေစကား 드리다)','ဒီနေရာမှာ 주다 ရဲ့ ရိုသေစကား 드리다 ကို သုံးထားတယ်။'),
('o21','다르다'):(0,'다른 = 다르다 + -ㄴ','-ㄴ : «…တဲ့» — «တခြား…» လို့ နာမ်ရှေ့မှာ သုံးတယ်။'),
('o23','슬프다'):(0,'슬퍼지는 = 슬프다 + -어지다 + -는','슬프 + -어지다 → 슬퍼지다 («ဝမ်းနည်းလာတယ်»)။ ㅡ သံ ပျောက်သွားတယ်။'),
('o66','다르다'):(0,'달라집니다 = 다르다 + -아지다 + -ㅂ니다','르 ပုံစံ ပြောင်းတဲ့ ကြိယာပါ — 다르 + -아 → 달라။ 달라지다 = «ပြောင်းသွားတယ်၊ ကွဲပြားလာတယ်»။'),
('o153','힘(이) 들다'):(0,'힘이 듭니다 = 힘 + 이 + 들다 + -ㅂ니다','들다 ရဲ့ ㄹ က -ㅂ니다 ရှေ့မှာ ပျောက်တယ် (들 → 듭니다)။ «ပင်ပန်းတယ်၊ ခက်တယ်»။'),
('o157','돕다'):(0,'도와줄 = 돕다 + -아 + 주다 + -ㄹ','ㅂ ပုံစံ ပြောင်းတဲ့ ကြိယာပါ — 돕 + -아 → 도와။ 도와주다 = «ကူညီပေးတယ်»။'),
('o242','살다'):(0,'사는 = 살다 + -는','살다 ရဲ့ ㄹ က -는 ရှေ့မှာ ပျောက်တယ် (살 → 사는)။'),
('o246','크다'):(0,'커지고 = 크다 + -어지다 + -고','크 + -어지다 → 커지다 («ကြီးလာတယ်»)။ ㅡ သံ ပျောက်သွားတယ်။')}
for (k,w),(i,f,n) in VF.items():
  for s in U[k]['sents']:
    for v in s.get('vocab',[]):
      if v[0]==w: v[3]=f; v[4]=n
# ---- 같은 문법 이름 = 같은 설명 (o8 먼저, 그다음 책 차례)
order=['o8']+[k for k in U if k!='o8']
first={}
for k in order:
  for s in U[k]['sents']:
    for g in s.get('grammar',[]): first.setdefault(g['pt'],g['my'])
for k in U:
  for s in U[k]['sents']:
    for g in s.get('grammar',[]): g['my']=first[g['pt']]
D['_register']='spoken'
json.dump(D,open('tools/out/my-talklearn/DL-0005.v2.json','w'),ensure_ascii=False,indent=1)
print('grammar names',len(first))
