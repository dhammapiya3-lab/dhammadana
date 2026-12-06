import sys
from PIL import Image
v=sys.argv[1]; ps=[int(x) for x in sys.argv[2].split(',')]
W=900; rows=[]
for p in ps:
    im=Image.open(f'img{v}/{p:03d}.png').convert('L'); w,h=im.size
    c=im.crop((0,0,w,int(h*0.09))).resize((W,int(W*h*0.09/w)))
    rows.append(c)
H=sum(r.size[1] for r in rows); out=Image.new('L',(W,H),255); y=0
for r in rows: out.paste(r,(0,y)); y+=r.size[1]
out.save(sys.argv[3])
