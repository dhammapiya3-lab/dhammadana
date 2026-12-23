import sys;sys.path[:0]=['/home/claude','/home/claude/jt']
import cv2,numpy as np,glob,os,shutil
from PIL import Image
import clean2 as c2, starcheck as sc
from fit4 import M
D='/home/claude/storybooks-src/new/New-Jataka/'; O='/tmp/w/o/'; shutil.rmtree(O,ignore_errors=True)
X0,Y0=1695,855
A={17:.49,1:.23,6:0}   # 2번 이야기 장별 진하기(나머지 .29)
def box(I):
    """글 상자(크림색 큰 덩어리) + 테두리 자리"""
    m=(np.abs(I.astype(int)-np.array([214,236,245])).max(2)<=9).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    n,l,s,_=cv2.connectedComponentsWithStats(m); o=np.zeros(m.shape,np.uint8)
    for k in range(1,n):
        x,y,w,h,a=s[k]
        if a>15000 and w>300: o[y:y+h,x:x+w]=1
    m=cv2.morphologyEx(m*o,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8))  # 글자 자리를 메운 실제 상자 모양(둥근 모서리)
    k=lambda r:cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))>0
    J=I.astype(int); return k(6)|(k(9)&(J[...,2]-J[...,0]>62)&(J[...,2]>105))  # 금색 테두리
def fill24(J):
    # 24장: 별이 한 번 더 덧그려져 옅은 물방울 자국이 남음 → 왼쪽 가사 색으로 채움(가지와 아래 주름선은 그대로)
    P=np.array([(1711,900),(1724,893),(1735,884),(1741,876),(1746,887),(1753,895),(1761,902),(1763,908),(1757,918),(1748,916),(1735,914),(1722,911)],np.int32)
    z=np.zeros(J.shape[:2],np.uint8); cv2.fillPoly(z,[P],1); w=cv2.GaussianBlur(z.astype(np.float32),(0,0),1.6)[...,None]
    q=np.clip(J,0,255).astype(np.uint8); s=q[896:910,1700:1716].reshape(-1,3); s=np.median(s[s.max(1)>150],0)
    yy,xx=np.mgrid[0:J.shape[0],0:J.shape[1]].astype(np.float32); sh=1-.0022*np.clip(xx-1712,0,60)-.003*np.clip(yy-900,-20,20)
    n=cv2.GaussianBlur(np.random.default_rng(3).normal(0,1,J.shape[:2]).astype(np.float32),(0,0),.9)*7
    return J*(1-w)+np.clip(s[None,None]*sh[...,None]+n[...,None],0,255)*w
def six(I):
    # 6번 9장: 거의 불투명한 별이 모서리에 걸림 → 왼쪽 나뭇결을 비스듬한 기울기(.185)에 맞춰 옮겨 채움
    c=I.astype(int); sat=c.max(2)-c.min(2); z=np.zeros(c.shape[:2],np.uint8); z[964:994,1796:1834]=((sat<48)&(c.min(2)>95))[964:994,1796:1834]
    n,l,st,_=cv2.connectedComponentsWithStats(z); z=(l==1+np.argmax(st[1:,4])).astype(np.uint8); z=cv2.dilate(z,np.ones((5,5),np.uint8)); z[:,1834:]=0; z[994:]=0
    dx=37; J=I.astype(np.float32); s=cv2.warpAffine(J,np.float32([[1,0,-dx],[0,1,-dx*.185]]),(J.shape[1],J.shape[0]),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    w=cv2.GaussianBlur(z.astype(np.float32),(0,0),1.)[...,None]; w[:,1834:]=0; w[994:]=0; return J*(1-w)+s*w
def star(I,a,ring=1):
    c=I[Y0:Y0+100,X0:X0+100].astype(np.float32); m=M(49.25,49.3,36.4,.66); r=np.clip(c2.rv(c,np.float32(a)*m),0,255)
    r=c2.heal(r,None,m>.5,ring=ring,poi=0); z=c2.di(m>.3,2)&~c2.er(m>.5,3); r=c2.chroma(r,z,3); J=I.astype(np.float32).copy(); J[Y0:Y0+100,X0:X0+100]=r; return J
def one(st,n,I):
    J=I.astype(np.float32)
    if st=='002':
        if A.get(n,.29): J=star(J,A.get(n,.29))
        if n==24: J=fill24(J)
        if n in(1,6,24): J=c2.corner(J)
    elif st=='006': J=six(I)
    else: J=c2.corner(J)
    b=box(I); return np.where(b[...,None],I,np.clip(J,0,255).astype(np.uint8))
if __name__=='__main__':
    for d in sorted(glob.glob(D+'00[2-6]*')):
        nm=os.path.basename(d); st=nm[:3]; os.makedirs(O+nm)
        for f in sorted(glob.glob(d+'/[0-9][0-9].jpg')):
            n=int(f[-6:-4])
            if st=='006' and n!=9: continue
            I=cv2.imread(f); J=one(st,n,I); q=Image.open(f).quantization
            Image.fromarray(J[:,:,::-1]).save(f'{O}{nm}/{n:02d}.jpg',qtables=q,subsampling=2)
            K=cv2.imread(f'{O}{nm}/{n:02d}.jpg'); e=np.abs(K.astype(int)-I).max(2); e[850:996,1690:1836]=0; assert (e>40).sum()<250,(nm,n,(e>40).sum())
