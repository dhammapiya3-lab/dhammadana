import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
from easy import save,relief,B,O
import easy
S=8; X0,Y0,W,H=1270,425,66,73      # 완성본 좌표, 그림은 4배 확대 좌표(원점 1160,330)로 적음
SC=S/4*1.0
def P(pts): return np.array([[(1160+a/4-X0)*S*4,(330+b/4-Y0)*S*4] for a,b in pts])/4*1
def bez(*seg,n=24):
    out=[]; t=np.linspace(0,1,n)[:,None]
    for p in seg:
        p=np.array(p,float)
        if len(p)==2: out.append((1-t)*p[0]+t*p[1])
        elif len(p)==3: out.append((1-t)**2*p[0]+2*t*(1-t)*p[1]+t*t*p[2])
        else: out.append((1-t)**3*p[0]+3*t*(1-t)**2*p[1]+3*t*t*(1-t)*p[2]+t**3*p[3])
    return np.vstack(out)
cx=572; mir=lambda p:[(2*cx-a,b) for a,b in p]
fill=np.zeros((H*S,W*S),np.uint8); shade=fill.copy(); line=np.zeros((H*S,W*S),np.float32)
def px(c): return np.round(np.c_[(1160+c[:,0]/4-X0)*S,(330+c[:,1]/4-Y0)*S]*16).astype(np.int32)
def shape(c,lw=2.7,op=1.):
    q=px(c); cv2.fillPoly(fill,[q],255,cv2.LINE_AA,4); m=np.zeros_like(fill); cv2.fillPoly(m,[q],255,cv2.LINE_AA,4); line[m>127]=0
    stroke(c,lw,op,True); return m
def stroke(c,lw=2.,op=.8,closed=False):
    l=np.zeros_like(fill); cv2.polylines(l,[px(c)],closed,255,max(1,round(lw*S/4)),cv2.LINE_AA,4); np.maximum(line,l/255.*op,out=line)
def petal(bx,by,tx,ty,w):
    d=np.array([tx-bx,ty-by],float); n=np.array([-d[1],d[0]])/np.hypot(*d)*w; b=np.array([bx,by]); t=np.array([tx,ty])
    return bez([b,b+d*.25+n*1.15,b+d*.75+n*.95,t],[t,b+d*.75-n*.95,b+d*.25-n*1.15,b])
def flower(x,y,r):
    for a,l,w in((-78,.95,.24),(78,.95,.24),(-50,1.,.27),(50,1.,.27),(-24,1.06,.28),(24,1.06,.28),(0,1.1,.3)):
        a=np.radians(a); shape(petal(x,y,x+r*l*np.sin(a),y-r*l*np.cos(a),r*w),2.3)
# 줄기
for p in ([(572,566),(572,520)],): stroke(bez(p),3,.9)
for m in (lambda p:p,mir): stroke(bez(m([(568,566),(556,540),(530,536)])),2.6,.9); 
# 잎과 봉오리(좌우)
for m in (lambda p:p,mir):
    shape(bez(m([(562,566),(540,572),(520,562),(508,546)]),m([(508,546),(530,544),(552,548),(562,566)])),2.3); stroke(bez(m([(560,565),(536,558),(516,550)])),1.5,.6)
    shape(bez(m([(534,540),(514,534),(512,516),(520,500)]),m([(520,500),(540,508),(546,526),(534,540)])),2.3); stroke(bez(m([(533,538),(524,522),(521,504)])),1.6,.65)
flower(572,530,52)
# 항아리
body=bez([(556,580),(516,588),(520,618),(552,628)],[(552,628),(592,628)],[(592,628),(624,618),(628,588),(588,580)],[(588,580),(556,580)]); m=shape(body,2.8)
sh=bez([(598,581),(632,592),(622,620),(590,628)],[(590,628),(612,606),(598,581)]); cv2.fillPoly(shade,[px(sh)],255,cv2.LINE_AA,4)
shape(bez([(552,570),(592,570)],[(592,570),(596,575),(590,581)],[(590,581),(554,581)],[(554,581),(548,575),(552,570)]),2.5)
shape(bez([(552,628),(546,637)],[(546,637),(598,637)],[(598,637),(592,628)],[(592,628),(552,628)]),2.4)
stroke(bez([(526,598),(572,609),(618,598)]),1.7,.7); stroke(bez([(527,605),(572,617),(617,605)]),1.7,.6)
ds=lambda a:cv2.resize(a.astype(np.float32),(W,H),interpolation=cv2.INTER_AREA)
f=ds(fill)/255; s=ds(shade)/255; l=ds(line); f=cv2.GaussianBlur(f,(0,0),.45); l=cv2.GaussianBlur(l,(0,0),.35)
def put(I):
    easy.rng=np.random.default_rng(3); J=relief(I).astype(np.float32); c=J[Y0:Y0+H,X0:X0+W]; o=I[Y0:Y0+H,X0:X0+W]
    stone=np.array([139,176,204],np.float32); ink=np.array([48,70,96],np.float32)
    n=cv2.GaussianBlur(np.random.default_rng(5).normal(0,1,(H,W)).astype(np.float32),(0,0),.9)[...,None]*8
    b=stone*(1-.13*s[...,None])+n; c=c*(1-.92*f[...,None])+b*.92*f[...,None]; a=(.8*l)[...,None]; c=c*(1-a)+ink*a
    J[Y0:Y0+H,X0:X0+W]=c; return np.clip(J,0,255).round().astype(np.uint8)
k='007-Katthahari'
for e in('','-en'): q=f'{B}{k}{e}/20.jpg'; save(put(cv2.imread(q)),f'{O}{k}{e}/20.jpg',q)
F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',34); b=(1160,330,1460,560)
R=Image.new('RGB',(1500,1490),(250,246,238)); D=ImageDraw.Draw(R)
for i,(t,p) in enumerate((('7번 20장 처음 그림',B),('연꽃 항아리를 넣은 그림',O))):
    D.text((10+i*750,6),t,font=F,fill=(80,40,20)); R.paste(Image.open(f'{p}{k}/20.jpg').crop(b).resize((740,567),3),(5+i*750,56))
D.text((10,628),'전체 그림',font=F,fill=(80,40,20)); R.paste(Image.open(f'{O}{k}/20.jpg').resize((1440,810),1),(30,676)); R.save('고친그림_7번_20장.jpg',quality=93)
Image.open(f'{O}{k}/20.jpg').crop((1255,410,1350,505)).resize((760,760),3).save('z.png')
