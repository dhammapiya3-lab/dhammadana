import cv2,numpy as np
a=cv2.imread('/home/claude/rev/Dhammapada/08-03/01.jpg'); H,W=a.shape[:2]; print(a.shape)
R=(222,60,588,208); S=3
g=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
th=cv2.morphologyEx(g,cv2.MORPH_TOPHAT,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
m=np.zeros((H,W),np.uint8)
for x0,y0,x1,y1 in [(240,72,568,102),(238,102,568,125),(274,135,531,192)]: m[y0:y1,x0:x1]=th[y0:y1,x0:x1]>14
d=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
f=cv2.inpaint(a,d,4,cv2.INPAINT_TELEA)
e=cv2.morphologyEx(d,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))
b=cv2.GaussianBlur(f,(0,0),5)
w=np.maximum(cv2.GaussianBlur(e.astype(np.float32),(0,0),5),cv2.GaussianBlur(d.astype(np.float32),(0,0),1.5))[...,None]
o=f*(1-w)+b*w
lum=cv2.GaussianBlur(o.astype(np.float32),(0,0),9).mean(2,keepdims=True); 
t=np.zeros((H,W),np.float32); t[84:180,290:535]=1; t=cv2.GaussianBlur(t,(0,0),20)
X=np.arange(W)[None,:]; Y=np.arange(H)[:,None]; t=t*np.clip((R[2]-8-X)/40,0,1)*np.clip((X-R[0]-8)/30,0,1)*np.clip((R[3]-8-Y)/30,0,1)*np.clip((Y-R[1]-8)/20,0,1)
o=o*(1-(t[...,None])*np.clip((lum-95)/100,0,1)*.33)
n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(H,W)).astype(np.float32),(0,0),.8); o+=(n/n.std()*1.8)[...,None]*w
c=np.clip(o,0,255).astype(np.uint8)[R[1]:R[3],R[0]:R[2]]
import os; os.makedirs('/home/claude/sb/fix/Dhammapada/patch',exist_ok=True)
cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/08-03-01.png',cv2.resize(c,None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC))
