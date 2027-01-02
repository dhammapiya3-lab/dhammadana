# 글 없는 새 원본(new/·er/) -> 한국어·영어 완성본 out_new/
import cv2,os,glob,subprocess,json,sys
T='/home/claude/jataka_new/';S='/home/claude/dhammadana/new/New-Jataka/'
from lists import ALL
from pr import P as P1
from pr2 import P as P2
A2=json.load(open('all2.json'));GEMS=set(P1)|set(P2)
Z2=sorted(f[:6] for f in os.listdir('z2')) if os.path.isdir('z2') else []   # 2차로 이마 표시를 지운 장
def srcof(k):
  if os.path.exists(f'z2/{k}.png'):return f'z2/{k}.png'
  if os.path.exists(f'new/{k}.png'):return f'new/{k}.png'
  if k in GEMS:return None
  return f'er/{k}.png' if os.path.exists(f'er/{k}.png') else ''
if __name__=='__main__':
  K=sorted(set(ALL)|GEMS|set(A2)|set(Z2));wait=[k for k in K if srcof(k) is None];print('고칠 것 없음',[k for k in K if srcof(k)=='']);print(len(K),'대기',len(wait))
  only=sys.argv[1:]
  for no in sorted({k[:3] for k in K}):
    if only and no not in only:continue
    L=[]
    for k in K:
      if k[:3]!=no or not srcof(k):continue
      os.makedirs(f's_new/{no}',exist_ok=True);cv2.imwrite(f's_new/{no}/scene_{k[4:]}.png',cv2.imread(srcof(k)),[16,1]);L.append(k[4:])
    if no=='028':
      for n in('08','10','16','17','19','21','22','26'):
        if n in L or f'028_{n}' in GEMS:continue
        os.makedirs(f's_new/{no}',exist_ok=True);cv2.imwrite(f's_new/{no}/scene_{n}.png',cv2.imread(f'raw2/028_{n}.jpg'),[16,1]);L.append(n)
    L=sorted(set(L))
    if not L:continue
    n=len(glob.glob([g for g in glob.glob(S+no+'-*') if not g.endswith('-en')][0]+'/*.jpg'))
    for sfx,cap,font in(('',f'captions_{no}.json',None),('-en',f'en/captions_{no}_en.json',T+'fonts/LiberationSerif-Regular.ttf')):
      e=dict(os.environ)
      if font:e['CAPFONT']=font
      subprocess.run(['python3',T+'compose.py',f'/home/claude/fix9/s_new/{no}',T+cap,f'/home/claude/fix9/out_new/{no}{sfx}',str(n),*L],env=e,cwd=T,capture_output=True,text=True,check=True)
    print(no,len(L),*L,flush=True)
