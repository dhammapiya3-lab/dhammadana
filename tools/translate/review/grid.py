import sys
from PIL import Image, ImageDraw
src,out=sys.argv[1],sys.argv[2]; box=[int(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else None
im=Image.open(src).convert('RGB')
if box: x0,y0,x1,y1=box
else: x0,y0,x1,y1=0,0,*im.size
c=im.crop((x0,y0,x1,y1)); sc=max(1,int(1000/(x1-x0))); c=c.resize(((x1-x0)*sc,(y1-y0)*sc))
d=ImageDraw.Draw(c)
for x in range((x0//20+1)*20,x1,20):
    X=(x-x0)*sc; d.line([(X,0),(X,c.size[1])],fill=(0,160,255) if x%100 else (255,0,0),width=1)
    if x%100==0: d.text((X+2,2),str(x),fill=(255,0,0))
for y in range((y0//20+1)*20,y1,20):
    Y=(y-y0)*sc; d.line([(0,Y),(c.size[0],Y)],fill=(0,160,255) if y%100 else (255,0,0),width=1)
    if y%100==0 or True: d.text((2,Y+1),str(y),fill=(255,0,0))
c.save(out)
