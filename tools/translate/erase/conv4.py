"""글자 획만 지우고(erase) 글은 판 안 빈 곳에. 처음 ko(HEAD)에서 시작. 손으로 정한 것은 fix4.py 의 M"""
import sys; sys.path.insert(0,'/home/claude'); from conv3 import *
def full16(img): return cv2.resize(cv2.imread(F+os.path.basename(img)),(1600,900),interpolation=cv2.INTER_AREA)
def lines4(im,rect,ws):
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); L=[]
    for q in sorted(ws,key=lambda q:(q[1]+q[3])/2):
        c=(q[1]+q[3])/2
        for l in L:
            if abs(l['c']-c)<0.4*max(l['h'],q[3]-q[1]): l['w'].append(q); l['c']=np.median([(a[1]+a[3])/2 for a in l['w']]); l['h']=np.median([a[3]-a[1] for a in l['w']]); break
        else: L.append(dict(c=c,h=q[3]-q[1],w=[q]))
    out=[]
    for l in L:
        h=l['h']; ok=[a for a in l['w'] if a[3]-a[1]<1.6*h] or l['w']
        y0,y1=max(min(a[1] for a in ok),l['c']-0.85*h)-1.5,min(max(a[3] for a in ok),l['c']+0.95*h)+1.5
        x0,x1=min(a[0] for a in ok),max(a[2] for a in ok)
        X0,X1=max(0,int(x0*2-260)),min(1600,int(x1*2+260)); Y0,Y1=max(0,int(y0*2)),min(900,int(y1*2)+1)
        c=im[Y0:Y1,X0:X1]; gc=g[Y0:Y1,X0:X1]; P=max(0,Y0-30); Q=min(900,Y1+30)
        k=max(9,int(h*2*1.0)|1); bk=cv2.medianBlur(g[P:Q,X0:X1],k)[Y0-P:Y0-P+(Y1-Y0)]
        m=(np.abs(gc.astype(int)-bk.astype(int))>30).astype(np.uint8); n,lb,st,_=cv2.connectedComponentsWithStats(m,8)
        core=m.astype(bool).copy(); core[:,:max(0,int(x0*2)-X0)]=0; core[:,int(x1*2)-X0:]=0
        sgn=np.sign(np.median((gc.astype(int)-bk.astype(int))[core])) if core.any() else -1
        ink=np.median(c[core&(np.sign(gc.astype(int)-bk)==sgn)],0) if core.any() else np.zeros(3)
        cs=[]
        for z in range(1,n):
            x,y,w,hh,a=st[z]
            if a<6 or w>5*h or hh<0.35*h or hh>1.02*(Y1-Y0): continue
            if y==0 and y+hh==Y1-Y0: continue
            if np.abs(np.median(c[lb==z],0)-ink).max()>45: continue
            cs.append((x+X0,x+w+X0))
        a0,a1=x0*2,x1*2; gap=h*2*0.55; ch=True
        while ch:
            ch=False
            for u,v in cs:
                if u<a0 and v>a0-gap: a0=u; ch=True
                if v>a1 and u<a1+gap: a1=v; ch=True
        out.append([a0/2-2,y0,a1/2+2.5,y1])
    return sorted(out,key=lambda r:r[1])
def room(im,E):
    """E(영어 덩어리)에서 바깥으로 넓히며 테두리·그림에 닿기 전까지"""
    g=cv2.GaussianBlur(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),(5,5),0).astype(np.float32)
    e=np.hypot(cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1))>75
    x0,y0,x1,y1=[int(v) for v in E]; go=dict.fromkeys('tblr',True); lim=dict(t=y0-70,b=y1+70,l=x0-150,r=x1+150)
    while any(go.values()):
        for s in 'tblr':
            if not go[s]: continue
            if s=='t': st=e[max(0,y0-2):y0,x0:x1]; ed=y0<=3 or y0<=lim['t']
            if s=='b': st=e[y1:y1+2,x0:x1]; ed=y1>=447 or y1>=lim['b']
            if s=='l': st=e[y0:y1,max(0,x0-2):x0]; ed=x0<=3 or x0<=lim['l']
            if s=='r': st=e[y0:y1,x1:x1+2]; ed=x1>=797 or x1>=lim['r']
            if ed or st.size==0 or st.mean()>0.05: go[s]=False; continue
            if s=='t': y0-=1
            if s=='b': y1+=1
            if s=='l': x0-=1
            if s=='r': x1+=1
    return x0,y0,x1,y1
