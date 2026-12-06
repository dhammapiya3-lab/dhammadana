import sys
from PIL import Image, ImageOps
# view.py v page part(0..n-1) n [width]
v,p,k,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); W=int(sys.argv[5]) if len(sys.argv)>5 else 1150
im=Image.open(f'img{v}/{p:03d}.png').convert('L')
# trim margins
inv=ImageOps.invert(im); bb=inv.point(lambda x:255 if x>100 else 0).getbbox() or (0,0)+im.size
x0,y0,x1,y1=bb; x0=max(0,x0-15);y0=max(0,y0-15);x1=min(im.size[0],x1+15);y1=min(im.size[1],y1+15)
h=y1-y0; ov=40
a=y0+h*k//n-(ov if k else 0); b=y0+h*(k+1)//n+(ov if k<n-1 else 0)
c=im.crop((x0,a,x1,b)); r=W/c.size[0]; c=c.resize((W,int(c.size[1]*r)),Image.LANCZOS)
c.save(f'/tmp/v.png'); print(c.size)
