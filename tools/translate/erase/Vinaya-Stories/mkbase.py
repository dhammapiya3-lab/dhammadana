"""덮개 판(HEAD) → fn/base/*.json : seed 상자에 네모를 주고, 글 없는 덮개 상자는 뺌"""
import json,glob,os,subprocess
B='Vinaya-Stories'; SB='/home/claude/sb'; os.makedirs('/home/claude/vs/base',exist_ok=True)
SEED={}
for f in sorted(glob.glob(f'{SB}/ko/{B}/*.json')):
    s=os.path.basename(f); d=json.loads(subprocess.check_output(['git','-C',SB,'show',f'2306b7a:ko/{B}/{s}']))
    for n,p in enumerate(d,1):
        for i,b in enumerate(p['boxes']):
            if not b.get('rect'): b['rect']=SEED[(s[:2],n,i)]
            b.setdefault('align','center'); b.setdefault('em',16)
        p['boxes']=[b for b in p['boxes'] if b['ko'].strip()]
    json.dump(d,open(f'/home/claude/vs/base/{s}','w'),ensure_ascii=False,indent=1)
