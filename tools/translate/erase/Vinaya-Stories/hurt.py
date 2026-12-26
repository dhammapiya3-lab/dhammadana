"""영어 글줄이 없던 자리인데 바뀐 곳 → 목록과 원본|지운 뒤"""
import json,glob,os,cv2,numpy as np,sys
sys.argv=['x']; exec(open('panel.py').read().split("if __name__=='__main__':")[0])
C=[]
for f in sorted(set(glob.glob(f'{SB}/ko/{B}/*.json'))-set(glob.glob(f'{SB}/ko/{B}/3[19]*.json'))):
    sid=os.path.basename(f)[:-5]
    for n,p in enumerate(json.load(open(f)),1):
        c=f'/tmp/cl/{sid}/{n:02d}.jpg'
        if not p['boxes'] or not os.path.exists(c): continue
        o=cv2.imread(f'{BIG}/{sid}/{n:02d}.jpg'); c=cv2.imread(c); c=cv2.resize(c,(o.shape[1],o.shape[0])); k=f'{sid[:2]}-{n}'
        d=(np.abs(o.astype(int)-c).max(2)>40).astype(np.uint8)
        for l in WD[k]:
            h=min(l[3]-l[1],20); d[max(0,int(2*(l[1]-h*.35))):int(2*(l[3]+h*.4)),max(0,int(2*(l[0]-h*.8))):int(2*(l[2]+h*.9))]=0
        d=cv2.dilate(cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((2,2),np.uint8)),np.ones((13,13),np.uint8)); q,lb,st,_=cv2.connectedComponentsWithStats(d,8)
        for z in range(1,q):
            x,y,w,h,A=st[z]
            if A<420: continue
            X,Y=x+w//2,y+h//2; r=(max(0,X-75),max(0,Y-45)); C.append((A,k,(X//2,Y//2),o[r[1]:r[1]+90,r[0]:r[0]+150],c[r[1]:r[1]+90,r[0]:r[0]+150]))
C.sort(key=lambda t:-t[0]); print(len(C)); C=C[:105]; S=np.full((21*104,5*306,3),255,np.uint8)
for i,(A,k,r,a,b) in enumerate(C):
    X,Y=(i%5)*306,(i//5)*104
    for j,t in enumerate((a,b)): S[Y+12:Y+12+t.shape[0],X+j*151:X+j*151+t.shape[1]]=t
    cv2.putText(S,f'{k} {int(r[0])},{int(r[1])} {A}',(X,Y+10),0,.38,(0,0,255),1)
cv2.imwrite('/tmp/hurt.jpg',S,[1,88])
