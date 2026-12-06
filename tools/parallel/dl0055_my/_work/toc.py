import sys
# toc.py <PDF쪽> <쪽 이름>  — 표준 입력: 줄마다 '번호။ 제목<TAB>쪽' 또는 '## 제목'
p=int(sys.argv[1]); name=sys.argv[2] if len(sys.argv)>2 else ''
out=['@ '+name if name else '@',':: မာတိကာ',':: စဉ် အကြောင်းအရာ\tစာမျက်နှာ']
for l in sys.stdin.read().splitlines():
    l=l.rstrip()
    if not l: continue
    out.append(l if l.startswith('## ') else '%% '+l)
open(f'/home/claude/dhammadana/tools/parallel/dl0055_my/1/{p:03d}.txt','w',encoding='utf-8').write('\n'.join(out)+'\n')
print('\n'.join(out))
