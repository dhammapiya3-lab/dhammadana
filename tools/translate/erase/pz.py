"""원본|지금 잘라 크게: python3 pz.py out '편-쪽:x0,y0,x1,y1' … (눈금 50px)"""
import sys,glob
from PIL import Image,ImageDraw
rows=[]
for a in sys.argv[2:]:
    k,r=a.split(':'); s,n=k.split('-'); x0,y0,x1,y1=map(int,r.split(','))
    f=glob.glob(f'/tmp/f/{s}-*/{int(n):02d}.jpg')[0]; sid=f.split('/')[3]
    import json; img=json.load(open(f'/home/claude/sb/ko/The-Great-Emancipation/{sid}.json'))[int(n)-1]['img'].split('/')[-1]
    o=Image.open(f'/home/claude/pw/cache/orig/The-Great-Emancipation/images/{img}').convert('RGB').resize((1600,900)); c=Image.open(f)
    z=760/(x1-x0); w=[]
    for im in(o,c):
        q=im.crop((2*x0,2*y0,2*x1,2*y1)).resize((760,round((y1-y0)*z))); d=ImageDraw.Draw(q)
        for x in range((x0//50+1)*50,x1,50): X=(x-x0)*z; d.line((X,0,X,7),fill='blue',width=2); d.text((X+2,0),str(x),fill='blue')
        for y in range((y0//25+1)*25,y1,25): Y=(y-y0)*z; d.line((0,Y,7,Y),fill='blue',width=2); d.text((9,Y-5),str(y),fill='blue')
        w.append(q)
    ImageDraw.Draw(w[0]).text((300,1),k,fill='red')
    R=Image.new('RGB',(1524,w[0].height+4),'red'); R.paste(w[0],(0,0)); R.paste(w[1],(764,0)); rows.append(R)
S=Image.new('RGB',(1524,sum(r.height for r in rows))); y=0
for r in rows: S.paste(r,(0,y)); y+=r.height
S.save(sys.argv[1],quality=85); print(S.size)
