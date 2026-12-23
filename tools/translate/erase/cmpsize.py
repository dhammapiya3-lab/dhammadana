import pickle
O=pickle.load(open('/tmp/old.pkl','rb'));N=pickle.load(open('/tmp/new.pkl','rb'))
for k,x in sorted(N.items()):
    o=O.get(k)
    if not o or not x[4].strip(): continue
    if x[2]<o[0]-1.2 or x[3]!=len(o[1]) or x[2]<14.4: print(k,'크기',o[0],'→',x[2],'줄',len(o[1]),'→',x[3],o[1][0][:18])
