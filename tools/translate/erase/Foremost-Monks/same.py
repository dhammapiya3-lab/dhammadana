"""글자가 기준 판과 같은지(상자 차례·줄바꿈은 따지지 않음)"""
import json,glob,subprocess,re
from collections import Counter
n=0
for f in sorted(glob.glob('/home/claude/sb/ko/Foremost-Monks/*.json')):
    a=json.load(open(f)); b=json.loads(subprocess.check_output(['git','-C','/home/claude/sb','show','08d3b3a:'+f.split('/sb/')[1]]))
    w=lambda p:Counter(' '.join(x['ko'] for x in p['boxes']).split())
    g=lambda p:Counter(re.sub(r'\s','',''.join(x['ko'] for x in p['boxes'])))
    for i,(x,y) in enumerate(zip(a,b),1):
        if g(x)!=g(y): n+=1; print('글자 다름',f.split('/')[-1],i,g(x)-g(y),g(y)-g(x))
        elif w(x)!=w(y): print('띄어쓰기 다름',f.split('/')[-1],i,dict(w(x)-w(y)),dict(w(y)-w(x)))
print('글자 다른 쪽',n)
