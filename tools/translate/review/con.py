import cv2,numpy as np,sys,glob
# 대비 키워 원본|한글: con.py out 책 편-쪽 ...
out,B=sys.argv[1:3];L=[]
for a in sys.argv[3:]:
    s,n=a.split('-');f=glob.glob(f'/home/claude/rev/{B}/{s}-*/{int(n):02d}.jpg')[0];g=f.replace('/rev/','/qa/')
    A=[cv2.resize(cv2.imread(x),(800,447)).astype(np.float32) for x in (f,g)]
    med=np.median(A[0].reshape(-1,3),0) if '-m' not in sys.argv else 128
    c=np.hstack([np.clip((x-med)*3+150,0,255) for x in A]).astype(np.uint8);cv2.putText(c,a,(4,18),0,.6,(0,0,255),2);L.append(c)
cv2.imwrite(out,np.vstack(L),[1,85])
