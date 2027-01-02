#!/usr/bin/env python3
"""DL-0092 미얀마어 원서 대조 — 손으로 정한 짝(hand_DL-0092.my.tsv)으로 짝 자료의 묶음·문장 짝을 다시 만든다.
   자동 짝짓기(LaBSE)는 게송·낱말 풀이(닛사야)·목록에서 어긋나서, 한국어 1,451·미얀마어 1,644 문장(줄)을 모두 읽고 정했다.
   글자는 바꾸지 않고 자리만. --units 는 번호 붙은 글 목록, --table 은 지금 짝 표를 tools/out/parallel/DL-0092.my.hand.txt 로."""
import json, re, sys
R = __file__.rsplit('/tools/', 1)[0] if '/tools/' in __file__ else '.'
F = R + '/content/parallel/DL-0092.my.json'
d = json.load(open(F)); E = d['orig']
pt = re.split(r'^===([^\n]*)===\s*$', json.load(open(R + '/content/texts/DL-0092.json'))['body'], flags=re.M); KP = []
for i in range(1, len(pt), 2):
    for j, p in enumerate([p.strip() for p in re.split(r'\n\s*\n', pt[i + 1]) if p.strip()]): KP.append((f'{(i+1)//2}:{j}', p))
def spl(t, rx):
    out = []; a = 0
    for m in re.finditer(rx, t):
        z = m.end()
        if t[a:z].strip(): out.append((a, z)); a = z
    if t[a:].strip(): out.append((a, len(t)))
    res = []
    for a, z in out:
        while t[a].isspace(): a += 1
        while t[z - 1].isspace(): z -= 1
        res.append((a, z))
    return res
KU = [(k, a, z) for k, p in KP if 146 <= int(k.split(':')[0]) <= 228 and not p.startswith('![') for a, z in spl(p, r'(?:[.?!…]+(?:\[\^\d+\])?[”’)』」]*(?=\s)|\n)')]
MU = [(o, a, z) for o, p in enumerate(E) for a, z in spl(p['t'], r'(?:(?:တယ်|ဖူး|ဘူး|တာ|ပြီ|မယ်|လား|တုန်း|လဲ)၊|[။?]+[”’)]*(?=\s|$)|\n|။(?=\S))')]
KT = dict(KP)
if (len(KU), len(MU)) != (1451, 1644): sys.exit(f'문장 수가 바뀌었습니다: {len(KU)}, {len(MU)} (1451, 1644 이어야 함) — 본문이나 원서 글이 바뀌었으면 손 짝 번호를 다시 맞추세요')
kt = lambda i: KT[KU[i][0]][KU[i][1]:KU[i][2]]
mt = lambda i: E[MU[i][0]]['t'][MU[i][1]:MU[i][2]]
if '--units' in sys.argv:
    for i in range(len(KU)): print(f'K{i}\t{KU[i][0]}\t' + kt(i).replace('\n', ' / '))
    for i in range(len(MU)): print(f'M{i}\t{MU[i][0]}\t' + mt(i).replace('\n', ' / '))
    sys.exit()
def rng(s):
    out = []
    for q in s.split(','):
        if q: a, *z = q.split('-'); out += range(int(a), int(z[0] if z else a) + 1)
    return out
P = []
for l in open(R + '/tools/parallel/hand_DL-0092.my.tsv'):
    if l.startswith('#') or not l.strip(): continue
    k, m = l.strip().split('='); P.append((rng(k), rng(m)))
ks = [x for k, m in P for x in k]; ms = [x for k, m in P for x in m]
assert len(ks) == len(set(ks)) == len(KU) and len(ms) == len(set(ms)), '번호가 빠졌거나 겹칩니다'
foot = {k for k, p in KT.items() if p.startswith('[^')}
# 묶음: 짝으로 이어진 한국어 문단·원서 문단
par = {}
def fd(x):
    par.setdefault(x, x)
    while par[x] != x: x = par[x]
    return x
def un(a, b): par[fd(a)] = fd(b)
for k, m in P:
    a = [('k', KU[x][0]) for x in k] + [('m', MU[x][0]) for x in m]
    for b in a[1:]: un(a[0], b)
    for b in a: fd(b)
KO = [k for k, p in KP if 146 <= int(k.split(':')[0]) <= 228 and not p.startswith('![') and k not in foot]
for _ in range(9):   # 한 묶음 사이에 낀 한국어 문단도 그 묶음에
    seen = {}
    for i, k in enumerate(KO): seen.setdefault(fd(('k', k)), []).append(i)
    for r, v in seen.items():
        for i in range(v[0], v[-1]): un(('k', KO[i]), ('k', KO[v[-1]]))
