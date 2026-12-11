import json,glob,sys,render,os
out=[]
for book in sys.argv[1:]:
 for f in sorted(glob.glob(f'/home/claude/sb/ko/{book}/*.json')):
  st=os.path.basename(f)[:-5]; pages=json.load(open(f))
  for i,p in enumerate(pages,1):
    img=f'/home/claude/rev/{book}/{st}/{i:02d}.jpg'
    if not os.path.exists(img) or not p.get('boxes'): continue
    bs=p['boxes']; render.render(img,bs)
    for j,(b,d) in enumerate(zip(bs,render.render.drawn)):
      if not d or not d.get('lines'): continue
      x0,y0,x1,y1=d['box']; W,H=x1-x0,y1-y0
      lx0=min(l[0] for l in d['lines']); lx1=max(l[2] for l in d['lines']); ly0=min(l[1] for l in d['lines']); ly1=max(l[3] for l in d['lines'])
      wu=(lx1-lx0)/W; hu=(ly1-ly0)/H
      dx=((lx0+lx1)/2-(x0+x1)/2)/W; dy=((ly0+ly1)/2-(y0+y1)/2)/H
      tags=[]
      if d['size']<15 and wu<0.8 and hu<0.85: tags.append(f'작음+자리남음(폭{wu:.0%} 높이{hu:.0%})')
      if d['size']<15 and wu<0.8 and hu>=0.85: tags.append(f'작음·줄짧음(폭{wu:.0%})')
      if abs(dx)>0.08: tags.append(f'옆쏠림{dx:+.0%}')
      if abs(dy)>0.12: tags.append(f'위아래쏠림{dy:+.0%}')
      if d.get('overflow'): tags.append('넘침')
      if tags: out.append((book,st[:12],i,j,d['size'],' '.join(tags),b['ko'][:14].replace('\n','/')))
    R=[b['rect'] for b in bs if b.get('rect')]
    for a in range(len(R)):
      for c in range(a+1,len(R)):
        A,B=R[a],R[c]; w=min(A[2],B[2])-max(A[0],B[0]); h=min(A[3],B[3])-max(A[1],B[1])
        if w>2 and h>2: out.append((book,st[:12],i,f'{a}x{c}',0,f'겹침 {w}x{h}',''))
for o in out: print(*o,sep=' | ')
print('합계',len(out))
