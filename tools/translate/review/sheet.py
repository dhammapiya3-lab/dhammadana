"""한글판 미리보기를 한 장에 아홉 쪽씩(3×3) 모아 마지막 회차 보기: sheet.py 책 이야기번호 .. → /tmp/x/sNN.jpg"""
import sys,json,glob
sys.path[:0]=['/home/claude/sb/tools/translate','/home/claude/sb/pipeline']
from paths import SB,REV
from render import render
bk=sys.argv[1]; L=[(f.split('/')[-1][:-5],n,p['boxes']) for f in sorted(glob.glob(f'{SB}/ko/{bk}/*.json')) if f.split('/')[-1][:2] in sys.argv[2:] for n,p in enumerate(json.load(open(f)),1)]
from PIL import Image
for i in range(0,len(L),9):
    S=Image.new('RGB',(1812,1020),'white')
    for j,(s,n,b) in enumerate(L[i:i+9]): S.paste(render(f'{REV}/{bk}/{s}/{n:02d}.jpg',b).convert('RGB').resize((600,337)),((j%3)*606,(j//3)*341))
    S.save(f'/tmp/x/s{i//9:02d}.jpg',quality=88); print(i//9,[f'{s[:2]}-{n}' for s,n,_ in L[i:i+9]])
