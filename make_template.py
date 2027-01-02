# 새 이야기 본보기: NNN-이름/make.py 로 복사해 인물표와 장면만 쓴다(39번부터. 앞 이야기 make.py 를 복사하지 않는다)
import sys; sys.path.insert(0,'/home/claude/jataka_new')
from common import *
cast={
"BUDDHA":BUDDHA,
"MONKS":MONKS,
# 인물마다: 나이·얼굴·수염 유무(CLEAN-SHAVEN …)·머리·두른 천의 색·지닌 물건. 일꾼은 WORKERS, 병사는 GUARDS 를 본보기로.
}
S=[
# ── 현재 이야기
(["BUDDHA","MONKS"],"… "+NOBOWL),
]
save('NNN-이름',cast,S)
