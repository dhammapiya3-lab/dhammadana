"""ko 파일로 모든 쪽을 다시 그림(/tmp/r/책/이야기/NN.jpg 800px) + 여섯 장씩 모아 보기(/tmp/r/책/six_이야기_K.jpg)
python3 tools/translate/review/rall.py 책 [이야기..]"""
import json,glob,os,sys
from _p import SB,REV
from render import render
from PIL import Image
book=sys.argv[1]; want=sys.argv[2:]
for f in sorted(glob.glob(f'{SB}/ko/{book}/*.json')):
    sid=os.path.basename(f)[:-5]
    if want and not any(sid.startswith(w) for w in want): continue
    od=f'/tmp/r/{book}/{sid}'; os.makedirs(od,exist_ok=True); ims=[]
    for n,pg in enumerate(json.load(open(f)),1):
        im=render(f'{REV}/{book}/{sid}/{n:02d}.jpg',pg['boxes']).convert('RGB')
        im=im.resize((800,round(im.height*800/im.width))); im.save(f'{od}/{n:02d}.jpg',quality=88); ims.append(im)
    for k in range(0,len(ims),6):
        g=ims[k:k+6]; w=600; h=max(round(i.height*w/800) for i in g)
        s=Image.new('RGB',(w*2+6,(h+6)*3),'white')
        for j,i in enumerate(g): s.paste(i.resize((w,round(i.height*w/800))),((j%2)*(w+6),(j//2)*(h+6)))
        s.save(f'/tmp/r/{book}/six_{sid[:2]}_{k//6+1}.jpg',quality=85)
    print(sid,len(ims))
