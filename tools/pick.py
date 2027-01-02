import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont
import glob,os
fs=glob.glob('/usr/share/fonts/**/*CJK*',recursive=True)+glob.glob('/usr/share/fonts/**/Nanum*',recursive=True);F=ImageFont.truetype(fs[0],34)
D='/home/claude/mr/done/';A='/home/claude/mr/alt/'
def sheet(out,rows,W=900):
    H=int(W*9/16);R=[]
    im=Image.new('RGB',(W*max(len(r) for r in rows),(H+50)*len(rows)),'white');d=ImageDraw.Draw(im)
    for y,r in enumerate(rows):
        for x,(t,p) in enumerate(r):
            im.paste(Image.open(p).convert('RGB').resize((W,H)),(x*W,y*(H+50)+50));d.text((x*W+14,y*(H+50)+4),t,fill='black',font=F)
    im.save(out,quality=90)
o='out/'
sheet('13편_새그림.jpg',[[(f'13편 {int(a)}쪽',o+f'13-{a}.jpg') for a in q] for q in (('01','02'),('04','06'),('09','11'),('12',))])
sheet('고르실_그림.jpg',[[('① 7편 1쪽 지금',D+'07-01.jpg'),('① 7편 1쪽 젊은 얼굴',A+'07-01.jpg')],[('① 9편 3쪽 지금',D+'09-03.jpg'),('① 9편 3쪽 젊은 얼굴',A+'09-03.jpg')],[('② 13편 7쪽 지금','k/13-07.jpg'),('② 13편 8쪽 지금','k/13-08.jpg')]]+([[('③ 9편 2쪽 지금','k/09-02.jpg')]] if os.path.getsize('k/09-02.jpg')>50000 else []))
