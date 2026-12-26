"""휘어진 글자·새긴 글자: 원본 큰 그림에서 글자 획만 메운 조각 → fix/Vinaya-Stories/patch/편이름-쪽.jpg (율장, 2026-12-26)"""
import cv2,glob,os,numpy as np
D='/home/claude/sb/fix/Vinaya-Stories/patch/'
R=lambda *r:[(r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3])]
# 쪽: (여러 모양, 어두움 기준, blackhat 기준, 넓힘(800px))
P={
'05-20':([[(432,172),(438,150),(450,126),(468,108),(490,97),(508,95),(509,115),(492,121),(474,133),(462,150),(454,172)],[(631,97),(650,99),(674,111),(692,134),(702,160),(702,173),(682,173),(676,153),(664,135),(646,121),(631,115)],[(523,323),(545,334),(568,338),(592,334),(612,323),(622,334),(606,349),(585,358),(560,359),(536,351),(521,338)]],105,40,1.6),
'15-14':([R(456,150,596,172),R(515,188,593,211),R(486,228,563,249),R(476,266,505,292),R(420,308,487,329),R(365,353,454,373)],85,46,1.7),
'16-9':([[(471,62),(500,55),(525,53),(552,56),(584,66),(581,83),(552,75),(525,73),(500,75),(476,83)],[(500,80),(553,80),(551,101),(502,101)],[(490,104),(515,99),(540,99),(565,106),(563,124),(540,118),(515,118),(492,123)],[(483,162),(500,153),(525,147),(550,151),(573,163),(567,178),(550,171),(525,167),(503,171),(489,179)],[(485,280),(492,275),(510,284),(528,287),(548,284),(562,275),(571,283),(553,299),(530,307),(508,300),(488,291)]],88,40,1.5),
'36-8':([[(54,172),(106,126),(178,86),(258,60),(340,48),(400,44),(460,48),(542,62),(622,88),(692,128),(746,172),(746,192),(698,192),(676,178),(620,143),(540,109),(462,93),(424,89),(412,86),(388,86),(372,92),(340,99),(300,104),(222,121),(152,151),(114,188),(56,192)]],88,36,1.5),
'01-26':([[(224,124),(248,104),(300,83),(350,70),(400,62),(450,64),(500,74),(552,95),(580,112),(574,132),(560,128),(520,112),(470,96),(400,90),(340,95),(290,106),(238,128)],R(280,180,524,208),R(288,206,514,356),R(500,256,545,356)],150,24,1.8),
'11-4':([R(98,295,141,313),R(268,299,313,317)],0,9,1.6),
}
WK={'16-9':.85,'15-14':.8}
def go(k):
    s,n=k.split('-'); f=glob.glob(f'full/{s}-*/{int(n):02d}.jpg')[0]; i=cv2.imread(f); z=i.shape[1]/800; A,L,B,gr=P[k]; al=np.concatenate(A); x0,y0=(al.min(0)-14).astype(int); x1,y1=(al.max(0)+14).astype(int); x0,y0=max(0,x0),max(0,y0)
    c=i[int(y0*z):int(y1*z),int(x0*z):int(x1*z)]; q=2.0/z*1.0; s_=cv2.resize(c,None,fx=q,fy=q,interpolation=cv2.INTER_AREA); g=cv2.cvtColor(s_,6)
    m=np.zeros_like(g)
    for a in A: cv2.fillPoly(m,[np.round((np.array(a,float)-(x0,y0))*2).astype(int)],1)
    bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,cv2.getStructuringElement(2,(19,19))); core=((bh>B)&((g<L)|(L==0))).astype(np.uint8)*m
    if L==0: core|=((cv2.morphologyEx(g,cv2.MORPH_TOPHAT,cv2.getStructuringElement(2,(11,11)))>12).astype(np.uint8)*m)
    weak=((bh>B*WK.get(k,.5)).astype(np.uint8))*m; e=cv2.getStructuringElement(2,(5,5)); w=core.copy()
    for _ in range(3): w=cv2.dilate(w,e)&(weak|core)
    r=int(round(gr*2)); w=cv2.dilate(w,cv2.getStructuringElement(2,(2*r+1,2*r+1))); f_=cv2.inpaint(s_,w,6,cv2.INPAINT_TELEA)
    # 메운 자리에 둘레만큼의 잔무늬
    hi=g.astype(np.float32)-cv2.GaussianBlur(g.astype(np.float32),(0,0),2); sd=float(np.std(hi[(cv2.dilate(m,np.ones((9,9),np.uint8))>0)&(cv2.dilate(w,np.ones((5,5),np.uint8))==0)])) if (w==0).any() else 3
    sd=min(sd,7); ns=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,g.shape).astype(np.float32),(0,0),1); ns*=sd*.8/(ns.std()+1e-6); bl=cv2.GaussianBlur(f_.astype(np.float32),(0,0),1.6); f_=np.clip(np.where(w[...,None]>0,bl+ns[...,None],f_.astype(np.float32)),0,255).astype(np.uint8)
    F=cv2.resize(f_,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC); W=cv2.GaussianBlur(cv2.resize(w.astype(np.float32),(c.shape[1],c.shape[0])),(0,0),1.5)[...,None]; o=np.clip(c*(1-W)+F*W,0,255).astype(np.uint8)
    cv2.imwrite(f'{D}{k}.jpg',o,[1,95]); return k,[int(x0),int(y0),int(x1),int(y1)],np.vstack([c,o])
if __name__=='__main__':
    import json; T={};V=[]
    for k in P:
        k,r,v=go(k); T[k]=r; v=cv2.resize(v,(760,int(v.shape[0]*760/v.shape[1])),interpolation=cv2.INTER_AREA); cv2.putText(v,k,(4,14),0,.5,(0,0,255),1); V.append(v)
    json.dump(T,open('patchv.json','w')); cols=[[],[]];h=[0,0]
    for v in V: j=int(h[1]<h[0]); cols[j].append(v); h[j]+=v.shape[0]
    H=max(h); cv2.imwrite('/tmp/a.jpg',np.hstack([np.vstack(c+[np.full((H-t,760,3),255,np.uint8)]) for c,t in zip(cols,h)]),[1,90])
