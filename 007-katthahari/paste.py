import cv2,numpy as np,os
from PIL import Image,ImageDraw,ImageFont
DOT=(31,44); B='new/New-Jataka/'; O='out/'
L=[('008-Gamani','25',(1220,320,1375,670)),('007-Katthahari','27',(990,290,1470,945)),('008-Gamani','09',(1195,420,1325,885))]
def box(E):  # 글 상자(크림색) 자리
    c=np.abs(E.astype(int)-[217,238,247]).max(2)<14; c=cv2.morphologyEx(c.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((41,41),np.uint8)); c[:700]=0; c=cv2.morphologyEx(c,cv2.MORPH_OPEN,np.ones((31,201),np.uint8))
    n,l,s,_=cv2.connectedComponentsWithStats(c); k=1+np.argmax(s[1:,4]); return s[k][:4]
for k,n,(x0,y0,x1,y1) in L:
    W=np.load(f'W_{k[:3]}_{n}.npy'); I=cv2.imread(f'{B}{k}/{n}.jpg')
    if n=='27':  # 이마의 작은 점
        c=W[495:545,1160:1215].astype(np.uint8); cv2.imwrite('f0.png',cv2.resize(c,None,fx=12,fy=12,interpolation=3))
        m=np.zeros(c.shape[:2],np.uint8); cv2.ellipse(m,DOT,(3,5),0,0,360,1,-1); W[495:545,1160:1215]=cv2.inpaint(c,m,3,cv2.INPAINT_TELEA); cv2.imwrite('f1.png',cv2.resize(W[495:545,1160:1215],None,fx=12,fy=12,interpolation=3))
    for e in('','-en'):
        s=f'{B}{k}{e}/{n}.jpg'; E=cv2.imread(s); bx,by,bw,bh=box(E); by-=4
        d=np.abs(cv2.GaussianBlur(W,(0,0),2).astype(int)-cv2.GaussianBlur(E,(0,0),2)).mean(2); z=np.zeros(d.shape,np.uint8); z[y0:y1,x0:x1]=(d[y0:y1,x0:x1]>11); z[by:]=0
        z=cv2.morphologyEx(z,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); m,l,st,_=cv2.connectedComponentsWithStats(cv2.dilate(z,np.ones((13,13),np.uint8))); q=1+np.argmax(st[1:,4]); z=(l==q).astype(np.uint8)
        z=cv2.morphologyEx(cv2.copyMakeBorder(z,60,60,60,60,0),cv2.MORPH_CLOSE,np.ones((45,45),np.uint8))[60:-60,60:-60]
        # 구멍 메우기
        f=cv2.copyMakeBorder(z,1,1,1,1,0); cv2.floodFill(f,None,(0,0),2); z[f[1:-1,1:-1]==0]=1
        w=cv2.GaussianBlur(z.astype(np.float32),(0,0),2.2); w[by:]=0
        # 색 맞춤: 자리 둘레에서 W 와 E 의 평균 차이
        ring=(cv2.dilate(z,np.ones((41,41),np.uint8))-cv2.dilate(z,np.ones((9,9),np.uint8)))>0; ring[by-4:]=0; off=(E.astype(float)-W)[ring].mean(0); print(k+e,n,'상자',bx,by,bw,'자리',st[q][:4],'색 차',off.round(1))
        r=np.clip(E*(1-w[...,None])+(W+off)*w[...,None],0,255).round().astype(np.uint8); os.makedirs(O+k+e,exist_ok=True)
        Image.fromarray(r[:,:,::-1]).save(f'{O}{k}{e}/{n}.jpg',qtables=Image.open(s).quantization,subsampling=2)
F=ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc',34)
for k,n,_ in L:
    t=f'{int(k[:3])}번 {int(n)}장'; P=Image.new('RGB',(1500,1800),(250,246,238)); D=ImageDraw.Draw(P)
    for i,(a,p) in enumerate((('고치기 전',B),('고친 뒤',O))):
        D.text((10,4+i*900),f'{t} {a}',font=F,fill=(80,40,20)); P.paste(Image.open(f'{p}{k}/{n}.jpg').resize((1490,838),1),(5,54+i*900))
    P.save(f'고친그림_{t.replace(" ","_")}.jpg',quality=92)
C=[Image.open(f'{O}008-Gamani/25.jpg').crop((1130,300,1530,700)),Image.open(f'{O}007-Katthahari/27.jpg').crop((960,400,1560,960)),Image.open(f'{O}007-Katthahari-en/27.jpg').crop((960,400,1560,960)),Image.open(f'{O}008-Gamani/09.jpg').crop((1130,480,1530,900))]
S=Image.new('RGB',(1840,1720))
for i,c in enumerate(C): c=c.resize((900,round(900*c.height/c.width)),3); S.paste(c,((i%2)*920,(i//2)*860))
S.save('z.png')
