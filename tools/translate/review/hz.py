# 큰 원본(cache/orig/Ajahn-Mun)과 한글판을 나란히 크게: hz.py 나올그림.jpg 이야기:쪽:x0,y0,x1,y1 … (800px 좌표)
import sys,json,os
sys.path[:0]=['/home/claude/sb/tools/translate','/home/claude/sb/pipeline']
from render import render
from PIL import Image
os.chdir('/home/claude/sb'); k=2645/800; R=[]
for a in sys.argv[2:]:
    s,n,r=a.split(':'); n=int(n); r=[int(v) for v in r.split(',')]; f=f'cache/orig/Ajahn-Mun/images/{s}-{n:02d}-Original.jpg'
    B=render(f,json.load(open(f'ko/Ajahn-Mun/{s}.json'))[n-1]['boxes']).convert('RGB'); A=Image.open(f).convert('RGB')
    c=[int(v*k) for v in r]; h=int(700*(r[3]-r[1])/(r[2]-r[0])); z=Image.new('RGB',(1410,h+4),'magenta'); z.paste(A.crop(c).resize((700,h)),(0,0)); z.paste(B.crop(c).resize((700,h)),(710,0)); R.append(z)
S=Image.new('RGB',(1410,sum(z.height for z in R))); y=0
for z in R: S.paste(z,(0,y)); y+=z.height
S.save(sys.argv[1],quality=88); print(S.size)