comp = {}
for k in KO: comp.setdefault(fd(('k', k)), [[], []])[0].append(k)
for o in range(len(E)):
    if ('m', o) in par: comp.setdefault(fd(('m', o)), [[], []])[1].append(o)
own = {o for c in comp.values() for o in c[1]}
pos = {k: i for i, k in enumerate(KO)}
def spans(us, U):
    out = []
    for x in us:
        k, a, z = U[x]
        if out and out[-1][0] == k: out[-1][2] = z
        else: out.append([k, a, z])
    return out
def pg(o): return f"{E[o]['pg']}쪽" + (f"(PDF {E[o]['pdf']}쪽)" if E[o].get('pdf') else '')
G = []; top = -1
for ko, om in sorted(comp.values(), key=lambda c: pos[c[0][0]]):
    assert ko == KO[pos[ko[0]]:pos[ko[-1]] + 1], ('한국어 문단이 끊김', ko)
    if om: om = [o for o in range(om[0], om[-1] + 1) if o in om or o not in own]
    g = {'ko': ko, 'or': om, 'ka': KT[ko[0]][:30]}; kset = set(ko); rows = []
    for k, m in P:
        k = [x for x in k if KU[x][0] in kset]
        if k: rows.append({'ko': spans(k, KU), 'or': spans(m, MU), '_m': m})
    have = {x for r in rows for x in r['_m']}
    rest = [x for x in range(len(MU)) if MU[x][0] in om and x not in have]
    runs = []
    for x in rest:
        if runs and runs[-1][-1] == x - 1 and MU[x][0] == MU[runs[-1][-1]][0]: runs[-1].append(x)
        else: runs.append([x])
    for r in runs:   # 원서에만 있는 줄: 바로 앞 원서 글 다음에
        n = max([i for i, q in enumerate(rows) if q['_m'] and q['_m'][-1] < r[0]], default=None)
        if n is None: n = next((i for i, q in enumerate(rows) if q['_m']), 0) - 1
        rows.insert(n + 1, {'ko': [], 'or': spans(r, MU), '_m': r})
    for r in rows: del r['_m']
    g['s'] = rows
    if om:
        if om[0] < top: g['note'] = f'원서와 순서가 다릅니다 — 원서 {pg(om[0])}에 있는 글입니다.'
        top = max(top, om[-1])
    G.append(g)
import hashlib, os, numpy as np
_C = R + '/tools/out/parallel/DL-0092.my.emb.json'; cache = json.load(open(_C)) if os.path.exists(_C) else {}   # 글마다 뜻 벡터를 적어 두어 다시 돌릴 때 빠름
def enc(xs):
    h = [hashlib.md5(x.encode()).hexdigest() for x in xs]; new = [i for i, q in enumerate(h) if q not in cache]
    if new:
        from sentence_transformers import SentenceTransformer
        v = SentenceTransformer('sentence-transformers/LaBSE').encode([xs[i] for i in new], batch_size=32, normalize_embeddings=True, show_progress_bar=False)
        for i, w in zip(new, v): cache[h[i]] = [round(float(z), 4) for z in w]
        json.dump(cache, open(_C, 'w'))
    return np.array([cache[q] for q in h])
R2 = [r for g in G for r in g['s'] if r['ko'] and r['or']]
a = enc([' '.join(re.sub(r'[*_#]+|\[\^\d+\]', '', KT[k][x:z]) for k, x, z in r['ko']) for r in R2]); b = enc([' '.join(E[o]['t'][x:z] for o, x, z in r['or']) for r in R2])
for r, x, y in zip(R2, a, b): r['sc'] = round(float((x * y).sum()), 2)
d['groups'] = G
d['method'] = '모든 문장을 읽고 손으로 정한 짝(hand_DL-0092.my.tsv), sc 는 LaBSE 문장 뜻 비교'
json.dump(d, open(F, 'w'), ensure_ascii=False, separators=(',', ':'))
print('묶음', len(G), '문장 짝', len(R2), '평균', round(sum(r['sc'] for r in R2) / len(R2), 3), '원서만 줄', sum(not r['ko'] for g in G for r in g['s']), '순서 메모', [(g['ka'][:12], g['note']) for g in G if g.get('note')])
# 글자 덮기 검사
def chk(side, text, groups):
    for g in groups:
        cov = {k: [0] * len(text(k)) for k in g[side]}
        for r in g['s']:
            for k, x, z in r[side]:
                for i in range(x, z): cov[k][i] += 1
        for k, c in cov.items():
            bad = [i for i, n in enumerate(c) if (n != 1 and not text(k)[i].isspace()) or n > 1]
            if bad: print('덮기 어긋남', side, k, bad[:5])
chk('ko', lambda k: KT[k], G); chk('or', lambda o: E[o]['t'], G)
