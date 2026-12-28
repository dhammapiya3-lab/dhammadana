# check_lines.py 가 쓰는 줄 자리(seg.json) 만들기 — DL-0091 조판에 맞춘 본보기
# 쪽 그림 → 줄 나누기(본문/각주/금색)
import cv2,numpy as np,json,glob,sys
def gold(im):
    b,g,r=[im[:,:,i].astype(int) for i in range(3)]
    return (r-b>35)
def runs(a,gap):
    out=[];s=None;last=None
    for i,v in enumerate(a):
        if v:
            if s is None: s=i
            last=i
        elif s is not None and i-last>gap: out.append((s,last+1)); s=None
    if s is not None: out.append((s,last+1))
    return out
def seg(n):
    im=cv2.imread(f'p/i-{n:03d}.jpg'); H,W=im.shape[:2]
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); 
    if np.median(g)<250: return None
    ink=(g<200); gd=gold(im)&(g<225)
    m=(ink|gd); m[:150]=0; m[1330:]=0
    # 각주 막대: 금색 가로 150+ 두께 3+
    rule=None
    for y in range(200,1300):
        for a,b in runs(gd[y],1):
            if b-a>180 and rule is None: rule=(a,b,y)
    notes=[]; 
    if rule:
        a,b,y=rule; nm=np.zeros_like(m); nm[y+8:1330,a-6:b+8]=m[y+8:1330,a-6:b+8]; m[y-6:1330,a-6:b+8]=0
        for t,e in runs(nm.any(1),1):
            xs=np.where(nm[t:e].any(0))[0]; notes.append([t,e,int(xs[0]),int(xs[-1])+1])
    lines=[]
    for t,e in runs(m.sum(1)>0,2):
        if e-t<6: continue
        xs=np.where(m[t:e].any(0))[0]
        lines.append([t,e,int(xs[0]),int(xs[-1])+1,round(float((gd[t:e]&m[t:e]).sum()/max(1,m[t:e].sum())),2)])
    return dict(n=n,rule=rule and list(map(int,rule)),lines=lines,notes=notes)
if __name__=='__main__':
    R=[seg(n) for n in range(300)]
    json.dump(R,open('seg.json','w'))
    from collections import Counter
    print('그림쪽',[i for i,r in enumerate(R) if r is None])
    c=Counter();h=Counter();cn=Counter()
    for r in R:
        if r:
            for l in r['lines']: c[l[2]]+=1; h[l[1]-l[0]]+=1
            for l in r['notes']: cn[l[1]-l[0]]+=1
    print(c.most_common(30)); print(sorted(h.items())); print(sorted(cn.items()))
    print([ (r['n'],len(r['lines'])) for r in R if r and (len(r['lines'])>24 or len(r['lines'])<5)])
