"""영어 낱말이 없던 자리인데 그림이 바뀐 곳(무늬·그림이 뭉개짐) 찾기 → /tmp/hurt.json, 원본|지운 뒤 조각 /tmp/hurt_N.jpg"""
import sys; sys.path.insert(0,'/home/claude'); from conv3 import *
from multiprocessing import Pool
from PIL import ImageDraw
def go(a):
    sid,n,p,old=a; o=cv2.resize(cv2.imread(F+os.path.basename(p['img'])),(1600,900),interpolation=cv2.INTER_AREA)
    c=np.asarray(render(F+os.path.basename(p['img']),[dict(b,ko=' ') for b in copy.deepcopy(p['boxes'])]).convert('RGB').resize((1600,900),Image.LANCZOS))[:,:,::-1]
    oc=json.load(open(f'{SB}/data/ocr/{B}/{sid}.json')); voc=set(re.findall('[a-zā-ṿ]+',json.dumps(oc[n-1],ensure_ascii=False).lower()))
    w=[q for q in words(p['img'])+old if any(len(t)>=2 and (t in voc or len(t)>=4) for t in re.findall('[a-zā-ṿ]+',q[4].lower())) and q[3]-q[1]<48]
    ch=(np.abs(o.astype(int)-c.astype(int)).max(2)>28).astype(np.uint8); ch0=ch.copy()
    for q in w:
        h=q[3]-q[1]; x0,y0,x1,y1=q[0]-h*.7,q[1]-h*.35,q[2]+h*.7,q[3]+h*.35; ch[max(0,int(y0*2)):int(y1*2),max(0,int(x0*2)):int(x1*2)]=0
    tx=(ch0>0)&(ch==0); st=ch0.astype(bool)&(np.abs(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY).astype(int)-cv2.cvtColor(c.copy(),cv2.COLOR_BGR2GRAY).astype(int))>45); ink=np.median(o[tx&st],0) if (tx&st).sum()>50 else np.zeros(3)
    raw=ch.astype(bool)
    ch=cv2.dilate(ch,np.ones((9,9),np.uint8)); k,l,s,_=cv2.connectedComponentsWithStats(ch,8); out=[]
    for z in range(1,k):
        x,y,W,H,A=s[z]
        m_=(l==z)&raw; near=(np.abs(o[m_].astype(int)-ink).max(1)<40).mean() if m_.any() else 1
        if A>=350 and near<0.22 and m_.sum()>=70:
            X,Y=x+W//2,y+H//2; r=(max(0,X-75),max(0,Y-45),X+75,Y+45); out.append(([int(v)//2 for v in (x,y,x+W,y+H)],int(A),o[r[1]:r[3],r[0]:r[2]].copy(),c[r[1]:r[3],r[0]:r[2]].copy()))
    return f'{sid[:2]}-{n}',out
if __name__=='__main__':
    J=[]
    for f in sorted(glob.glob(f'{SB}/ko/{B}/*.json')):
        sid=os.path.basename(f)[:-5]; O=json.loads(subprocess.check_output(['git','-C',SB,'show',f'99528d3~1:ko/{B}/{sid}.json']))
        for n,(p,o) in enumerate(zip(json.load(open(f)),O),1):
            J.append((sid,n,p,sum((crop_words((o['img'],b['rect'])) for b in o['boxes'] if b.get('cover')),[])))
    with Pool(2) as P: R=P.map(go,J,chunksize=3)
    C=[(k,r,A,a,b) for k,o in R for r,A,a,b in o]; print(len(C)); json.dump([(k,r,A) for k,r,A,_,_ in C],open('/tmp/hurt.json','w'))
    for g in range(0,len(C),65):
        S=Image.new('RGB',(5*306,13*104),'white'); d=ImageDraw.Draw(S)
        for i,(k,r,A,a,b) in enumerate(C[g:g+65]):
            X,Y=(i%5)*306,(i//5)*104
            for j,q in enumerate((a,b)): S.paste(Image.fromarray(q[:,:,::-1]),(X+j*151,Y+12))
            d.text((X,Y),f'{g+i} {k} {r}',fill='red')
        S.save(f'/tmp/hurt_{g//65}.jpg',quality=88)
