import cv2,glob,os,subprocess,numpy as np,sys
T='/home/claude/jataka_new/';S='/home/claude/dhammadana/new/New-Jataka/'
N={'012':27,'021':20,'022':39,'023':37,'024':28,'025':33}
for no,n in N.items():
  L=[]
  for f in sorted(glob.glob(f'raw/{no}_*.jpg')):
    k=f[-6:-4];os.makedirs(f's_raw/{no}',exist_ok=True);cv2.imwrite(f's_raw/{no}/scene_{k}.png',cv2.imread(f));L.append(k)
  if not L: continue
  subprocess.run(['python3',T+'compose.py',f'/home/claude/fix8/s_raw/{no}',T+f'captions_{no}.json',f'/home/claude/fix8/chk/{no}',str(n),*L],cwd=T,capture_output=True,text=True,check=True)
  d=[g for g in glob.glob(S+no+'-*') if not g.endswith('-en')][0]
  for k in L:
    a=cv2.imread(f'chk/{no}/{k}.jpg');b=cv2.imread(f'{d}/{k}.jpg')
    e=cv2.absdiff(a,b).mean(2);print(no,k,'평균 차이 %.2f, 크게 다른 점 %.3f%%'%(e.mean(),(e>40).mean()*100))
