import json,glob,os,subprocess,time
from concurrent.futures import ThreadPoolExecutor
B='Foremost-Monks';os.makedirs(B,exist_ok=True);J=[]
for f in sorted(glob.glob(f'/home/claude/sb/ko/{B}/*.json')):
    s=os.path.basename(f)[:-5]
    J+=[(s,n) for n in range(1,len(json.load(open(f)))+1)]
def g(a):
    s,n=a;o=f'{B}/{s[:2]}-{n:02d}.jpg'
    for k in range(3):
        if subprocess.run(['curl','-sf','-m','90','-o',o,f'https://files.dhammadana.kr/storybooks/{B}/{s}/big/{n:02d}.jpg?v={int(time.time())}']).returncode==0: return
    return a
with ThreadPoolExecutor(8) as p: R=[r for r in p.map(g,J) if r]
print(len(J),'못받음',len(R),R[:5])
