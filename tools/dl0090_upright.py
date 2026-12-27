"""『의도』(DL-0090) 한글 파일 — 41쪽에 넣은 '의도(쩨따나cetanā)'의 기울임 바로잡기 (로마자만 기울임)
  python3 tools/dl0090_upright.py 파일.hwp 결과.hwp      dl0090_pagebreak.py 다음에. 글자는 그대로."""
import sys,os,zlib,struct,olefile
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'hwpfix'))
from hwplib import rd,recs,pack
from cfb import write_cfb
src,out=sys.argv[1:3]
o=olefile.OleFileIO(src); rs=recs(rd(o,'BodyText/Section0')); di=recs(rd(o,'DocInfo')); o.close()
sh=[r[2] for r in di if r[0]==21]; blue=lambda s:struct.unpack_from('<I',sh[s],52)[0]==0xFF0000
K='saññā), 의도(쩨따나cetanā), 집중('
hit=[i for i,r in enumerate(rs) if r[0]==67 and K.encode('utf-16-le') in r[2]]; assert len(hit)==1
t=hit[0]; c=next(j for j in range(t+1,len(rs)) if rs[j][0]==68); h=next(j for j in range(t-1,-1,-1) if rs[j][0]==66)
T=rs[t][2]; L=len(T)//2; p=T.index(K.encode('utf-16-le'))//2
runs=[struct.unpack_from('<II',rs[c][2],x*8) for x in range(len(rs[c][2])//8)]
S=[[s for s0,s in runs if s0<=q][-1] for q in range(L)]
IT=S[p]; UP=S[p+len(K)-2]; new=p+K.index('의도')
half=len(sh)//2 if any(blue(s) for s in S) else 0
for q in range(p,p+5): S[q]=IT                                  # saññā
for q in range(p+5,p+7): S[q]=UP                                # ),
a=p+K.index('의도'); b=p+K.index('cetan'); e=p+K.index('집중')
for q in range(a-1,e): S[q]=(IT if b<=q<b+6 else UP)+half        # 넣은 글 (파란색 판은 파랑)
nr=[]
for q,s in enumerate(S):
    if not nr or nr[-1][1]!=s: nr.append((q,s))
rs[c][2]=b''.join(struct.pack('<II',*x) for x in nr)
hb=bytearray(rs[h][2]); struct.pack_into('<H',hb,12,len(nr)); rs[h][2]=bytes(hb)
z=zlib.compressobj(9,zlib.DEFLATED,-15); write_cfb(src,out,{'BodyText/Section0':z.compress(pack(rs))+z.flush()})
