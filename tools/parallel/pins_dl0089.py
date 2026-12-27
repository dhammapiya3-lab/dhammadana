#!/usr/bin/env python3
"""DL-0089 손 짝 — 한국어판과 영어 원서는 1~155쪽이 같은 쪽에 같은 법문이라, 쪽마다 제목끼리 --pin 하고 그 자리를 넘지 않을 경계(--seg)로 삼는다. 출력: align.py 에 넘길 줄."""
import json, os, re
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
b = json.load(open(R + '/content/texts/DL-0089.json'))['body']
E = json.load(open(R + '/tools/out/parallel/DL-0089.en.paras.json'))
pt = re.split(r'^===([^\n]*)===\s*$', b, flags=re.M)
KO = {}   # 쪽 순번(1부터) → (쪽 이름, 문단들)
for i in range(1, len(pt), 2): KO[(i + 1) // 2] = (pt[i].strip(), [p.strip() for p in re.split(r'\n\s*\n', pt[i + 1]) if p.strip()])
def ek(s, pg=None): return next(i for i, p in enumerate(E) if p['t'].startswith(s) and p['k'] != 'toc' and (pg is None or p['pg'] == pg))
def both(k, *o): print('--pin'); print(f"{k}={'+'.join(map(str, o))}"); print('--seg'); print(f'{k}={o[0]}')
def pin(k, *o): print('--pin'); print(f"{k}={'+'.join(map(str, o))}")
n = 0
for s, (name, ps) in KO.items():
    m = re.fullmatch(r'(\d+)쪽', name)
    if not m or int(m.group(1)) > 154: continue
    k = [j for j, p in enumerate(ps) if p.startswith('## ')]; h = [i for i, p in enumerate(E) if p['pg'] == m.group(1) and p['k'] == 'h']
    assert len(k) == len(h) <= 1, (name, k, h)
    if k: both(f'{s}:{k[0]}', h[0]); n += 1
assert n == 153, n
A = {169: {0: ('Appendix', 'THE BUDDHIST CULTURE COURSE'), 1: ('Introduction',), 3: ('Place and Time',)}, 170: {0: ('Admission',), 2: ('Aims',)}, 171: {0: ('Class Division',), 2: ('Syllabus',)},
     172: {1: ('Schedule',)}, 173: {0: ('Daily Timetable',)}, 174: {0: ('Evaluation',), 2: ('Graduation',)}}
for s, d in A.items():
    for j, t in d.items(): both(f'{s}:{j}', *[ek(x) for x in t])
pin('1:0', ek('Raindrops in Hot Summer')); pin('1:1', ek('Words of Advice from')); pin('1:2+1:3'); pin('2:0+2:1'); pin('3:0')
print('--seg'); print(f"3:1={ek('In the blazing')}")   # 소개 글은 --pin 으로 묶지 않아야 '원서와 순서가 다릅니다' 메모가 붙음
pin('+'.join(f'{s}:{j}' for s in (5, 6, 7) for j in range(len(KO[s][1]))))
both('8:0', ek('Foreword')); pin('11:4', ek('A\n1994')); pin('12:0', ek('Contents')); pin('', ek('Sayadaw’s Words of Advice'))
a = ek('In the blazing'); print('--move'); print(f"{a}-{a + 3}>{ek('Foreword')}")
