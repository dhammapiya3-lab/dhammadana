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
# 자동 지우개가 놓친 영어 글자 (x3sheet 로 찾음, 2027-01-02)
X('01-3',[[536.0, 52.5, 567.0, 81.5]])
X('01-13',[[348.5, 40.5, 512.0, 75.5]])
X('03-6',[[205.5, 122.0, 222.0, 142.0], [227.5, 122.0, 243.5, 142.0]])
X('03-13',[[480.0, 300.0, 556.5, 333.5]])
X('04-12',[[357.0, 105.0, 379.5, 130.5], [377.5, 99.5, 401.0, 130.5], [456.5, 185.0, 472.5, 208.0], [459.0, 105.0, 482.0, 130.5], [547.5, 105.5, 571.5, 130.5]],dark=True)
X('08-11',[[394.5, 53.0, 419.0, 83.5]],dark=True)
X('10-3',[[459.5, 339.0, 484.5, 362.0], [476.5, 358.0, 497.0, 381.0]],dark=True)
X('11-10',[[44.0, 366.5, 124.5, 416.5]])
X('14-3',[[137.5, 53.5, 207.0, 85.5], [500.5, 55.5, 534.5, 85.0], [595.0, 58.0, 627.0, 85.0]],dark=True)
X('14-14',[[464.5, 265.5, 478.0, 285.0]],dark=True)
X('18-6',[[257.0, 397.0, 273.0, 416.0], [459.5, 393.5, 483.0, 413.0], [511.0, 397.0, 540.0, 416.0]])
X('20-14',[[674.0, 308.0, 686.5, 327.0]],dark=True)
X('21-1',[[245.5, 252.5, 263.0, 273.0], [488.5, 246.5, 569.0, 277.0]],dark=True)
X('22-1',[[498.5, 55.5, 521.5, 77.5], [502.5, 19.0, 527.5, 51.5], [546.5, 55.5, 565.5, 78.0]],dark=True)
X('24-7',[[304.5, 379.0, 321.5, 402.5]])
X('28-6',[[87.0, 252.0, 105.0, 274.5], [274.0, 173.0, 290.5, 192.0]])
X('28-11',[[279.0, 351.0, 303.5, 379.5]])
X('29-1',[[337.5, 78.0, 359.5, 105.0]])
X('29-6',[[437.5, 75.5, 457.0, 113.5]])
X('31-15',[[292.0, 161.5, 316.5, 181.5], [491.5, 161.5, 508.5, 181.5]])
X('36-13',[[524.0, 141.5, 542.0, 168.0]],dark=True)
X('39-5',[[420.5, 151.0, 513.5, 181.0]])
X('40-21',[[484.5, 244.5, 503.0, 264.5]])
X('43-8',[[498.5, 362.0, 516.0, 381.0]])
X('44-11',[[280.5, 186.0, 307.0, 205.5], [370.5, 181.5, 439.5, 209.5]])
X('44-12',[[490.0, 364.0, 514.5, 381.0]])
X('46-5',[[402.0, 328.0, 485.0, 360.0]])
