"""문장 짝을 문장 단위로 다시 나누기 (운영자 요청 2026-12-17 — 미얀마어 화면 '문장마다'가 문단 보기와 다르지 않던 것)

짝 자료(content/parallel/<ID>.<말>.json)의 문장 짝(groups[].s[]) 가운데 원서 쪽·한국어 쪽 모두 문장이 둘 넘는 짝을
그 안에서만 다시 맞춰 잘게 나눈다 — 짝 바깥 경계·글자는 그대로, 글자 자리(시작·끝)만 새로 적는다.
  · 문장 나누기: 원서 ။ ? ! (미얀마어) / . ? ! … (그 밖), 한국어 . ? ! … — 뒤에 붙은 닫는 따옴표·괄호까지, 그다음 빈칸에서
  · 맞추기: LaBSE 뜻 벡터, 순서를 지키며 1:1·1:2·2:1·2:2·1:3·3:1·2:3·3:2·1:4·4:1 (건너뛰기 없음 — 모든 문장이 어느 짝엔가 듦)
    점수 = Σ(뜻 비슷함 − 기준), 기준(--base, 처음 값 0.30)보다 못한 짝으로 쪼개느니 묶어 둠
  · 확인: 나눈 짝들이 덮는 글자(빈칸 빼고)가 예전 짝과 같은지 짝마다 대조 — 다르면 멈춤
쓰기: PYTHONPATH=tools/parallel/onnx_st python3 tools/parallel/refine_sents.py DL-0010 my [--write] [--report 파일.tsv]
"""
import json, re, sys, argparse
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('id'); ap.add_argument('lang')
ap.add_argument('--write', action='store_true')
ap.add_argument('--base', type=float, default=0.30)
ap.add_argument('--report')
ap.add_argument('--only', action='store_true', help='나누지 않을 곳 목록만 지키고 이미 나눈 짝은 그대로 (다시 돌릴 때)')
A = ap.parse_args()

P = f'content/parallel/{A.id}.{A.lang}.json'
d = json.load(open(P))
T = json.load(open(f'content/texts/{A.id}.json'))

# 한국어 본문 → 쪽 순번(1부터)·문단 순번(0부터) — build.mjs 쪽 나눔·app.js paras 와 같게
body = T['body'].replace('\r\n', '\n')
ms_ = list(re.finditer(r'^===\s*(.*?)\s*===\s*$', body, flags=re.M))
pages = [body[m.end():(ms_[i+1].start() if i+1 < len(ms_) else len(body))].strip() for i, m in enumerate(ms_)] or [body.strip()]
def paras(t):
    out = []
    for s in re.split(r'\n\s*\n', t):
        s = '\n'.join(l.strip() for l in s.strip().split('\n'))
        if s: out.append(s)
    return out
_kc = {}
def ko(key):
    if key not in _kc:
        p, j = map(int, key.split(':'))
        ps = paras(pages[p - 1]) if 0 < p <= len(pages) else []
        _kc[key] = ps[j] if j < len(ps) else ''
    return _kc[key]
orig = d['orig']
# 나누지 않을 곳 (읽어 보니 쪼개면 어긋나는 짝) — tools/parallel/refine_skip_<ID>.<말>.tsv: 줄마다 그 짝 원서 글 첫머리(빈칸 빼고 앞 12자 이상)
import os
SKIP = []
_sf = f'tools/parallel/refine_skip_{A.id}.{A.lang}.tsv'
if os.path.exists(_sf):
    SKIP = [re.sub(r'\s+', '', l.split('\t')[0]) for l in open(_sf) if l.strip() and not l.startswith('#')]

END_MY = r'[။?!]' if A.lang == 'my' else r'[.?!…]'
END_KO = r'[.?!…]'
def cuts(t, a, e, end):
    """[a,e) 안을 문장으로 — (시작, 끝) 목록, 앞뒤 빈칸은 뺌"""
    out, s = [], a
    for m in re.finditer(end + r'+["”’\'」』)\]]*(?=\s)', t[a:e]):
        x = a + m.end()
        out.append((s, x)); s = x
    out.append((s, e))
    res = []
    for x, y in out:
        while x < y and t[x].isspace(): x += 1
        while y > x and t[y - 1].isspace(): y -= 1
        if x < y: res.append((x, y))
    return res
def units(spans, get, end):
    u = []
    for ref, a, e in spans:
        t = get(ref)
        for x, y in cuts(t, a, e, end): u.append((ref, x, y))
    return u

from sentence_transformers import SentenceTransformer
M = SentenceTransformer('sentence-transformers/LaBSE')
_ec = {}
def emb(texts):
    need = [t for t in set(texts) if t not in _ec]
    if need:
        for t, v in zip(need, M.encode(need)): _ec[t] = v
    return [_ec[t] for t in texts]

MOVES = [(1,1),(1,2),(2,1),(2,2),(1,3),(3,1),(2,3),(3,2),(1,4),(4,1)]
def join(us, get, i, j):
    return ' '.join(re.sub(r'\[\^[^\]]*\]', '', get(r)[a:b]) for r, a, b in us[i:j])

