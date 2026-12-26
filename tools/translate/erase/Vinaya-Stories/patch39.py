"""39편 11쪽 도시 이름표 여섯: 영어 획만 메운 조각"""
import cv2,numpy as np
i=cv2.imread('/home/claude/vs/orig/39-Second-Council/11.jpg');K=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))
for n,(x,y,w) in enumerate(((268,154,29),(353,184,29),(435,215,31),(517,243,30),(600,219,32),(681,190,28))):
    X0,Y0,X1,Y1=[2*v for v in (x-44,y-18,x+44,y+18)]; s=i[Y0:Y1,X0:X1].copy(); g=cv2.cvtColor(s,6)
    m=((cv2.morphologyEx(g,cv2.MORPH_BLACKHAT,K)>22)|(g<95)).astype(np.uint8); z=np.zeros_like(m); z[2*18-17:2*18+18,2*(44-w):2*(44+w)]=1
    m=cv2.dilate(m*z,np.ones((7,9),np.uint8))
    # 이름표 안은 옆으로 고르므로, 줄마다 글자 아닌 자리의 가운데값으로 메움(테두리 선이 번지지 않음)
    r=s.copy().astype(np.float32); u=slice(2*(44-w),2*(44+w))
    for yy in range(s.shape[0]):
        q=m[yy,u]>0
        if q.any(): L=s[yy,u].astype(int).sum(1); r[yy,u][q]=np.median(s[yy,u][L>=np.percentile(L,72)],0)
    # 색은 이름표 양 끝의 돌 색으로 맞춤(글자 가장자리의 보랏빛이 섞이지 않게)
    lb=cv2.cvtColor(r.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2LAB); e=cv2.cvtColor(s,cv2.COLOR_BGR2LAB); ring=np.concatenate([e[20:52,2*(44-w)-8:2*(44-w)+2].reshape(-1,3),e[20:52,2*(44+w)-2:2*(44+w)+8].reshape(-1,3)]); lb[...,1:]=np.where(m[...,None]>0,np.median(ring,0)[1:],lb[...,1:]).astype(np.uint8); r=cv2.cvtColor(lb,cv2.COLOR_LAB2BGR).astype(np.float32)
    f=cv2.GaussianBlur(r,(0,0),1.5); r=np.where(m[...,None]>0,f,r); r=np.where(m[...,None]>0,np.clip(r+cv2.GaussianBlur(np.random.default_rng(n).normal(0,4,g.shape),(0,0),.8)[...,None],0,255),r).astype(np.uint8)
    cv2.imwrite(f'/home/claude/sb/fix/Vinaya-Stories/patch/39-Second-Council-11-{n}.jpg',r,[1,95])
