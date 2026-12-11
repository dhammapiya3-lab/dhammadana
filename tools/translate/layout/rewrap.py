import json,glob,sys,os,re,render,copy
book=sys.argv[1]; write='-w' in sys.argv
def wrap(par,k):
  ws=par.split(' '); L=[]; cur=''
  for w in ws:
    if cur and len(cur)+1+len(w)>k: L.append(cur); cur=w
    else: cur=(cur+' '+w) if cur else w
  L.append(cur); return '\n'.join(L)
tot=0
for f in sorted(glob.glob(f'/home/claude/sb/ko/{book}/*.json')):
  st=os.path.basename(f)[:-5]; pages=json.load(open(f)); ch=False
  for i,p in enumerate(pages,1):
    img=f'/home/claude/rev/{book}/{st}/{i:02d}.jpg'
    if not os.path.exists(img) or not p.get('boxes'): continue
    bs=p['boxes']; render.render(img,bs); D=render.render.drawn
    for j,(b,d) in enumerate(zip(bs,D)):
      if not d or not d.get('lines') or d['size']>=15: continue
      x0,y0,x1,y1=d['box']; W=x1-x0
      wu=(max(l[2] for l in d['lines'])-min(l[0] for l in d['lines']))/W
      t=b['ko']
      if wu>=0.8 or '위깔라' in t or '•' in t or re.search(r':\s*\n|^\s*\d+\.|→|\n  ',t,re.M) : continue
      pars=[re.sub(r'\s*\n\s*',' ',x).strip() for x in t.split('\n\n')]
      if len(t.split('\n'))<3: continue
      best=(d['size'],t)
      for k in range(8,60):
        nt='\n\n'.join(wrap(x,k) for x in pars)
        bb=copy.deepcopy(bs); bb[j]['ko']=nt
        render.render(img,bb); dd=render.render.drawn[j]
        if dd and not dd.get('overflow') and dd['size']>best[0]+0.4 and not render.render.qa: best=(dd['size'],nt)
      if best[1]!=t:
        tot+=1; print(f'{st[:14]} {i}쪽 #{j}: {d["size"]} → {best[0]}')
        if write: b['ko']=best[1]; ch=True
  if ch: open(f,'w').write(json.dumps(pages,ensure_ascii=False,indent=1))
print('합계',tot)
