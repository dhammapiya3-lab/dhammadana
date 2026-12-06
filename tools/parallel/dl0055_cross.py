#!/usr/bin/env python3
"""DL-0055『마하시 사야도의 12연기』 원서 대조 — 한국어판이 원서 문장 차례를 바꿔 옮긴 곳을 손으로 다시 짝지음 (2026-12-06).
짝짓기(align.py)는 차례를 지켜야 해서 문장 차례가 엇갈린 곳(한 원서 문단 안에서 앞뒤가 바뀐 곳)은 짝을 지을 수 없어 이 도구로 묶음을 새로 만든다.
글자는 바꾸지 않고 자리만. 두 번 돌려도 같음. run_dl0055.sh 끝(repair.py 다음)에서 부름.
    python3 tools/parallel/dl0055_cross.py [--write]
목록 tools/parallel/dl0055_cross.txt:
  @ <한국어 문단 열쇠들 , 로> | <원서 문단 번호들 , 로>   — 이 문단들을 품은 묶음을 지우고 아래 줄로 새로 만듦
  G                                                      — 새 묶음 시작
  <한국어 첫머리><TAB><원서 첫머리>                       — 한 문장 짝 ('-' 는 그쪽 없음). 조각은 다음 첫머리까지(각자 글 차례대로)
"""
import json, re, os, sys, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = f'{ROOT}/content/parallel/DL-0055.en.json'; W = '--write' in sys.argv
D = json.load(open(F)); O = D['orig']; G = D['groups']
T = json.load(open(f'{ROOT}/content/texts/DL-0055.json'))['body'].replace('\r\n', '\n')
ms = list(re.finditer(r'^===\s*(.*?)\s*===\s*$', T, flags=re.M)); P = {}
for i, m in enumerate(ms):
    e = ms[i + 1].start() if i + 1 < len(ms) else len(T)
    for j, s in enumerate([x for x in re.split(r'\n\s*\n', T[m.end():e].strip()) if x.strip()]): P[f'{i + 1}:{j}'] = s.strip()
KORD = {k: n for n, k in enumerate(P)}
def nz(s): return re.sub(r'\s+|\*\*|°°', '', unicodedata.normalize('NFC', s))
def norm_map(t):   # 빈칸·꾸밈 표시(** °°)를 뺀 글과 원래 글 자리
    z = []; mp = []; p = 0
    while p < len(t):
        if t.startswith('**', p) or t.startswith('°°', p): p += 2; continue
        if not t[p].isspace(): z.append(t[p]); mp.append(p)
        p += 1
    return ''.join(z), mp
def find(texts, head):   # texts: [(열쇠, 글)] — 첫머리의 (열쇠 차례, 자리)
    h = nz(head); hits = []
    for n, (k, t) in enumerate(texts):
        z, mp = norm_map(unicodedata.normalize('NFC', t))
        for m in re.finditer(re.escape(h), z): hits.append((n, mp[m.start()]))
    if len(hits) != 1: sys.exit(f'첫머리 "{head}" 가 {len(hits)}곳에 맞음')
    return hits[0]
def spans(texts, starts):   # 첫머리 자리들 → 조각 [[(열쇠, 시작, 끝)…] …] (글 차례대로 다음 첫머리까지)
    order = sorted(set(starts)); out = {}
    for i, (n, p) in enumerate(order):
        nn, np_ = order[i + 1] if i + 1 < len(order) else (len(texts) - 1, len(texts[-1][1]))
        if i + 1 == len(order): nn, np_ = len(texts) - 1, len(texts[-1][1])
        seg = []
        for x in range(n, nn + 1):
            a = p if x == n else 0; b = np_ if x == nn else len(texts[x][1])
            while b > a and texts[x][1][b - 1] in ' \n': b -= 1
            if b > a: seg.append([texts[x][0], a, b])
        out[(n, p)] = seg
    return out
spec = open(f'{ROOT}/tools/parallel/dl0055_cross.txt').read().split('\n')
blocks = []
for l in spec:
    if not l.strip() or l.startswith('# '): continue
    if l.startswith('@'):
        k, o = l[1:].split('|'); blocks.append({'ko': [x.strip() for x in k.split(',')], 'or': [int(x) for x in o.split(',')], 'gs': []})
    elif l.strip() == 'G': blocks[-1]['gs'].append([])
    else:
        a, b = l.split('\t'); blocks[-1]['gs'][-1].append((a.strip(), b.strip()))
done = 0
for bl in blocks:
    KT = [(k, P[k]) for k in bl['ko']]; OT = [(i, O[i]['t']) for i in bl['or']]
    ks = {}; os_ = {}
    for g in bl['gs']:
        for a, b in g:
            if a != '-': ks[a] = find(KT, a)
            if b != '-': os_[b] = find(OT, b)
    KS = spans(KT, list(ks.values())); OS = spans(OT, list(os_.values()))
    if '-v' in sys.argv: print(ks)
    new = []
    for g in bl['gs']:
        S = [{'ko': KS[ks[a]] if a != '-' else [], 'or': OS[os_[b]] if b != '-' else []} for a, b in g]
        kk = [r[0] for s in S for r in s['ko']]; oo = [r[0] for s in S for r in s['or']]
        new.append({'ko': list(dict.fromkeys(kk)), 'or': list(dict.fromkeys(oo)), 'ka': (P[kk[0]] if kk else '')[:24], 'pin': 1, 'cross': 1, 's': S})
    # 다 덮었는지: 한국어·원서 글이 조각으로 빠짐없이
    for side, TT, key in (('한국어', KT, 'ko'), ('원서', OT, 'or')):
        cov = {}
        for g in new:
            for s in g['s']:
                for r in s[key]: cov.setdefault(r[0], []).append((r[1], r[2]))
        for k, t in TT:
            got = ''.join(t[a:b] for a, b in sorted(cov.get(k, [])))
            if re.sub(r'\s', '', got) != re.sub(r'\s', '', t): sys.exit(f'{side} {k} 이 빠짐없이 덮이지 않음 {t[:40]!r} {sorted(cov.get(k, []))}')
    old = [g for g in G if (set(g['ko']) & set(bl['ko'])) or (set(g['or']) & set(bl['or']) and not g.get('toc'))]
    if old and all(g.get('cross') for g in old) and [g['s'] for g in old] == [g['s'] for g in new]: continue
    for g in old:
        if not (set(g['ko']) <= set(bl['ko']) and set(g['or']) <= set(bl['or'])): sys.exit(f"지우려는 묶음이 범위 밖 문단을 품음: {g['ko']} {g['or']}")
    pos = G.index(old[0]); G[:] = [g for g in G if g not in old]
    for g in new:   # 한국어 차례대로 넣음
        k0 = KORD[g['ko'][0]]
        i = next((n for n, x in enumerate(G) if x['ko'] and not x.get('toc') and KORD[x['ko'][0]] > k0), len(G))
        G.insert(i, g)
    done += 1
print('DL-0055 차례가 엇갈린 곳 다시 짝지음:', done, '' if W else '(미리 보기 — --write 로 저장)')
if W and done: json.dump(D, open(F, 'w'), ensure_ascii=False, separators=(',', ':'))
