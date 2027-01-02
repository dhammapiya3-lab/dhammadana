"""python3 addfl.py '3 10-18 …' : x3sheet 번호의 조각을 fl3.json 에 낱말로 더함(지우고, 가운데도 다시 잼)"""
import json,sys,re,os,shutil
sys_argv=sys.argv[1]; S=set()
for t in sys_argv.split():
    a,*b=t.split('-'); S|=set(range(int(a),int(b[0] if b else a)+1))
X=json.load(open('/tmp/w/x3.json')); I=json.load(open('/tmp/w/x3i.json')); F=json.load(open('/tmp/w/fl3.json')); A=json.load(open('/home/claude/fm/addfl.json')) if os.path.exists('/home/claude/fm/addfl.json') else {}
oc={}
import glob
def voc(k):
    f=glob.glob(f'/home/claude/sb/data/ocr/Foremost-Monks/{k[:2]}-*.json')[0]; d=json.load(open(f))[int(k[3:])-1]
    w=sorted(v for v in re.findall('[a-z]+',' '.join(b.get('en','') for b in d['boxes']).lower()+' '+' '.join(map(str,d.get('loose',[]))).lower()) if len(v)>3); return w[0] if w else 'size'
for j in sorted(S):
    k,i=I[j]; q=X[k][i]; w=[q[0]+1.5,q[1]+1.5,q[2]-1.5,q[3]-1.5,voc(k)]; F.setdefault(k,[]).append(w); A.setdefault(k,[]).append(w)
json.dump(F,open('/tmp/w/fl3.json','w'),ensure_ascii=False); json.dump(A,open('/home/claude/fm/addfl.json','w'),ensure_ascii=False); os.remove('/tmp/w/x3.json'); print(len(S),sorted(A))
