#!/usr/bin/env python3
"""제미나이 별 표식(✦)이 남았는지 완성본에서 자동으로 찾기 (운영자 요청, 2026-12-24)
  python3 starcheck.py <완성본 폴더 또는 그림…> [--sheet 묶음.jpg]
완성본(1920×1080, 테두리까지 입힌 것)을 받아 ① 그림 안에 남은 별 ② 오른쪽 아래 액자 모서리에 걸린 별 끝(흰 활꼴)을 찾는다.
의심이 하나라도 있으면 끝값 1. --sheet 는 모든 장의 오른쪽 아래를 모아 한 장으로 — 자동 검사와 따로 꼭 눈으로 본다."""
import sys,os,glob,cv2,numpy as np
TH=.5
X1,Y1=1834,994                      # 액자 안쪽 오른쪽·아래 끝
def tmpl(R,p=.66,n=6):
    N=int(R*2+9)|1; c=N/2; g=(np.arange(N*n)+.5)/n; m=((np.abs(g[None]-c)/R)**p+(np.abs(g[:,None]-c)/R)**p<1).astype(np.float32)
    return cv2.GaussianBlur(cv2.resize(m,(N,N),interpolation=cv2.INTER_AREA),(0,0),.6)
def grad(a): return cv2.Sobel(a,cv2.CV_32F,1,0,ksize=3),cv2.Sobel(a,cv2.CV_32F,0,1,ksize=3)
def clip(gx,gy,L=60.):
    s=np.minimum(1,L/np.maximum(np.hypot(gx,gy),1e-3)); return gx*s,gy*s
T=[(R,*grad(tmpl(R))) for R in(26,30,33,36,40,48)]
def star(I):
    """그림 안의 별: 윤곽 방향이 별 모양과 맞는 정도(0~1)가 가장 큰 곳"""
    b=cv2.GaussianBlur(I[Y1-330:Y1,X1-460:X1,0].astype(np.float32),(0,0),.7); gx,gy=clip(*grad(b)); best=(0,)
    for R,hx,hy in T:
        w=(np.hypot(hx,hy)>.4).astype(np.float32)
        num=cv2.matchTemplate(gx,hx,cv2.TM_CCORR)+cv2.matchTemplate(gy,hy,cv2.TM_CCORR)
        den=np.sqrt(np.maximum(cv2.matchTemplate(gx*gx+gy*gy,w,cv2.TM_CCORR),1)*float((hx*hx+hy*hy).sum())); s=num/np.maximum(den,1500)
        _,v,_,(x,y)=cv2.minMaxLoc(s); k=hx.shape[0]//2
        if v>best[0]: best=(v,X1-460+x+k,Y1-330+y+k,R)
    return best
def arc(I,g=None):
    f=cv2.GaussianBlur(I.astype(np.float32),(0,0),.7); best=(0,)
    for cx in range(1788,1800,2):
        for cy in range(948,960,2):
            for r in range(34,50,2):
                t=np.linspace(.12,1.45,26); q=[]
                for d in(-3.,3.):
                    x=cx+(r+d)*np.cos(t); y=cy+(r+d)*np.sin(t); ok=(x<X1-1)&(y<Y1-1)
                    q.append((cv2.remap(f,x.astype(np.float32)[None],y.astype(np.float32)[None],cv2.INTER_LINEAR)[0],ok))
                ok=q[0][1]&q[1][1]
                if ok.sum()<14: continue
                a3=((q[1][0]-q[0][0])/np.maximum(255-q[0][0],25))[ok]; a=a3.min(1); v=float(np.percentile(a,25))
                if v>best[0]: best=(v,cx,cy,r,np.median(a3,0),float(np.percentile(a,75)-np.percentile(a,25)))
    return best
def small(I):
    """작은 별(반지름 약 18)의 윗부분이 액자 모서리에 걸린 것 — 6~10번에서 놓쳤던 자국(2026-12-24). 별 자리만 얼마나 희게 덮였는지(0~1)와 고른 정도"""
    S=8; yy,xx=np.mgrid[0:34*S,0:44*S].astype(np.float32); yy=(yy+.5)/S+960; xx=(xx+.5)/S+1790
    m=cv2.resize(((np.abs(xx-1825.6)/18.5)**.66+(np.abs(yy-989.7)/18.5)**.66<1).astype(np.float32),(44,34),interpolation=cv2.INTER_AREA)
    c=I[960:994,1790:1834].astype(np.float32); o=(m<.02).astype(np.float32); i=(m>.98).astype(np.float32)
    f=lambda w:(cv2.GaussianBlur(c*w[...,None],(0,0),3)/(cv2.GaussianBlur(w,(0,0),3)+1e-6)[...,None])
    z=(cv2.GaussianBlur(o,(0,0),3)>.2)&(cv2.GaussianBlur(i,(0,0),3)>.12); d=((f(i)-f(o))/np.maximum(255-f(o),25)).mean(2)[z]
    g=cv2.GaussianBlur(c,(0,0),.6).mean(2); gx,gy=clip(*grad(g),L=60.); hx,hy=grad(cv2.GaussianBlur(m,(0,0),.6)); w=np.hypot(hx,hy)>.4
    r=float((gx*hx+gy*hy)[w].sum()/np.sqrt(max(float((gx*gx+gy*gy)[w].sum()),400)*float((hx*hx+hy*hy)[w].sum())))
    return r,float(np.median(d))
def isstar(s):   # 제미나이 별이 늘 놓이는 자리(1744,904)에서는 더 예민하게
    near=len(s)>1 and abs(s[1]-1744)<=6 and abs(s[2]-904)<=6; return s[0]>(.50 if near else .66)
def iscorner(c): # 흰색 51%가 고르게 덮임: 파랑·빨강이 비슷하게 밝아짐(물감이 끝나 종이가 드러난 곳은 빨강이 더 밝아짐)
    return c[0]>.14 and c[4][0]>=.42 and c[4][2]-c[4][0]<=.13 and c[5]<=.26
def main(a):
    sh=None
    if '--sheet' in a: k=a.index('--sheet'); sh=a[k+1]; del a[k:k+2]
    F=[f for p in a for f in(sorted(glob.glob(p+'/[0-9][0-9].jpg')) if os.path.isdir(p) else [p])]; bad=[]; t=[]
    for f in F:
        I=cv2.imread(f); s=star(I); c=arc(I); e=small(I); n=os.path.basename(f)
        if '-v' in sys.argv: print(n,'별 %.2f'%s[0],s[1:],'모서리 %.2f'%c[0],'작은별 %.2f %.2f'%e)
        if isstar(s): bad.append(n); print('별 의심',f,'자리',s[1:3],'%.2f'%s[0])
        if iscorner(c): bad.append(n); print('모서리 자국 의심',f,'%.2f'%c[0])
        if e[0]>TH and e[1]>.2: bad.append(n); print('모서리 작은 별 의심',f,'%.2f %.2f'%e)
        g=I[765:1000,1500:1840].copy(); cv2.putText(g,n[:2],(6,26),0,.8,(255,255,255),4); cv2.putText(g,n[:2],(6,26),0,.8,(0,0,0),2); t.append(g)
    if sh and t:
        while len(t)%6: t.append(t[0]*0)
        cv2.imwrite(sh,np.vstack([np.hstack(t[i:i+6]) for i in range(0,len(t),6)]))
    print(f'별 표식 검사: {len(F)}장, 의심 {len(bad)}곳'); return 1 if bad else 0
if __name__=='__main__': sys.exit(main([x for x in sys.argv[1:] if x!='-v']))