def align(mu, ku):
    gm = lambda r: orig[r]['t']
    n, m = len(mu), len(ku)
    cand = {}
    for i in range(n):
        for j in range(m):
            for di, dj in MOVES:
                if i + di <= n and j + dj <= m: cand[(i, j, di, dj)] = (join(mu, gm, i, i+di), join(ku, ko, j, j+dj))
    vs = emb([v for p in cand.values() for v in p])
    sims = {}
    for k, idx in zip(cand, range(len(cand))):
        a, b = vs[2*idx], vs[2*idx+1]; sims[k] = float(a @ b)
    NEG = -1e9
    best = [[NEG]*(m+1) for _ in range(n+1)]; back = {}
    best[0][0] = 0
    for i in range(n+1):
        for j in range(m+1):
            if best[i][j] == NEG: continue
            for di, dj in MOVES:
                if (i, j, di, dj) not in sims: continue
                s = sims[(i, j, di, dj)]
                sc = best[i][j] + (s - A.base) * max(di, dj) ** 0 - 0.02 * (di + dj - 2)
                if sc > best[i+di][j+dj]:
                    best[i+di][j+dj] = sc; back[(i+di, j+dj)] = (i, j, di, dj, s)
    if best[n][m] == NEG: return None
    segs, i, j = [], n, m
    while (i, j) != (0, 0):
        pi, pj, di, dj, s = back[(i, j)]; segs.append((pi, pj, di, dj, s)); i, j = pi, pj
    return segs[::-1]

def spans(us, get):
    """같은 문단에서 빈칸만 사이에 둔 조각은 이어서 [ref, a, e] 목록으로 (떨어진 조각은 따로 — 사이 글자를 삼키지 않게)"""
    out = []
    for r, a, b in us:
        if out and out[-1][0] == r and not get(r)[out[-1][2]:a].strip(): out[-1][2] = b
        else: out.append([r, a, b])
    return out

def nsp(s): return re.sub(r'\s+', '', s)
def covered(sp, get):
    return ''.join(nsp(get(r)[a:b]) for r, a, b in sp)

rep, nsplit, nnew = [], 0, 0
for g in d['groups']:
    if g.get('toc') or not g.get('s'): continue
    new_s = []
    for x in g['s']:
        mu = units(x.get('or') or [], lambda r: orig[r]['t'], END_MY)
        ku = units(x.get('ko') or [], ko, END_KO)
        if len(mu) < 2 or len(ku) < 2:
            new_s.append(x); continue
        head = re.sub(r'\s+', '', ''.join(orig[r]['t'][a:b] for r, a, b in mu))
        if any(head.startswith(k) for k in SKIP):
            new_s.append(x); continue
        segs = align(mu, ku)
        if not segs or len(segs) == 1:
            new_s.append(x); continue
        extra = {k: v for k, v in x.items() if k not in ('ko', 'or', 'sc')}
        parts = []
        for i, j, di, dj, s in segs:
            y = dict(extra)
            y['ko'] = spans(ku[j:j+dj], ko); y['or'] = spans(mu[i:i+di], lambda r: orig[r]['t']); y['sc'] = round(s, 3)
            parts.append(y)
        # 경계 지키기: 첫 조각은 예전 시작부터, 마지막 조각은 예전 끝까지(앞뒤 빈칸 포함) — 덮는 글자 대조
        before_o = covered(x.get('or') or [], lambda r: orig[r]['t']); after_o = ''.join(covered(p['or'], lambda r: orig[r]['t']) for p in parts)
        before_k = covered(x.get('ko') or [], ko); after_k = ''.join(covered(p['ko'], ko) for p in parts)
        if before_o != after_o or before_k != after_k:
            sys.exit(f'글자 대조가 맞지 않음: {g.get("ko")} {before_o[:40]} / {after_o[:40]}')
        nsplit += 1; nnew += len(parts) - 1
        for p in parts:
            rep.append((g['ko'][0] if g.get('ko') else '', p['sc'], join(mu, lambda r: orig[r]['t'], 0, 0) if False else ' '.join(orig[r]['t'][a:b] for r, a, b in p['or']), ' '.join(ko(r)[a:b] for r, a, b in p['ko'])))
        rep.append(('', '', '', ''))
        new_s.extend(parts)
    g['s'] = new_s

print(f'{A.id} {A.lang}: 나눈 짝 {nsplit} → 새로 생긴 줄 {nnew}')
if A.report:
    with open(A.report, 'w') as f:
        for r in rep: f.write('\t'.join(str(c).replace('\n', ' ') for c in r) + '\n')
if A.write:
    raw = open(P).read()
    ind = 1 if raw.startswith('{\n ') and not raw.startswith('{\n  ') else (2 if raw.startswith('{\n  ') else None)
    json.dump(d, open(P, 'w'), ensure_ascii=False, indent=ind, separators=None if ind else (',', ':'))
    print('적음:', P)
