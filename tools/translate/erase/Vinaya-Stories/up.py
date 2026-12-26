"""올리기 전 시험: 원본을 2645px 로 늘려 진짜 큰 그림처럼 그림. up.py 편이름 쪽 x0,y0,x1,y1 …"""
import json,sys,copy,cv2,numpy as np
sys.path.insert(0,'/home/claude/sb/pipeline'); from render import render; from PIL import Image
o=[]
for a in sys.argv[1:]:
    s,n,r=a.split(':'); n=int(n); q=[int(v) for v in r.split(',')]; e=Image.open(f'/home/claude/vs/orig/{s}/{n:02d}.jpg').convert('RGB'); e.resize((2645,round(e.height*2645/e.width)),Image.LANCZOS).save('/tmp/u.jpg',quality=95)
    im=np.asarray(render('/tmp/u.jpg',copy.deepcopy(json.load(open(f'/home/claude/sb/ko/Vinaya-Stories/{s}.json'))[n-1]['boxes'])).convert('RGB'))[...,::-1]; z=2645/800; c=im[int(q[1]*z):int(q[3]*z),int(q[0]*z):int(q[2]*z)]; o.append(cv2.resize(c,(1300,int(c.shape[0]*1300/c.shape[1])),interpolation=cv2.INTER_AREA))
cv2.imwrite('/tmp/a.jpg',np.vstack(o))
