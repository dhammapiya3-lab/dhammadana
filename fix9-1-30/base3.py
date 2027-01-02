# 새로 받은 원본 43장 → raw3/ → 사이트 완성본에서 이미 고친 곳(점·별)을 옮겨 base/ 로
import json,os,glob,shutil,cv2,numpy as np,subprocess,collections
from base import geo,to_raw,site
need=json.load(open('need.json'));os.makedirs('raw3',exist_ok=True);F={os.path.getsize(f):f for f in glob.glob('/mnt/user-data/uploads/Downloads/scene_*.jpg')}
T='/home/claude/jataka_new/'
for k,s in need.items():
  f=F.get(s)
  if not f:print('없음',k,s);continue
  assert os.path.basename(f)[6:8]==k[4:],(k,f);shutil.copy(f,f'raw3/{k}.jpg')
st=collections.defaultdict(list)
for k in need:st[k[:3]].append(k[4:])
for no,L in st.items():
  os.makedirs(f's3/{no}',exist_ok=True)
  for n in L:cv2.imwrite(f's3/{no}/scene_{n}.png',cv2.imread(f'raw3/{no}_{n}.jpg'),[16,1])
  n=len(glob.glob([g for g in glob.glob('/home/claude/dhammadana/new/New-Jataka/'+no+'-*') if not g.endswith('-en')][0]+'/*.jpg'))
  subprocess.run(['python3',T+'compose.py',f'/home/claude/fix9/s3/{no}',T+f'captions_{no}.json',f'/home/claude/fix9/chk/{no}',str(n),*L],cwd=T,capture_output=True,check=True)
S=[]
for k in sorted(need):
  R=cv2.imread(f'raw3/{k}.jpg');H,W=R.shape[:2];a=cv2.imread(f'chk/{k[:3]}/{k[4:]}.jpg');b=site(k)
  q=cv2.GaussianBlur(cv2.absdiff(a,b).max(2),(5,5),0);m=(q>14).astype(np.uint8);m[:88]=0;m[:,:88]=0;m[992:]=0;m[:,1832:]=0
  n,l,t,_=cv2.connectedComponentsWithStats(cv2.dilate(m,np.ones((5,5))))
  print(k,W,round(m.mean()*100,2),[tuple(int(v) for v in x) for x in t[1:]][:5])
  if n>1:
    M=to_raw(cv2.dilate(m,cv2.getStructuringElement(2,(9,9))).astype(np.float32),W,H,1);A=cv2.GaussianBlur(M,(0,0),2)[...,None];R=np.clip(R*(1-A)+to_raw(b,W,H)*A,0,255).astype(np.uint8)
  cv2.imwrite(f'base/{k}.png',R,[16,1])
