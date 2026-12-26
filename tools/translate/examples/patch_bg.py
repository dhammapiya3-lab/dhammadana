"""반떼 지: 좁은 물감 바탕을 부드럽게 넓힌 조각 만들기 → fix/Bhante-G/patch/NN-MM.png
python3 patch_bg.py  (ko 파일은 그림 이름을 찾는 데만 씀 — 영어를 지운 큰 원본 위에 칠함). 표 B: 편,쪽: (조각 자리, 칠할 자리, 색을 뜰 자리, 번짐, 영어를 지울 자리)"""
import sys,json,os,glob,cv2,numpy as np
sys.path[:0]=['/home/claude/sb/pipeline','/home/claude/sb/tools/translate']; sys.path.insert(0,'/home/claude/sb/tools/translate/examples'); from common_bg import EK; from render import render
SB='/home/claude/sb'; os.chdir(SB)
B={('06',8):((376,6,680,190),(398,24,660,170),(446,120,600,144),7,(444,42,650,138)),
   ('08',11):((96,330,520,450),(140,350,476,434),(200,425,330,433),9,(168,350,376,424)),
   ('08',13):((516,254,800,450),(542,284,776,424),(560,300,740,304),7,(544,306,772,416)),
   ('09',10):((0,328,330,450),(-20,350,298,470),(40,436,200,448),5,(24,346,280,436))}
if __name__=='__main__':
    for (s,n),(R,I,C,f,W) in B.items():
        k=glob.glob(f'ko/Bhante-G/{s}-*.json')[0]; p=json.load(open(k))[n-1]
        bs=[EK(list(W))]
        g=np.asarray(render(f'cache/orig/Bhante-G/{p["img"]}',bs).convert('RGB'))[...,::-1]; z=g.shape[1]/800
        c=lambda r:[round(v*z) for v in r]
        x0,y0,x1,y1=c(R); a=g[y0:y1,x0:x1].astype(np.float32)
        u0,v0,u1,v1=c(C); col=np.median(g[v0:v1,u0:u1].reshape(-1,3),0)
        i0,j0,i1,j1=c(I); m=np.zeros(a.shape[:2],np.float32); m[max(0,j0-y0):max(0,j1-y0),max(0,i0-x0):max(0,i1-x0)]=1
        r=np.random.default_rng(7); w=cv2.GaussianBlur(r.normal(0,1,m.shape).astype(np.float32),(0,0),z*7); w/=w.std()
        m=cv2.GaussianBlur(m,(0,0),f*z); m=np.clip((m+w*.05-.22)/.5,0,1)[...,None]*.97      # 가장자리를 물감처럼 고르지 않게
        t=cv2.GaussianBlur(r.normal(0,1,a.shape[:2]).astype(np.float32),(0,0),1.2); t=(t/t.std()*1.6)[...,None]
        o=a*(1-m)+(col+t)*m; cv2.imwrite(f'fix/Bhante-G/patch/{s}-{n:02d}.png',np.clip(o,0,255).astype(np.uint8)); print(s,n,col)
