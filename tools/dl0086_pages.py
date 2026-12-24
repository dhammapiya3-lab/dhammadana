#!/usr/bin/env python3
"""DL-0086 『위빳싸나 수행방법 • 수행보고 방법 길라잡이』 — 쪽 구분을 종이책대로 (운영자 요청, 2026-12-24).
  python3 tools/dl0086_pages.py --book [--write]   화면용 PDF 쪽(A4 1~53쪽) 본문 → 종이책 쪽(3~94쪽)
  python3 tools/dl0086_pages.py --a4   [--write]   종이책 쪽 본문 → A4 쪽 (교정 도구·원서 대조 다시 짝짓기·최종 교정 목록 도구는 A4 쪽 기준)
글자는 하나도 바꾸지 않고 쪽 표시와, 쪽을 넘는 문단의 나눔만 바꾼다. 읽기 목차(toc)와 원서 대조 짝(content/parallel)의 자리도 함께 옮긴다.
쪽 경계는 tools/dl0086_pages.json — 운영자가 준 종이책 조판 한글 파일('위빠싸나수행방법_내용-완본.hwp')의 줄 배치 정보(쪽마다 줄 높이가 0 으로
돌아가는 자리)에서 옮김. 한글 파일 n번째 장 = 책 n+1쪽(책 정보의 차례 32곳과 모두 같음 — 첫 줄 '1쪽'만 본문 없는 제목 장). 한글 파일은 저장소에 두지 않음.
  book: [책 쪽, 문단 순번(책 전체), 그 쪽 첫머리 글, 문단 안 자리]   a4: A4 쪽마다 첫 문단 순번
쪽을 넘어간 낱말은 앞 쪽에 붙인다(지침). 본문이 고쳐져 첫머리 글을 못 찾으면 멈춤 — json 의 그 줄을 새 글로 고친다."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F, G, C = (os.path.join(R, x) for x in ('content/texts/DL-0086.json', 'content/parallel/DL-0086.my.json', 'tools/dl0086_pages.json'))
to = 'book' if '--book' in sys.argv else 'a4' if '--a4' in sys.argv else sys.exit(__doc__)
J, M = json.load(open(F)), json.load(open(C))
letters = lambda s: re.sub(r'\s', '', re.sub(r'^=== .* ===$', '', s, flags=re.M))
PRE = re.compile(r'^(## |\^\^ |:: |>> |\+\+ |\|\| )')


def plain(s): return re.sub(r'\*\*|==|°°', '', re.sub(r'^(## |\^\^ |:: |>> |\+\+ |\|\| |%% )', '', s, flags=re.M))


def read(body):
    x = re.split(r'^=== (\d+)쪽 ===\n', body, flags=re.M)
    return [(int(a), [p.strip() for p in re.split(r'\n\s*\n', b) if p.strip()]) for a, b in zip(x[1::2], x[2::2])]


old = read(J['body'])
now = 'book' if old[-1][0] > 60 else 'a4'
if now == to: print(f'이미 {to} 쪽입니다'); sys.exit()

# 1) 지금 쪽 → 문단 전체(FULL)와 지금 열쇠 → (문단, 시작 자리)
cont = {b[0]: b[3] for b in M['book'] if b[3]}      # 문단 가운데서 시작하는 책 쪽
FULL, A = [], {}
for n, (lab, ps) in enumerate(old, 1):
    for s, p in enumerate(ps):
        if now == 'book' and s == 0 and lab in cont:
            FULL[-1] += ('\n' if lab in M['line'] else ' ') + p
            A[f'{n}:{s}'] = (len(FULL) - 1, len(FULL[-1]) - len(p))
        else:
            FULL.append(p); A[f'{n}:{s}'] = (len(FULL) - 1, 0)

# 2) 새 쪽
starts = []       # (쪽, 문단, 자리)
if to == 'a4': starts = [(i + 1, k, 0) for i, k in enumerate(M['a4'])]
else:
    for lab, k, head, at in M['book']:
        if at == 0:
            if not FULL[k].startswith(head): sys.exit(f'{lab}쪽 첫머리를 못 찾음: {head}')
            j = 0
        else:
            c = [m.start() for m in re.finditer(re.escape(head), FULL[k])]
            if not c: sys.exit(f'{lab}쪽 첫머리를 못 찾음: {head}')
            j = min(c, key=lambda x: abs(x - at))
        starts.append((lab, k, j))
new, PIECE = [], []       # PIECE: (문단, 시작, 끝, 열쇠)
for i, (lab, k, j) in enumerate(starts):
    k2, j2 = starts[i + 1][1:] if i + 1 < len(starts) else (len(FULL), 0)
    ps = []
    for q in range(k, k2 + (1 if j2 else 0)):
        a, b = (j if q == k else 0), (j2 if q == k2 else len(FULL[q]))
        t = FULL[q][a:b].rstrip()
        assert t and t.count('**') % 2 == 0, (lab, t)
        PIECE.append((q, a, a + len(t), f'{i + 1}:{len(ps)}')); ps.append(t)
    new.append((lab, ps))
KEY = {p[3]: p for p in PIECE}
body = ''.join(f'=== {lab}쪽 ===\n\n' + ''.join(p + '\n\n' for p in ps) for lab, ps in new).rstrip() + '\n'
assert letters(body) == letters(J['body']), '글자가 달라짐'

# 3) 읽기 목차
it = iter([(p, FULL[p[0]]) for p in PIECE if p[1] == 0 and re.match(r'(## |\^\^ )', FULL[p[0]])])
for e in J['toc']:
    p, t = next(it)
    assert plain(t) == e['title'] and t.startswith('## ') == e['sub'], (t, e)
    n, s = map(int, p[3].split(':'))
    e['page'] = n; e.pop('at', None)
    if s: e['at'] = plain(t)[:20].strip()
assert next(it, None) is None
J['body'] = body
J.pop('cont', None)      # 쪽 끝에서 나뉜 문단 — 미얀마어 화면(쪽 표시 없음)이 한 문단으로 이어 보임 (tools/my_site.mjs)
if to == 'book': J['cont'] = {str(i + 1): '\n' if lab in M['line'] else ' ' for i, (lab, _, j) in enumerate(starts) if j}

# 4) 원서 대조 짝 — 자리만 옮김
D = json.load(open(G))
OLDP = {f'{n}:{s}': p for n, (_, ps) in enumerate(old, 1) for s, p in enumerate(ps)}


def move(refs):
    rng = []
    for key, a, b in refs:
        k, o = A[key]; a, b = a + o, b + o
        if rng and rng[-1][0] == k and rng[-1][2] <= a and not FULL[k][rng[-1][2]:a].strip() and any(o == x[1] and x[0] == k for x in SPLIT): rng[-1][2] = b
        else: rng.append([k, a, b])
    out = []
    for k, a, b in rng:
        for q, x, y, key in PIECE:
            if q == k and max(a, x) < min(b, y): out.append([key, max(a, x) - x, min(b, y) - x])
    return out


SPLIT = [v for v in A.values() if v[1]]
used = lambda r: ''.join(re.sub(r'\s', '', FULL[k][a:b]) for k, a, b in r)
for g in D['groups']:
    if not g.get('ko'): continue
    was = plain(OLDP[g['ko'][0]])[:24]
    ks = []
    for key in g['ko']:
        k = A[key][0]
        whole = [p[3] for p in PIECE if p[0] == k]
        parts = [v for v in A if A[v][0] == k]
        assert all(v in g['ko'] for v in parts), key       # 한 문단 조각은 늘 같은 묶음
        ks += [w for w in whole if w not in ks]
    for s in g.get('s', []):
        if s.get('ko'):
            bef = used([(A[r[0]][0], A[r[0]][1] + r[1], A[r[0]][1] + r[2]) for r in s['ko']])
            s['ko'] = move(s['ko'])
            assert bef == used([(KEY[r[0]][0], KEY[r[0]][1] + r[1], KEY[r[0]][1] + r[2]) for r in s['ko']])
    g['ko'] = ks
    if g.get('ka') == was: g['ka'] = plain(FULL[KEY[ks[0]][0]][KEY[ks[0]][1]:KEY[ks[0]][2]])[:24]
print(f'{now} {len(old)}쪽 → {to} {len(new)}쪽 · 문단 {len(FULL)} · 문단 가운데서 시작하는 쪽 {sum(1 for s in starts if s[2])} · 글자 {len(letters(body))} 같음')
if '--write' in sys.argv:
    json.dump(J, open(F, 'w'), ensure_ascii=False, indent=1)
    json.dump(D, open(G, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('적용함')
