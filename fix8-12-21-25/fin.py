import cv2,os,glob,subprocess
T='/home/claude/jataka_new/';N={'012':27,'021':20,'022':39,'023':37,'024':28,'025':33}
for no,n in N.items():
  os.makedirs(f's_new/{no}',exist_ok=True);L=[]
  for f in sorted(glob.glob(f'new/{no}_??.png')):
    k=f[-6:-4];cv2.imwrite(f's_new/{no}/scene_{k}.png',cv2.imread(f));L.append(k)
  for sfx,cap,font in(('',f'captions_{no}.json',None),('-en',f'en/captions_{no}_en.json',T+'fonts/LiberationSerif-Regular.ttf')):
    e=dict(os.environ)
    if font:e['CAPFONT']=font
    subprocess.run(['python3',T+'compose.py',f'/home/claude/fix8/s_new/{no}',T+cap,f'/home/claude/fix8/out_new/{no}{sfx}',str(n),*L],env=e,cwd=T,capture_output=True,text=True,check=True)
  print(no,len(L),*L)
