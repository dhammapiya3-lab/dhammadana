"""python3 up1.py 편-쪽…|all : 두 갈래로 p1.py (all = refit.json 의 모든 쪽)"""
import sys,json,subprocess
K=sys.argv[1:]
if K==['all']: K=sorted({k.split(':')[0] for k in json.load(open('refit.json'))})
S=sorted({k[:2] for k in K}); 
for s in range(0,len(K),60): print(subprocess.run(['python3','p1.py',*K[s:s+60]],capture_output=True,text=True).stderr[-800:],end='')
