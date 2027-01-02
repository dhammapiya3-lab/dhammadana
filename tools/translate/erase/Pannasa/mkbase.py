"""덮개 판(e23a178) → fm/base/*.json : seed 상자에는 글자 인식 자리(data/ocr bbox)로 네모를 줌. 없으면 region_masks"""
import json,glob,os,subprocess,sys
sys.path.insert(0,'/home/claude/sb/pipeline')
import numpy as np
from PIL import Image
B='Pannasa'; SB='/home/claude/sb'; os.makedirs('/home/claude/pn/base',exist_ok=True)
SEED={}
NO=[]
for f in sorted(glob.glob(f'{SB}/ko/{B}/*.json')):
    s=os.path.basename(f); d=json.loads(subprocess.check_output(['git','-C',SB,'show',f'e23a178:ko/{B}/{s}'])); oc=json.load(open(f'{SB}/data/ocr/{B}/{s}'))
    for n,p in enumerate(d,1):
        o=next((q for q in oc if q['img']==p['img']),None); z=(o['size'][0] if o else 2645)/800
        for i,b in enumerate(p['boxes']):
            if not b.get('rect'):
                sd=b['seed']; sd=sd[0] if isinstance(sd[0],(list,tuple)) else sd
                if (s[:2],n,i) in SEED: b['rect']=SEED[(s[:2],n,i)]
                else:
                    c=[[round(v/z) for v in q['bbox']] for q in (o or {}).get('boxes',[]) if q.get('bbox') and (q.get('seed')==b['seed'] or (q['bbox'][0]/z-6<=sd[0]<=q['bbox'][2]/z+6 and q['bbox'][1]/z-6<=sd[1]<=q['bbox'][3]/z+6))]
                    e=[q for q in (o or {}).get('boxes',[]) if q.get('seed')==b['seed']]
                    if e: c=[[round(v/z) for v in e[0]['bbox']]]
                    if c: b['rect']=min(c,key=lambda r:(r[2]-r[0])*(r[3]-r[1])); b['rs']='ocr'
                    else:
                        from render import region_masks
                        import cv2; im=cv2.imread(f'/home/claude/rev/{B}/{s[:-5]}/{n:02d}.jpg')
                        try: full,_=region_masks(im,sd); ys,xs=np.nonzero(full); b['rect']=[int(xs.min())+4,int(ys.min())+4,int(xs.max())-4,int(ys.max())-4]; b['rs']='reg'
                        except Exception as ex: b['rect']=[sd[0]-60,sd[1]-20,sd[0]+60,sd[1]+20]; b['rs']='fail '+str(ex)[:60]
                    NO.append((f'{s[:2]}-{n}',i,b.pop('rs'),b['rect'],b['ko'][:14]))
            b.setdefault('align','center'); b.setdefault('em',16)
        p['boxes']=[b for b in p['boxes'] if b['ko'].strip()]
    for p_ in d:   # 운영자가 정한 표기 (2027-01-02): 산 이름은 원작(Sineru)대로 시네루 산, 끄샤뜨리야는 캇띠야
        for b_ in p_['boxes']: b_['ko']=b_['ko'].replace('수메루 산','시네루 산').replace('수미산','시네루 산').replace('끄샤뜨리야','캇띠야')
    json.dump(d,open(f'/home/claude/pn/base/{s}','w'),ensure_ascii=False,indent=1)
import collections; print(collections.Counter(x[2][:4] for x in NO)); [print(*x) for x in NO if x[2]!='ocr']
