import sys
from PIL import Image
# stack.py v "p:y0:y1:x0:x1" ...  fractions of original image
v=sys.argv[1]; ims=[]
for a in sys.argv[2:]:
    p,y0,y1,x0,x1=a.split(':'); im=Image.open(f'img{v}/{int(p):03d}.png').convert('L'); w,h=im.size
    c=im.crop((int(w*float(x0)),int(h*float(y0)),int(w*float(x1)),int(h*float(y1))))
    r=1300/c.size[0]; ims.append(c.resize((1300,int(c.size[1]*r)),Image.LANCZOS))
H=sum(i.size[1]+8 for i in ims); out=Image.new('L',(1300,H),128); y=0
for i in ims: out.paste(i,(0,y)); y+=i.size[1]+8
out.save('/tmp/s.png'); print(out.size)
