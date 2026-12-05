#!/usr/bin/env python3
"""원서 대조 짝 자료에서 제목과 본문 문장이 한 문장 짝에 섞인 곳을 나눔 (운영자 요청, 2026-12-05 — 지침)

    python3 tools/parallel/fix_heads.py <책 ID> <말> [--write]

'…생깁니다. 1. 좌선할 때' ↔ '…ဉာဏ်ပွင့်တယ်။ ထိုင်ပြီးအားထုတ်တဲ့အခါ' 처럼 제목(한국어 '## '·'^^ ' 문단, 원서 h)이
앞뒤 본문 문장과 한 짝이 되면 '문장마다' 보기에서 제목이 본문 줄에 붙어 두 번 보임 → 제목 조각과 본문 조각을 두 문장 짝으로 나눔.
글자·짝 범위는 그대로, 문장 짝(s)만 나눔. align.py 는 2026-12-05 부터 처음부터 섞지 않지만,
그 전에 만든 짝 자료·다른 도구(pivot_*.py, pi_*.py)로 만든 짝 자료는 이 도구로 고침.
"""
import json, re, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
b, lang = sys.argv[1], sys.argv[2]
path = f'{ROOT}/content/parallel/{b}.{lang}.json'
d = json.load(open(path)); O = d['orig']
T = json.load(open(f'{ROOT}/content/texts/{b}.json'))['body'].replace('\r\n', '\n')
ms = list(re.finditer(r'^===\s*(.*?)\s*===\s*$', T, flags=re.M)); P = {}
for i, m in enumerate(ms):
    e = ms[i + 1].start() if i + 1 < len(ms) else len(T)
    for j, s in enumerate([x for x in re.split(r'\n\s*\n', T[m.end():e].strip()) if x.strip()]): P[f'{i + 1}:{j}'] = s.strip()
kh = lambda k: bool(re.match(r'(## |\^\^ )', P.get(k, '')))
oh = lambda i: O[i]['k'] == 'h'
n = 0
for g in d['groups']:
    if g.get('toc'): continue
    out = []
    for s in g['s']:
        K, M = s.get('ko', []), s.get('or', [])
        if len({kh(x[0]) for x in K}) < 2 and len({oh(x[0]) for x in M}) < 2: out.append(s); continue
        # 제목 쪽(제목 조각)과 본문 쪽으로 나눔 — 차례는 한국어 조각 순서대로
        Kh, Kb = [x for x in K if kh(x[0])], [x for x in K if not kh(x[0])]
        Mh, Mb = [x for x in M if oh(x[0])], [x for x in M if not oh(x[0])]
        if not Kh and Mh and not Mb: out.append(s); continue
        head = {'ko': Kh, 'or': Mh}; body = {'ko': Kb, 'or': Mb}
        first_head = (M and oh(M[0][0])) if (not Kb or not Kh) and Mh else (K and kh(K[0][0]))   # 한쪽 말에만 본문이 있으면 그 말의 순서대로
        parts = [head, body] if first_head else [body, head]
        out += [p for p in parts if p['ko'] or p['or']]; n += 1
        print('나눔', [P.get(x[0], '')[x[1]:x[2]][:30] for x in K], '|', [O[x[0]]['t'][x[1]:x[2]][:20] for x in M])
    g['s'] = out
# 제목 문단이 본문 문단과 한 묶음이면 묶음도 나눔 — '문장마다' 보기는 묶음의 문장 줄을 묶음 마지막 문단 뒤에 넣으므로,
# 제목 앞 본문 문장이 제목 아래에 보임 (2026-12-05 DL-0010 '1. 좌선할 때')
ng = []; gn = 0
for g in d['groups']:
    if g.get('toc') or not any(kh(k) for k in g['ko']) or all(kh(k) for k in g['ko']): ng.append(g); continue
    parts = []; cur = None
    for s in g['s']:
        kind = kh(s['ko'][0][0]) if s.get('ko') else (cur['kind'] if cur else False)
        if cur is None or kind != cur['kind']: cur = {'kind': kind, 's': []}; parts.append(cur)
        cur['s'].append(s)
    if len(parts) < 2: ng.append(g); continue
    _os = [{x[0] for s in pt['s'] for x in s.get('or', [])} for pt in parts]
    if any(_os[a] & _os[c] for a in range(len(_os)) for c in range(a + 1, len(_os))): ng.append(g); continue   # 한 원서 문단이 두 묶음에 걸치면 '문단 나란히'에서 두 번 보이므로 나누지 않음
    gn += 1
    for n_, pt in enumerate(parts):
        ks = sorted({x[0] for s in pt['s'] for x in s.get('ko', [])}, key=lambda k: tuple(map(int, k.split(':'))))
        os_ = sorted({x[0] for s in pt['s'] for x in s.get('or', [])})
        h = {k: v for k, v in g.items() if k not in ('ko', 'or', 's')} if n_ == 0 else {k: v for k, v in g.items() if k == 'pin'}
        ng.append({**h, 'ko': ks, 'or': os_, 's': pt['s']})
d['groups'] = ng
n += gn
print(b, lang, '나눈 문장 짝·묶음', n, '(묶음', gn, ')')
if '--write' in sys.argv and n:
    json.dump(d, open(path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('→', path)
