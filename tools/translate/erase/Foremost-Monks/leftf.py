"""left.json 에서 글판 안(옛 네모 둘레 16px)이고 바탕이 고른 조각만 추림 → left.json 덮어쓰고 /tmp/lf_N.jpg"""
import json,glob,cv2,numpy as np
L=json.load(open('/tmp/w/left.json')); O=[]; C=[]; B={}; G={}
def base(k):
    s=k[:2]
    if s not in B: B[s]=json.load(open(glob.glob(f'/home/claude/fm/base/{s}-*.json')[0]))
    return B[s][int(k[3:])-1]['boxes']
for k,t,w,r in L:
    if k not in G: G={k:(cv2.imread(glob.glob(f'/tmp/cl/{k[:2]}-*/{int(k[3:]):02d}.jpg')[0]),)}
    c=G[k][0]; cx,cy=(r[0]+r[2])/2,(r[1]+r[3])/2
    b=[q for q in base(k) if q['rect'][0]-16<cx<q['rect'][2]+16 and q['rect'][1]-16<cy<q['rect'][3]+16]
    if not b: continue
    x0,y0,x1,y1=[int(2*v) for v in r]; lab=cv2.cvtColor(c,cv2.COLOR_BGR2LAB).astype(int)
    R=[max(0,int(2*v)) for v in b[0]['rect']]; bg=np.median(lab[R[1]:R[3],R[0]:R[2]].reshape(-1,3),0)
    e=5; a0,b0=max(0,x0-e),max(0,y0-e); s=lab[b0:y1+e,a0:x1+e]; m=np.ones(s.shape[:2],bool); m[3:-3,3:-3]=False
    d=np.abs(s[m]-bg); flat=((d[:,0]<45)&(d[:,1]<14)&(d[:,2]<20)).mean()
    if flat<(.55 if t=='낱말' else .8): continue
    O.append((k,t,w,r)); x,y=int(max(0,min(1600-200,x0+x1-200)//1)) if 0 else int(max(0,(x0+x1)/2-80)),int(max(0,(y0+y1)/2-26)); q=c[y:y+52,x:x+160].copy(); q=cv2.copyMakeBorder(q,0,52-q.shape[0],0,160-q.shape[1],cv2.BORDER_CONSTANT); cv2.rectangle(q,(x0-x-2,y0-y-2),(x1-x+2,y1-y+2),(255,0,0),1); q=cv2.copyMakeBorder(q,12,2,0,2,cv2.BORDER_CONSTANT,value=(255,255,255)); cv2.putText(q,f'{len(O)-1} {k}',(1,10),0,.38,(0,0,255),1); C.append(q)
json.dump(O,open('/tmp/w/left.json','w'),ensure_ascii=False); print(len(O))
import os; os.system('rm -f /tmp/lf_*')
for p in range(0,len(C),200):
    c=C[p:p+200]; c+=[np.full_like(C[0],255)]*(-len(c)%10); cv2.imwrite(f'/tmp/lf_{p//200}.jpg',np.vstack([np.hstack(c[j:j+10]) for j in range(0,len(c),10)]),[1,86])
