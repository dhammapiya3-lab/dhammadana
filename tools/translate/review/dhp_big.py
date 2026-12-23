"""python3 big.py 05-11 [쪽 …] — 진짜 큰 원본에 ko 파일을 그려 원본(왼쪽)·한글판(오른쪽) 나란히 $XD/bigNN.jpg"""
import sys,json,os,subprocess,numpy as np; sys.path.insert(0,'/home/claude/sb/pipeline'); import render
from PIL import Image
s=sys.argv[1]; oc=json.load(open(f'/home/claude/sb/data/ocr/Dhammapada/{s}.json')); ko=json.load(open(f'/home/claude/sb/ko/Dhammapada/{s}.json'))
ps=[int(x) for x in sys.argv[2:]] or range(1,len(oc)+1); xd=os.environ.get('XD',f'/tmp/x/{s}'); os.makedirs(xd,exist_ok=True)
for n in ps:
    im=oc[n-1]['img']; f='/home/claude/orig/'+os.path.basename(im)
    if not os.path.exists(f): subprocess.run(['curl','-sSf','-m','90','-o',f,'https://dharma-storybooks.net/Dhammapada/'+im],check=True)
    g=render.render(f,ko[n-1]['boxes']); g=g if isinstance(g,Image.Image) else Image.fromarray(np.asarray(g)[...,::-1])
    o=Image.open(f).convert('RGB'); w,h=1000,round(1000*o.height/o.width)
    S=Image.new('RGB',(2*w+8,h)); S.paste(o.resize((w,h)),(0,0)); S.paste(g.convert('RGB').resize((w,h)),(w+8,0)); S.save(f'{xd}/big{n:02d}.jpg',quality=88); print(n,o.size)
