"""원본(위)·글 뺀 그림(아래) 띠 비교: strip.py out 'sid:쪽' ..  상자 둘레만"""
import sys,json,os,numpy as np
BKN=os.environ.get('BOOK','Ajahn-Mun')
sys.path.insert(0,'/home/claude/sb/tools/translate')
from paths import SB,REV
from render import render
from PIL import Image
L=[]
for a in sys.argv[2:]:
    sid,n=a.split(':')[:2]; n=int(n); bs=json.load(open(f'{SB}/ko/{BKN}/{sid}.json'))[n-1]['boxes']
    if a.count(':')==2: x0,y0,x1,y1=map(int,a.split(':')[2].split(','))
    else:
        R=[b['rect'] for b in bs]; y0=max(0,min(r[1] for r in R)-12); y1=min(450,max(r[3] for r in R)+14); x0,x1=0,800
        if y1-y0>200: 
            r=max(R,key=lambda r:r[3]); y0,y1=r[1]-12,min(450,r[3]+14)
    bx=[]
    for b in bs:
        b=dict(b,ko=' '); 
        if b.get('parts'): b['parts']=[dict(p,ko=' ') for p in b['parts']]
        bx.append(b)
    p=f'{REV}/{BKN}/{sid}/{n:02d}.jpg'
    for im in (Image.open(p).convert('RGB'),render(p,bx).convert('RGB').resize((800,Image.open(p).height))): L.append(im.crop((x0,y0,x1,y1)).resize((800,int(800*(y1-y0)/(x1-x0)))))
cols=[[],[]]
for i in range(0,len(L),2): cols[(i//2)%2]+=L[i:i+2]
H=max(sum(x.height+3 for x in c) for c in cols); s=Image.new('RGB',(1610,H),'magenta')
for j,c in enumerate(cols):
    y=0
    for x in c: s.paste(x,(810*j,y)); y+=x.height+3
s.save(sys.argv[1],quality=88)
