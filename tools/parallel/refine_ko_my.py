#!/usr/bin/env python3
"""영어를 다리로 만든 미얀마어 짝(pivot_my.py)을 한국어 ↔ 미얀마어 뜻 비교로 묶음 안에서 다시 나눔 (2026-12-06 DL-0055)

    python3 tools/parallel/refine_ko_my.py <책 ID> [--write] [--base .25] [--keep .04]

pivot 은 영어 짝의 경계를 그대로 옮겨서, 한국어판이 영어판을 줄이거나 문장을 합친 곳에서 미얀마어 문장이 한 줄씩 밀린 곳이 생김
(내용 검수 때 이웃 줄의 미얀마어가 더 맞는 곳 240). 묶음(같은 한국어 문단들)은 그대로 두고, 그 안 미얀마어 문장을
글 차례대로 한국어 줄에 다시 나눈다 — 차례는 지키고(앞 줄로 거꾸로 가지 않음), 어느 줄과도 닮지 않은 문장은 '원서만 있는 줄'.
점수: 문장마다 LaBSE(한국어 줄, 미얀마어 문장) − base, 원래 줄 그대로면 + keep. 원서 글·한국어 글은 바꾸지 않음(짝 자리만).
그 뒤 늘 repair.py → fix_heads.py → mark_verse.py 를 다시 돌린다 (run_dl0055.sh).
"""
import json, os, sys, pickle, re, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import argparse
ap = argparse.ArgumentParser(); ap.add_argument('book'); ap.add_argument('--write', action='store_true')
ap.add_argument('--base', type=float, default=.25); ap.add_argument('--keep', type=float, default=.04)
A = ap.parse_args()
import importlib.util as iu
sp = iu.spec_from_file_location('toc', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'toc.py')); tm = iu.module_from_spec(sp); sp.loader.exec_module(tm)
KT = json.load(open(f'{ROOT}/content/texts/{A.book}.json'))['body']
KOT = {f'{n}:{k}': p for n, pg in enumerate(tm._pages(KT), 1) for k, p in enumerate(tm._paras(pg))}
path = f'{ROOT}/content/parallel/{A.book}.my.json'
d = json.load(open(path)); O = d['orig']
def kt(s): return ' '.join(KOT[k][a:b] for k, a, b in s['ko'])
def mt(u): o, a, b = u; return O[o]['t'][a:b]
texts = set()
for g in d['groups']:
    if g.get('toc') or g.get('pin'): continue
    for s in g['s']:
        if s['ko']: texts.add(kt(s))
        for u in s['or']: texts.add(mt(u))
cp = f'{ROOT}/tools/out/parallel/{A.book}.komy.emb.pkl'
C = pickle.load(open(cp, 'rb')) if os.path.exists(cp) else {}
need = [x for x in texts if x not in C]
if need:
    from sentence_transformers import SentenceTransformer
    m = SentenceTransformer('sentence-transformers/LaBSE')
    for x, v in zip(need, m.encode(need, batch_size=64, normalize_embeddings=True)): C[x] = v
    os.makedirs(os.path.dirname(cp), exist_ok=True); pickle.dump(C, open(cp, 'wb'))
NEG = -1e9; moved = 0; touched = 0
for gi, g in enumerate(d['groups']):
    if g.get('toc') or g.get('pin'): continue
    rows = g['s']
    lines = [r for r in rows if r['ko']]
    if not lines: continue
    units = []   # (o, a, b, 원래 줄 번호 또는 -1)
    for r in rows:
        li = next((k for k, x in enumerate(lines) if x is r), -1)
        for u in r['or']: units.append((u[0], u[1], u[2], li))
    units.sort(key=lambda x: (x[0], x[1]))
    if not units: continue
    hk = [bool(re.match(r'(## |\^\^ )', KOT[r['ko'][0][0]])) for r in lines]
    KE = np.array([C[kt(r)] for r in lines]); ME = np.array([C[mt(u[:3])] for u in units])
    S = ME @ KE.T   # 문장 × 줄
    nU, nL = len(units), len(lines)
    # DP: 문장 j 까지, 마지막으로 쓴 줄 i — 문장은 줄 i(≥ 앞 줄) 또는 원서만(−1)
    V = np.full((nU + 1, nL), NEG); B = np.zeros((nU + 1, nL, 2), int); V[0, :] = 0.0
    for j in range(nU):
        isH = O[units[j][0]]['k'] == 'h'
        for i in range(nL):
            if V[j, i] <= NEG / 2: continue
            # 원서만 있는 줄로
            v = V[j, i] + (A.keep if units[j][3] == -1 else 0)
            if v > V[j + 1, i]: V[j + 1, i] = v; B[j + 1, i] = (i, -1)
            for i2 in range(i, nL):
                if isH != hk[i2]: continue   # 제목은 제목 줄에만
                v = V[j, i] + S[j, i2] - A.base + (A.keep if units[j][3] == i2 else 0)
                if v > V[j + 1, i2]: V[j + 1, i2] = v; B[j + 1, i2] = (i, i2)
    i = int(np.argmax(V[nU])); asg = [None] * nU
    for j in range(nU, 0, -1):
        pi, a = B[j, i]; asg[j - 1] = int(a); i = int(pi)
    if [u[3] for u in units] == asg: continue
    touched += 1; moved += sum(1 for u, a in zip(units, asg) if u[3] != a)
    # 새 줄: 한국어 줄은 차례대로, 원서만 있는 문장은 글 차례 자리에
    new = []; li_done = -1
    def put_line(k):
        new.append({'ko': lines[k]['ko'], 'or': [list(u[:3]) for u, a in zip(units, asg) if a == k]})
    for u, a in zip(units, asg):
        if a == -1:
            new.append({'ko': [], 'or': [list(u[:3])]})
        else:
            while li_done < a: li_done += 1; put_line(li_done)
    while li_done < nL - 1: li_done += 1; put_line(li_done)
    for r in new:
        if r['ko'] and r['or']:
            r['sc'] = round(float(np.mean([S[next(j for j, u in enumerate(units) if list(u[:3]) == x), next(k for k, l in enumerate(lines) if l['ko'] == r['ko'])] for x in r['or']])), 3)
    # 원서만 있는 줄이 이어지면 한 줄로
    g['s'] = new
print(A.book, 'my: 다시 나눈 묶음', touched, '옮긴 미얀마어 문장', moved, '' if A.write else '(미리 보기 — --write 로 저장)')
if A.write: json.dump(d, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
