import sys,json; sys.path.insert(0,'/home/claude/sb/tools/translate')
from paths import REV,SB
import render
from PIL import Image
sid,book=sys.argv[1],sys.argv[2]
pages=json.load(open(f'{SB}/ko/{book}/{sid}.json'))
for i,p in enumerate(pages,1):
    f=f'{REV}/{book}/{sid}/{i:02d}.jpg'; W=Image.open(f).width
    render.render(f,p['boxes'])
    out=[round(d['size']*800/W,1) for d in render.render.drawn]
    print(i,out)
