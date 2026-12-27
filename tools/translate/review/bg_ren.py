"""반떼 지: 한글판을 큰 그림으로 그려 /tmp/k/<편>/NN.jpg 로, 쪽마다 가장 작은 글씨 크기 출력. python3 bg_ren.py 16 17 → bg_mk6.py /tmp/k/16 /tmp/r16"""
import json,glob,sys,os
sys.path.insert(0,'/home/claude/sb/pipeline'); from render import render
os.chdir('/home/claude/sb')
from PIL import Image
for a in sys.argv[1:]:
    f=glob.glob(f'ko/Bhante-G/{a}-*.json')[0]; os.makedirs(f'/tmp/k/{a}',exist_ok=True)
    for i,p in enumerate(json.load(open(f)),1):
        g=render(f'cache/orig/Bhante-G/{p["img"]}',p['boxes']).convert('RGB'); g.resize((1600,900),Image.LANCZOS).save(f'/tmp/k/{a}/{i:02d}.jpg',quality=92)
        z=g.width/800; q=[round(d['size']/z,2) for d in render.drawn if ''.join(d['texts']).strip()]; print(a,i,min(q) if q else '-',render.qa or '')
