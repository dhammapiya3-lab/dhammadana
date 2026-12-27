import cv2,json,os,subprocess,numpy as np,glob,shutil
from ell2 import C
from base import geo,site,to_raw
from er2 import emask
from er import wipe
E={0:[(86,78,16,36)],1:[(89,87,10,10)],2:[(88,90,16,26)],3:[(86,83,9,16)],4:[(84,67,14,22)],6:[(90,102,12,26)],7:[(88,82,12,20)],11:[(102,88,7,14)],13:[(90,83,7,10)],14:[(89,87,8,8),(89,104,8,9)],15:[(91,88,11,12)],16:[(87,88,9,11)],17:[(90,88,9,10),(119,91,8,9)],18:[(108,65,6,7)],19:[(101,84,6,12)],20:[(90,90,10,11)],21:[(85,90,12,12)],22:[(88,87,8,10)],23:[(88,88,9,11)],24:[(87,90,8,9)],25:[(88,88,12,14)],26:[(89,89,10,11)],28:[(87,77,9,10),(90,94,9,10)],29:[(88,88,9,12)],30:[(88,88,13,13)],31:[(88,88,8,12)],32:[(87,95,7,9)],33:[(89,87,9,12)],34:[(87,89,9,11)],35:[(88,88,10,13)],37:[(88,89,6,9)],38:[(89,92,7,12)],40:[(79,108,9,16)],41:[(88,89,15,22)],42:[(87,86,13,17)]}
G2='026_17 027_22 028_13 028_14 028_15 028_16 028_24 028_25 028_26 029_13 029_14 029_15 029_16 029_17 029_19 029_20 029_21 029_22 030_03 030_10 030_15 030_20 030_21'.split()
MK=sorted({C[i][0] for i in E});ALL2=sorted(set(MK)|set(G2))
json.dump(ALL2,open('all2.json','w'));print(len(MK),len(G2),len(ALL2))
T='/home/claude/jataka_new/'
for k in ALL2:
  no,n=k.split('_');os.makedirs(f's_raw/{no}',exist_ok=True);I=cv2.imread(f'raw2/{k}.jpg');cv2.imwrite(f's_raw/{no}/scene_{n}.png',I,[16,1])
for no in sorted({k[:3] for k in ALL2}):
  L=[k[4:] for k in ALL2 if k[:3]==no]
  subprocess.run(['python3',T+'compose.py',f'/home/claude/fix9/s_raw/{no}',T+f'captions_{no}.json',f'/home/claude/fix9/chk/{no}','99',*L],cwd=T,capture_output=True,text=True,check=True)
for k in ALL2:
  I=cv2.imread(f'raw2/{k}.jpg');H,W=I.shape[:2];a=cv2.imread(f'chk/{k[:3]}/{k[4:]}.jpg');b=site(k);q=cv2.absdiff(a,b).max(2)
  big=(q>40).mean()*100;q=cv2.GaussianBlur(q,(5,5),0);m=(q>14).astype(np.uint8);m[:88]=0;m[:,:88]=0;m[992:]=0;m[:,1832:]=0
  n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((5,5))))
  if n>1:
    M=to_raw(cv2.dilate(m,cv2.getStructuringElement(2,(9,9))).astype(np.float32),W,H,1);A=cv2.GaussianBlur(M,(0,0),2)[...,None];I=np.clip(I*(1-A)+to_raw(b,W,H)*A,0,255).astype(np.uint8);print(k,'%.2f'%big,[tuple(map(int,x)) for x in st[1:]][:4])
  cv2.imwrite(f'base/{k}.png',I,[16,1])
cur={};S=[]
for i,L in E.items():
  k,x,y=C[i]
  if k not in cur:cur[k]=cv2.imread(f'base/{k}.png')
  I=cur[k];O=I.copy();H,W=I.shape[:2];c,s,t=geo(W,H);f=1920/W
  for u,v,a,b in L:
    X=((x+(u-90)*52/180-86)/s+c)*f;Y=((y+(v-90)*52/180-86+t)/s+c)*f;z=52/180/s*f
    m=emask(I,X,Y,a*z,b*z)
    if m.sum():wipe(I,m)
    else:print('없음',i)
  X=int(((x-86)/s+c));Y=int((y-86+t)/s+c);r=int(26/s)
  S.append(np.hstack([cv2.resize(J[max(0,Y-r):Y+r,max(0,X-r):X+r],(110,130),interpolation=3) for J in(O,I)]))
for k,I in cur.items():cv2.imwrite(f'er/{k}.png',I,[16,1])
while len(S)%8:S.append(S[0]*0)
cv2.imwrite('er3.jpg',np.vstack([np.hstack(S[i:i+8]) for i in range(0,len(S),8)]),[1,92])
