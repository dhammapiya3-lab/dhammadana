"""『의도』(DL-0090) 한글 파일 — 장 제목 앞에 '쪽 나누기'를 넣음 (운영자 요청, 2026-12-27)

  python3 tools/dl0090_pagebreak.py 의도_교정본.hwp 결과.hwp

원본은 제목을 다음 쪽으로 넘기려고 빈 줄만 여러 개 넣어 두어, 한글 버전에 따라 '질문과 답변'이 33쪽,
'업의 법칙에 대한 이해'가 39쪽 맨 아래에 남음(차례는 34·40쪽). 제목 문단에 쪽 나누기를 켜고, 앞의 빈 줄은
넘쳐서 빈 쪽이 생기지 않게 뒤에서부터 줄임. '업의 분류'(49쪽)도 앞 장이 밀려도 쪽 첫머리에 있게 함께.
글자는 바꾸지 않음. tools/hwpfix/run.py → 앞표지 고치기 다음에 돌림. 두 번 돌려도 같음."""
import sys,os,zlib,olefile
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'hwpfix'))
from hwplib import rd,recs,pack
from cfb import write_cfb
HEADS={'질문과 답변':3,'업의 법칙에 대한 이해':3,'업의 분류':6}   # 제목: 줄일 빈 줄 수
src,out=sys.argv[1:3]
o=olefile.OleFileIO(src); rs=recs(rd(o,'BodyText/Section0')); o.close()
st=[i for i,r in enumerate(rs) if r[0]==66 and r[1]==0]
P=[rs[a:b] for a,b in zip(st,st[1:]+[len(rs)])]; head=rs[:st[0]]
txt=lambda p:next((r[2].decode('utf-16-le','replace').strip('\r') for r in p if r[0]==67 and r[1]==1),'')
blank=lambda p:len(p)==3 and not any(r[0]==67 for r in p)
drop=set(); done=[]
for i,p in enumerate(P):
    t=txt(p)
    if t not in HEADS: continue
    assert t not in done; done.append(t)
    h=bytearray(p[0][2])
    if h[11]&4: print('이미 있음',t); continue
    h[11]|=4; p[0]=[p[0][0],p[0][1],bytes(h)]
    for j in range(i-HEADS[t],i): assert blank(P[j]),(t,j); drop.add(j)
    print('쪽 나누기 넣음:',t,'· 앞 빈 줄',HEADS[t],'개 줄임')
assert set(done)==set(HEADS)
new=head+[r for i,p in enumerate(P) if i not in drop for r in p]
c=zlib.compressobj(9,zlib.DEFLATED,-15)
write_cfb(src,out,{'BodyText/Section0':c.compress(pack(new))+c.flush()})
