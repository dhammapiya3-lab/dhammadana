"""원본(위)·지금(아래)을 잘라 크게 (rall 뒤에). 좌표는 800px 기준
python3 tools/translate/review/cmp.py 책 out.jpg "이야기앞글자:쪽:x0,y0,x1,y1" ..."""
import sys,glob
from _p import SB,REV
from PIL import Image,ImageDraw
book,out=sys.argv[1:3]; rows=[]
for a in sys.argv[3:]:
    s,n,r=a.split(':'); n=int(n); x0,y0,x1,y1=map(int,r.split(','))
    sid=glob.glob(f'/tmp/r/{book}/{s}*')[0].split('/')[-1]
    o=Image.open(f'{REV}/{book}/{sid}/{n:02d}.jpg').convert('RGB'); o=o.resize((800,round(o.height*800/o.width)))
    c=Image.open(f'/tmp/r/{book}/{sid}/{n:02d}.jpg')
    z=min(2.0,1150/(x1-x0))
    for im in (o,c): rows.append(im.crop((x0,y0,x1,y1)).resize((round((x1-x0)*z),round((y1-y0)*z))))
W=max(r.width for r in rows); H=sum(r.height+6 for r in rows)
s=Image.new('RGB',(W,H),'red'); y=0
for r in rows: s.paste(r,(0,y)); y+=r.height+6
s.save(out,quality=88); print(out,s.size)
