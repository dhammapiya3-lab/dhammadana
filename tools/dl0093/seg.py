# 쪽마다 글자 줄 자리 찾기 → body.md 줄과 수 견줌
import numpy as np,json
from PIL import Image
from lib import *
P=pages();S={};bad=[]
for n,L in P.items():
    im=Image.open(f'p/{n+1:03d}.png').convert('L');A=np.array(im)<120;H,W=A.shape
    A[:{7:330,8:330,5:300}.get(n,285)]=0;A[2300:]=0
    # 머리글(쪽번호) 아래부터
    r=A[:,20:W-20].sum(1)>1
    runs=[];s=None
    for y in range(H):
        if r[y]:
            if s is None:s=y
            e=y
        elif s is not None and y-e>3: runs.append([s,e]);s=None
    runs=[x for x in runs if x[1]-x[0]>=9]
    S[n]=runs
    k=sum(1 for l in L if l.strip())
    if k!=len(runs): bad.append((n,k,len(runs)))
json.dump(S,open('seg.json','w'));print(len(bad),bad);print(S[15][:5],S[14][:3],S[4][:3])
for n,k,m in bad: print(n,k,m,S[n])
