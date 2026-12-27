# 고친 자리(wkeep)를 원본|지금 으로 확대: /tmp/sp 에 "/책/편/NN.jpg" 를 줄마다 적고 lv 폴더에서 돌림 → /tmp/z/N.jpg
import cv2,json,os,numpy as np
out=[]
for l in open('/tmp/sp').read().split():
    _,B,sid,n=l.split('/'); p=int(n[:2]); bx=json.load(open(f'/home/claude/sb/ko/{B}/{sid}.json'))[p-1]['boxes']
    K=[r for b in bx for r in b.get('wkeep',[])]
    if not K: K=[b['wipe'][0] for b in bx if b.get('wipe')][:2]; tag='*'
    else: tag=''
    # 가까운 네모 묶기
    G=[]
    for r in K:
        r=list(r)
        while True:
            h=[g for g in G if r[0]<g[2]+25 and r[2]>g[0]-25 and r[1]<g[3]+25 and r[3]>g[1]-25]
            if not h: break
            for g in h: G.remove(g); r=[min(r[0],g[0]),min(r[1],g[1]),max(r[2],g[2]),max(r[3],g[3])]
        G.append(r)
    b=cv2.imread(f'{B}/{sid[:2]}-{n}'); o=cv2.imread(f'/home/claude/rev{l}') if os.path.exists(f'/home/claude/rev{l}') else None
    H=b.shape[0]*800/b.shape[1]
    for a in G:
        w=max(130,a[2]-a[0]+50,(a[3]-a[1]+40)*1.7); h=w/1.7; x0=max(0,min((a[0]+a[2])/2-w/2,800-w)); y0=max(0,min((a[1]+a[3])/2-h/2,H-h)); t=[]
        for z in (o,b):
            if z is None: t.append(np.full((282,480,3),200,np.uint8)); continue
            g=z.shape[1]/800; t.append(cv2.resize(z[int(y0*g):int((y0+h)*g),int(x0*g):int((x0+w)*g)],(480,282),interpolation=cv2.INTER_AREA if w*g>480 else cv2.INTER_CUBIC))
        t=cv2.copyMakeBorder(cv2.hconcat(t),18,2,2,6,cv2.BORDER_CONSTANT,value=(255,255,255)); cv2.putText(t,f'{B[:12]} {sid[:2]}-{p}{tag}',(4,14),0,.45,(0,0,200),1,16); out.append(t)
print(len(out))
if len(out)%2: out.append(np.full_like(out[0],255))
os.makedirs('/tmp/z',exist_ok=True)
for q in range(0,len(out),10): cv2.imwrite(f'/tmp/z/{q//10}.jpg',cv2.vconcat([cv2.hconcat(out[j:j+2]) for j in range(q,min(q+10,len(out)),2)]),[1,90])
