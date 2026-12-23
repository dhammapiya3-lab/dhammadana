"""python3 addx.py 번호… : left.json 의 번호를 extra.json 에 더함 (번호c = 테두리에 붙은 글자도 자름)"""
import json,sys,os
L=json.load(open('/tmp/w/left.json')); f='/home/claude/jm/extra.json'; E=json.load(open(f)) if os.path.exists(f) else {}
for a in sys.argv[1:]:
    k,t,w,r=L[int(a.rstrip('c'))]; E.setdefault(k,[]).append([round(v,1) for v in r]+([1] if a.endswith('c') else [])); print(k,end=' ')
json.dump(E,open(f,'w'))
