# 이마 표시 지우기 2차: marks2.json = [[장, 완성본x, y, 얼굴배율s, 반너비, 반높이]] (crop 단위)
import cv2,numpy as np,json,sys,os
from er import wipe
def mask(I,x,y,s,a,b,force=0):
  # crop 단위 a,b → 원본 px. 안에서 살색보다 어둡거나 붉은 것만
  a,b=a/s,b/s;H,W=I.shape[:2];P=int(max(a,b)*2.2+8);x0,y0,x1,y1=max(0,int(x-P)),max(0,int(y-P)),min(W,int(x+P)),min(H,int(y+P))
  L=cv2.cvtColor(I[y0:y1,x0:x1],cv2.COLOR_BGR2LAB).astype(np.float32);yy,xx=np.mgrid[y0:y1,x0:x1];d=((xx-x)/a)**2+((yy-y)/b)**2;e=d<=1
  ring=(d>1)&(d<3);rv=L[ring];sk=rv[:,0]>np.percentile(rv[:,0],35);ref=np.median(rv[sk],0)
  D=np.sqrt(((L[...,0]-ref[0])*.55)**2+((L[...,1]-ref[1])*1.4)**2+((L[...,2]-ref[2])*.6)**2)
  c=(e&(D>5)).astype(np.uint8);dark=((L[...,0]<ref[0]*.62)&(L[...,1]<ref[1]+9)).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(dark);keep=np.zeros_like(c)
  for i in range(1,n):
    q=lab==i
    if (q&~e).sum()>(.8 if force else .35)*q.sum():keep[q]=1
  if force==2:keep[:]=0;c=(e&(D>3.5)).astype(np.uint8)
  r=max(3,int(2.6/s+1.5)|1);k=cv2.dilate(c,cv2.getStructuringElement(2,(r,r)));k[cv2.dilate(keep,np.ones((3,3),np.uint8))>0]=0
  m=np.zeros((H,W),np.uint8);m[y0:y1,x0:x1]=k;return m
def erase(I,x,y,s,a,b,force=0):
  m=mask(I,x,y,s,a,b,force)
  if m.sum():wipe(I,m)
  return m.sum()
