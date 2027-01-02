import re,ov
from PIL import Image,ImageDraw
B=[]
for n in ov.P:
    if n in(7,8,175): flt=lambda l:bool(re.search('[āīūṁṇñḍṭ]|[a-z]{4}',l))
    else: flt=lambda l:bool(re.search('[a-zA-Z]{3}',l))
    b=ov.page(n,flt)
    for i in range(0,len(b),2): B.append((n,b[i],b[i+1]))
print(len(B))
per=3*22
for g in range(0,len(B),per):
    W=Image.new('RGB',(3*860,22*84),'white');d=ImageDraw.Draw(W)
    for k,(n,a,b) in enumerate(B[g:g+per]):
        x=(k//22)*860;y=(k%22)*84;W.paste(a.crop((0,0,800,min(44,a.height))),(x+50,y));W.paste(b.crop((0,0,800,38)),(x+50,y+42));d.text((x,y+10),str(n),font=ov.G,fill='blue')
    W.resize((1980,int(22*84*1980/2580)),3).save(f'l{g//per}.png')
