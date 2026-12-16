import json,sys,difflib,re,importlib.util,pickle
sys.argv=['x']
spec=importlib.util.spec_from_file_location('fx','/home/claude/dhammadana/tools/dl0034_fix.py');fx=importlib.util.module_from_spec(spec);spec.loader.exec_module(fx)
base=json.load(open('/tmp/d34/base.json'))['body']
fixes=json.load(open('/home/claude/dhammadana/tools/dl0034_fixes.json'))
lines=base.split('\n')
tags=[[set() for _ in l] for l in lines]   # per char: entries that wrote it
dtag=[dict() for _ in lines]               # position -> entries that deleted before this pos
cur=base
for i,f in enumerate(fixes):
    log=[]
    new=fx.apply(cur,[f],log)
    if new==cur: continue
    ol=cur.split('\n'); nl=new.split('\n')
    lsm=difflib.SequenceMatcher(None,ol,nl,autojunk=False)
    NT=[];ND=[]
    for op,a1,a2,b1,b2 in lsm.get_opcodes():
        if op=='equal':
            NT+=tags[a1:a2]; ND+=dtag[a1:a2]; continue
        A='\n'.join(ol[a1:a2]); B='\n'.join(nl[b1:b2])
        TA=[];DA={}
        off=0
        for k in range(a1,a2):
            TA+=tags[k]+[set()]
            for p,v in dtag[k].items(): DA[off+p]=set(v)
            off+=len(ol[k])+1
        sm=difflib.SequenceMatcher(None,A,B,autojunk=False)
        T=[];D={}
        for o,i1,i2,j1,j2 in sm.get_opcodes():
            if o=='equal':
                for x in range(i1,i2):
                    T.append(TA[x])
                    if x in DA: D.setdefault(j1+(x-i1),set()).update(DA[x])
            else:
                for x in range(j1,j2): T.append({i})
                if j1==j2: D.setdefault(j1,set()).add(i)
                for x in range(i1,i2+1):
                    if x in DA: D.setdefault(j1,set()).update(DA[x])
        if len(A) in DA: D.setdefault(len(B),set()).update(DA[len(A)])
        pos=0
        for k in range(b1,b2):
            L=len(nl[k]); NT.append(T[pos:pos+L]); ND.append({p-pos:v for p,v in D.items() if pos<=p<=pos+L}); pos+=L+1
    tags=NT; dtag=ND
    cur=new
print('done',len(fixes))
pickle.dump((cur,tags,dtag),open('/tmp/d34/fl/prov.pkl','wb'))
