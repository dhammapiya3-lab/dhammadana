"""6~10번: 액자 모서리에 걸린 작은 별(중심 약 1825.5,989.7 · R 17)을 흰색 되살리기로 지움"""
import cv2,numpy as np,glob,os,sys
from PIL import Image
D='/home/claude/src/new/New-Jataka/'; O='/tmp/w/o610/'; X0,Y0,X1,Y1=1795,960,1834,994; S=8
yy,xx=np.mgrid[0:(Y1-Y0)*S,0:(X1-X0)*S].astype(np.float32); yy=(yy+.5)/S+Y0; xx=(xx+.5)/S+X0
def M(x,y,R,p): return cv2.resize(((np.abs(xx-x)/R)**p+(np.abs(yy-y)/R)**p<1).astype(np.float32),(X1-X0,Y1-Y0),interpolation=cv2.INTER_AREA)
rv=lambda c,a:(c-a[...,None]*255)/(1-a[...,None])
def rough(r): return np.abs(np.diff(r,axis=0)).sum()+np.abs(np.diff(r,axis=1)).sum()
files={s:[f for f in sorted(glob.glob(D+f'{s:03d}-*/[0-9][0-9].jpg')) if '-en/' not in f] for s in range(6,11)}
L=lambda f:cv2.imread(f)
def geo():
    A=np.mean([L(f)[Y0:Y1,X0:X1].astype(np.float32) for s in files for f in files[s] if not f.endswith('006-Devadhamma/09.jpg')],0)
    b=(1e9,1826,990,17,.66,.4)
    for st in(1,.5,.25,.12):
        for _ in range(4):
            c=b
            for k in range(1,6):
                for d in(-2,-1,1,2):
                    q=list(c[1:]); q[k-1]+=d*st*(1,1,1,.04,.04)[k-1]
                    v=rough(np.clip(rv(A,M(*q[:4])*q[4]),0,255))
                    if v<b[0]: b=(v,*q)
    return b,rough(A)
def alpha(c,m):
    """이 장에서 별이 가장 매끈하게 사라지는 진하기"""
    return min((rough(np.clip(rv(c,m*a),0,255)),a) for a in np.arange(0,.62,.01))[1]
if __name__=='__main__':
    g,r0=geo(); print('모양',[round(float(v),3) for v in g],'처음',r0); m=M(*g[1:5])
    rg=((m>.04)&(m<.96)).astype(np.uint8); al={}
    for s in files:
        al[s]=[round(float(alpha(L(f)[Y0:Y1,X0:X1].astype(np.float32),m)),2) for f in files[s]]; print(s,al[s])
