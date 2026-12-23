"""아잔 차 책: 그림 위에 바로 쓰인 영어를 지운 조각(render.py 'patch' 상자용). 둘레 그림에서 비슷한 조각을 찾아 메움(cv2.xphoto SHIFTMAP).
make('01','06',[네모들 또는 네 점], 조각 네모, lo=밝은 글자 기준) → fix/Ajahn-Chah/patch/01-06.png, 대본에서는 PT()"""
import cv2,numpy as np,glob,os,sys
SB='/home/claude/sb'; K=2645/800
def make(s,n,quads,r,thr=None,tag='',halo=9,dark=False,meth=0,sc=0.5,lab=None,hat=None,hk=61,soft=0):
    f=glob.glob(f'{SB}/cache/orig/Ajahn-Chah/images/{s}-*-{n}-Original.jpg')[0]; im=cv2.imread(f)
    x0,y0,x1,y1=[int(round(v*K)) for v in r]; c=im[y0:y1,x0:x1].copy(); pm=np.zeros(c.shape[:2],np.uint8)
    for q in quads:
        if len(q)==4 and not hasattr(q[0],'__len__'): q=[(q[0],q[1]),(q[2],q[1]),(q[2],q[3]),(q[0],q[3])]
        cv2.fillPoly(pm,[((np.array(q,float)-[r[0],r[1]])*K).astype(int)],255)
    if hat is not None:   # 둘레 가운뎃값보다 hat 넘게 밝거나 어두운 획(글자와 테두리 선) + 둘레 halo
        g_=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY); md=cv2.medianBlur(g_,hk).astype(int); m=(np.abs(g_-md)>hat).astype(np.uint8)*255&pm; m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*halo+1,)*2))
    elif lab is not None:   # 노란(금빛) 글자: LAB 의 b 값이 lab 넘는 곳 + 둘레
        L=cv2.cvtColor(c,cv2.COLOR_BGR2LAB); m=((L[...,2]>lab)&(L[...,0]>(thr or 0))).astype(np.uint8)*255&pm; m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*halo+1,)*2))
    elif thr is not None:
        g=c.min(2) if not dark else c.max(2); m=((g>thr) if not dark else (g<thr)).astype(np.uint8)*255&pm
        el=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*halo+1,2*halo+1)); m=cv2.dilate(m,el)
    else: m=pm
    a=cv2.resize(c,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); ms=(cv2.resize(m,(a.shape[1],a.shape[0]))>10).astype(np.uint8)
    lab=cv2.cvtColor(a,cv2.COLOR_BGR2LAB); o=np.zeros_like(lab)
    cv2.setRNGSeed(5)
    if meth==0: cv2.xphoto.inpaint(lab,((1-ms)*255).astype(np.uint8),o,cv2.xphoto.INPAINT_SHIFTMAP); o=cv2.cvtColor(o,cv2.COLOR_LAB2BGR)
    else: o=cv2.inpaint(a,ms*255,5,cv2.INPAINT_TELEA)
    if soft:   # 메운 자리만 부드럽게(글이 넓게 깔린 연꽃잎·물결)
        w0=1-ms.astype(np.float32)*0.999; q0=cv2.GaussianBlur(a.astype(np.float32)*w0[...,None],(0,0),soft)/(cv2.GaussianBlur(w0,(0,0),soft)[...,None]+1e-6); o=np.where(ms[...,None]>0,0.55*cv2.GaussianBlur(o.astype(np.float32),(0,0),soft)+0.45*q0,o); nz=cv2.GaussianBlur(np.random.default_rng(2).normal(0,1,ms.shape).astype(np.float32),(0,0),.8); o=np.clip(o+(nz/nz.std()*2.2)[...,None]*ms[...,None],0,255).astype(np.uint8)
    o=cv2.resize(o,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC)
    w=cv2.GaussianBlur(cv2.dilate(m,np.ones((5,5),np.uint8)).astype(np.float32)/255,(0,0),2)[...,None]
    if soft: w=np.minimum(1,cv2.GaussianBlur(cv2.dilate(m,np.ones((31,31),np.uint8)).astype(np.float32)/255,(0,0),14))[...,None]
    out=np.clip(c*(1-w)+o*w,0,255).astype(np.uint8); d=f'{SB}/fix/Ajahn-Chah/patch'; os.makedirs(d,exist_ok=True)
    cv2.imwrite(f'{d}/{s}-{n}{tag}.png',out); cv2.imwrite(f'/tmp/x/pt_{s}-{n}{tag}.jpg',np.vstack([c,out]))
def Q(x0,y0,x1,y1): return [v*.8 for v in (x0,y0-(566 if y0>=564 else 0),x1,y1-(566 if y0>=564 else 0))]
if __name__=='__main__':
    make('01','06',[(180,298,344,336)],[150,270,374,366])
    q=lambda *p:[(168+x/5,136+y/5) for x,y in p]
    make('01','11',[q((262,345),(480,395),(716,440),(712,512),(470,470),(256,400))],[212,203,322,252],tag='a')
    make('01','11',[[(503,221),(552,214),(600,202),(605,214),(556,229),(507,236)]],[500,205,622,252],tag='b')
    P=lambda *q:[(x*.8,(y-(566 if y>=564 else 0))*.8) for x,y in q]
    make('03','09',[Q(98,996,904,1116)],[70,336,740,446],hat=13,halo=9,meth=1,hk=91,soft=16)
    make('03','11',[Q(212,1016,776,1122)],[160,350,632,449],hat=13,halo=8,meth=1,hk=91,soft=16)
    make('03','08',[Q(156,84,354,122)],[110,58,296,108],hat=14,halo=7,meth=1,tag='a'); make('03','08',[Q(686,86,802,122)],[540,60,650,108],hat=14,halo=7,meth=1,tag='b')
    make('03','04',[[(316,172),(360,161),(368,178),(324,190)]],[306,150,378,196],thr=105,dark=True,halo=5,meth=1,tag='a')
    make('03','04',[[(308,293),(352,283),(358,303),(314,314)]],[300,272,366,322],thr=105,dark=True,halo=5,meth=1,tag='b')
    make('03','05',[P((146,284),(280,222),(404,196),(408,238),(290,266),(156,314))],[106,146,336,260],hat=11,halo=6,meth=1,tag='a')
    make('03','05',[P((596,196),(720,222),(868,280),(856,314),(720,268),(592,236))],[464,146,704,260],hat=11,halo=6,meth=1,tag='b')
    make('03','14',[P((294,470),(488,429),(502,524),(300,540))],[222,330,406,440],hat=22,halo=5,meth=1,tag='a')
    make('03','14',[P((504,431),(734,480),(730,534),(502,524))],[396,330,594,440],hat=22,halo=5,meth=1,tag='b')
