import cv2,numpy as np,os
from PIL import Image
B='new/New-Jataka/'; O='out/'; rng=np.random.default_rng(3)
def save(J,p,src):
    os.makedirs(os.path.dirname(p),exist_ok=True); Image.fromarray(J[:,:,::-1]).save(p,qtables=Image.open(src).quantization,subsampling=2)
def relief(I):
    x0,y0,x1,y1=1270,425,1336,498; S=8
    c=I[y0:y1,x0:x1].astype(np.float32); h,w=c.shape[:2]
    m=np.zeros((h*S,w*S),np.uint8)
    f=lambda P:np.array([[(1160+a/4-x0)*S,(330+b/4-y0)*S] for a,b in P],np.int32)
    # 앉은 모습의 둘레(배율 4 그림에서 잰 자리)
    fig=[(568,448),(586,468),(590,492),(588,505),(610,520),(622,545),(622,575),(655,588),(654,634),(492,638),(494,604),(516,590),(520,560),(530,528),(550,508),(548,488),(552,468)]
    cv2.fillPoly(m,[f(fig)],255); m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    M=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))),(0,0),.7)
    # 감실 안쪽의 회갈색 바탕: 모습 바깥이면서 감실 안인 밝지 않은 점들
    n=np.zeros((h*S,w*S),np.uint8); niche=[(560,428),(600,450),(630,470),(638,500),(650,515),(652,632),(494,638),(490,520),(502,500),(505,470),(530,450)]
    cv2.fillPoly(n,[f(niche)],255); n=cv2.resize(n,(w,h),interpolation=cv2.INTER_AREA)/255.
    g=c.mean(2); ok=((n>.9)&(M<.05)&(g>85)).astype(np.float32); med=np.median(c[ok>0],0); print('바탕',ok.sum(),med)
    b=cv2.GaussianBlur(c*ok[...,None],(0,0),7)+med*.02; b/=(cv2.GaussianBlur(ok,(0,0),7)+.02)[...,None]
    yy=np.linspace(-1,1,h)[:,None,None]; b=b*(1+.035*yy)
    b+=cv2.GaussianBlur(rng.normal(0,1,(h,w)).astype(np.float32),(0,0),.9)[...,None]*7
    J=I.copy(); J[y0:y1,x0:x1]=np.clip(c*(1-M[...,None])+b*M[...,None],0,255).round(); return J
def brow(I):
    x0,y0,x1,y1=530,275,610,340; c=I[y0:y1,x0:x1]
    box=np.zeros(c.shape[:2],np.uint8); P=[(1728,375),(1875,375),(1920,600),(1880,622),(1840,628),(1795,605),(1765,560)]
    cv2.fillPoly(box,[np.array([[(a-1210)/6.133+470-x0,b/6.133+230-y0] for a,b in P]).round().astype(np.int32)],1)
    L=cv2.cvtColor(c,cv2.COLOR_BGR2LAB)[...,0].astype(np.float32); bg=cv2.morphologyEx(L,cv2.MORPH_CLOSE,np.ones((13,13),np.uint8))
    m=((bg-L>9)&(box>0)).astype(np.uint8); m=cv2.dilate(m,np.ones((5,5),np.uint8))&cv2.dilate(box,np.ones((3,3),np.uint8))
    r=cv2.inpaint(c,m,4,cv2.INPAINT_TELEA).astype(np.float32)
    r=r+cv2.GaussianBlur(rng.normal(0,1,m.shape).astype(np.float32),(0,0),.9)[...,None]*5*m[...,None]
    w=cv2.GaussianBlur(m.astype(np.float32),(0,0),.8)[...,None]; J=I.copy(); J[y0:y1,x0:x1]=np.clip(c*(1-w)+r*w,0,255).round(); return J
if __name__=="__main__":
  for k,n,fn in(('007-Katthahari','20',relief),('009-Maghadeva','14',brow)):
      for e in('','-en'):
          s=f'{B}{k}{e}/{n}.jpg'; rng=np.random.default_rng(3); save(fn(cv2.imread(s)),f'{O}{k}{e}/{n}.jpg',s)
if __name__=="__main__":
  a=Image.open(O+'007-Katthahari/20.jpg').crop((1160,330,1460,560)).resize((1200,920),3); b=Image.open(O+'009-Maghadeva/14.jpg').crop((470,230,620,380)).resize((920,920),3)
  s=Image.new('RGB',(2130,920)); s.paste(a,(0,0)); s.paste(b,(1210,0)); s.save('z.png')
