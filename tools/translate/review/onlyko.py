# 한글판만 크게 여러 곳 모아 보기: onlyko.py 나올그림.jpg 칸수 이야기:쪽:x0,y0,x1,y1 … (800px 좌표, 아잔 만 책)
import sys,json,os
sys.path[:0]=['/home/claude/sb/tools/translate','/home/claude/sb/pipeline']
from render import render
from PIL import Image
os.chdir('/home/claude/sb'); k=2645/800; c=int(sys.argv[2]); W=1400//c; R=[]
for a in sys.argv[3:]:
    s,n,r=a.split(':'); n=int(n); r=[int(int(v)*k) for v in r.split(',')]
    B=render(f'cache/orig/Ajahn-Mun/images/{s}-{n:02d}-Original.jpg',json.load(open(f'ko/Ajahn-Mun/{s}.json'))[n-1]['boxes']).convert('RGB').crop(r); R.append(B.resize((W-6,int((W-6)*B.height/B.width))))
ys=[0]*c; P=[]
for z in R:
    j=ys.index(min(ys)); P.append((z,j*W,ys[j])); ys[j]+=z.height+6
S=Image.new('RGB',(1400,max(ys)),'magenta')
for z,x,y in P: S.paste(z,(x,y))
S.save(sys.argv[1],quality=88)
