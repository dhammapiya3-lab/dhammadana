import re
CHO='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNG=['a','ae','ya','yae','eo','e','yeo','ye','o','wa','wae','oe','yo','u','wo','we','wi','yu','eu','ui','i']
JONG=['','ㄱ','ㄲ','ㄳ','ㄴ','ㄵ','ㄶ','ㄷ','ㄹ','ㄺ','ㄻ','ㄼ','ㄽ','ㄾ','ㄿ','ㅀ','ㅁ','ㅂ','ㅄ','ㅅ','ㅆ','ㅇ','ㅈ','ㅊ','ㅋ','ㅌ','ㅍ','ㅎ']
ON={'ㄱ':'g','ㄲ':'kk','ㄴ':'n','ㄷ':'d','ㄸ':'tt','ㄹ':'r','ㅁ':'m','ㅂ':'b','ㅃ':'pp','ㅅ':'s','ㅆ':'ss','ㅇ':'','ㅈ':'j','ㅉ':'jj','ㅊ':'ch','ㅋ':'k','ㅌ':'t','ㅍ':'p','ㅎ':'h'}
CO={'':'','ㄱ':'k','ㄴ':'n','ㄷ':'t','ㄹ':'l','ㅁ':'m','ㅂ':'p','ㅇ':'ng'}
SPLIT={'ㄳ':('ㄱ','ㅅ'),'ㄵ':('ㄴ','ㅈ'),'ㄶ':('ㄴ','ㅎ'),'ㄺ':('ㄹ','ㄱ'),'ㄻ':('ㄹ','ㅁ'),'ㄼ':('ㄹ','ㅂ'),'ㄽ':('ㄹ','ㅅ'),'ㄾ':('ㄹ','ㅌ'),'ㄿ':('ㄹ','ㅍ'),'ㅀ':('ㄹ','ㅎ'),'ㅄ':('ㅂ','ㅅ')}
SIMP={'ㄳ':'ㄱ','ㄵ':'ㄴ','ㄶ':'ㄴ','ㄺ':'ㄱ','ㄻ':'ㅁ','ㄼ':'ㄹ','ㄽ':'ㄹ','ㄾ':'ㄹ','ㄿ':'ㅂ','ㅀ':'ㄹ','ㅄ':'ㅂ'}
REP={'ㄲ':'ㄱ','ㅋ':'ㄱ','ㅅ':'ㄷ','ㅆ':'ㄷ','ㅈ':'ㄷ','ㅊ':'ㄷ','ㅌ':'ㄷ','ㅎ':'ㄷ','ㅍ':'ㅂ'}
ASP={'ㄱ':'ㅋ','ㄷ':'ㅌ','ㅂ':'ㅍ','ㅈ':'ㅊ'}
def dec(w):
  out=[]
  for ch in w:
    c=ord(ch)-0xAC00
    if 0<=c<11172: out.append([CHO[c//588],c%588//28,JONG[c%28]])
    else: out.append(ch)
  return out
def word(w):
  s=dec(w)
  syl=[x for x in s if isinstance(x,list)]
  for i in range(len(syl)-1):
    a,b=syl[i],syl[i+1]; c=a[2]; o=b[0]
    if not c: continue
    if o=='ㅇ':
      if c=='ㅇ': continue
      if c=='ㅎ': a[2]=''; continue
      if c in ('ㄶ','ㅀ'): a[2]=''; b[0]=SPLIT[c][0]; continue   # 잃어 [이러] ireo · 많아 [마나] mana
      if c in SPLIT: a[2],b[0]=SPLIT[c]
      else:
        if c in ('ㄷ','ㅌ') and b[1]==20: b[0]='ㅈ' if c=='ㄷ' else 'ㅊ'
        else: b[0]=c
        a[2]=''
      continue
    if o=='ㅎ' and (REP.get(c,c) in ASP or SIMP.get(c,c) in ASP):
      cc=SIMP.get(c,c); cc=REP.get(cc,cc)
      if cc in ASP: b[0]=ASP[cc]; a[2]=SPLIT[c][0] if c in SPLIT and c not in ('ㄺ',) else ''; continue
    if c in ('ㅎ','ㄶ','ㅀ') and o in ASP:
      b[0]=ASP[o]; a[2]='' if c=='ㅎ' else SPLIT[c][0]; continue
    cc=SIMP.get(c,c); cc=REP.get(cc,cc); a[2]=cc
    if o=='ㄹ':
      if cc in ('ㄴ','ㄹ'): a[2]='ㄹ'; b[0]='ㄹ'; continue
      b[0]='ㄴ'
    if b[0] in ('ㄴ','ㅁ'):
      if cc=='ㄱ': a[2]='ㅇ'
      elif cc=='ㄷ': a[2]='ㄴ'
      elif cc=='ㅂ': a[2]='ㅁ'
      elif cc=='ㄹ' and b[0]=='ㄴ': b[0]='ㄹ'
  r=''; prevl=False
  for x in s:
    if isinstance(x,list):
      on=ON[x[0]]
      if x[0]=='ㄹ' and prevl: on='l'
      cc=SIMP.get(x[2],x[2]); cc=REP.get(cc,cc)
      r+=on+JUNG[x[1]]+CO[cc]; prevl=(cc=='ㄹ')
    else: r+=x; prevl=False
  return r
def rom(t): return re.sub(r'[가-힣]+',lambda m:word(m.group()).replace('ttt','tt'),t)   # 삿따 satta
if __name__=='__main__':
  for t in ['내가 무엇을 하고 싶은지 분명하고 확실하게 알도록 하십시오.','그러면 하루해가 질 때마다 목표에 더 가까워져 있을 것입니다.','독립','신라','좋아요','많다','굳이','같이','읽다','닭이','앉아','국물','입니다','삶','설날','몰라요','젊은이']: print(rom(t))
