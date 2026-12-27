import sys,cv2,os,glob,subprocess,numpy as np,json
T='/home/claude/jataka_new/';sys.path[:0]=[T,T+'015-kharadiya'];import dewm_nb3
im,info=dewm_nb3.fix(cv2.imread('/mnt/user-data/uploads/Downloads/fix7_A1616b.jpg'));cv2.imwrite('new/016_16.png',im);cv2.imwrite('c16.jpg',im[1000:,1900:])
N={'016':39,'017':18,'018':28,'019':23}
for no,n in N.items():
  os.makedirs(f's_new/{no}',exist_ok=True);L=[]
  for f in sorted(glob.glob(f'new/{no}_??.png')):
    k=f[-6:-4];cv2.imwrite(f's_new/{no}/scene_{k}.png',cv2.imread(f));L.append(k)
  for sfx,cap,font in(('',f'captions_{no}.json',None),('-en',f'en/captions_{no}_en.json',T+'fonts/LiberationSerif-Regular.ttf')):
    e=dict(os.environ); 
    if font:e['CAPFONT']=font
    print(no+sfx,subprocess.run(['python3',T+'compose.py',f'/home/claude/fix7/s_new/{no}',T+cap,f'/home/claude/fix7/out_new/{no}{sfx}',str(n),*L],env=e,cwd=T,capture_output=True,text=True,check=True).stdout.replace('\n','; '))
