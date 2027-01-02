"""python3 addx2.py x|l '번호…' : x3sheet(x) / lf(l) 번호를 extra.json 에 (그 네모만 지움)"""
import json,sys
S=set()
for t in sys.argv[2].split():
    a,*b=t.split('-'); S|=set(range(int(a),int(b[0] if b else a)+1))
E=json.load(open('extra.json'))
if sys.argv[1]=='x':
    X=json.load(open('/tmp/w/x3.json')); I=json.load(open('/tmp/w/x3i.json')); G=[(I[j][0],X[I[j][0]][I[j][1]]) for j in S]
else: L=json.load(open('/tmp/w/left.json')); G=[(L[j][0],L[j][3]) for j in S]
for k,r in G: E.setdefault(k,[]).append([round(float(v),1) for v in r])
json.dump(E,open('extra.json','w')); print(len(G))
