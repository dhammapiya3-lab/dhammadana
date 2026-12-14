"""상자 하나의 설정을 여러 가지로 바꿔 그려 비교 → /tmp/try.jpg (위부터 원본·지금·바꾼 것들, 4배까지 확대)
python3 tools/translate/review/try.py 책 이야기앞글자 쪽 상자N '{json}' ['{json}'..] x0,y0,x1,y1   (null = 그 열쇠 빼기)"""
import json,glob,sys,copy
from _p import SB,REV
from render import render
from PIL import Image
book,s,n,i=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); vs=sys.argv[5:-1]; r=tuple(map(int,sys.argv[-1].split(',')))
f=glob.glob(f'{SB}/ko/{book}/{s}*.json')[0]; sid=f.split('/')[-1][:-5]; pg=json.load(open(f))[n-1]
src=f'{REV}/{book}/{sid}/{n:02d}.jpg'
def sm(im): return im.convert('RGB').resize((800,round(im.height*800/im.width)))
ims=[sm(Image.open(src)),sm(render(src,pg['boxes']))]
for v in vs:
    bx=copy.deepcopy(pg['boxes']); d=json.loads(v)
    if i>=len(bx): bx.append({'ko':' ','cover':None,'whole':True,'thr':20,'grow':2,'speck':True})   # 상자N=개수 → 새 지우기 상자
    for k,x in d.items():
        if x is None: bx[i].pop(k,None)
        else: bx[i][k]=x
    ims.append(sm(render(src,bx)))
z=min(4,1100/(r[2]-r[0])); rows=[im.crop(r).resize((round((r[2]-r[0])*z),round((r[3]-r[1])*z))) for im in ims]
S=Image.new('RGB',(rows[0].width,sum(x.height+6 for x in rows)),'red'); y=0
for x in rows: S.paste(x,(0,y)); y+=x.height+6
S.save('/tmp/try.jpg',quality=88); print(S.size)
