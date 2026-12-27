import sys; sys.path.insert(0,'/home/claude/w')
from props import *
# 운영자 결정 2026-12-27: 19 그대로, 15 는 '안전한 생을 보장받을'
LN=[]
for i,r in enumerate(R,1):
    if (i<=26 or 101<=i<=105) and i!=19:
        r=list(r)
        if i==15: r[3]='안전한 생을 보장[^27]받을'; r[4]='‘생의 보장받을’은 말이 이어지지 않음. 조사 ‘의’ → ‘을’ (운영자가 정한 글)'
        r[4]=r[4].replace(' 이렇게 고칠까요?','').replace(' 넣을까요?',' 따옴표를 넣음').replace(' 셋을 모두 적을까요?',' 셋을 모두 적음').replace(' ‘는’을 뺄까요?',' ‘는’을 뺌')
        LN.append((i,tuple(r)))
