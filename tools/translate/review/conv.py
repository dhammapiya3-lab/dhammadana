"""밝은 바탕 위 덮개(cover 색) 상자를 '영어만 지우기'(cover:null thr 120 grow 3 whole)로 바꿈. 글씨 크기·줄 수가 같은 상자만 바꿈.
python3 tools/translate/review/conv.py 책 이야기.. [--dry]   (label 상자·어두운 덮개는 그대로)"""
import json,glob,os,sys,copy
from _p import SB,REV
import render as R
book=sys.argv[1]; sids=[a for a in sys.argv[2:] if not a.startswith('--')]; dry='--dry' in sys.argv
def drawn(src,boxes):
    R.render(src,boxes); d=getattr(R.render,'drawn',None); return d
tot=0
for sid in sids:
    f=f'{SB}/ko/{book}/{sid}.json'; pages=json.load(open(f)); ch=0
    for n,pg in enumerate(pages,1):
        src=f'{REV}/{book}/{sid}/{n:02d}.jpg'
        for i,b in enumerate(pg['boxes']):
            c=b.get('cover')
            if not c or b.get('label') or not b.get('rect') or sum(c)/3<200: continue
            sig=lambda d:[(round(x['size'],1),len(x['texts'])) for x in d]
            d0=sig(drawn(src,pg['boxes']))
            nb=copy.deepcopy(pg['boxes']); nb[i].update(cover=None,thr=120,grow=3,whole=True)
            d1=sig(drawn(src,nb)); ok=d0==d1
            print(sid,n,i,'바꿈' if ok else '그대로', '' if ok else (d0,d1))
            if ok: pg['boxes']=nb; ch+=1
    tot+=ch
    if not dry: json.dump(pages,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('바꾼 상자',tot)
