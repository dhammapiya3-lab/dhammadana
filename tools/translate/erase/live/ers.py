# 책.er 후보를 원본|글 뺀 그림|지금 으로: python3 ers.py 책 L|N [최소]
import sys,json,cv2,glob,numpy as np,os
B,T=sys.argv[1:3]; mn=int(sys.argv[3]) if len(sys.argv)>3 else 0; H={}
for k,t,c,x,y,w,h in json.load(open(B+'.er')):
    if t==T and c>=mn: H.setdefault(k,[]).append([x,y,x+w,y+h])
C=[]
for k,v in sorted(H.items()):
    im=[cv2.imread(glob.glob(f'/home/claude/rev/{B}/{k[:2]}-*/{k[3:]}.jpg')[0]),cv2.imread(f'er/{B}/{k}.jpg'),cv2.imread(f'{B}/{k}.jpg')]; G=[]
    for r in v:
        r=list(r)
        while 1:
            h=[g for g in G if r[0]<g[2]+25 and r[2]>g[0]-25 and r[1]<g[3]+20 and r[3]>g[1]-20 and max(r[2],g[2])-min(r[0],g[0])<200]
            if not h: break
            g=h[0]; G.remove(g); r=[min(r[0],g[0]),min(r[1],g[1]),max(r[2],g[2]),max(r[3],g[3])]
        G.append(r)
    for g in G:
        w=max(100,g[2]-g[0]+40,(g[3]-g[1]+25)*1.7); h=w/1.7; x0=max(0,min((g[0]+g[2])/2-w/2,800-w)); y0=max(0,min((g[1]+g[3])/2-h/2,450-h)); t=[]
        for z in im:
            q=z.shape[1]/800; c=z[int(y0*q):int((y0+h)*q),int(x0*q):int((x0+w)*q)]; t.append(cv2.resize(c,(200,118),interpolation=cv2.INTER_AREA if c.shape[1]>200 else cv2.INTER_CUBIC))
        t=cv2.copyMakeBorder(cv2.hconcat(t),16,3,2,8,cv2.BORDER_CONSTANT,value=(255,255,255)); cv2.putText(t,f'{k} {g}',(4,12),0,.42,(0,0,200),1,16); C.append(t)
n=24
for f in glob.glob(f'/tmp/sd/{T}_*'): os.remove(f)
for q in range(0,len(C),n):
    c=C[q:q+n]; c+=[np.full_like(C[0],255)]*(-len(c)%3); cv2.imwrite(f'/tmp/sd/{T}_{q//n}.jpg',cv2.vconcat([cv2.hconcat(c[r:r+3]) for r in range(0,len(c),3)]),[1,90])
print(T,len(C))
