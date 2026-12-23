"""fix5 뒤 다시 드러난 획 지우기"""
import json,glob
def ed(k,i,fn):
    s,n=k.split('-'); f=glob.glob(f'/home/claude/sb/ko/The-Great-Emancipation/{s}-*.json')[0]; D=json.load(open(f)); fn(D[int(n)-1]['boxes'][i]); json.dump(D,open(f,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
def seti(j,v): return lambda b:b['erase'].__setitem__(j,v)
def add(*v): return lambda b:b['erase'].extend(v)
if __name__=='__main__':
    ed('33-9',1,seti(0,[148,114,324,138.5,1]))
    ed('42-10',0,seti(0,[23,31,378,54,1]))
    ed('43-5',0,seti(0,[186,361,613,388,1]))
    ed('42-7',6,seti(1,[645,299,684,316,1]))
    ed('18-7',0,add([664,338,682,374,1],[108,336,124,370,1],[640,336,668,345,1]))
    ed('42-12',0,add([396,47,411,57,1],[484,47,500,57,1]))
