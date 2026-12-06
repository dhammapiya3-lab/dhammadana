import sys
from PIL import Image
# zoom.py v page y0frac y1frac [x0frac x1frac] [W]
a=sys.argv; v,p=a[1],int(a[2]); y0,y1=float(a[3]),float(a[4])
x0,x1=(float(a[5]),float(a[6])) if len(a)>6 else (0,1); W=int(a[7]) if len(a)>7 else 1200
im=Image.open(f'img{v}/{p:03d}.png').convert('L'); w,h=im.size
c=im.crop((int(w*x0),int(h*y0),int(w*x1),int(h*y1))); r=W/c.size[0]
c.resize((W,int(c.size[1]*r)),Image.LANCZOS).save('/tmp/z.png')
