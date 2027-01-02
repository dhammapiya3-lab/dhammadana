def A(k,i=0,**d): s,n=k.split('-'); MAN.setdefault((s,int(n),i),{}).update(d)
def BR(k,t,i=0,**d): A(k,i,ko=t,br=1,**d)
def LB(k,i,z,cx=None,cy=None,hw=None,hh=10,**d):
    A(k,i,lab=z,**d)
    if cx: A(k,i,c=(cx,cy,hw,hh))
def TR(cx,y,t,fs,al='center'):
    L=t.split('/'); w=max(width(fs,x) for x in L)/2+9; h=len(L)*fs*1.25+6
    return [int(cx-3),int(y),int(cx+2*w),int(y+h)] if al=='left' else [int(cx-w),int(y),int(cx+w),int(y+h)]
def T(k,i,cx,y,t,fs=16.6,al='center',**d): A(k,i,p=TR(cx,y,t,fs,al),ko=t.replace('/','\n'),raw=1,cap=fs,align=al,**dict(d,b=dict({'em':max(18,fs+1)},**d.get('b',{}))))
def TX(cx,y,t,fs,**d): return dict({'rect':TR(cx,y,t,fs),'ko':t.replace('/','\n'),'align':'center','em':18,'shape':'box','manual':True,'fs':fs,'wipe':[]},**d)
def W(r): return {'rect':r[0],'ko':' ','align':'center','em':12,'shape':'box','manual':True,'wipe':r,'wcut':True,'wcore':60,'wthr':30,'dark':r[0][1]<300 and r[0][0]<560}
def X(k,R,i=0,**d): A(k,i,post=MAN.get((k[:2],int(k[3:]),i),{}).get('post',[])+[dict({'rect':r,'ko':' ','align':'center','em':12,'shape':'box','manual':True,'wipe':[r],'wcut':True,'wcore':60,'wthr':35},**d) for r in R])
def C(k,i,cx,cy,t,fs=16.6,**d):
    "글 가운데(cx,cy)로 놓기"
    n=t.count('/')+1; T(k,i,cx,cy-(n*fs*1.25+6)/2+.5,t,fs,**d)
def CL(k,i,x,cy,t,fs=16.6,**d):
    "왼쪽 맞춤: 글 왼쪽 x, 가운데 cy"
    n=t.count('/')+1; T(k,i,x,cy-(n*fs*1.25+6)/2+.5,t,fs,al='left',**d)
def SP(k,i,*parts,**d):
    "한 상자의 글을 여러 덩이로: (c|l|r, x, 가운데y, '줄/줄', 크기). r 은 한 줄만(오른쪽 끝 x)"
    parts=[('c',x-width(fs,t)/2,y,t,fs) if m=='r' else (m,x,y,t,fs) for m,x,y,t,fs in parts]
    f=C if parts[0][0]=='c' else CL; f(k,i,*parts[0][1:],**d); P=[]
    for m,x,cy,t,fs in parts[1:]:
        n=t.count('/')+1; al='center' if m=='c' else 'left'; e=TX(x,0,t,fs); e.update(rect=TR(x,cy-(n*fs*1.25+6)/2+.5,t,fs,al),align=al)
        if d.get('dark'): e['dark']=True
        P.append(e)
    A(k,i,post=MAN.get((k[:2],int(k[3:]),i),{}).get('post',[])+P)
CUT=dict(wcut=True,wcore=60,wthr=30)
def INP(k,R,th=90,i=0,**d):
    "그림 위 진한 글자 획만 메움"
    A(k,i,post=MAN.get((k[:2],int(k[3:]),i),{}).get('post',[])+[dict({'rect':R[0],'ko':' ','align':'center','em':12,'shape':'box','manual':True,'inp':R,'ithr':th,'icore':0},**d)])
def NEW(k,cx,cy,t,fs=16.6,R=(),i=0,**d):
    "원작의 짧은 영어 이름표를 새로 한글로: R 을 지우고 씀 (원래 번역에 없던 글)"
    n=t.count('/')+1; e=TX(cx,cy-(n*fs*1.25+6)/2+.5,t,fs,**d); e['wipe']=[list(r) for r in R]; e.update(d); e={a:b for a,b in e.items() if b is not None}; A(k,i,post=MAN.get((k[:2],int(k[3:]),i),{}).get('post',[])+[e])
def RC(k,i,t,fs=None,**d):
    "지금 판 가운데는 그대로 두고 줄만 다시(크기를 정하면 자리까지)"
    BR(k,t,i,**({'cap':fs} if fs else {}),**d)
def KEEP(k,R,i=0):
    "지우개가 먹은 테두리 선을 원본대로"
    A(k,i,post=MAN.get((k[:2],int(k[3:]),i),{}).get('post',[])+[{'rect':[0,0,2,2],'ko':' ','align':'center','em':12,'shape':'box','manual':True,'wipe':[],'wkeep':R}])
def CLONE(k,name,i=0,**d):
    A(k,i,post=MAN.get((k[:2],int(k[3:]),i),{}).get('post',[])+[dict({'rect':d['patch_rect'],'ko':' ','align':'center','em':12,'shape':'box','manual':True,'patch':f'fix/Pannasa/patch/{name}.jpg'},**d)])
# ── 여기부터 란나 자따까에서 손으로 정한 쪽 ──
