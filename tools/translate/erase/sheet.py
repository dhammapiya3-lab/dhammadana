import sys,glob,os
from PIL import Image,ImageDraw
src=sys.argv[1]; out=sys.argv[2]; os.makedirs(out,exist_ok=True)
fs=sorted(glob.glob(src+'/*/*.jpg')); 
for s in sys.argv[3:]: fs=[f for f in fs if f.split('/')[-2].startswith(tuple(sys.argv[3:]))]
w=640;h=360
for k in range(0,len(fs),6):
    S=Image.new('RGB',(w*2+6,(h+6)*3),'white'); d=ImageDraw.Draw(S)
    for j,f in enumerate(fs[k:k+6]):
        i=Image.open(f).convert('RGB').resize((w,h)); x,y=(j%2)*(w+6),(j//2)*(h+6); S.paste(i,(x,y))
        d.rectangle((x,y,x+44,y+13),fill='yellow'); d.text((x+2,y+1),f.split('/')[-2][:2]+'-'+f[-6:-4],fill='red')
    S.save(f'{out}/{k//6+1:02d}.jpg',quality=85)
print(len(fs))
