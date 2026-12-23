"""글이 테두리·그림 선에 닿은 곳 찾기 (큰 그림, 2026-12-24 마하시 16~21).
쓰는 법: touch.py <한글 그림 폴더>. 준비: /tmp/big/list(이야기/쪽 줄), /tmp/blank(글만 뺀 큰 그림) — 글 뺀 그림은 상자 ko 를 빈칸으로 바꿔 render. 책 이름은 파일 안 Mahasi."""
import sys,json,cv2,numpy as np
cur=sys.argv[1]
L=[l.strip() for l in open('/tmp/big/list')]
for k in L:
    s,n=k.split('/');bs=json.load(open(f'/home/claude/sb/ko/Mahasi/{s}.json'))[int(n)-1]['boxes']
    a=cv2.imread(f'/tmp/blank/{k}.jpg');b=cv2.imread(f'{cur}/{k}.jpg');z=a.shape[1]/800
    d=np.abs(a.astype(int)-b).max(2)>45
    d=cv2.morphologyEx(d.astype(np.uint8),cv2.MORPH_OPEN,np.ones((2,2)))
    for i,x in enumerate(bs):
        if not x.get('ko','').strip() or not x.get('rect'): continue
        r=[int(v*z) for v in x['rect']];p=12
        y0,y1,x0,x1=max(0,r[1]-p),r[3]+p,max(0,r[0]-p),r[2]+p
        m=d[y0:y1,x0:x1]; ys,xs=np.where(m)
        if len(ys)<50: print(k,i,'글 없음?');continue
        tb=[xs.min(),ys.min(),xs.max(),ys.max()]
        # 글 둘레에서 바탕의 강한 선
        g=cv2.cvtColor(a[y0:y1,x0:x1],cv2.COLOR_BGR2GRAY).astype(np.float32)
        e=np.abs(cv2.morphologyEx(g,cv2.MORPH_GRADIENT,np.ones((5,5))))>60
        dil=cv2.dilate(m,np.ones((13,13)))
        t=int((dil.astype(bool)&e).sum())
        # 글이 닿은 자리(가까운 선)
        if t>150:
            yy,xx=np.where(dil.astype(bool)&e); print(k,i,x['ko'][:14].replace('\n','/'),'닿음',t,'자리',[int((xx.mean()+x0)/z),int((yy.mean()+y0)/z)],[round((yy.min()+y0)/z),round((yy.max()+y0)/z)])
