"""깨달음 이후: conv4 결과(/tmp/base)에서 시작해 손으로 정한 자리·줄·지울 네모를 넣음 (2026-12-23)"""
import json,glob,os,sys,math,copy
sys.path.insert(0,'/home/claude/sb/pipeline')
import cv2,numpy as np
SB='/home/claude/sb'; B='After-Awakening'; F=f'/home/claude/pw/cache/orig/{B}/images/'
M={}; DEL=set(); PATCH={}; FLOWER={}; SLABR={}
def S(k,i,**d): M.setdefault(k,{}).setdefault(i,{}).update(d)
def one(*r): return [list(r)+[1]]
exec(open('/home/claude/fixA_data.py').read())
def norm(s): return ''.join(s.split())
def slab(k,i,src,tgt,bw,n):
    """영어를 지운 판(src, 800px)을 테두리(bw)는 그대로 두고 tgt 크기로 늘린 조각을 저장"""
    from render import render
    s,_=k.split('-'); sid=os.path.basename(glob.glob(f'/tmp/base2/{s}-*.json')[0])[:-5]
    p=D[sid][int(n)-1]; b=copy.deepcopy(p['boxes'][i]); b['ko']=' '; z=2645/800
    if (k,i) in SLABR: b={'rect':[0,0,9,9],'ko':' ','rowfill':SLABR[(k,i)],'rwide':True}
    im=cv2.cvtColor(np.asarray(render(F+os.path.basename(p['img']),[b]).convert('RGB')),cv2.COLOR_RGB2BGR)
    x0,y0,x1,y1=[round(v*z) for v in src]; c=im[y0:y1,x0:x1]; W=round((tgt[2]-tgt[0])*z); H=round((tgt[3]-tgt[1])*z); m=round(bw*z)
    def ax(L,N): return np.concatenate([np.arange(m),np.linspace(m,L-m-1,N-2*m),np.arange(L-m,L)]).astype(np.float32)
    mx,my=np.meshgrid(ax(c.shape[1],W),ax(c.shape[0],H)); o=cv2.remap(c,mx,my,cv2.INTER_LINEAR)
    if (k,i) in FLOWER:  # 판을 넓힌 자리에 걸친 꽃·잎은 원본에서 다시 얹음
        X0,Y0,X1,Y1=[round(v*z) for v in tgt]; g0=cv2.imread(F+os.path.basename(p['img']))[Y0:Y1,X0:X1]; g0=cv2.resize(g0,(W,H)); hv=cv2.cvtColor(g0,cv2.COLOR_BGR2HSV); fl=(((hv[...,0]<7)|(hv[...,0]>30))&(hv[...,1]>60)&(hv[...,2]>40)).astype(np.uint8)
        fx0,fy0=[round((a-b_)*z) for a,b_ in zip(FLOWER[(k,i)],tgt)]; fl[:fy0]=0; fl[:,:fx0]=0
        fl=cv2.morphologyEx(cv2.morphologyEx(fl,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)),cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); a_=cv2.GaussianBlur(fl.astype(np.float32),(5,5),0)[...,None]; o=(o*(1-a_)+g0*a_).astype(np.uint8)
    f=f'fix/{B}/patch/{sid}-{int(n):02d}.jpg'; os.makedirs(os.path.dirname(f'{SB}/{f}'),exist_ok=True); cv2.imwrite(f'{SB}/{f}',o,[1,92]); return f
D={}; base0={}
for f in sorted(glob.glob('/tmp/base2/*.json')):
    sid=os.path.basename(f)[:-5]; D[sid]=json.load(open(f)); 
    for n,p in enumerate(D[sid],1):
        k=f'{sid[:2]}-{n}'
        for i,b in enumerate(p['boxes']):
            d=M.get(k,{}).get(i,{}); old=b['ko']; base0[(sid,n,i)]=json.dumps(b.get('erase',[]))
            if 'E' in d:
                b['erase']=d['E']
                for z in('ellipse','nobig','dark'): b.pop(z,None)
                b.update(cover=None,whole=True,grow=2)
            if 'r' in d: b['rect']=d['r']
            b['erase']=b.get('erase',[])+d.get('X',[])
            c=d.get('clip')
            if c: b['erase']=[q for q in ([max(e[0],c[0]),max(e[1],c[1]),min(e[2],c[2]),min(e[3],c[3])]+e[4:] for e in b['erase']) if q[2]-q[0]>2 and q[3]-q[1]>2]
            for z_ in d.get('cut',[]):
                for e in b['erase']:
                    if e[0]<z_[2] and e[2]>z_[0] and e[1]<z_[3] and e[3]>z_[1]:
                        o=[z_[2]-e[0],e[2]-z_[0],z_[3]-e[1],e[3]-z_[1]]; j=o.index(min(o))
                        if j==0: e[0]=z_[2]
                        elif j==1: e[2]=z_[0]
                        elif j==2: e[1]=z_[3]
                        else: e[3]=z_[1]
            b['erase']=[e for e in b['erase'] if e[2]-e[0]>2 and e[3]-e[1]>2]
            if d.get('R')=='auto':
                L_=[e for e in json.loads(base0[(sid,n,i)]) if len(e)<5]; d['R']=[[e[0]-4,max(0,e[1]-2),e[2]+4,min(450,e[3]+4)] for e in L_]
            if 'Rc' in d: c=d['Rc']; d['R']=[[max(e[0],c[0]),max(e[1],c[1]),min(e[2],c[2]),min(e[3],c[3])] for e in d['R']]
            if 'R' in d:
                b['rowfill']=d['R']; [b.pop(z,None) for z in('erase','cover','whole','grow','ellipse','nobig')]
            for z in('em','rthr','rvert','rwide','ethr','angle','keep','align'):
                if z=='em' and d.get('em',16)<16: b['fs']=d['em']; continue
                if z in d: b[z]=d[z]
            if 'dy' in d: b['rect']=[b['rect'][0],b['rect'][1]+d['dy'],b['rect'][2],b['rect'][3]+d['dy']]
            if 'ko' in d: assert norm(d['ko'])==norm(old),(k,i,old,d['ko']); b['ko']=d['ko']
            if not b.get('erase'): b.pop('erase',None)
for (k,i),(src,tgt,bw,r) in PATCH.items():
    s,n=k.split('-'); sid=[x for x in D if x.startswith(s)][0]; b=D[sid][int(n)-1]['boxes'][i]; f=slab(k,i,src,tgt,bw,n)
    for z in('erase','cover','whole','grow','rowfill'): b.pop(z,None)
    b.update(patch=f,patch_rect=tgt,rect=r)
for sid in D:
    for n,p in enumerate(D[sid],1): p['boxes']=[b for i,b in enumerate(p['boxes']) if (f'{sid[:2]}-{n}',i) not in DEL]
    json.dump(D[sid],open(f'{SB}/ko/{B}/{sid}.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(M),'쪽',len(PATCH),'판')
