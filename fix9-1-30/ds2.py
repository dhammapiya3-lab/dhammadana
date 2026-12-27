import cv2,glob,json,numpy as np
T=[];Z=[]
for d in sorted(glob.glob('/home/claude/dhammadana/new/New-Jataka/02[1-5]*')):
  if d.endswith('-en'):continue
  for f in sorted(glob.glob(d+'/*.jpg')):
    im=cv2.imread(f);L=cv2.cvtColor(im,cv2.COLOR_BGR2LAB).astype(int);a=L[...,1];b=L[...,2];l=L[...,0]
    A=a.astype(np.uint8);bg=cv2.medianBlur(A,21).astype(int);lb=cv2.medianBlur(l.astype(np.uint8),21).astype(int)
    sk=((bg>134)&(bg<160)&(b>140)&(b<175)&(lb>95)&(lb<205)).astype(np.uint8)
    m=(((a-bg)>8)&(l>60)&(sk>0)).astype(np.uint8)
    n,lab,st,c=cv2.connectedComponentsWithStats(m,connectivity=8)
    dark=(l<70).astype(np.float32);skin=((a>132)&(a<162)&(b>140)&(b<178)&(l>85)).astype(np.float32)
    for i in range(1,n):
      x,y,w,h,ar=st[i]
      if not(4<=ar<=260 and w<=16 and 3<=h<=34 and h>=w*.9 and 90<y<870):continue
      s=max(8,h)
      side=np.concatenate([skin[y:y+h,max(0,x-s):x].ravel(),skin[y:y+h,x+w:x+w+s].ravel()])
      if side.size==0 or side.mean()<.85:continue
      # 눈썹: 바로 아래 양쪽에 어두운 곳
      q=dark[y+h:y+h+int(1.6*s)+6,max(0,x-int(2.5*s)-8):x+w+int(2.5*s)+8]
      if q.size==0 or q.mean()<.06:continue
      top=dark[max(0,y-3*s-10):y,max(0,x-20):x+20]
      Z.append((f.split('/')[-2][:3]+'_'+f[-6:-4],int(x),int(y),int(w),int(h)))
      cx,cy=x+w//2,y+h//2;r=max(28,int(h*2.4));p=cv2.copyMakeBorder(im,r,r,r,r,cv2.BORDER_REPLICATE)
      c0=cv2.resize(p[cy:cy+2*r,cx:cx+2*r],(120,120),interpolation=2);cv2.putText(c0,str(len(Z)),(2,12),0,.45,(255,0,0),1);T.append(c0)
print(len(T));json.dump(Z,open('dots2.json','w'))
while len(T)%16:T.append(np.zeros((120,120,3),np.uint8))
for k in range(0,len(T),256):cv2.imwrite(f'd2_{k//256}.jpg',np.vstack([np.hstack(T[j:j+16]) for j in range(k,min(k+256,len(T)),16)]))
