"""운영자가 정한 오식 고치기(2027-01-03) — typo_items.py 의 번호대로 body.md 를 고침. 한 번만 돌림(다시 돌리면 '없음'으로 나오고 아무것도 안 바뀜).
쓰는 법: python3 tools/dl0093/typo_apply.py [--write]"""
import os, re, sys
H = os.path.dirname(os.path.abspath(__file__))
T = re.search(r"T='''(.*?)'''", open(H + '/typo_items.py', encoding='utf-8').read(), re.S)[1].strip('\n').split('\n')
KEEP = set(map(int, '5 6 12 13 15 28 30 38 41 43 45 49 50 52 53 58 59 61 62 63 64 65 66 67 68 70 71 72 73 74 75 76 77 78 81 82 86 94 95 97 98 99 103 104 105 116 164 165 166'.split()))
WAIT = {46, 47, 60}   # 운영자가 더 알아본 뒤 정함
OTHER = {29: '어떠한 것도', 118: 'pajānāti)"라는', 142: 'Natoahaṁ'}
f = H + '/body.md'; pp = re.split(r'(^<<< \d+ >>>\n)', open(f, encoding='utf-8').read(), flags=re.M)
at = {re.search(r'\d+', pp[i])[0]: i + 1 for i in range(1, len(pp), 2)}
tot = 0
for n, l in enumerate(T, 1):
    if n in KEEP or n in WAIT: continue
    k, p, a, c, m = l.split('|', 4)
    c = OTHER.get(n, re.sub(r' ?\?$', '', c))
    # 찍힌 글의 빈칸 자리에 원고의 줄 이음(+ 줄바꿈)이 있으면 그대로 둠
    if p == '': idx = list(at.values())
    else: idx = [at[p]]
    A = [(a, c)] + ([('rupa', 'rūpa')] if a == 'Rupa' else []) + ([('paramatta', 'paramattha')] if a == 'Paramatta' else [])
    cnt = 0
    for x, y in A:
        for i in idx: cnt += pp[i].count(x); pp[i] = pp[i].replace(x, y)
    tot += cnt
    if cnt != 1: print(n, p, a, '→', c, cnt, '곳')
print('모두', tot, '곳')
if '--write' in sys.argv: open(f, 'w', encoding='utf-8').write(''.join(pp))
