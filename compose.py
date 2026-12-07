import json,sys,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
# 사용: python3 compose.py SRC_DIR CAPTIONS_JSON OUT_DIR N [장번호...]
SRC,CAPF,OUT,N=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4])
only=sys.argv[5:]
W,H=1920,1080; B=int(H*0.08)
import os
_DEF=os.path.join(os.path.dirname(os.path.abspath(__file__)),'fonts','GowunDodum-Regular.ttf')
FONT=os.environ.get('CAPFONT',_DEF if os.path.exists(_DEF) else '/home/claude/fonts/GowunDodum-Regular.ttf')
cap=json.load(open(CAPF))
MAR=(96,38,26); GOLD=(214,174,88); GOLD2=(150,110,50)
def border():
    im=Image.new('RGB',(W,H),MAR); d=ImageDraw.Draw(im)
    for o,c,w in [(6,GOLD,3),(14,GOLD2,1),(B-14,GOLD2,1),(B-6,GOLD,3)]:
        d.rectangle([o,o,W-1-o,H-1-o],outline=c,width=w)
    m=B//2; step=46
    def motif(x,y,k):
        if k%2==0:
            r=11; d.polygon([(x,y-r),(x+r,y),(x,y+r),(x-r,y)],outline=GOLD,fill=None,width=2); d.ellipse([x-3,y-3,x+3,y+3],fill=GOLD)
        else:
            for a in range(8):
                t=a*math.pi/4; d.ellipse([x+8*math.cos(t)-3,y+8*math.sin(t)-3,x+8*math.cos(t)+3,y+8*math.sin(t)+3],outline=GOLD2,width=1)
            d.ellipse([x-4,y-4,x+4,y+4],outline=GOLD,width=2)
    nx=(W-2*B)//step; ox=B+((W-2*B)-nx*step)//2+step//2
    for i in range(nx): motif(ox+i*step,m,i); motif(ox+i*step,H-m,i)
    ny=(H-2*B)//step; oy=B+((H-2*B)-ny*step)//2+step//2
    for i in range(ny): motif(m,oy+i*step,i); motif(W-m,oy+i*step,i)
    for (x,y) in [(m,m),(W-m,m),(m,H-m),(W-m,H-m)]:
        d.ellipse([x-17,y-17,x+17,y+17],outline=GOLD,width=3); d.ellipse([x-7,y-7,x+7,y+7],fill=GOLD)
    return im
BR=border()
def wrap(text,font,maxw,d):
    if '\n' in text:
        out=[]
        for part in text.split('\n'): out+=wrap(part.strip(),font,maxw,d)
        return out
    words=text.split(' '); lines=[]; cur=''
    for w in words:
        t=(cur+' '+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur)
    if len(lines)==2 and os.environ.get('NATBREAK','1')=='1':
        best=None
        for i in range(1,len(words)):
            a=' '.join(words[:i]); b=' '.join(words[i:])
            wa=d.textlength(a,font=font); wb=d.textlength(b,font=font)
            if wa>maxw or wb>maxw: continue
            sc=abs(wa-wb)
            inq=a.count('“')>a.count('”') or a.count('‘')>a.count('’')
            if a[-1] in ',.!?' and not inq: sc-=maxw*0.45
            elif a[-1] in ',.!?': sc-=maxw*0.1
            elif a[-1] in '”’"': sc-=maxw*0.25
            if best is None or sc<best[0]: best=(sc,[a,b])
        if best: lines=best[1]
    return lines
def make(n):
    src=Image.open(f'{SRC}/scene_{int(n):02d}.png').convert('RGB'); sw,sh=src.size
    c=int(sw*0.04); src=src.crop((c,c,sw-c,sh-c)); sw,sh=src.size
    iw,ih=W-2*B,H-2*B; s=iw/sw; nh=int(sh*s); src=src.resize((iw,nh),Image.LANCZOS)
    extra=nh-ih; top=int(extra*0.6) if extra>0 else 0
    src=src.crop((0,top,iw,top+ih)) if extra>0 else src.resize((iw,ih))
    im=BR.copy(); im.paste(src,(B,B)); d=ImageDraw.Draw(im,'RGBA')
    d.rectangle([B-2,B-2,W-B+1,H-B+1],outline=GOLD,width=2)
    text=cap[str(int(n))]; fs=40; font=ImageFont.truetype(FONT,fs)
    maxw=1560; lines=wrap(text,font,maxw,d)
    lh=int(fs*1.45); bw=max(d.textlength(l,font=font) for l in lines)+70; bh=lh*len(lines)+34
    x0=(W-bw)/2; y1=H-B//2+6; y0=y1-bh
    sh_=Image.new('RGBA',(W,H),(0,0,0,0)); ds=ImageDraw.Draw(sh_)
    ds.rounded_rectangle([x0+4,y0+6,x0+bw+4,y1+6],18,fill=(0,0,0,90)); sh_=sh_.filter(ImageFilter.GaussianBlur(6))
    im=Image.alpha_composite(im.convert('RGBA'),sh_); d=ImageDraw.Draw(im)
    d.rounded_rectangle([x0,y0,x0+bw,y1],18,fill=(246,236,212),outline=GOLD2,width=3)
    d.rounded_rectangle([x0+6,y0+6,x0+bw-6,y1-6],14,outline=(214,190,140),width=1)
    for i,l in enumerate(lines):
        tw=d.textlength(l,font=font); d.text(((W-tw)/2,y0+17+i*lh),l,font=font,fill=(58,36,20))
    im.convert('RGB').save(f'{OUT}/{int(n):02d}.jpg',quality=92)
    return len(lines)
import os; os.makedirs(OUT,exist_ok=True)
for n in (only or [str(i) for i in range(1,N+1)]): print(n,make(n))
