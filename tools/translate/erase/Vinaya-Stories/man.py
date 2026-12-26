def A(k,i=0,**d): s,n=k.split('-'); MAN.setdefault((s,int(n),i),{}).update(d)
def BR(k,t,i=0,**d): A(k,i,ko=t,br=1,**d)
def LB(k,i,z,cx=None,cy=None,hw=None,hh=10,**d):
    A(k,i,lab=z,**d)
    if cx: A(k,i,c=(cx,cy,hw,hh))
def TR(cx,y,t,fs,al='center'):
    L=t.split('/'); w=max(width(fs,x) for x in L)/2+9; h=len(L)*fs*1.25+6
    return [int(cx-3),int(y),int(cx+2*w),int(y+h)] if al=='left' else [int(cx-w),int(y),int(cx+w),int(y+h)]
def T(k,i,cx,y,t,fs=16.6,al='center',**d): A(k,i,p=TR(cx,y,t,fs,al),ko=t.replace('/','\n'),raw=1,cap=fs,align=al,**d)
def TX(cx,y,t,fs,**d): return dict({'rect':TR(cx,y,t,fs),'ko':t.replace('/','\n'),'align':'center','em':18,'shape':'box','manual':True,'fs':fs,'wipe':[]},**d)
def W(r): return {'rect':r[0],'ko':' ','align':'center','em':12,'shape':'box','manual':True,'wipe':r,'wcut':True,'wcore':60,'wthr':30,'dark':r[0][1]<300 and r[0][0]<560}
def X(k,R,i=0,**d): A(k,i,post=MAN.get((k[:2],int(k[3:]),i),{}).get('post',[])+[dict({'rect':r,'ko':' ','align':'center','em':12,'shape':'box','manual':True,'wipe':[r],'wcut':True,'wcore':60,'wthr':35},**d) for r in R])
