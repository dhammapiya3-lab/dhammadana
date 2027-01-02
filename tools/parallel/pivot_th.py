#!/usr/bin/env python3
# DL-0040 『위빠싸나 성자 아짠 문』 태국어 원서 짝 — 영어 원서를 다리로 (2027-01-02 다시 만듦, 모델 없이 몇 초)
#   python3 tools/parallel/pivot_th.py
#   한국어 ↔ 영어 짝: content/parallel/DL-0040.en.json (검수한 것) + 영어 ↔ 태국어 짝: tools/parallel/dl0040_th_pairs.tsv
#   (처음부터 끝까지 읽고 정한 목록 — 짝을 고치려면 그 파일의 글자 범위를 고치고 다시 돌림) → content/parallel/DL-0040.th.json
#   태국어 글은 th_dl0040.py 가 뽑은 tools/out/parallel/DL-0040.th.paras.json (없으면 저장해 둔 dl0040_th_paras.json.gz 를 씀 — th_dl0040.py 를 고쳐 다시 뽑으면 gz 도 새로)
import gzip, json, os, re
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.normpath(os.path.join(H, '..', '..'))
EN = json.load(open(f'{R}/content/parallel/DL-0040.en.json')); EO = EN['orig']
_p = f'{R}/tools/out/parallel/DL-0040.th.paras.json'
TH = json.load(open(_p) if os.path.exists(_p) else gzip.open(f'{H}/dl0040_th_paras.json.gz', 'rt'))
def rg(s): return [(int(i), int(a), int(b)) for i, a, b in (re.match(r'(\d+):(\d+)-(\d+)$', x).groups() for x in s.split(','))]
PAIRS = []
for ln in open(f'{H}/dl0040_th_pairs.tsv'):
    if ln.startswith('#') or not ln.strip(): continue
    e, t, s, eh, th = ln.rstrip('\n').split('\t'); e, t = rg(e), rg(t)
    assert EO[e[0][0]]['t'][e[0][1]:e[0][2]].strip().startswith(eh.strip()), ('영어 글이 목록과 다름', ln)
    assert TH[t[0][0]]['t'][t[0][1]:t[0][2]].startswith(th.strip()), ('태국어 글이 목록과 다름', ln)
    PAIRS.append((e, t, float(s)))
def place(i, a):   # 글자 자리의 쪽
    pg, pdf = TH[i]['pg'], TH[i]['pdf']
    for o, g, d in TH[i].get('pb', []):
        if a >= o: pg, pdf = g, d
    return pg, pdf
def blank(i, a, b): return not TH[i]['t'][a:b].strip()
# 태국어가 이미 쓰인 자리 (겹치면 멈춤)
used = {}
for k, (e, t, s) in enumerate(PAIRS):
    for i, a, b in t:
        for x, y, q in used.get(i, []): assert b <= x or y <= a, ('태국어 겹침', PAIRS[k], PAIRS[q])
        used.setdefault(i, []).append((a, b, k))
eix = {}
for k, (e, t, s) in enumerate(PAIRS):
    for i, a, b in e: eix.setdefault(i, []).append((a, b, k))
taken = set(); G = []
for g in EN['groups']:
    if g.get('toc') or not g['ko']: continue
    rows = []
    for s in g['s']:
        ks = sorted({k for i, a, b in s['or'] for x, y, k in eix.get(i, []) if x < b and a < y} - {k for k in taken})
        rows.append([list(s['ko']), ks])
    # 한 태국어 덩이가 영어 여러 문장과 짝이면 그 한국어 줄들을 한 줄로
    i = 0
    while i < len(rows):
        j = max((q for q in range(i + 1, len(rows)) if set(rows[q][1]) & set(rows[i][1])), default=None)
        if j is None: i += 1; continue
        m = [sum((r[0] for r in rows[i:j + 1]), []), sorted({k for r in rows[i:j + 1] for k in r[1]})]
        rows[i:j + 1] = [m]
    ks = {k for r in rows for k in r[1]}; taken |= ks
    if ks: G.append({'ko': g['ko'], 'note': bool(g.get('note')), 'rows': [[ko, sorted((x for k in kk for x in PAIRS[k][1])), [PAIRS[k][2] for k in kk]] for ko, kk in rows]})
# 쓰이지 않은 태국어 글 — 바로 앞 태국어가 든 줄 다음에 원서만 있는 줄로 (제목은 묶음에 넣지 않음 → 화면이 차례 자리에 따로 보임)
own = {}
for gi, g in enumerate(G):
    for r in g['rows']:
        for i, a, b in r[1]: own.setdefault(i, []).append((a, b, gi))
