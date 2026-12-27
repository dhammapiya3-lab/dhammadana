# 바탕(base·er)의 오른쪽 아래 별을 액자 밖 부분까지 지움
import sys,cv2,numpy as np,glob,os;sys.path.insert(0,'/home/claude/jataka_new')
import dewm3,dewm15
from base import geo
def clean(k):
  R=cv2.imread(f'raw/{k}.jpg');H,W=R.shape[:2]
  if k[:3] in('001','003','004'):dewm3.main(R)
  elif k[:3] in('006','007','008','009','010'):dewm15.main2(R)
  else:return
  c,s,t=geo(W,H);X=int((1829-86)/s+c);Y=int((988-86+t)/s+c)
  A=np.zeros((H,W),np.float32);A[H-330:,X:]=1;A[Y:,W-360:]=1
  A=cv2.GaussianBlur(A,(0,0),1.2)[...,None]
  for d in('base','er'):
    f=f'{d}/{k}.png'
    if os.path.exists(f):
      I=cv2.imread(f);cv2.imwrite(f,np.clip(I*(1-A)+R*A,0,255).astype(np.uint8),[16,1])
if __name__=='__main__':
  from lists import ALL
  for k in sorted(ALL):clean(k)
