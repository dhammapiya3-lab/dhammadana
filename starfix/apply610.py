import sys; from fix610 import *
G=(1825.6,989.7,18.5,.66); OV=eval(open('/home/claude/jataka_new/starfix/ov610.txt').read()) if os.path.exists('/home/claude/jataka_new/starfix/ov610.txt') else {}
m=M(*G); K3=np.ones((3,3),np.uint8); y0,x0=Y0-20,X0-40
def fix(I,a,hl=True):
    c=I[Y0:Y1,X0:X1].astype(np.float32); r=np.clip(rv(c,m*a),0,255); J=I.copy()
    P=J[y0:Y1,x0:X1].copy(); P[20:,40:]=r.round().astype(np.uint8); z=np.zeros(P.shape[:2],np.uint8); z[20:,40:]=(m>.03)&(m<.97)
    # 액자(1834,994)에 닿은 끝도 메우기 위해 가장자리를 늘림
    P=cv2.copyMakeBorder(P,0,8,0,8,cv2.BORDER_REPLICATE); z=cv2.copyMakeBorder(z,0,8,0,8,cv2.BORDER_REPLICATE)
    P=cv2.inpaint(P,z,2,cv2.INPAINT_TELEA)
    # 색 번짐(JPEG): 별 둘레의 색감만 부드럽게 이음
    q=cv2.cvtColor(P,cv2.COLOR_BGR2YCrCb); u=q.copy(); u[...,0]=128; Z=cv2.dilate(z,np.ones((5,5),np.uint8)); u=cv2.medianBlur(cv2.inpaint(u,Z,3,cv2.INPAINT_TELEA),3)
    w=cv2.GaussianBlur(Z.astype(np.float32),(0,0),.8)[...,None]; q=q.astype(np.float32); q[...,1:]=q[...,1:]*(1-w)+u[...,1:]*w; P=cv2.cvtColor(q.round().astype(np.uint8),cv2.COLOR_YCrCb2BGR)
    J[y0:Y1,x0:X1]=P[:-8,:-8]; return J
def spot(J):   # 7번 12·14장: 모래 위의 작은 흰 얼룩 (액자 금색이 번지지 않게 안쪽만 잘라서 메움)
    J=J.copy(); P=cv2.copyMakeBorder(J[950:Y1-1,1780:X1-1],0,14,0,14,cv2.BORDER_REFLECT); z=np.zeros(P.shape[:2],np.uint8); cv2.circle(z,(44,34),9,1,-1)
    J[950:Y1-1,1780:X1-1]=cv2.inpaint(P,z,4,cv2.INPAINT_TELEA)[:-14,:-14]; return J
def do(I,s,n):
    if (s,n)==(6,9): return I
    a=OV.get((s,n),.33); J=fix(I,a) if a else I
    return spot(J) if s==7 and n in(12,14) else J
if __name__=='__main__':
    import shutil; shutil.rmtree(O,ignore_errors=True)
    for s in files:
        t=[]; k=0
        for f in files[s]:
            n=int(f[-6:-4]); g=f.replace('/'+f[-6:],'-en/'+f[-6:]); I,E=L(f),L(g); J,F=do(I,s,n),do(E,s,n)
            d=np.abs(I[y0:Y1,x0:X1].astype(int)-E[y0:Y1,x0:X1]).max(); 
            if d>40: print('영어판 모서리가 다름',s,n,d)
            for p,A,B in((f,I,J),(g,E,F)):
                if (A==B).all(): continue
                o=O+p[len(D):]; os.makedirs(os.path.dirname(o),exist_ok=True)
                Image.fromarray(B[:,:,::-1]).save(o,qtables=Image.open(p).quantization,subsampling=2); k+=1
                e=np.abs(L(o).astype(int)-A).max(2); e[y0-8:Y1+8,x0-8:X1+8]=0; assert (e>40).sum()<250,(p,(e>40).sum())
                B=L(o); t.append((n,p,A,B))
        T=[]
        for n,p,A,B in t:
            if '-en/' in p: w=np.hstack([cv2.resize(z[934:1000,1774:1840],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC) for z in(A,B)])
            else: w=np.hstack([cv2.resize(z[934:1000,1774:1840],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC) for z in(A,B)])
            cv2.putText(w,('E' if '-en/' in p else 'K')+str(n),(3,20),0,.7,(255,255,255),4); cv2.putText(w,('E' if '-en/' in p else 'K')+str(n),(3,20),0,.7,(0,0,0),2); T.append(w[:,198:])
        while len(T)%12: T.append(T[0]*0)
        cv2.imwrite(f'/tmp/w/f{s}.jpg',np.vstack([np.hstack(T[i:i+12]) for i in range(0,len(T),12)])); print(s,'고친 그림',k)
