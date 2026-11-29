#!/usr/bin/env python3
"""DL-0046 용어집 줄 짝 — 한국어 용어집 문단(낱말 하나) ↔ 원서 용어집 줄을 로마자 낱말로 순서대로 맞춰 --pin·--seg 줄을 냄
   (run_dl0046.sh 가 부름; 원서 문단 번호를 쓰므로 원서 글을 다시 뽑으면 늘 다시 돌림)"""
import json, re, sys, unicodedata, difflib
R = __import__('os').path.dirname(__file__) + '/../../'
P = json.load(open(R + 'tools/out/parallel/DL-0046.en.paras.json'))
b = json.load(open(R + 'content/texts/DL-0046.json'))['body']
ms = list(re.finditer(r'^===\s*(.*?)\s*===\s*$', b, flags=re.M))
K = []
for i, m in enumerate(ms):
    if not 286 <= i + 1 <= 301: continue
    e = ms[i + 1].start() if i + 1 < len(ms) else len(b)
    for s_, x in enumerate([x for x in re.split(r'\n\s*\n', b[m.end():e].strip()) if x.strip()]):
        if x.startswith(('##', '[^')): continue
        K.append((f'{i + 1}:{s_}', x))
E = [(i, p['t']) for i, p in enumerate(P) if p.get('pdf', 0) >= 161 and p['k'] == 'p']
def sk(t):
    t = re.sub(r'^[\s―\-–(]*(\d+[.)]|\(\w\)|\w\))?\s*', '', t)
    t = unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z]', '', t.split(' - ')[0].split('.')[0])[:14]
def num(t):
    m = re.match(r'^\s*(\d+)\s?\.', t); return int(m.group(1)) if m else None
n, m_ = len(K), len(E)
import numpy as np
G = np.zeros((n + 1, m_ + 1)); B = {}
for i in range(n + 1):
    for j in range(m_ + 1):
        if not i and not j: continue
        c = []
        if i and j:
            a, z = sk(K[i - 1][1]), sk(E[j - 1][1])
            r = difflib.SequenceMatcher(None, a, z).ratio() if a and z else 0
            ka, ea = num(K[i - 1][1]), num(E[j - 1][1])
            if ka is not None and ea is not None: r = 1.2 if ea == (ka + 1 if ka >= 35 else ka) else -1
            c.append((G[i - 1, j - 1] + r - .45, 'd'))
        if i: c.append((G[i - 1, j], 'u'))
        if j: c.append((G[i, j - 1], 'l'))
        G[i, j], B[(i, j)] = max(c)
i, j = n, m_; out = []
while i or j:
    d = B[(i, j)]
    if d == 'd': out.append((K[i - 1][0], E[j - 1][0])); i -= 1; j -= 1
    elif d == 'u': i -= 1
    else: j -= 1
out.reverse()
# 원서는 한 줄에 여러 낱말을 쉼표로 늘어놓은 곳이 있음(Cakkhayatana (eye base), Sotayatana …) — 짝 없는 한국어 낱말은 그 낱말이 든 앞뒤 원서 줄에 함께
def flat(t): return re.sub(r'[^a-z]', '', unicodedata.normalize('NFD', t).encode('ascii', 'ignore').decode().lower())
got = dict(out); keys = [k for k, _ in K]; grp = {}
for k, e in out: grp.setdefault(e, []).append(k)
prev = None
for idx, (k, t) in enumerate(K):
    if k in got: prev = got[k]; continue
    nxt = next((got[x] for x in keys[idx + 1:] if x in got), None)
    a = sk(t)
    if len(a) < 4: continue
    cand = [e for e in (prev, nxt) if e is not None and a[:min(len(a), 8)] in flat(P[e]['t'])]
    if cand: grp[cand[0]].append(k); got[k] = cand[0]
# 앞뒤 짝이 같은 원서 줄이면 사이의 한국어 낱말도 그 줄에
for idx, (k, t) in enumerate(K):
    if k in got: continue
    pv = next((got[x] for x in reversed(keys[:idx]) if x in got), None); nx = next((got[x] for x in keys[idx + 1:] if x in got), None)
    if pv is not None and pv == nx: grp[pv].append(k); got[k] = pv
# 손으로 정한 곳 (쪽 그림·원서 줄과 대조): 한국어 열쇠들 → 원서 줄 문단(첫머리 글로 찾음, 여럿은 +)
def oi(h): return next(i for i, p in enumerate(P) if p.get('pdf', 0) >= 161 and p['t'].startswith(h))
HAND = [('287:3+287:4', ['Dukkha - Unpleasurable']), ('296:6+296:7', ['Phala Samma']), ('288:7+288:8', ['2.(a)']), ('288:9+288:10+288:11+288:12+288:13+288:14+288:15', ['Cakkhayatana']),
        ('288:16', ['(b) External']), ('289:8', ['81 Lokiya']), ('289:13+290:0+290:1+290:2', ['Kamisa']),
        ('291:0', ['7. Silabbat', 'Attachment to wrong precepts']), ('291:1', ['8. Attavad', 'Attachment to the theory']),
        ('292:8+292:9+292:10+292:11+292:12+292:13+292:14+292:15+292:16+293:0', ['Kamaraga Samyojana'])]
hand = {}
for ks, hs in HAND:
    for k in ks.split('+'): got.pop(k, None)
    for e in grp: grp[e] = [k for k in grp[e] if k not in ks.split('+')]
    hand[ks] = '+'.join(str(oi(h)) for h in hs)
for ks, es in hand.items(): print(f'{ks}={es}')
for e in sorted(grp, key=lambda e: e):
    if not grp[e]: continue
    ks = sorted(grp[e], key=keys.index)
    print('+'.join(ks) + f'={e}')
print(f'용어집 줄 짝 {len(out)} / 한국어 {n} 원서 {m_}', file=sys.stderr)
