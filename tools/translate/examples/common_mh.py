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
