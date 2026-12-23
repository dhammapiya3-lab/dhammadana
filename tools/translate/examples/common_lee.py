"""아잔 리 자서전(Ajahn-Lee)용 — common_pf 와 같음(정한 크기 그대로, 글 0.15배 올림). go(SID,T) 로 그림"""
import sys; sys.path.insert(0,'/home/claude/sb/tools/translate/examples')
import common_pf as _p
from common_pf import *
BK=_p.BK='Ajahn-Lee'
def PT(n,r): return dict(patch=f'fix/Ajahn-Lee/patch/{n}.png',patch_rect=r,rect=r,ko=' ',align='center')
