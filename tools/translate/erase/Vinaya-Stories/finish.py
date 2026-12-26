"""panel.py 뒤에: ① 손으로 정한 쪽(MP) ② 남은 글자 네모(x3) ③ 글 자리 맞춤(테두리·그림에 걸리지 않는 자리와 줄바꿈을 찾음)
python3 finish.py [편-쪽…]   입력 snap/cur(새 배치)·snap/old(옛 배치), 결과 sb/ko"""
import sys; avf=sys.argv[1:]; sys.argv=['x']; exec(open('panel.py').read().split("if __name__=='__main__':")[0]); import copy
from render import render
PV=json.load(open('patchv.json')); X3=json.load(open('/tmp/w/x3.json')); exec(open('mp.py').read())
PRT=re.compile(r'(은|는|이|가|을|를|에|에게|께|께서|의|고|며|서|로|와|과|도|한|된|던|린|면|지|게|니|만|려고|까지|부터|처럼|,|할|될|둘|온|간|난|든|른|큰|운|본|신|친|진|선|인)$')
NT=tuple('세존께서 웨란자의|법의 틀이|수딘나에게는|아버지 집에서|일에서 돌아온|어머니는 방법을|대를 이을|태아는|안거를 마친 비구들|삶을 싫어하게|부처님께서는 웨살리에|승가를 지키려고|빠띠목카는|부처님께서는 승가의|석 달|비구들이 이|소나는|비구가 먹지|고기에 관한 율은|철이 지나|3. 무리 지어|바라나시에|세존과 비구들은|한편 한|수담마는|이를 들은|부처님께서 승가를 모으시고|세존께서 물으시자|왓다의|부처님께서 차례로|겸손히|아누룻다는|세존께서 꼬삼비에서|청정한 여래는 계와|데와닷따는 피로써|공손히|새벽이|청정하지 않은 이를|드러날까|마하빠자빠띠 고따미|부처님께서 청정범행에|마하깟사빠가|반열반하시기|찬나가|승가가 모여'.split('|'))
YT=('업의 결과','가사의 중도','찬나의 권리정지','왕의 창고 같다는 비난')
def reflow(t):
    """문장 줄은 이어 붙이고 제목 첫 줄·목록·빈 줄·낱말 풀이는 그대로"""
    if t.startswith('젊은 의사가'): t=t.replace('젊은 의사가\n','젊은 의사가 ')
    L=t.split('\n'); o=[L[0]]
    if t.startswith('젊은 의사가'): return L[0]+'\n'+' '.join(L[1:])
    for j,s in enumerate(L[1:],1):
        a=o[-1]; bl=re.match(r'(•|\d+\.|\(|[^ ]{1,8}: )',s); end=bool(re.search(r'[.?!]["”’)]*$',a)); ttl=j==1 and not end and (a in YT or not (PRT.search(a) or a.startswith(NT) or re.search(r'다\.[”’]? ',a)))
        if not a.strip() or not s.strip() or bl or re.match(r'(•|\d+\.)',a) and end or a.endswith(':') or ttl: o.append(s)
        else: o[-1]=a+' '+s
    return '\n'.join(o)
def edges(c16):
    g=cv2.GaussianBlur(cv2.cvtColor(c16,cv2.COLOR_BGR2GRAY),(5,5),0).astype(np.float32); return cv2.resize((np.hypot(cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1))>80).astype(np.uint8),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
def clean(sid,n,boxes):
    f=f'/home/claude/vs/orig/{sid}/{n:02d}.jpg'; c=cv2.cvtColor(np.asarray(render(f,[dict(b,ko=' ') for b in copy.deepcopy(boxes)]).convert('RGB')),cv2.COLOR_RGB2BGR); return c
def lrects(b,r=None,fs=None,ko=None):
    r=r or b['rect']; fs=fs or b['fs']; L=(ko or b['ko']).split('\n'); lh=fs*1.25; up=.16*fs; y=(r[1]+r[3])/2+up-len(L)*lh/2; o=[]
    for t in L:
        w=width(fs,t)
        if t.strip(): x=r[0]+3 if b['align']=='left' else (r[0]+r[2]-w)/2; o.append((x,y,x+w,y+lh))
        y+=lh
    return o