first = min((i, a) for i in own for a, b, q in own[i]); last = max((i, b) for i in own for a, b, q in own[i])
cur = None; alone = []; nadd = 0
for i in range(first[0], last[0] + 1):
    p = TH[i]; c = sorted(own.get(i, [])); pos = 0
    if p['k'] in ('toc', 'sep'): continue
    def gap(a, b):
        global nadd
        t = p['t']
        while a < b and t[a] == ' ': a += 1
        while b > a and t[b - 1] == ' ': b -= 1
        if a >= b: return
        if p['k'] == 'h': alone.append((i, a, b)); return
        g = G[cur]; at = max((q for q, r in enumerate(g['rows']) if r[1] and r[1][0] < (i, a)), key=lambda q: max(x for x in g['rows'][q][1] if x < (i, a)), default=-1)
        g['rows'].insert(at + 1, [[], [(i, a, b)], []]); nadd += 1
    for a, b, gi in c:
        gap(pos, a); pos = b; cur = gi
    gap(pos, len(p['t']))
# 묶음마다 이어진 글을 한 조각으로 → 원서 차례대로 번호
pcs = []
for gi, g in enumerate(G):
    m = []
    for i, a, b in sorted(x for r in g['rows'] for x in r[1]):
        if m and m[-1][0] == i and blank(i, m[-1][2], a): m[-1][2] = b
        else: m.append([i, a, b])
    pcs += [(i, a, b, gi) for i, a, b in m]
pcs += [(i, a, b, None) for i, a, b in alone]; pcs.sort()
orig = []; no = {}
for n, (i, a, b, gi) in enumerate(pcs):
    pg, pdf = place(i, a); orig.append({'pg': pg, 'pdf': pdf, 'k': TH[i]['k'], 't': TH[i]['t'][a:b]}); no.setdefault(gi, []).append((i, a, b, n))
def at(gi, i, a, b): return next([n, a - x, b - x] for j, x, y, n in no[gi] if j == i and x <= a and b <= y)
groups = []
for gi, g in enumerate(G):
    o = {'ko': g['ko'], 'or': [n for *_, n in no[gi]], 's': []}
    for ko, ts, sc in g['rows']:
        m = []
        for i, a, b in ts:
            n, x, y = at(gi, i, a, b)
            if m and m[-1][0] == n and not orig[n]['t'][m[-1][2]:x].strip(): m[-1][2] = y
            else: m.append([n, x, y])
        r = {'ko': ko, 'or': m}
        if sc and ko: r['sc'] = round(sum(sc) / len(sc), 3)
        if ko or m: o['s'].append(r)
    if g['note']: o['note'] = f"원서와 순서가 다릅니다 — 원서 {orig[o['or'][0]]['pg']}쪽에 있는 글입니다."
    groups.append(o)
res = {'book': 'DL-0040', 'lang': 'th', 'title': 'ประวัติท่านพระอาจารย์มั่น ภูริทัตตเถระ', 'by': 'ท่านอาจารย์พระมหาบัว ญาณสัมปันโน', 'source': 'ประวัติท่านพระอาจารย์มั่น ภูริทัตตเถระ (PDF 287쪽)',
       'made': '2027-01-02', 'method': '영어 원서를 다리로 — 영어 ↔ 태국어 짝을 처음부터 끝까지 읽고 정함 (tools/parallel/dl0040_th_pairs.tsv)', 'orig': orig, 'groups': groups}
json.dump(res, open(f'{R}/content/parallel/DL-0040.th.json', 'w'), ensure_ascii=False, separators=(',', ':'))
# 확인: 첫 짝부터 마지막 짝까지 태국어 글자가 한 번씩, 차례대로
z = lambda s: re.sub(r'\s', '', s)
A = z(''.join(p['t'] for i, p in enumerate(TH) if first[0] <= i <= last[0] and p['k'] not in ('toc', 'sep'))); B = z(''.join(o['t'] for o in orig))
cov = [z(''.join(orig[i]['t'][a:b] for s in g['s'] for i, a, b in s['or'])) for g in groups]; whole = [z(''.join(orig[i]['t'] for i in g['or'])) for g in groups]
print('묶음', len(groups), '원서 조각', len(orig), '짝', len(PAIRS), '쓴 짝', len(taken), '원서만 있는 줄', nadd, '따로 둔 제목', len(alone))
print('태국어 글자', len(A), '차례대로 같음' if A == B else '다름!', '· 문장 짝이 덮지 않은 묶음', sum(sorted(x) != sorted(y) for x, y in zip(cov, whole)), '· 한국어 짝 줄', sum(1 for g in groups for s in g['s'] if s['ko'] and s['or']))
assert A == B
