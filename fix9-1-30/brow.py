# 얼굴마다 두 눈 사이 위쪽(이마)의 작은 어둡거나 붉은 점 찾기. 결과 brow.json, 모음 그림 bw0.jpg~
import mt,cv2,numpy as np,glob,os,json,sys
B='/home/claude/dhammadana/new/New-Jataka/';F=[]
for d in sorted(os.listdir(B)):
  if d.endswith('-en') or not d[:3].isdigit():continue
  n=int(d[:3])
  if 1<=n<=20 or 26<=n<=30:
    for f in sorted(glob.glob(B+d+'/*.jpg')):
      q=f'out_new/{d[:3]}/{f[-6:]}';F.append((f'{d[:3]}_{f[-6:-4]}',q if os.path.exists(q) else f))
m=mt.MTCNN();R=[];nf=0
for k,f in F:
  I=cv2.imread(f)
  try:D=m.detect_faces(cv2.cvtColor(cv2.resize(I,(2880,1620),interpolation=2),4))
  except Exception:D=[]
  J=cv2.cvtColor(I,cv2.COLOR_BGR2LAB)
  for r in D:
    p=r['keypoints'];a,b=np.array(p['left_eye'])/1.5,np.array(p['right_eye'])/1.5;ed=max(np.hypot(*(b-a)),r['box'][2]/1.5*.42);c=(a+b)/2
    if r['box'][2]<18 or r['confidence']<.8:continue
    nf+=1;v=(b-a)/max(np.hypot(*(b-a)),1);ang=np.degrees(np.arctan2(v[1],v[0]))
    if abs(ang)>50:ang=0
    s=64/ed;M=cv2.getRotationMatrix2D((float(c[0]),float(c[1])),ang,s);M[:,2]+=np.array([60,100])-c
    P=cv2.warpAffine(I,M,(120,140),flags=2,borderMode=1);L=cv2.cvtColor(P,cv2.COLOR_BGR2LAB).astype(np.float32);S=0;at=(0,0)
    for z in(3.,4.5,6.5):
      g=cv2.GaussianBlur(L,(0,0),z*.7);q=int(z*2.6);K=np.zeros((2*q+1,2*q+1),np.float32);cv2.circle(K,(q,q),q,1,2);K/=K.sum()
      mm=cv2.filter2D(L,-1,K);sd=np.sqrt(np.maximum(cv2.filter2D(L*L,-1,K)-mm*mm,0))
      e=(mm[...,0]-g[...,0])+1.5*np.maximum(g[...,1]-mm[...,1],0)-.7*sd[...,0];e[:28]=-9;e[92:]=-9;e[:,:32]=-9;e[:,88:]=-9
      i=np.unravel_index(np.argmax(e),e.shape)
      if e[i]>S:S=float(e[i]);at=(int(i[1]),int(i[0]))
    N=cv2.invertAffineTransform(M)@np.array([at[0],at[1],1.])
    R.append((S,k,float(c[0]),float(c[1]),float(ed),float(N[0]),float(N[1]),P.tolist() if 0 else None,M.tolist(),f))
R.sort(key=lambda r:-r[0]);json.dump(R,open('brow.json','w'));print(len(F),nf,[round(r[0]) for r in R[::300]])
