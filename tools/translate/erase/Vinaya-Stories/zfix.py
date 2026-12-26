"""획 조각(patchz)을 쓰는 쪽: 지우개를 모두 빼고 조각 하나로. snap/f2(글 자리) → snap/f3"""
import json,glob,os
PZ=json.load(open('patchz.json')); os.makedirs('snap/f3',exist_ok=True); LIGHT={'38-10','38-1','38-2','38-3','38-4','38-5','38-6','38-7','38-8','38-13','38-14','38-15','32-39'}|{'12-5','20-12','26-4'}
for f in sorted(glob.glob('snap/f2/*.json')):
    s=os.path.basename(f)[:2]; d=json.load(open(f))
    for n,p in enumerate(d,1):
        k=f'{s}-{n}'
        if k in PZ:
            B=[b for b in p['boxes'] if b['ko'].strip()]
            for b in B: b['wipe']=[]; b.pop('patch',None); b.pop('patch_rect',None)
            p['boxes']=[{'rect':PZ[k],'ko':' ','align':'center','em':12,'shape':'box','manual':True,'patch':f'fix/Vinaya-Stories/patch/{k}.jpg','patch_rect':PZ[k]}]+B
        if k in LIGHT:
            for b in p['boxes']:
                if b['ko'].strip(): b['dark']=True
        elif k in PZ and k!='23-10':
            for b in p['boxes']: b.pop('dark',None)
    json.dump(d,open(f'snap/f3/{os.path.basename(f)}','w'),ensure_ascii=False,indent=1)
