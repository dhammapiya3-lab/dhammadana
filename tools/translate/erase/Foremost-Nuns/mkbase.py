"""덮개 판(HEAD) → fn/base/*.json : seed 상자에 네모를 주고, 글 없는 덮개 상자는 뺌"""
import json,glob,os,subprocess
B='Foremost-Nuns'; SB='/home/claude/sb'; os.makedirs('/home/claude/fn/base',exist_ok=True)
SEED={('01',6,0):[210,334,598,413],('13',1,0):[93,158,358,293],('13',3,0):[105,361,305,416],('13',3,1):[500,361,695,416],('13',4,0):[298,64,502,102],('13',5,0):[295,210,511,302],('13',6,0):[473,99,693,215],
('13',7,0):[75,93,170,128],('13',7,1):[612,83,750,147],('13',7,2):[58,343,181,380],('13',7,3):[610,343,750,380],('13',8,0):[95,372,706,411],('13',9,0):[75,121,283,266],('13',11,0):[469,134,717,311],('13',11,1):[299,249,368,280],('13',13,0):[147,343,656,407]}
for f in sorted(glob.glob(f'{SB}/ko/{B}/*.json')):
    s=os.path.basename(f); d=json.loads(subprocess.check_output(['git','-C',SB,'show',f'd883bca:ko/{B}/{s}']))
    for n,p in enumerate(d,1):
        for i,b in enumerate(p['boxes']):
            if not b.get('rect'): b['rect']=SEED[(s[:2],n,i)]
            b.setdefault('align','center'); b.setdefault('em',16)
        p['boxes']=[b for b in p['boxes'] if b['ko'].strip()]
    json.dump(d,open(f'/home/claude/fn/base/{s}','w'),ensure_ascii=False,indent=1)
