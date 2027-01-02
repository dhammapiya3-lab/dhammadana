import sys,json,cv2,numpy as np
sys.path.insert(0,'/home/claude/jataka_new/picfix');import faces as F
J=json.load(open('faces.json'));T=[]
for a in sys.argv[2:]:
    a=a.strip();i=int(J['dots'][int(a[1:])][0]) if a[0]=='p' else int(a[1:]);r=J['faces'][i];P=F.crop(cv2.imread(F.pic(r['k'])),r['M'])[20:120]
    P=cv2.resize(P,(240,200),interpolation=2);cv2.putText(P,f"{a} {r['k']} s{r['s']:.1f}",(2,12),0,.42,(255,0,0),1);T.append(P)
while len(T)%8:T.append(T[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[i:i+8]) for i in range(0,len(T),8)]),[1,90])