def one(a):
    sid,n,p,CWp=a; import render as R; rep=[]; k=f'{sid[:2]}-{n:02d}'
    oc=json.load(open(f'{SB}/data/ocr/{B}/{sid}.json')); voc=set(re.findall('[a-zā-ṿ]+',json.dumps(oc[n-1],ensure_ascii=False).lower()))
    good=lambda q:any(len(t)>=3 and t in voc for t in re.findall('[a-zā-ṿ]+',q[4].lower())) and 4<q[3]-q[1]<48
    w=[q for q in words(p['img']) if good(q)]+CWp; src=f'{RV}/{B}/{sid}/{n:02d}.jpg'
    R.render(src,copy.deepcopy(p['boxes'])); d0=R.render.drawn; im=full16(p['img'])
    G=[[] for _ in p['boxes']]; 
    for q in w:
        best=(0,None)
        for i,b in enumerate(p['boxes']):
            r=b['rect']; ov=max(0,min(q[2],r[2]+3)-max(q[0],r[0]-3))*max(0,min(q[3],r[3]+12)-max(q[1],r[1]-12))
            if ov>best[0]: best=(ov,i)
        if best[1] is not None: G[best[1]].append(q)
        else: rep.append(f'상자밖 {k} {q[4]} {[int(v) for v in q[:4]]}')
    todo=[]
    for i,b in enumerate(p['boxes']):
        if not G[i]: rep.append(f'영어못찾음 {k} {i} {b["rect"]} {b["ko"][:20]!r}'); b['_no']=1; continue
        L=lines4(im,b['rect'],G[i]); b['erase']=[[round(v,1) for v in l] for l in L]
        for z in('ellipse','nobig','cover','dark'): b.pop(z,None)
        b.update(cover=None,whole=True,grow=2); todo.append((i,L))
    clean=np.asarray(R.render(src,[dict(b,ko=' ') for b in p['boxes'] if not b.get('_no')]).convert('RGB').resize((800,450)))[:,:,::-1].copy() if todo else None
    for i,L in todo:
        b=p['boxes'][i]; E=[min(l[0] for l in L)+2,min(l[1] for l in L)+1,max(l[2] for l in L)-2,max(l[3] for l in L)-1]
        x0,y0,x1,y1=room(clean,E); size=d0[i]['size']; tx=d0[i]['texts']; tw,th=d0[i]['tw']+8,size*1.25*len(tx)+7
        x0+=3;x1-=3;y0+=2;y1-=2; cx,cy=(E[0]+E[2])/2,(E[1]+E[3])/2
        if b.get('align')=='left': rx=[max(x0,E[0]-4),x1]; aw=rx[1]-rx[0]
        else: hw=min(cx-x0,x1-cx); hw=max(hw,(E[2]-E[0])/2); rx=[cx-hw,cx+hw]; aw=2*hw
        sl=0.16*size; nh=min(max(th,E[3]-E[1]),y1-y0+2*sl); t=min(max(cy-nh/2,y0-sl),y1+sl-nh); b['rect']=[int(max(1,rx[0])),int(max(1,t)),int(min(799,rx[1]+1)),int(min(449,t+nh+1))]
        if aw+2<tw or y1-y0+2*sl<th-1: rep.append(f'모자람 {k} {i} 폭{aw:.0f}/{tw:.0f} 높이{y1-y0:.0f}/{th:.0f} 크기{size:.1f} {tx[0][:14]!r}')
    for b in p['boxes']: b.pop('_no',None)
    return sid,n,p['boxes'],rep
if __name__=='__main__':
    from multiprocessing import Pool
    subprocess.run(['git','-C',SB,'checkout','-q',f'ko/{B}'],check=True); J=[]; D={}
    for f in sorted(glob.glob(f'{SB}/ko/{B}/*.json')):
        sid=os.path.basename(f)[:-5]; D[sid]=json.load(open(f))
        for n,p in enumerate(D[sid],1):
            c=[]
            for b in p['boxes']:
                if b.get('cover'): c+=crop_words((p['img'],b['rect']))
            J.append((sid,n,p,c))
    with Pool(2) as P: O=P.map(one,J,chunksize=3)
    for sid,n,bx,rep in O:
        D[sid][n-1]['boxes']=bx
        for r in rep: print(r)
    for sid in D: json.dump(D[sid],open(f'{SB}/ko/{B}/{sid}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
