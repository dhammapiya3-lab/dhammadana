# 손으로 쓴 낱말 풀이 묶음 넣기: python3 tools/my_talklearn_hand.py <ID> 묶음.json — {"date":…, "units":{열쇠:{"v":{낱말:풀이 또는 [문장 속 꼴, 풀이]}, "rom":[문장 로마자…], "nis":{"문장.조각":미얀마어}, "add":{"문장":[[기본형, 뜻, 품사, 꼴, 풀이, 로마자]…]}, "mean":{낱말:뜻}}}, "g":{문법 이름:설명}} — 잠언의 낱말을 빠짐없이 써야 넣음, 넣은 잠언에 hand
# add: 자동 초안이 빠뜨린 낱말을 그 문장 vocab 끝에 더함(풀이까지 적으므로 v 에 다시 쓰지 않아도 됨), mean: 낱말 뜻(둘째 칸)을 고침 (2026-12-19)
import json,sys,datetime
P=f'content/my-talklearn/{sys.argv[1]}.json'
D=json.load(open(P)); U=D['units']; B=json.load(open(sys.argv[2]))
bad=0
for k,x in B.get('units',{}).items():
  u=U[k]; done=set()
  for i,ws in x.get('add',{}).items():
    for w in ws:
      assert len(w)==6, w
      if any(v[0]==w[0] for s in u['sents'] for v in s.get('vocab',[])): print('이미 있는 낱말',k,w[0]); bad+=1; continue
      u['sents'][int(i)].setdefault('vocab',[]).append(w); done.add(w[0])
  for s in u['sents']:
    for v in s.get('vocab',[]):
      if v[0] in x.get('mean',{}): v[1]=x['mean'][v[0]]
  for s in u['sents']:
    for v in s.get('vocab',[]):
      if v[0] in x.get('v',{}) and v[0] not in done:
        y=x['v'][v[0]]
        if isinstance(y,list): v[3],v[4]=y
        else: v[4]=y
        done.add(v[0])
  for w in x.get('v',{}):
    if w not in done: print('없는 낱말',k,w); bad+=1
  allv=[v[0] for s in u['sents'] for v in s.get('vocab',[])]
  for w in allv:
    if w not in x.get('v',{}) and w not in done: print('풀이 안 씀',k,w); bad+=1
  for i,r in enumerate(x.get('rom',[])):
    if r: u['sents'][i]['rom']=r
  for ij,t in x.get('nis',{}).items():
    i,j=map(int,ij.split('.')); u['sents'][i]['nis'][j][1]=t
  u['hand']=B.get('date','2026-12-19')
for pt,my in B.get('g',{}).items():
  n=0
  for u in U.values():
    for s in u['sents']:
      for g in s.get('grammar',[]):
        if g['pt']==pt: g['my']=my; n+=1
  if not n: print('없는 문법',pt); bad+=1
if bad: sys.exit('멈춤')
json.dump(D,open(P,'w'),ensure_ascii=False,indent=1); print('넣음',len(B.get('units',{})))
