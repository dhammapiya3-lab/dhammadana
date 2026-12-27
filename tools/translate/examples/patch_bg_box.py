"""반떼 지: 글 상자(양피지)를 통째로 키운 조각 → fix/Bhante-G/patch/NN-MM.png  (python3 patch_bg_box.py [편])
영어를 지운 큰 원본에서 상자를 오려 새 자리 크기로 늘여 붙임. 표 X: 편,쪽: (원래 상자, 새 상자, 영어를 지울 자리). 조각 자리 = 새 상자 둘레 4 → 대본의 PB 와 같게"""
import sys,json,os,glob,cv2,numpy as np
sys.path[:0]=['/home/claude/sb/pipeline','/home/claude/sb/tools/translate']; sys.path.insert(0,'/home/claude/sb/tools/translate/examples'); from common_bg import EK; from render import render
SB='/home/claude/sb'
X={('13',1):((55,275,351,406),(54,212,392,408),(64,284,342,396)),
   ('13',2):((338,82,578,240),(322,16,668,218),(348,92,572,236)),
   ('13',3):((142,25,660,137),(104,22,698,158),(158,36,646,128)),
   ('13',4):((420,278,767,423),(368,266,776,430),(432,288,756,410)),
   ('13',5):((423,38,769,183),(388,30,776,190),(436,48,752,172)),
   ('13',7):((33,33,376,234),(26,18,412,242),(40,42,370,226)),
   ('13',8):((201,33,548,218),(140,22,558,219),(210,42,542,212)),
   ('13',9):((38,268,349,410),(26,226,352,414),(50,284,340,402)),
   ('13',10):((201,89,548,278),(156,58,592,279),(210,98,542,270)),
   ('18',1):((544,286,777,421),(530,234,786,434),(554,294,770,414)),
   ('18',2):((533,41,770,153),(470,16,784,174),(542,48,762,146)),
   ('18',9):((455,28,758,135),(440,14,784,156),(465,38,748,124)),
   ('18',10):((612,152,794,287),(604,92,796,350),(616,156,790,282)),
   ('21',11):((429,42,755,190),(372,28,760,206),(438,52,747,184))}
def R4(d): return [d[0]-4,d[1]-4,d[2]+4,d[3]+4]
if __name__=='__main__':
    os.chdir(SB)
    for (s,n),(a,d,w) in X.items():
        if len(sys.argv)>1 and s not in sys.argv[1:]: continue
        k=glob.glob(f'data/ocr/Bhante-G/{s}-*.json')[0]; p=json.load(open(k))[n-1]
        g=np.asarray(render(f'cache/orig/Bhante-G/{p["img"]}',[EK(list(w))]).convert('RGB'))[...,::-1].copy(); z=g.shape[1]/800
        c=lambda r:[round(v*z) for v in r]
        if (s,n)==('13',2):   # 아래로 남는 원래 상자 끝은 같은 벽판의 위쪽 나뭇결로 메움
            h=round(30*z); t0=round(213*z); f0=round(42*z); l0,r0=round(334*z),round(584*z); W=g[f0:f0+h,l0:r0].copy(); A=np.zeros((h,r0-l0),np.float32); A[:-6,6:-6]=1; A=cv2.GaussianBlur(A,(0,0),3)[...,None]
        x0,y0,x1,y1=c(a); u0,v0,u1,v1=c(d); b=cv2.resize(g[y0:y1,x0:x1],(u1-u0,v1-v0),interpolation=cv2.INTER_CUBIC).astype(np.float32)
        m=np.zeros((v1-v0,u1-u0),np.float32); q=round(2*z); cv2.rectangle(m,(q,q),(u1-u0-q,v1-v0-q),1,-1); m=cv2.GaussianBlur(m,(0,0),.9*z)[...,None]
        g[v0:v1,u0:u1]=(g[v0:v1,u0:u1]*(1-m)+b*m).astype(np.uint8)
        if (s,n)==('13',2):
            T=g[v1:t0+h,l0:r0]; k=v1-t0; T[:]=(T*(1-A[k:])+W[k:]*A[k:]).astype(np.uint8); d=(d[0],d[1],d[2],242)
        x0,y0,x1,y1=c(R4(d)); cv2.imwrite(f'fix/Bhante-G/patch/{s}-{n:02d}.png',g[y0:y1,x0:x1]); print(s,n)
