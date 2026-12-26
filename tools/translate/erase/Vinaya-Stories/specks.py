"""지운 그림(/tmp/cl)에서 영어 줄 가까이에 남은 작은 조각(점·꼬리) 찾기 → /tmp/sp.jpg"""
import sys; sys.argv=['x']; exec(open('panel.py').read().split("if __name__=='__main__':")[0])
C=[]
for f in sorted(set(glob.glob(f'{SB}/ko/{B}/*.json'))-set(glob.glob(f'{SB}/ko/{B}/3[19]*.json'))):
    sid=os.path.basename(f)[:-5]
    for n,p in enumerate(json.load(open(f)),1):
        fc=f'/tmp/cl/{sid}/{n:02d}.jpg'
        if not os.path.exists(fc) or not p['boxes']: continue
        c=cv2.imread(fc); o=cv2.imread(f'{BIG}/{sid}/{n:02d}.jpg'); g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY); bg=cv2.medianBlur(g,41); k=f'{sid[:2]}-{n}'
        m=np.zeros_like(g)
        for i,b in enumerate(p['boxes']):
            e=MEAS.get(f'{k}:{i}'); 
            for l in ([e['E']] if e else (b.get('wipe') or [])): m[max(0,int(2*l[1])-6):int(2*l[3])+8,max(0,int(2*l[0])-34):int(2*l[2])+34]=1
        d=((np.abs(g.astype(int)-bg)>42)).astype(np.uint8); q,lb,st,ce=cv2.connectedComponentsWithStats(d,connectivity=8)
        for i in range(1,q):
            x,y,w,h,A=st[i]
            if 8<A<500 and w<40 and h<40 and m[y:y+h,x:x+w].mean()>.9 and not any(b.get('nah') for b in p['boxes']):
                X,Y=x+w//2,y+h//2; r=(max(0,X-75),max(0,Y-45)); C.append((A,k,(X//2,Y//2),o[r[1]:r[1]+90,r[0]:r[0]+150],c[r[1]:r[1]+90,r[0]:r[0]+150]))
from collections import Counter
ct=Counter(); D=[]
for t in sorted(C,key=lambda t:-t[0]):
    if ct[t[1]]<4: ct[t[1]]+=1; D.append(t)
print(len(C),len(D),Counter(t[1] for t in C).most_common(30)); D=D[:105]; S=np.full((21*104,5*306,3),255,np.uint8)
for i,(A,k,r,a,b) in enumerate(D):
    X,Y=(i%5)*306,(i//5)*104
    for j,t in enumerate((a,b)): S[Y+12:Y+12+t.shape[0],X+j*151:X+j*151+t.shape[1]]=t
    cv2.putText(S,f'{k} {int(r[0])},{int(r[1])} {A}',(X,Y+10),0,.38,(0,0,255),1)
cv2.imwrite('/tmp/sp.jpg',S,[1,88])
