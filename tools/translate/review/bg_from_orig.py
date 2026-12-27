"""반떼 지: PDF 없이 storybooks-orig 가지에서 원본을 받아 작업 자리 준비 (2026-12-27). python3 bg_from_orig.py 16 17 18 …
cache/orig(큰 원본) + /home/claude/pdf/raw/i-NNN.jpg + /home/claude/tr/bg/seq.json 을 만든다. 그다음 pipeline/preview.py Bhante-G <이야기>.htm … → review/Bhante-G 를 /home/claude/rev/ 로 옮김 → bg_blk.py"""
import json,os,sys,subprocess,shutil
SB='/home/claude/sb'; O='/home/claude/orig_bg'
b=json.load(open(f'{SB}/data/catalog.json'))['books']['Bhante-G']['stories']
seq=[(s[:-4],i,x['img']) for s,v in sorted(b.items()) for i,x in enumerate([x for x in v['items'] if 'img' in x],1)]; assert len(seq)==379
os.makedirs('/home/claude/tr/bg',exist_ok=True); os.makedirs('/home/claude/pdf/raw',exist_ok=True); json.dump(seq,open('/home/claude/tr/bg/seq.json','w'))
r=lambda *a: subprocess.run(a,check=True)
if not os.path.exists(O): r('git','clone','-q','--depth','1','--filter=blob:none','--no-checkout','-b','storybooks-orig','https://github.com/dhammapiya3-lab/dhammadana',O)
r('git','-C',O,'sparse-checkout','set','--no-cone',*[f'/Bhante-G/images/{s}-*' for s in sys.argv[1:]]); r('git','-C',O,'checkout','-q')
k=0
for n,(s,i,img) in enumerate(seq,1):
    if s[:2] in sys.argv[1:]:
        d=f'{SB}/cache/orig/Bhante-G/{img}'; os.makedirs(os.path.dirname(d),exist_ok=True); shutil.copy(f'{O}/Bhante-G/{img}',d); shutil.copy(d,f'/home/claude/pdf/raw/i-{n:03d}.jpg'); k+=1
print(k,'장')
