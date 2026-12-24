#!/usr/bin/env python3
"""원서 대조 짝 자료의 한국어 글자 자리 옮기기 (2026-11-18).
한국어 본문에서 문단 안의 글자 몇 개(빈칸·줄 끝 하이픈 등)만 고쳐 쪽·문단 열쇠는 그대로일 때,
짝짓기를 처음부터 다시 돌리지 않고 content/parallel/<ID>.*.json 의 한국어 자리 [열쇠, 시작, 끝] 와 ka 만 새 글에 맞춤.
  python3 tools/parallel/shift.py <ID> <고치기 전 본문 JSON>   (고친 뒤 본문은 content/texts/<ID>.json)
같은 쪽에서 끊긴 문단을 이은 때(fix_breaks.py join — 2026-12-24)는 문단 열쇠도 새 번호로 옮김.
그 밖에 문단 수가 달라졌으면 멈춤 — 그때는 run_<id>.sh 로 다시 짝지음."""
import json, re, sys, os, glob, difflib
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
bk, oldp = sys.argv[1], sys.argv[2]

def paras(t): return ['\n'.join(l.strip() for l in s.strip().split('\n')) for s in re.split(r'\n\s*\n', t or '') if s.strip()]
def plain(s):
    s = re.sub(r'\[\^[^\]]+\]', '', s); s = re.sub(r'^(## |\^\^ |:: |>> |\+\+ |\|\| |%% )', '', s, flags=re.M)
    return re.sub(r'\*\*|==|°°|§§|@@|\{\{|\}\}', '', s)
def keys(body):
    body = body.replace('\r\n', '\n'); pages = []
    for m in re.finditer(r'^===\s*(.*?)\s*===\s*$', body, flags=re.M): pages.append([m.group(1), m.end()])
    for i, p in enumerate(pages):
        end = pages[i + 1][1] - len(re.search(r'===[^\n]*===\s*$', body[:pages[i + 1][1]]).group(0)) if i + 1 < len(pages) else len(body)
        p.append(body[p[1]:end].strip())
    return {f'{n}:{s}': t for n, (_, _, txt) in enumerate(pages, 1) for s, t in enumerate(paras(txt))}

A = keys(json.load(open(oldp))['body']); B = keys(json.load(open(os.path.join(REPO, 'content/texts', bk + '.json')))['body'])
STOP = '문단 열쇠가 달라졌습니다 — run_<id>.sh 로 다시 짝지으세요'
J = {}   # 옛 열쇠 → (새 열쇠, 앞에 이어 붙은 글자 수): 같은 쪽 문단을 이은 쪽만
if set(A) != set(B):
    sq = lambda t: re.sub(r'\s', '', t)
    A2 = {}
    for n in sorted({k.split(':')[0] for k in A}, key=int):
        o = [A[k] for k in sorted((k for k in A if k.split(':')[0] == n), key=lambda k: int(k.split(':')[1]))]
        w = [B[k] for k in sorted((k for k in B if k.split(':')[0] == n), key=lambda k: int(k.split(':')[1]))]
        if len(o) == len(w):
            for i, t in enumerate(o): A2[f'{n}:{i}'] = t
            continue
        i = 0
        for j, t in enumerate(w):   # 새 문단 하나 = 옛 문단 하나 또는 잇닿은 여럿 (빈칸 빼고 글자가 같아야 함)
            acc = ''
            while i < len(o) and (not acc or sq(acc) != sq(t)):
                J[f'{n}:{i}'] = (f'{n}:{j}', len(acc)); acc += o[i]; i += 1
            if sq(acc) != sq(t): sys.exit(STOP)
            A2[f'{n}:{j}'] = acc
        if i != len(o): sys.exit(STOP)
    A = A2
if set(A) != set(B): sys.exit(STOP)
ch = {k for k in A if A[k] != B[k]}
maps = {}
for k in ch:
    m = [None] * (len(A[k]) + 1)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A[k], B[k], autojunk=False).get_opcodes():
        for t in range(i1, i2 + 1): m[t] = j1 + min(t - i1, j2 - j1)
    maps[k] = m
for f in glob.glob(os.path.join(REPO, 'content/parallel', bk + '.*.json')):
    raw = open(f).read(); d = json.loads(raw); n = 0
    for g in d['groups']:
        if J and any(k in J for k in g.get('ko', [])):
            g['ko'] = list(dict.fromkeys(J[k][0] if k in J else k for k in g['ko']))
            for s in g.get('s', []):
                for r in s.get('ko', []):
                    if isinstance(r, list) and r and r[0] in J: nk, o = J[r[0]]; r[0], r[1], r[2] = nk, r[1] + o, r[2] + o; n += 1
        for s in g.get('s', []):
            for r in s.get('ko', []):
                if isinstance(r, list) and r and r[0] in maps: r[1], r[2] = maps[r[0]][r[1]], (len(B[r[0]]) if r[2] == len(A[r[0]]) else maps[r[0]][r[2]]); n += 1   # 문단 끝까지인 자리는 늘 새 문단 끝까지(쪽 경계 낱말을 앞 문단 끝에 붙인 때 — 2026-11-23)
        if g.get('ko') and g['ko'][0] in ch and g.get('ka') not in ('차례', None): g['ka'] = plain(B[g['ko'][0]])[:24]
    ind = re.match(r'\{\n( *)"', raw); ind = len(ind.group(1)) if ind else None
    open(f, 'w').write(json.dumps(d, ensure_ascii=False, indent=ind, separators=None if ind else (',', ':')) + ('\n' if raw.endswith('\n') else ''))
    print(os.path.basename(f), f'고친 문단 {len(ch)}, 옮긴 자리 {n}')
