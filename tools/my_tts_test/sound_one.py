import json,sys
o=json.load(open(sys.argv[2]));s=json.load(open(f'content/my-tts/{sys.argv[1]}.script.json'))
c=[x for x in s['ch'] if x['n']==o['n']][0]
print('문단',len(o['ps']),len(c['ps']),'hash',o['hash']==c['hash'],'길이',o['dur'])
bad=0;prev=0;r=[]
for a,b in zip(o['ps'],c['ps']):
  w=a['w'];n=sum(map(len,b['s']));t=a['t']
  p=[]
  if (a['b'],a['p'])!=(b['b'],b['p']):p.append('자리')
  if t<prev-.05:p.append('겹침')
  prev=t+a['d']
  if not w:p.append('낱말 없음')
  elif any(w[i+1][0]<w[i][0] or w[i+1][1]<w[i][1] for i in range(len(w)-1)):p.append('낱말 차례')
  elif w[-1][0]>n+len(b['s']):p.append('글자 넘침')
  v=n/a['d'];r.append(v)
  if p or v<6 or v>22 :bad+=1;print(a['b'],a['p'],p,round(v,1),n,a['d'],''.join(b['s'])[:60])
print('확인할 곳',bad,'초당 글자',min(r),sum(r)/len(r),max(r),'낱말',sum(len(a['w']) for a in o['ps']))
