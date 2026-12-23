"""눈금 있는 모아 보기: python3 rsheet.py 태그 '편-쪽[:x0,y0,x1,y1]' …  (2열, 800px 좌표)"""
import sys,glob
from PIL import Image,ImageDraw
T=sys.argv[1]; C=[]
for a in sys.argv[2:]:
    k,_,r=a.partition(':'); s,n=k.split('-'); x0,y0,x1,y1=map(int,r.split(',')) if r else (0,0,800,450)
    im=Image.open(glob.glob(f'/tmp/f/{s}-*/{int(n):02d}.jpg')[0]); z=760/(x1-x0)
    q=im.crop((2*x0,2*y0,2*x1,2*y1)).resize((760,round((y1-y0)*z)),Image.LANCZOS); d=ImageDraw.Draw(q)
    st=50 if x1-x0>300 else 20
    for x in range((x0//st+1)*st,x1,st): X=(x-x0)*z; d.line((X,0,X,8),fill='blue',width=2); d.text((X+2,0),str(x),fill='blue')
    st=25 if y1-y0>120 else 10
    for y in range((y0//st+1)*st,y1,st): Y=(y-y0)*z; d.line((0,Y,8,Y),fill='blue',width=2); d.text((10,Y-5),str(y),fill='blue')
    d.rectangle((330,0,375,12),fill='yellow'); d.text((332,1),k,fill='red'); C.append(q)
S=[]; cols=[[],[]]; H=[0,0]; pg=1
def flush():
    global cols,H,pg
    if not any(cols): return
    I=Image.new('RGB',(1526,max(H)),'white')
    for c in(0,1):
        y=0
        for q in cols[c]: I.paste(q,(c*766,y)); y+=q.height+5
    I.save(f'/tmp/rs_{T}{pg}.jpg',quality=85); print(f'/tmp/rs_{T}{pg}.jpg',I.size); pg+=1; cols=[[],[]]; H=[0,0]
for q in C:
    c=0 if H[0]<=H[1] else 1
    if H[c]+q.height>1750: flush(); c=0
    cols[c].append(q); H[c]+=q.height+5
flush()
