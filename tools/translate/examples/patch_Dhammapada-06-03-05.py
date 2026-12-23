# 6.3편 5쪽: 흐린 비구 두 분 옷 위의 영어 획만 메움 → fix/Dhammapada/patch/06-03-05.png
# 획+둘레 흰 테를 위아래 깨끗한 자리에서 세로로 이어 메움(옷 주름·몸 테두리가 세로라 덜 뭉개짐), 그다음 3배로 늘림
import cv2,numpy as np
im=cv2.imread('/home/claude/rev/Dhammapada/06-03/05.jpg'); K=3
R=(476,208,660,332); pad=20
X0,Y0,X1,Y1=R[0]-pad,R[1],R[2]+pad,R[3]+pad
c=im[Y0:Y1,X0:X1].astype(np.float32); g=cv2.cvtColor(im[Y0:Y1,X0:X1],cv2.COLOR_BGR2GRAY)
el=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
bh=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,el(9))
core=((bh>45)&(g<140)).astype(np.uint8); core[:5]=0
m=cv2.dilate(core,el(7))
ns=cv2.inpaint(im[Y0:Y1,X0:X1],m,4,cv2.INPAINT_NS).astype(np.float32)
o=c.copy(); H,W=m.shape
src=cv2.GaussianBlur(c,(0,0),.1)
for x in range(W):
    ys=np.where(m[:,x]==0)[0]
    for y in np.where(m[:,x]>0)[0]:
        u=ys[ys<y]; d=ys[ys>y]
        if len(u) and len(d):
            t=(y-u[-1])/(d[0]-u[-1]); o[y,x]=src[u[-1],x]*(1-t)+src[d[0],x]*t
        else: o[y,x]=ns[y,x]
o=.75*o+.25*ns
s=cv2.GaussianBlur(o,(0,0),1.0); a=cv2.GaussianBlur(m.astype(np.float32),(0,0),.7)[...,None]
o=np.where(m[...,None]>0,s,o*(1-a)+s*a)
o=cv2.resize(o,None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC); M=cv2.resize(m.astype(np.float32),(o.shape[1],o.shape[0]))[...,None]
n=cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,o.shape[:2]).astype(np.float32),(0,0),1.5); n=n/n.std()*1.5
p=np.clip(o+n[...,None]*M,0,255).astype(np.uint8)
cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/06-03-05.png',p[:(R[3]-Y0)*K,pad*K:(pad+R[2]-R[0])*K])
b=cv2.resize(im[Y0:Y1,X0:X1],None,fx=K,fy=K,interpolation=cv2.INTER_CUBIC); cv2.imwrite('/tmp/x/06-03/v.png',np.hstack([b,p]))

# --- 2단계: 위 조각은 목·어깨가 흐려서, 획만 좁게 지운 조각(아래)의 밝기 선 0.75 + 위 조각의 색(LAB a·b) 0.8 로 섞어 마무리함
# # 6.3편 5쪽: 두 비구 옷·목 위 영어 획만 좁게 지우고, 글자 둘레 하얀 빛은 열림(opening)으로 눌러 없앤 조각
# import cv2,numpy as np
# im=cv2.imread('/home/claude/rev/Dhammapada/06-03/05.jpg'); x0,y0,x1,y1=476,208,660,332
# g=im.max(axis=2).astype(int); bg=cv2.medianBlur(im,31).max(axis=2).astype(int)
# core=((g<120)&(bg-g>60)).astype(np.uint8)
# halo=((bg-g)>14).astype(np.uint8)&cv2.dilate(core,np.ones((5,5),np.uint8))
# m=cv2.dilate(halo|core,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)))
# m[:y0+6]=0; m[y1-4:]=0
# S=3; big=cv2.resize(im,None,fx=S,fy=S,interpolation=cv2.INTER_LINEAR); bm=(cv2.resize(m*255,None,fx=S,fy=S)>60).astype(np.uint8)
# o=cv2.addWeighted(cv2.inpaint(big,bm,5,cv2.INPAINT_TELEA),.5,cv2.inpaint(big,bm,5,cv2.INPAINT_NS),.5,0)
# near=cv2.dilate(bm,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
# op=cv2.GaussianBlur(cv2.morphologyEx(o,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))),(0,0),3)
# f=cv2.GaussianBlur(np.minimum(o,op),(0,0),1.5)
# w=cv2.GaussianBlur(near.astype(np.float32),(0,0),3)[...,None]
# o=(o*(1-w)+f*w)
# n=cv2.GaussianBlur(np.random.default_rng(0).normal(0,6,o.shape[:2]).astype(np.float32),(0,0),1.2)[...,None]
# o=np.clip(o+n*w,0,255).astype(np.uint8)
# cv2.imwrite('/home/claude/sb/fix/Dhammapada/patch/06-03-05.png',o[y0*S:y1*S,x0*S:x1*S])
