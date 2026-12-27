# raw 를 사이트 그림과 같게 맞춘 바탕(base) 만들기: 사이트에서 이미 고친 점·별·사람을 원본 크기로 옮김
import cv2,glob,numpy as np,json,os
from lists import *
S='/home/claude/dhammadana/new/New-Jataka/'
def geo(W,H):
  c=int(W*.04);sw,sh=W-2*c,H-2*c;s=1748/sw;nh=int(sh*s);ex=nh-908;top=int(ex*.6) if ex>0 else 0
  return c,s,top      # 사이트 x=86+(X-c)*s, y=86+(Y-c)*s-top
def site(k,en=0):
  d=[g for g in glob.glob(S+k[:3]+'-*') if g.endswith('-en')==bool(en)][0];return cv2.imread(f'{d}/{k[4:]}.jpg')
def to_raw(im,W,H,fl=cv2.INTER_CUBIC):
  c,s,t=geo(W,H);M=np.float32([[s,0,86-c*s],[0,s,86-c*s-t]])
  return cv2.warpAffine(im,M,(W,H),flags=fl|cv2.WARP_INVERSE_MAP)
def capbox(k,en=0): # 글 상자 자리(사이트 좌표)
  im=site(k,en);return None
if __name__=='__main__':
  os.makedirs('base',exist_ok=True)
  for k in sorted(ALL):
    R=cv2.imread(f'raw/{k}.jpg');H,W=R.shape[:2]
    a=cv2.imread(f'chk/{k[:3]}/{k[4:]}.jpg');b=site(k)
    q=cv2.absdiff(a,b).max(2);q=cv2.GaussianBlur(q,(5,5),0);m=(q>14).astype(np.uint8)
    m[:88]=0;m[:, :88]=0;m[992:]=0;m[:,1832:]=0
    n,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((5,5))))
    if n>1:
      M=to_raw(cv2.dilate(m,cv2.getStructuringElement(2,(9,9))).astype(np.float32),W,H,cv2.INTER_LINEAR);A=cv2.GaussianBlur(M,(0,0),2)[...,None]
      R=np.clip(R*(1-A)+to_raw(b,W,H)*A,0,255).astype(np.uint8)
      print(k,[tuple(int(v) for v in x) for x in st[1:]][:6],flush=True)
    cv2.imwrite(f'base/{k}.png',R,[16,1])
