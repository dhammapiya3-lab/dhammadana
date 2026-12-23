import sys,glob,os
from paths import REV
XD=os.environ.get('XD','/tmp/x'); os.makedirs(XD,exist_ok=True)
from PIL import Image
bk,sid=sys.argv[1],sys.argv[2]
for f in glob.glob(XD+'/o*.jpg'): os.remove(f)
fs=sorted(glob.glob(f'{REV}/{bk}/{sid}/*.jpg'))
for k in range(0,len(fs),2):
  s=Image.new('RGB',(1000,1130),'white')
  for j,f in enumerate(fs[k:k+2]): s.paste(Image.open(f).resize((1000,562)),(0,j*566))
  s.save(f'{XD}/o{k//2+1}.jpg',quality=85)
print(len(fs))
