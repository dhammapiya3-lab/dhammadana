import sys,glob,os
XD=os.environ.get('XD','/tmp/x'); os.makedirs(XD,exist_ok=True)
from PIL import Image
sid=sys.argv[1]; fs=sorted(glob.glob(f'/tmp/pv/{sid}/*.jpg'))
# pv 파일 하나 = 그림 두 장(800 폭). 두 파일씩 옆으로 붙여 1200 폭으로
for k in range(0,len(fs),2):
    ims=[Image.open(f) for f in fs[k:k+2]]; h=max(i.height for i in ims)
    s=Image.new('RGB',(1200,int(h*0.75)),'white')
    for j,i in enumerate(ims): s.paste(i.resize((600,int(i.height*0.75))),(j*600,0))
    s.save(f'{XD}/g{k//2}.jpg',quality=88)
print((len(fs)+1)//2)
