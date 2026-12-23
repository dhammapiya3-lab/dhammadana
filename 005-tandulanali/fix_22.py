import cv2,numpy as np
B='/home/claude/src/new/New-Jataka/005-Tandulanali'
I=cv2.imread(B+'/22.jpg'); G=cv2.imread('/home/claude/g522/j5fix_22.jpg'); c=I[88:946,88:1832]
o=cv2.SIFT_create(8000); k1,d1=o.detectAndCompute(cv2.cvtColor(G,6),None); k2,d2=o.detectAndCompute(cv2.cvtColor(c,6),None)
m=[a for a,b in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.75*b.distance]
P=np.float32([k1[a.queryIdx].pt for a in m]); Q=np.float32([k2[a.trainIdx].pt for a in m])+88
H,s=cv2.findHomography(P,Q,cv2.RANSAC,2.); print(len(m),int(s.sum())); print(H.round(4))
W=cv2.warpPerspective(G,H,(1920,1080),flags=cv2.INTER_AREA)
cv2.imwrite('/tmp/w/W.png',W)
d=np.abs(cv2.GaussianBlur(W,(0,0),3).astype(int)-cv2.GaussianBlur(I,(0,0),3)).mean(2); d[:88]=0;d[944:]=0;d[:,:88]=0;d[:,1832:]=0
cv2.imwrite('/tmp/w/D.png',np.clip(d*5,0,255).astype(np.uint8))
import os
from PIL import Image,ImageDraw,ImageFont
import glob
z=(d>13).astype(np.uint8); z[:215]=0; z[835:]=0; z[:,:95]=0; z[:,752:]=0; z[445:,690:]=0
z=cv2.morphologyEx(z,cv2.MORPH_OPEN,np.ones((7,7),np.uint8)); n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(z,np.ones((15,15),np.uint8)))
k=1+np.argmax(st[1:,4]); z=(l==k).astype(np.uint8); print('자리',st[k])
z=cv2.morphologyEx(z,cv2.MORPH_CLOSE,np.ones((61,61),np.uint8)); z[442:,690:]=0
w=cv2.GaussianBlur(cv2.dilate(z,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),3)[...,None]
O='/home/claude/fix_2_5/005-Tandulanali'
for e in('','-en'):
    E=cv2.imread(B+e+'/22.jpg'); r=np.abs(E.astype(int)-I).max(2)*(w[...,0]>.01); print(e or 'ko','글 상자와 겹침',int((r>30).sum()))
    J=np.clip(E*(1-w)+W*w,0,255).round().astype(np.uint8); os.makedirs(O+e,exist_ok=True)
    Image.fromarray(J[:,:,::-1]).save(O+e+'/22.jpg',qtables=Image.open(B+e+'/22.jpg').quantization,subsampling=2)
F=ImageFont.truetype(sorted(glob.glob('/home/claude/tools/fonts/*.ttf'))[0],38); P=Image.new('RGB',(1920,2280),(250,246,238)); dr=ImageDraw.Draw(P)
for i,(t,f) in enumerate((('5번 22장 — 고치기 전',B+'/22.jpg'),('5번 22장 — 고친 뒤',O+'/22.jpg'))):
    dr.text((20,10+i*1140),t,font=F,fill=(80,40,20)); P.paste(Image.open(f),(0,60+i*1140))
P.save('/home/claude/고친그림_5번_22장.png'); cv2.imwrite('/tmp/w/t.png',cv2.imread(O+'/22.jpg')[180:880,88:900]); cv2.imwrite('/tmp/w/te.jpg',cv2.resize(cv2.imread(O+'-en/22.jpg'),(960,540)))
