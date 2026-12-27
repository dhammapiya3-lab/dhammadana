import hashlib,glob,sys
for d in sorted(glob.glob('/home/claude/src/new/New-Jataka/*')):
  h=hashlib.md5()
  for f in sorted(glob.glob(d+'/*.jpg'))+[d+'/captions.json']: h.update(open(f,'rb').read())
  print(d.split('/')[-1],h.hexdigest()[:8])
