# 다듬기+합성+미리보기 공용 도구 (이야기마다 proc.py 를 새로 쓰지 말 것)
#   python3 finish.py NNN-이름 [장번호…]
# raw/ 의 rNN.jpg(다시 그린 것)를 먼저, 없으면 j*_NN.jpg 를 씀 → 표식 지우기 → 이마 점(dots.json: {"장":[[x,y,r],…]}, 원본 좌표)
# → 이야기 폴더에 hook.py 가 있으면 fix(n,im) 호출(그 이야기만의 손질) → scene_NN.png/jpg → 한·영 합성 → preview_*.jpg
import sys,json,os,glob,subprocess,cv2
T='/home/claude/jataka_new/'; sys.path[:0]=[T,T+'015-kharadiya']
import dewm15,dots,dewm_nb3
d=sys.argv[1].rstrip('/'); no=d[:3]; P=T+d+'/'
ko=json.load(open(f'{T}captions_{no}.json')); en=json.load(open(f'{T}en/captions_{no}_en.json')); N=len(ko); assert len(en)==N,'한·영 해설 장 수가 다름'
D=next((json.load(open(f)) for f in glob.glob(P+'dots*.json')),{})
M2=json.load(open(P+'marks2.json')) if os.path.exists(P+'marks2.json') else []
if M2: sys.path.insert(0,T+'picfix'); import faces
hook=None
if os.path.exists(P+'hook.py'): sys.path.insert(0,P); import hook
done=[]
for n in [int(a) for a in sys.argv[2:]] or range(1,N+1):
    c=glob.glob(P+f'raw/r{n:02d}.jpg') or glob.glob(P+f'raw/j*_{n:02d}.jpg')
    if not c: print('없음',n); continue
    im=cv2.imread(c[0])
    if im.shape[1]==2688: im,_=dewm_nb3.fix(im)
    else: dewm15.main2(im)
    r=[dots.dot(im,x,y,r=k) for x,y,k in D.get(str(n),[])]
    if hook: im=hook.fix(n,im)
    L=[m for m in M2 if m[0]==f'{no}_{n:02d}']   # picfix/faces.py 로 찾은 이마 표시
    if L: faces.apply(im,L)
    cv2.imwrite(P+f'scene_{n:02d}.png',im); cv2.imwrite(P+f'scene_{n:02d}.jpg',im,[1,92]); done.append(str(n))
    if r: print(n,'이마 점',r)
for cap,out,font in ((f'captions_{no}.json','out',None),(f'en/captions_{no}_en.json','out_en',T+'fonts/LiberationSerif-Regular.ttf')):
    e=dict(os.environ); 
    if font: e['CAPFONT']=font
    o=subprocess.run(['python3',T+'compose.py',T+d,T+cap,P+out,str(N),*done],env=e,cwd=T,capture_output=True,text=True,check=True).stdout.split('\n')
    bad=[l for l in o if len(l.split())==2 and int(l.split()[1])>3]; print(out,'합성',len(done),'네 줄 넘는 장:',bad or '없음')
have=[n for n in range(1,N+1) if os.path.exists(P+f'out/{n:02d}.jpg')]
for k in range(0,len(have),20): subprocess.run(['python3',T+'sheet.py',P+'out/%02d.jpg',P+f'preview_{k//20+1}.jpg','2',*map(str,have[k:k+20])],check=True)
print('미리보기',(len(have)+19)//20,'장')
# 별 표식 검사 (운영자 요청, 2026-12-24): 완성본에 제미나이 ✦ 나 모서리 자국이 남으면 알림. star_*.jpg 는 꼭 눈으로 볼 것
for out in ('out','out_en'):
    r=subprocess.run(['python3',T+'starcheck.py',P+out,'--sheet',P+f'star_{out}.jpg'],capture_output=True,text=True); print(out,r.stdout.strip() or r.stderr[-300:])
print('다음: 이마 표시를 도구로 찾기 → cd',P,'&& python3 ../picfix/faces.py scan',no,'(지침 7장. 이것을 하기 전에는 검수가 끝난 것이 아님)')
