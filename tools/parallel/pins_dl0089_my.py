#!/usr/bin/env python3
"""DL-0089 미얀마어 원서 손 짝 — 말씀 153개가 한국어판·미얀마어 원서에 같은 차례로 있어, 제목끼리 차례대로 --pin 하고 그 자리를 넘지 않을 경계(--seg)로 삼음(미얀마어 원서는 영어 글이 길면 쪽이 하나 더 있어 쪽 번호는 40쪽부터 다름)."""
import json, os, re
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
b = json.load(open(R + '/content/texts/DL-0089.json'))['body']
E = json.load(open(R + '/tools/out/parallel/DL-0089.my.paras.json'))
pt = re.split(r'^===([^\n]*)===\s*$', b, flags=re.M); H = []
for i in range(1, len(pt), 2):
    m = re.fullmatch(r'(\d+)쪽', pt[i].strip())
    if m and int(m.group(1)) <= 155: H += [f'{(i + 1) // 2}:{j}' for j, p in enumerate([p.strip() for p in re.split(r'\n\s*\n', pt[i + 1]) if p.strip()]) if p.startswith('## ')]
M = [i for i, p in enumerate(E) if p['pg'] and p['k'] == 'h']
assert len(H) == len(M) == 153, (len(H), len(M))
for k, o in zip(H, M): print(f'--pin\n{k}={o}\n--seg\n{k}={o}')
t = next(i for i, p in enumerate(E) if p['pdf'] == 18)
print(f'--pin\n1:0+1:1={t}\n--pin\n={t + 1}\n--pin\n=0-{t - 1}\n--pin\n1:2+1:3+2:0+2:1+3:0=')
