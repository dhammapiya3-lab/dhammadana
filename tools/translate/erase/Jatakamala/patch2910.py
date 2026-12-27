import cv2,numpy as np,json,copy,sys
from PIL import Image
sys.path.insert(0,'/home/claude/sb/pipeline'); from render import render
S='/home/claude/sb/'; e=Image.open('/home/claude/rev/Jatakamala/29-Brahmaloka/10.jpg').convert('RGB'); e.resize((2645,round(e.height*2645/e.width)),Image.LANCZOS).save('/tmp/u.jpg',quality=95)
bx=copy.deepcopy(json.load(open(S+'ko/Jatakamala/29-Brahmaloka.json'))[9]['boxes'])[:2]; bx[0]['ko']=' '
b=np.asarray(render('/tmp/u.jpg',bx).convert('RGB'))[...,::-1].copy(); o=cv2.imread('/tmp/u.jpg'); k=2645/800
R=[462,240,524,302]; x0,y0,x1,y1=[round(v*k) for v in R]
g=cv2.cvtColor(o,6); m=np.zeros_like(g); Q=[round(v*k) for v in(464,264,501.5,290)]
# 글자: 둘레(열림)보다 뚜렷이 밝은 가는 획
top=g.astype(int)-cv2.morphologyEx(g,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(17,17))).astype(int)
m[Q[1]:Q[3],Q[0]:Q[2]]=(top>38)[Q[1]:Q[3],Q[0]:Q[2]]*1; m=cv2.dilate(m,cv2.getStructuringElement(2,(11,11)))
f=cv2.inpaint(o,m,9,cv2.INPAINT_TELEA); 
# 왼쪽은 지금 지운 바탕, 오른쪽(글자 끝~개 머리)은 원본에서 획만 메운 것
w=np.clip((np.arange(o.shape[1])/k-470)/14,0,1)[None,:,None]; yy=(np.arange(o.shape[0])/k)[:,None,None]; w=w*np.clip((yy-256)/6,0,1)
r=(b*(1-w)+f*w).astype(np.uint8)
t=np.zeros_like(g); q=[round(v*k) for v in(482,248,497,257)]; t[q[1]:q[3],q[0]:q[2]]=(cv2.cvtColor(r,6)>105)[q[1]:q[3],q[0]:q[2]]; t=cv2.dilate(t,cv2.getStructuringElement(2,(9,9))); r=cv2.inpaint(r,t,9,cv2.INPAINT_TELEA)
cv2.imwrite(S+'fix/Jatakamala/patch/29-Brahmaloka-10.jpg',r[y0:y1,x0:x1],[1,95])
c=[round(v*k) for v in(440,230,540,310)]; cv2.imwrite('/tmp/try/p.jpg',cv2.hconcat([z[c[1]:c[3],c[0]:c[2]]*(1 if z.ndim==3 else 1) for z in(o,b,cv2.merge([m*255]*3),f,r)]))
