"""『의도』(DL-0090) 한글 파일 — 3쪽 차례의 점선 고르게 (운영자 요청, 2026-12-27)
  python3 tools/dl0090_tocdots.py 파일.hwp 결과.hwp     dl0090_upright.py 다음에.
'업의 법칙' 줄에 섞인 마침표(.)를 다른 줄과 같은 점(U+2024)으로, '업의 법칙'·'질문과 답변'·'업의 분류' 줄은
점선 끝을 '서문'·'업의 법칙에 대한 이해' 줄과 맞춤. 점 말고는 그대로. 점은 모두 문단 끝 묶음이라 글자 모양 자리는 안 바뀜."""
import sys,os,re,zlib,struct,olefile
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'hwpfix'))
from hwplib import rd,recs,pack
from cfb import write_cfb
D='\u2024'; N={'업의 법칙':26,'질문과 답변':29,'업의 분류':34}   # 점 간격 2.122pt, '서문' 줄 끝 점 192.2pt 를 넘지 않게
src,out=sys.argv[1:3]
o=olefile.OleFileIO(src); rs=recs(rd(o,'BodyText/Section0')); o.close(); done=[]
for i,r in enumerate(rs):
    if r[0]!=67 or D.encode('utf-16-le') not in r[2]: continue
    t=r[2].decode('utf-16-le'); m=re.fullmatch(r'(.*?)([가-힣][가-힣 ]*?)( +)([․. ]+)\r',t,re.S); assert m,repr(t)
    k=m[2]; assert k in N,(k,t); n=m[1]+m[2]+m[3]+D*N[k]+'\r'; done.append(k)
    h=next(j for j in range(i-1,-1,-1) if rs[j][0]==66); hb=bytearray(rs[h][2]); c=struct.unpack_from('<I',hb,0)[0]
    assert c&0x7fffffff==len(t); struct.pack_into('<I',hb,0,(c&0x80000000)|len(n)); rs[h][2]=bytes(hb); r[2]=n.encode('utf-16-le')
    print(k,'점',N[k],'개')
assert sorted(done)==sorted(N),done
z=zlib.compressobj(9,zlib.DEFLATED,-15); write_cfb(src,out,{'BodyText/Section0':z.compress(pack(rs))+z.flush()})
