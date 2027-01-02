import re,json,io,base64,pickle,ov,lib
from typo_items import T
from PIL import Image,ImageDraw
P=lib.pages();PK=pickle.load(open('g2.pkl','rb'))[2]
from collections import defaultdict
LP=defaultdict(list)
for p in PK: LP[(p[0],p[1])].append(p)
LN={}
for n in P:
    try: LN[n]=ov.lines(n)
    except Exception as e: LN[n]=None
H=re.compile('[가-힣\u4e00-\u9fff]')
def w(c): return 1 if H.match(c) else .42 if c==' ' else .32 if c in '.,\'"·:;|iIl()' else .55
def box(n,i,k,L):
    l,(a,b)=LN[n][i];t=lib.clean(l).strip();im=Image.open(f'p/{n+1:03d}.png').convert('L')
    import numpy as np
    A=np.array(im)[a:b]<120;c=np.where(A[:,15:-15].sum(0)>0)[0];x0,x1=c[0]+15,c[-1]+16
    # 한글 자리로 눈금을 잡음
    anc=[(0,x0),(len(t),x1)];j=0
    for p in LP[(n,a)]:
        q=p[5];pre,ch,post=q[:q.index('[')],q[q.index('[')+1],q[q.index(']')+1:]
        s=t.find(pre+ch+post,max(0,j-5))
        if s<0: continue
        s+=len(pre);j=s;anc+=[(s,p[2]),(s+1,p[3])]
    anc=sorted(set(anc))
    def X(m):
        lo=max((z for z in anc if z[0]<=m),key=lambda z:(z[0],z[1]));hi=[z for z in anc if z[0]>=m]
        hi=min(hi,key=lambda z:(z[0],z[1]))
        if lo[0]==m: return lo[1]
        if hi[0]==m: return hi[1]
        W=sum(w(c) for c in t[lo[0]:hi[0]]) or 1
        return lo[1]+(hi[1]-lo[1])*sum(w(c) for c in t[lo[0]:m])/W
    return x0,x1,X(k),X(k+L),a,b,im
D=[];IM=[];bad=[]
for row in T.split('\n'):
    g,p,a,f,m=row.split('|')
    hit=[]
    for n in ([int(p)] if p else sorted(P)):
        if LN[n] is None: bad.append((n,'줄'));continue
        for i,(l,_) in enumerate(LN[n]):
            t=lib.clean(l).strip()
            for z in re.finditer(re.escape(a),t):
                if g=='r' and a in('Kāma','Sukkha','Nama','Rupa','Dhatu','kama','Paññāta','Paññati','Samātha','Samattha') :
                    if z.start() and t[z.start()-1].isalpha(): continue
                    if a not in('Rupa',) and z.end()<len(t) and t[z.end()].isalpha() and not H.match(t[z.end()]): continue
                hit.append((n,i,z.start(),t))
    if not hit: bad.append(row);continue
    if p and len(hit)>1: m=(m+' ' if m else '')+f'이 쪽에 {len(hit)}곳'
    n,i,k,t=hit[0]
    x0,x1,u,v,y0,y1,im=box(n,i,k,len(a))
    du,dv={(51,'shabbi Iriyāpatthaṁ'):(-95,-218),(63,'khipābhiññā'):(-103,-175),(26,'쥬스와'):(-30,-58),(60,'Samāthanimitta'):(72,16)}.get((n,a),(0,0));u+=du;v+=dv
    top=LN[n][i-1][1][0] if i and g!='r' else y0; bot=LN[n][i+1][1][1] if i+1<len(LN[n]) and g!='r' else y1
    if y0-top>120: top=y0-50
    if bot-y1>120: bot=y1+50
    cr=im.crop((30,max(0,top-10),im.width-30,bot+12)).convert('RGB');d=ImageDraw.Draw(cr);dy=max(0,top-10)
    d.rectangle((max(0,u-34),y0-dy-6,min(cr.width-1,v-26),y1-dy+6),outline=(220,0,0),width=3)
    b=io.BytesIO();cr.save(b,'WEBP',quality=42,method=6);IM.append(base64.b64encode(b.getvalue()).decode())
    cr.save(f'o/{len(D):03d}.png')
    ln=sum(1 for z in range(i+1))
    D.append(dict(g=g,p=n,l=ln,a=a,b=f,m=m,w=cr.width,h=cr.height,pre=t[max(0,k-14):k],post=t[k+len(a):k+len(a)+14],ps=[h[0] for h in hit] if not p else [],c=len(hit),i=len(D)))
print('못 찾음',bad);print(len(D),sum(map(len,IM))//1024,'KB')
from collections import Counter;print(Counter(d['g'] for d in D))
for d in D:
    if d['c']>1: print(d['p'],d['a'],d['c'],sorted(set(d['ps'])))
json.dump([D,IM],open('ob.json','w'),ensure_ascii=False)
S=[]
for d in D:
    im=Image.open(f"o/{d['i']:03d}.png");px=im.load();xs=[x for x in range(im.width) if any(px[x,y]==(220,0,0) for y in range(0,im.height,3))]
    ys=[y for y in range(im.height) if sum(px[x,y]==(220,0,0) for x in range(0,im.width,2))>5]
    c=(min(xs)+max(xs))//2;L=max(0,min(im.width-470,c-235))
    S.append((d,im.crop((L,max(0,min(ys)-4),L+470,max(ys)+5))))
N=66
for z in range(0,len(S),N):
    s=S[z:z+N];W=Image.new('RGB',(3*660,(len(s)+2)//3*58),'white');dr=ImageDraw.Draw(W)
    for q,(d,im) in enumerate(s):
        x=q%3*660;y=q//3*58;W.paste(im,(x,y));t=f"{d['p']} {d['a']}";xx=x+476
        for ch in t:
            f=ov.fo(ch);dr.text((xx,y+6),ch,font=f.font_variant(size=17),fill='green');xx+=f.font_variant(size=17).getlength(ch)
    W.save(f'k{z//N}.png')
