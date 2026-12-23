import sys; sys.path.insert(0,'/home/claude/sb/tools/translate/examples'); from common_sas import *
_E=E
def E(r,ko,em=22,t=None,align='center',**k):
    """양피지·판 위 글. r = 지우는 네모(영어 글자에 바짝, 테두리·인물에 닿지 않게),
    글은 t(없으면 r 을 바라는 크기 em 이 들어가게 넓힌 네모)에 따로 씀 — 넓힌 자리는 지우지 않으므로 그림이 상하지 않음"""
    r=list(r); b=_E(r,' ',em=em,**{'grow':4,**k})
    if ko.strip():
        t=list(t or r); need=em*1.25*(ko.count('\n')+1)+8
        if t[3]-t[1]<need: c=(t[1]+t[3])/2; t[1]=int(c-need/2); t[3]=int(c+need/2+1)
        if align=='center' and t==r[:]: pass
        b['ko']=ko.replace('\n',' '); b['parts']=[{'rect':t,'ko':ko,'align':align}]
    return b
def EL(r,ko,em=22,**k): return E(r,ko,em=em,align='left',**k)
def EK(r,**k): return E(r,' ',**k)
BK='Mahasi'
def EM(rs,ko,em=22,t=None,**k):
    """지우는 네모 여럿(줄마다 너비가 다를 때) + 글 하나. 돌려주는 것은 목록 — T 에 *EM(...) 로"""
    r=[min(a[0] for a in rs),min(a[1] for a in rs),max(a[2] for a in rs),max(a[3] for a in rs)]
    kk={x:y for x,y in k.items() if x!='align'}
    return [E(rs[0],ko,em=em,t=t or r,**k)]+[EK(a,**kk) for a in rs[1:]]
def CB(r,ko,cover,em=16,dy=0,whole=True,**k):
    """작은 이름표(두루마리 띠): 테두리 안쪽 r(800px)을 바탕색으로 칠하고, 글은 위아래로 조금 넘는 자리에 써서 크기를 지킴"""
    b=C(list(r),' ',cover=list(cover),whole=whole,em=em,**k); c=(r[1]+r[3])/2+dy; h=em*1.25+6
    b['ko']=ko; b['parts']=[{'rect':[r[0]-6,int(c-h/2),r[2]+6,int(c+h/2+1)],'ko':ko,'align':'center'}]
    return b
# --- 좁은 판에 제목+본문을 겹치지 않게 저절로 앉히기 (13~15편부터)
from PIL import ImageFont as _IF
_FN={}
def _w(s,z):
    f=_FN.setdefault(z,_IF.truetype(SB+'/pipeline/fonts/GowunDodum-Regular.ttf',int(z*4))); return f.getlength(s)/4
def brk(text,z,w,mx):
    """줄 mx 개 안에서 고르게, 되도록 쉼표·마침표 뒤에서 끊기. 안 되면 None. '/' 는 반드시 끊는 자리"""
    ws=[]
    for i,s in enumerate(text.split('/')):
        q=s.split()
        if i: ws[-1]+='/'
        ws+=q
    n=len(ws); best={(0,0):(0,None)}
    for i in range(n):
        for k in range(mx):
            if (i,k) not in best: continue
            for j in range(i+1,n+1):
                l=' '.join(ws[i:j]).rstrip('/'); L=_w(l,z)
                if L>w: break
                c=best[(i,k)][0]+((w-L)/w)**2*(0.4 if j==n else 1)-(0.12 if l[-1]=='.' else 0.06 if l[-1]==',' else 0)*(j<n)
                if j==n or True:
                    if (j,k+1) not in best or c<best[(j,k+1)][0]: best[(j,k+1)]=(c,i,l)
                if ws[j-1].endswith('/'): break
    e=[(best[(n,k)][0],k) for k in range(1,mx+1) if (n,k) in best]
    if not e: return None
    k=min(e)[1]; out=[]; j=n
    while j: c,i,l=best[(j,k)]; out.append(l); j=i; k-=1
    return '\n'.join(out[::-1])
def PB(pn,title,te,tr,body,br,emax=17,gap=2,align='center',log=True,tk=None,one=False,**k):
    """pn=판 안에서 글을 써도 되는 네모(800px), tr·br=영어를 지우는 네모, te=제목 크기, body=줄바꿈 없는 본문"""
    x0,y0,x1,y1=pn; out=[]; hy=y0
    if one: br=[min(tr[0],br[0]),min(tr[1],br[1]),max(tr[2],br[2]),max(tr[3],br[3])]; tr=br   # 제목·본문 영어를 한 네모로 지움(사이에 꼬리 얼룩이 안 생김)
    if title: hy=y0+int(te*1.25*(title.count('\n')+1)+4)+gap
    H=y1-hy; z=emax
    while z>10:
        mx=int((H+1)/(z*1.25)); t=mx and brk(body,z,x1-x0-8,mx)
        if t: break
        z-=0.5
    n=t.count('\n')+1; need=z*1.25*n+9; free=max(0,H-z*1.25*n); s=int(free/(3 if title else 2))
    if log: print(repr((title or body)[:14]),'본문',z,'줄',n,'남음',int(free))
    if title: out.append(E(tr,title,em=te,t=[x0,y0-7+s,x1,hy+1+s],**{**k,**(tk or {})}))
    c=hy+s*(2 if title else 1)+z*1.25*n/2 - (s if title else 0) - 4   # 고운돋움은 줄 안에서 조금 아래로 앉으므로 4px 올림
    more=[]
    if isinstance(br[0],list): br,more=br[0],br[1:]   # 줄마다 너비가 다르면 지우는 네모를 여럿
    out+=[EK(a,**k) for a in more]
    out.append(E(br,t,em=z,t=[x0-2,int(c-need/2),x1+2,int(c+need/2+2)],align=align,**k)); return out
# --- 16편부터: run 앞에 AUTO(T,SID) — render.py 의 wipe 로 쪽의 영어를 한꺼번에 지우고(테두리·무늬·이웃 줄이 안 번짐) 글만 얹음.
#     E·PB 의 지우는 네모는 영어를 넉넉히 감싸면 됨(테두리가 걸려도 됨). 쪽마다 정도를 바꾸려면 AUTO(…, opt={쪽:dict(wcore=,wthr=,wgrow=)}), 상자 하나만은 E(…, w=dict(…)). 글자 둘레 그림자·테두리까지 지우려면 wgrow=4, 바탕과 비슷한 금빛 첫 글자는 wcore=14
def AUTO(T,SID,book=BK,skip=(),opt=None,**kw):
    for n,bs in T.items():
        if n in skip: continue
        pre={}; txt=[]
        for b in bs:
            if b.get('cover') is not None or not b.get('whole') or b.pop('noauto',0): txt.append(b); continue
            d=b.get('dark',False); w=b.pop('w',None); pre.setdefault((d,tuple(sorted(w.items())) if w else None),[]).append([int(v) for v in b['rect']])
            for pt in (b.get('parts') or [{'rect':b['rect'],'ko':b['ko'],'align':b.get('align','center')}]):
                if pt['ko'].strip(): txt.append(dict(wipe=[],rect=[int(v) for v in pt['rect']],ko=pt['ko'],align=pt['align'],em=b.get('em'),dark=d))
        o={**kw,**((opt or {}).get(n,{}))}
        T[n]=[dict(wipe=rs,rect=[min(r[0] for r in rs),min(r[1] for r in rs),max(r[2] for r in rs),max(r[3] for r in rs)],ko=' ',dark=d,**{**o,**dict(w or ())}) for (d,w),rs in pre.items()]+txt
    return T
