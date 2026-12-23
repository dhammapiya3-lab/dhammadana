"""아잔 리 8편: 작은 글 카드를 모서리는 그대로 두고 가운데만 늘려(9칸) 키운 조각. 좌표는 원본 그림의 800px 기준.
card(쪽, 원래 카드(그림자까지), 영어 지우는 네모, 새 카드 자리, 모서리 크기, 가장자리 흐림) → fix/Ajahn-Lee/patch/08-NN.png"""
import sys,os,json,numpy as np,cv2; sys.path.insert(0,'/home/claude/sb/pipeline'); os.chdir('/home/claude/sb')
from render import render
def card(n,o,w,r,m=14,f=3):
    p=json.load(open('data/ocr/Ajahn-Lee/08-Jungle-Pilgrimage.json'))[n-1]['img']; p='cache/orig/Ajahn-Lee/images/'+os.path.basename(p)
    A=cv2.imread(p); z=A.shape[1]/800; B=np.asarray(render(p,[dict(wipe=[w],rect=w,ko=' ',align='center')]).convert('RGB'))[...,::-1].copy()
    o,r=[[round(v*z) for v in q] for q in (o,r)]; m=round(m*z); C=B[o[1]:o[3],o[0]:o[2]]; H,W=r[3]-r[1],r[2]-r[0]; h,w0=C.shape[:2]
    mx=np.interp(np.arange(W),[0,m,W-m-1,W-1],[0,m,w0-m-1,w0-1]).astype(np.float32); my=np.interp(np.arange(H),[0,m,H-m-1,H-1],[0,m,h-m-1,h-1]).astype(np.float32)
    D=cv2.remap(C,*np.meshgrid(mx,my),cv2.INTER_CUBIC)
    a=np.minimum.outer(np.minimum(np.arange(H),np.arange(H)[::-1]),np.minimum(np.arange(W),np.arange(W)[::-1])); a=np.clip(a/(f*z),0,1)[...,None]
    G=A[r[1]:r[3],r[0]:r[2]]; A[r[1]:r[3],r[0]:r[2]]=(D*a+G*(1-a)).round().astype(np.uint8); q=round(8*z)   # 덧댈 때 render.py 가 가장자리 5px 을 흐리므로 둘레 8px 을 원본 그대로 더 둠
    cv2.imwrite(f'fix/Ajahn-Lee/patch/08-{n:02d}.png',A[r[1]-q:r[3]+q,r[0]-q:r[2]+q])
if __name__=='__main__':
    # 새 카드는 옛 카드보다 사방 2~3px 크게(옛 테두리가 비치지 않게)
    card(3,[514,54,752,154],[527,70,738,136],[446,36,755,154],f=1.5)
    card(5,[586,41,759,129],[595,50,749,121],[486,38,763,162],m=10,f=1.5)
    card(6,[426,36,764,125],[438,47,752,109],[399,34,767,147],f=1.5)
    card(7,[509,26,776,158],[522,38,762,146],[472,23,779,174],f=1.5)
    card(8,[366,64,738,153],[383,76,722,141],[363,51,741,162],f=1.5)
    card(9,[45,259,288,404],[57,274,278,392],[44,240,290,406],f=1.5)