def work(a):
    sid,n,cur,old,base=a; k=f'{sid[:2]}-{n}'
    if k in MP:
        ix={'01-26':1,'08-8':6}.get(k,0); mb=[b for b in cur['boxes'] if b['ko'].strip()][ix]; return sid,n,[b or mb for b in MP[k](base)],[]
    B=[b for b in cur['boxes'] if not b.get('x3')]; q=X3.get(k)
    if q:
        e={'rect':q[0],'ko':' ','align':'center','em':12,'shape':'box','manual':True,'wipe':q,'wcut':True,'wcore':38,'wthr':18,'x3':1}
        if any(b.get('dark') for b in B if b['ko'].strip()): e['dark']=True
        B.insert(0,e)
    TB=[b for b in B if b['ko'].strip()]; OB=[b for b in old['boxes'] if b['ko'].strip()]
    if len(OB)!=len(TB) or k in KEEP: return sid,n,B,[]
    c16=clean(sid,n,B); os.makedirs(f'/tmp/cl/{sid}',exist_ok=True); cv2.imwrite(f'/tmp/cl/{sid}/{n:02d}.jpg',c16,[1,94]); H=c16.shape[0]//2; E=edges(c16); I=cv2.integral(E); lab=cv2.cvtColor(cv2.medianBlur(cv2.resize(c16,(800,H),interpolation=cv2.INTER_AREA),5),cv2.COLOR_BGR2LAB).astype(int)
    im=cv2.imread(f'{REV}/{sid}/{n:02d}.jpg'); rep=[]; placed=[]
    cnt=lambda J,x0,y0,x1,y1:J[y1,x1]-J[y0,x1]-J[y1,x0]+J[y0,x0]
    for i,(b,o) in enumerate(zip(TB,OB)):
        me=MEAS.get(f'{k}:{i}'); m=MAN.get((sid[:2],n,i),{})
        words=[w for w in WD.get(k,[]) if base['boxes'][i]['rect'][0]-12<(w[0]+w[2])/2<base['boxes'][i]['rect'][2]+12 and base['boxes'][i]['rect'][1]-10<(w[1]+w[3])/2<base['boxes'][i]['rect'][3]+10] if i<len(base['boxes']) else []
        W_=words and [min(w[0] for w in words),min(w[1] for w in words),max(w[2] for w in words),max(w[3] for w in words)]
        if len(base['boxes'])!=len(TB) or len(W_ or [])<4: W_=(me or {}).get('E') or o['rect']
        ecx,ecy=(W_[0]+W_[2])/2,(W_[1]+W_[3])/2; ew,eh=W_[2]-W_[0],W_[3]-W_[1]
        # 바탕색: 영어 자리의 가운데값
        q=lab[max(0,int(W_[1])):int(W_[3])+1,max(0,int(W_[0])):int(W_[2])+1].reshape(-1,3); bg=np.median(q,0); D=np.abs(lab-bg); bad=((D[...,0]>38)|(D[...,1]>14)|(D[...,2]>24)).astype(np.uint8); J=cv2.integral(bad)
        def pen_(R):
            s=0
            for x0,y0,x1,y1 in R:
                x0,y0,x1,y1=int(x0)-4,int(y0)+1,int(x1)+5,int(y1)-1
                if x0<3 or y0<3 or x1>797 or y1>H-3: return 99
                a=max(1,(x1-x0)*(y1-y0)); e=cnt(I,x0,y0,x1,y1)/a; d=cnt(J,x0,y0,x1,y1)/a
                s+=min(3,max(0,e-.006)*70)+min(3,max(0,d-.04)*9)
                for r in placed:
                    if x0<r[2]+3 and r[0]-3<x1 and y0<r[3]+1 and r[1]-1<y1: s+=4
            return s
        cap=max(16.6,min(b.get('em',18),30)); cap=min(cap,30)
        def tot(R,fs,x,y): 
            dy=abs(y-ecy); dx=abs(x-ecx)
            return pen_(R)*3+(cap-fs)*(1.0 if fs>=16 else 1.6)+max(0,16-fs)*2.0+.05*dx+.09*dy+max(0,dy-14)*.12
        mid=lambda R:((min(r[0] for r in R)+max(r[2] for r in R))/2,(min(r[1] for r in R)+max(r[3] for r in R))/2)
        cand=[]
        for t in (b,o):
            R=lrects(t); cand.append((tot(R,t['fs'],*mid(R))+ (0 if t is b else .4),t['fs'],t['ko'],t['rect'],pen_(R)))
        cand.sort(key=lambda t:t[0]); best=cand[0]
        if m.get('raw') and not m.get('lab'): best=(0,b['fs'],b['ko'],b['rect'],0)
        elif best[4]>.05 or best[1]<min(cap,15.8):
            ko=o['ko'] if m.get('br') else None; src=join('',base['boxes'][i]['ko']) if len(base['boxes'])==len(TB) else ' '.join(b['ko'].split('\n')); ls=o['align']=='left'; seen=set()
            P=panel(im,o['rect'],False); ws=sorted({int(v) for v in (ew*.7,ew*.85,ew,ew*1.12,ew*1.25,P[2]-P[0]-14,P[2]-P[0]-24) if v>30})
            # 영어 자리 둘레의 빈 높이·폭
            u=((E>0)|(bad>0)); xa,xb=int(max(0,W_[0]+ew*.15)),int(min(800,W_[2]-ew*.15)); ya,yb=int(max(0,W_[1]+2)),int(min(H,W_[3]-2)); rw=u[:,xa:xb].mean(1)>.10 if xb>xa+4 else np.zeros(H,bool); cl=u[ya:yb].mean(0)>.12 if yb>ya+2 else np.zeros(800,bool)
            t0,t1,l0,l1=int(ecy),int(ecy),int(ecx),int(ecx)
            while t0>3 and not rw[t0-1]: t0-=1
            while t1<H-4 and not rw[t1]: t1+=1
            while l0>3 and not cl[l0-1]: l0-=1
            while l1<796 and not cl[l1]: l1+=1
            FH,FW=t1-t0,l1-l0; ws=sorted(set(ws)|{v for v in (FW-10,FW-22) if v>40}); hs=[eh+4] if FH<14 else [min(FH-2,eh*1.9),min(FH-2,eh*1.9)*.8]; FY=(t0+t1)/2-ecy
            srcs=[s for s in dict.fromkeys([reflow(src),src]) if s]
            for fs in np.arange(cap,11.7,-.6):
                if best[0]<(cap-fs)*(1.0 if fs>=16 else 1.6)+max(0,16-fs)*2: break
                for src_,w,hh_ in [(s,w,h) for s in srcs for w in ws for h in hs]:
                    t=lay(src_,w,hh_,fs,lo=fs-.01)
                    if not t or (round(fs,1),t[1]) in seen: continue
                    seen.add((round(fs,1),t[1])); tx=t[1]; nl=tx.count('\n')+1; hh=nl*fs*1.25; mw=max(width(fs,s) for s in tx.split('\n')); up=.16*fs
                    for dy in sorted({*range(-30,31,3),int(FY)}):
                        for dx in ((0,) if ls else range(-40,41,5)):
                            x,y=(W_[0]+mw/2 if ls else ecx+dx),ecy+dy; r=[x-mw/2-(3 if ls else 9),y-hh/2-up,x+mw/2+9,y+hh/2-up]; tb={'align':o['align']}; 
                            if .05*abs(dx)+.09*abs(dy)+(cap-fs)*(1.0 if fs>=16 else 1.6)+max(0,16-fs)*2>=best[0]: continue
                            R=lrects(tb,r,fs,tx); s=tot(R,fs,x if not ls else ecx,y)
                            if s<best[0]: best=(s,float(fs),tx,r,pen_(R))
        b.update(fs=round(float(best[1]),1),ko=best[2],rect=[int(round(v)) for v in best[3]]); placed+=lrects(b)
        if best[4]>.3 or best[1]<13: rep.append(f'{k}:{i} 걸림{best[4]:.2f} 크기{best[1]:.1f}')
    return sid,n,B,rep
if __name__=='__main__':
    from multiprocessing import Pool
    J=[]
    for f in sorted(glob.glob('snap/cur/*.json')):
        s=os.path.basename(f)[:-5]
        if s[:2] in('31','39'): continue
        c,o,b=[json.load(open(p)) for p in (f,f'snap/old/{s}.json',f'base/{s}.json')]
        J+=[(s,n,x,y,z) for n,(x,y,z) in enumerate(zip(c,o,b),1) if not avf or f'{s[:2]}-{n}' in avf]
    D={}; N=[]
    with Pool(2) as P:
        for s,n,BX,r in P.imap(work,J,chunksize=2):
            if s not in D: D[s]=json.load(open(f'{SB}/ko/Vinaya-Stories/{s}.json'))
            D[s][n-1]['boxes']=BX; N+=r
    for s in D: json.dump(D[s],open(f'{SB}/ko/Vinaya-Stories/{s}.json','w'),ensure_ascii=False,indent=1,default=float)
    print('\n'.join(N)); print(len(N))
