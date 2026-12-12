import sys; sys.path.insert(0,'/home/claude/sb/tools/translate'); from common import *
def P(BK,SID,n,*bs):
    """판 하나 한 색: 상자들을 합친 자리의 바탕 중앙값을 모두에 똑같이"""
    r=[min(b['rect'][0] for b in bs),min(b['rect'][1] for b in bs),max(b['rect'][2] for b in bs),max(b['rect'][3] for b in bs)]
    c=samp(BK,SID,n,r)
    for b in bs: b['cover']=c
    return list(bs)
LB=lambda r,ko,em=15,**k: C(r,ko,cover='S',label=True,dark=False,em=em,**k)
E=lambda r,ko,em=17,**k: C(r,ko,cover=None,whole=True,em=em,**k)            # 영어 글자만 지우고 바탕은 그대로
EL=lambda r,ko,em=17,**k: C(r,ko,cover=None,whole=True,em=em,align='left',**k)
EW=lambda r,**k: C(r,' ',cover=None,whole=True,dark=True,**k)   # 바탕보다 밝은 글자(금빛 제목) 지우기만
EK=lambda r,**k: C(r,' ',cover=None,whole=True,**k)             # 어두운 글자 자국 지우기만
