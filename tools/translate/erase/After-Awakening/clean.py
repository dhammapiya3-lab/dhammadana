"""글 뺀 그림(/tmp/cl) → 원본(위)·지운 것(아래) 글판만 잘라 모아 보기 /tmp/cs_N.jpg"""
import sys,json,glob,os,copy
sys.path.insert(0,'/home/claude'); from conv2 import *
from multiprocessing import Pool
from PIL import ImageDraw
def go(a):
    sid,n,p=a; o=Image.open(F+os.path.basename(p['img'])).convert('RGB').resize((1600,900)); c=render(F+os.path.basename(p['img']),[dict(b,ko=' ') for b in copy.deepcopy(p['boxes'])]).convert('RGB').resize((1600,900))
    bs=[]
    for b in p['boxes']:
        E=b.get('erase') or b.get('rowfill') or [b.get('patch_rect') or b['rect']]; bs.append([min(e[0] for e in E)-22,min(e[1] for e in E)-14,max(e[2] for e in E)+22,max(e[3] for e in E)+14])
    ch=True
    while ch:  # 가까운 것 합치기
        ch=False
        for i in range(len(bs)):
            for j in range(i+1,len(bs)):
                A,B_=bs[i],bs[j]
                if A[0]<B_[2] and B_[0]<A[2] and A[1]<B_[3] and B_[1]<A[3]: bs[i]=[min(A[0],B_[0]),min(A[1],B_[1]),max(A[2],B_[2]),max(A[3],B_[3])]; bs.pop(j); ch=True; break
            if ch: break
    R=[]
    for r in bs:
        r=[int(max(0,r[0])),int(max(0,r[1])),int(min(800,r[2])),int(min(450,r[3]))]; q=[2*v for v in r]; z=min(1.0,756/(q[2]-q[0]))
        w,h=int((q[2]-q[0])*z),int((q[3]-q[1])*z); T=h>w*.75 and w<370
        S=Image.new('RGB',(2*w+3,h) if T else (w,2*h+2),'red')
        S.paste(o.crop(q).resize((w,h),Image.LANCZOS),(0,0)); S.paste(c.crop(q).resize((w,h),Image.LANCZOS),(w+3,0) if T else (0,h+2))
        d=ImageDraw.Draw(S); d.rectangle((0,0,96,10),fill='yellow'); d.text((1,0),f'{sid[:2]}-{n} {r[0]},{r[1]}',fill='red'); R.append(S)
    return R
if __name__=='__main__':
    J=[(os.path.basename(f)[:-5],n,p) for f in sorted(glob.glob(f'{SB}/ko/{B}/*.json')) for n,p in enumerate(json.load(open(f)),1)]
    if len(sys.argv)>1: J=[j for j in J if f'{j[0][:2]}-{j[1]}' in sys.argv[1:]]
    with Pool(2) as P: C=sum(P.map(go,J,chunksize=3),[])
    pg=0;H=[0,0];I=None
    for q in C:
        if I is None: I=Image.new('RGB',(1524,1900),'white')
        c=0 if H[0]<=H[1] else 1
        if H[c]+q.height>1900 and max(H)>0: I.crop((0,0,1524,max(H))).save(f'/tmp/cs_{pg}.jpg',quality=86); pg+=1; H=[0,0]; c=0; I=Image.new('RGB',(1524,1900),'white')
        I.paste(q,(c*766,H[c])); H[c]+=q.height+5
    I.crop((0,0,1524,max(H))).save(f'/tmp/cs_{pg}.jpg',quality=86); print(pg+1)
