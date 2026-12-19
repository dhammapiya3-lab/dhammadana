# 숫자와 단위 사이 빈칸 붙이기 (운영자 요청 2026-12-20): "10 분" → "10분". 이 폴더에서 python3 numspace.py [-v] [--write]
# 빼는 곳: N1·G6.3 처럼 글자·점 뒤 숫자, 숫자 읽기 목록(1 일, 2 이 …), "한국어 2 수업".
import re,sys,json
NUMW=r'[일이삼사오육칠팔구십백천만영공]+'
PAT=re.compile(r'(?<![A-Za-z0-9.])(\d[\d:\-]*) (?=[가-힣])')
def fix_line(l):
    if "“10 분”" in l: return l  # 이 번역에 대하여 — 보기 글
    if len(re.findall(r'\d+ '+NUMW+r',',l))>=2: return l
    if re.match(r'^\s*\d\) \d+ '+NUMW+r'\s*$',l): return l
    def rep(m):
        rest=l[m.end():]
        if rest.startswith('수업'): return m.group(0)
        return m.group(1)
    return PAT.sub(rep,l)
if __name__=='__main__':
    write='--write' in sys.argv
    tot=0
    for f in ['bk1_my.md','bk2_my.md']:
        L=open(f).read().split('\n'); out=[]
        n=0
        for i,l in enumerate(L):
            nl=fix_line(l)
            if nl!=l:
                n+=len(PAT.findall(l))-len(PAT.findall(nl))
                if '-v' in sys.argv: print(f,i+1,'|',nl[:160])
            out.append(nl)
        print(f,'고친 곳',n); tot+=n
        if write: open(f,'w').write('\n'.join(out))
    # leftovers
    for f in ['bk1_my.md','bk2_my.md']:
        for i,l in enumerate(open(f).read().split('\n') if write else []):
            for m in PAT.finditer(l): print('남김',f,i+1,l[max(0,m.start()-15):m.end()+8])
