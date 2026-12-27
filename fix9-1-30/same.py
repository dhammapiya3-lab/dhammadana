import cv2,glob,os,subprocess,numpy as np,json
from lists import *
T='/home/claude/jataka_new/';S='/home/claude/dhammadana/new/New-Jataka/'
from collections import defaultdict
G=defaultdict(list)
for k in sorted(ALL): G[k[:3]].append(k[4:])
R={}
for no,L in G.items():
  os.makedirs(f's_raw/{no}',exist_ok=True)
  for k in L: cv2.imwrite(f's_raw/{no}/scene_{k}.png',cv2.imread(f'raw/{no}_{k}.jpg'),[16,1])
  d=[g for g in glob.glob(S+no+'-*') if not g.endswith('-en')][0]
  n=len(glob.glob(d+'/*.jpg'))
  for sfx,cap,font in(('',f'captions_{no}.json',None),('-en',f'en/captions_{no}_en.json',T+'fonts/LiberationSerif-Regular.ttf')):
    e=dict(os.environ)
    if font:e['CAPFONT']=font
    subprocess.run(['python3',T+'compose.py',f'/home/claude/fix9/s_raw/{no}',T+cap,f'/home/claude/fix9/chk/{no}{sfx}',str(n),*L],cwd=T,env=e,capture_output=True,text=True,check=True)
  o=[]
  for k in L:
    r=[]
    for sfx in('','-en'):
      a=cv2.imread(f'chk/{no}{sfx}/{k}.jpg');b=cv2.imread(f'{d}{sfx}/{k}.jpg');q=cv2.absdiff(a,b).mean(2);r.append((q>40).mean()*100)
    R[f'{no}_{k}']=r;o.append(f'{k}:{r[0]:.2f}/{r[1]:.2f}')
  print(no,cv2.imread(f'raw/{no}_{L[0]}.jpg').shape[1::-1],' '.join(o),flush=True)
json.dump(R,open('same.json','w'))
