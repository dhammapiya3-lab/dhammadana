"""42편 12쪽 가는 줄 자리, 29편 10쪽 작은 무늬"""
import json,glob
from fix6 import ed
ed('42-12',0,lambda b:b['erase'].__setitem__(1,[182,51.5,626,59,2]))
f=glob.glob('/home/claude/sb/ko/The-Great-Emancipation/29-*.json')[0]
for i,b in enumerate(json.load(open(f))[9]['boxes']): print(i,b['ko'][:8],b['erase'])
def cut(b):
    out=[]
    for e in b['erase']:
        if e[0]<394 and e[2]>409 and e[1]<140 and e[3]>127:   # 무늬(395~408, 128~140)를 비켜 위쪽만
            out.append([e[0],e[1],393,e[3]]+e[4:]); out.append([410,e[1],e[2],e[3]]+e[4:]); out.append([393,e[1],410,126]+e[4:])
        else: out.append(e)
    b['erase']=[e for e in out if e[3]-e[1]>3]
for i in range(3): ed('29-10',i,cut)
