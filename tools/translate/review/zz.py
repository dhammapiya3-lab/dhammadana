"""고친 쪽만 모아 보기: zz.py 이야기 쪽..  → /tmp/x/z.jpg (원본 옆에 두려면 -o)"""
import sys
from PIL import Image
sid=sys.argv[1]; o='-o' in sys.argv; ns=[int(a) for a in sys.argv[2:] if a!='-o']
def pg(n):
    im=Image.open(f'/tmp/pv/{sid}/{(n+1)//2:02d}.jpg'); return im.crop((0,0 if n%2 else 458,800,450 if n%2 else im.height))
L=[]
for n in ns:
    if o: L.append(Image.open(f'/home/claude/rev/Ajahn-Mun/{sid}/{n:02d}.jpg'))
    L.append(pg(n))
s=Image.new('RGB',(1600,453*((len(L)+1)//2)))
for i,a in enumerate(L): s.paste(a,(800*(i%2),453*(i//2)))
s.save('/tmp/x/z.jpg',quality=88)
