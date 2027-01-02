KEEP=set()
def q(x,y,t,fs=16,al='center',**d): return dict({'rect':TR(x,y,t,fs,al),'ko':t.replace('/','\n'),'align':al,'em':max(18,fs),'shape':'box','manual':True,'fs':fs,'wipe':[]},**d)
def wp(*r,**d): return dict({'rect':list(r[0]),'ko':' ','align':'center','em':12,'shape':'box','manual':True,'wipe':[list(v) for v in r]},**d)
CT=dict(wcut=True,wcore=38,wthr=18)
def pt(k): return {'rect':PV[k],'ko':' ','align':'center','em':12,'shape':'box','manual':True,'patch':f'fix/Foremost-Monks/patch/{k}.jpg','patch_rect':PV[k]}
def ctr(x,y,t,fs=16,**d): h=(t.count('/')+1)*fs*1.25+6; return q(x,y-h/2-.16*fs,t,fs,**d)
MP={}
