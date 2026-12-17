import fitz,sys
d=fitz.open(sys.argv[1]);out=[]
for pi,p in enumerate(d):
    links=[(fitz.Rect(l['from']),l.get('uri')) for l in p.get_links() if l.get('uri')]
    out.append(f'\n===== P{pi+1} =====')
    items=[]
    for b in p.get_text('dict')['blocks']:
        if b['type']==1: items.append((round(b['bbox'][1]),b['bbox'][0],'[IMG]'));continue
        for l in b['lines']:
            parts=[]
            for s in l['spans']:
                t=s['text']
                r=fitz.Rect(s['bbox'])
                u=[uri for lr,uri in links if lr.intersects(r) and (lr&r).get_area()>0.5*r.get_area()]
                if u and t.strip(): t=f'{t}<{u[0]}>'
                parts.append(t)
            t=''.join(parts).strip()
            if t: items.append((round(l['bbox'][1]),l['bbox'][0],t))
    items.sort()
    prev=None;buf=[]
    for y,x,t in items:
        if prev is not None and abs(y-prev)<=3: buf[-1]+='  '+t
        else: buf.append(t)
        prev=y
    out+=buf
open(sys.argv[2],'w').write('\n'.join(out))
