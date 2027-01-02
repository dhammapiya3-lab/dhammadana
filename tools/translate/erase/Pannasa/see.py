"""python3 see.py [-n] 편-쪽 … → p1 로 고쳐 그리고 그 쪽만 /tmp/see.jpg 에 모음(-n 은 그리지 않음). 'o편-쪽' 은 원본"""
import sys,subprocess,cv2,glob,numpy as np
K=sys.argv[1:]; nd=K[0]=='-n'; K=K[nd:]
if not nd:
    subprocess.run(['python3','mkpatch.py',*[k for k in K if k[0]!='o']])
    r=subprocess.run(['python3','p1.py',*[k for k in K if k[0]!='o']],capture_output=True,text=True); print(' | '.join(' '.join(l.split()[:2])+' '+l.split(']')[1].split()[0] for l in r.stdout.splitlines() if l[:1].isdigit() and len(l.split())>6)); print(r.stderr[-1500:])
R=[]
for k in K:
    o=k[0]=='o'; s,n=k.lstrip('o').split('-'); i=cv2.imread(glob.glob(('/home/claude/pn/orig' if o else '/tmp/fb')+f'/{s}-*/{int(n):02d}.jpg')[0]); i=cv2.resize(i,(760,428),interpolation=cv2.INTER_AREA); cv2.rectangle(i,(0,0),(56,13),(0,255,255),-1); cv2.putText(i,k,(1,11),0,.42,(0,0,255),1); R.append(i)
if len(R)%2: R.append(np.full_like(R[0],255))
for a in range(0,len(R),8): cv2.imwrite(f'/tmp/see{a//8 or ""}.jpg',np.vstack([np.hstack(R[j:j+2]) for j in range(a,min(a+8,len(R)),2)]),[1,85])
