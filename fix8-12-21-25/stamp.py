import glob,hashlib,os
S='/home/claude/dhammadana/new/New-Jataka/'
for d in sorted(glob.glob('out_new/*')):
  no=d.split('/')[-1];en=no.endswith('-en');D=[g for g in glob.glob(S+no[:3]+'-*') if g.endswith('-en')==en][0];r=[]
  for w in(0,1):
    h=hashlib.md5()
    for f in sorted(glob.glob(D+'/*.jpg')):
      n=f'{d}/{f[-6:]}';h.update(open(n if w and os.path.exists(n) else f,'rb').read())
    h.update(open(D+'/captions.json','rb').read());r.append(h.hexdigest()[:8])
  print(D.split('/')[-1],len(glob.glob(D+'/*.jpg')),'옛',r[0],'새',r[1])
