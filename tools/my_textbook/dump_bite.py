import fitz,sys,collections
d=fitz.open(sys.argv[1]);out=[]
NAMES={649:'사이몬',647:'규인',635:'현정'}
cnt=collections.Counter()
for pi,p in enumerate(d):
    W=p.rect.width; halves=[(0,W/2),(W/2,W)]
    infos=p.get_image_info(xrefs=True)
    for hi,(x0,x1) in enumerate(halves):
        items=[]
        for im in infos:
            b=im['bbox'];cx=(b[0]+b[2])/2
            if not(x0<=cx<x1):continue
            w=b[2]-b[0];h=b[3]-b[1]
            if w<25 and h<25:
                cnt[im['xref']]+=1
                items.append((round(b[1]+2),b[0],'@'+NAMES.get(im['xref'],'X%d'%im['xref'])))
            else: items.append((round(b[1]),b[0],'[IMG]'))
        for b in p.get_text('dict')['blocks']:
            if b['type']!=0:continue
            for l in b['lines']:
                cx=(l['bbox'][0]+l['bbox'][2])/2
                if not(x0<=cx<x1):continue
                t=''.join(s['text'] for s in l['spans']).strip()
                if t: items.append((round(l['bbox'][1]),l['bbox'][0],t))
        items.sort()
        out.append(f'\n===== PDF {pi+1}{"ab"[hi]} =====')
        prev=None;buf=[]
        for y,x,t in items:
            if prev is not None and abs(y-prev)<=4: buf[-1]+='  '+t
            else: buf.append(t)
            prev=y
        out+=buf
open(sys.argv[2],'w').write('\n'.join(out))
print(cnt)
