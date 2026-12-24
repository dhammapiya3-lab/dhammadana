#!/usr/bin/env python3
"""DL-0087 최종 교정 목록 자료 — 교정 전 본문에 tools/dl0087_fixes.json 을 차례로 적용하며 바뀐 자리를 따라감.
교정 전 본문은 화면용 PDF 쪽, 지금 본문은 종이책 쪽(3~42)이라 쪽은 '앞에 있는 글자 수'로 지금 본문에서 찾음.
한 낱말 안에서 여러 번 고친 곳은 한 줄(처음 글 → 마지막 글). 결과가 사이트 본문과 다르면 멈춤.
  git show e967e1ec:content/texts/DL-0087.json > /tmp/orig.json; python3 rows.py /tmp/orig.json /tmp/rows.json"""
import json, re, sys, os, difflib
from collections import Counter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../..')
sys.path.insert(0, R + '/tools')
MK = re.compile(r'=== .*?===\n')
O = json.load(open(sys.argv[1]))['body']; N = json.load(open(R + '/content/texts/DL-0087.json'))['body']
O = MK.sub('', O + '\n')
sq = lambda s: re.sub(r'\s', '', s)
cur = [(c, i, i + 1) for i, c in enumerate(O)]; ED = []
S = lambda: ''.join(x[0] for x in cur)


def edit(k, m, b, src):
    if m > k: lo, hi = cur[k][1], cur[m - 1][2]
    else: lo = hi = cur[k - 1][2]
    ED.append((lo, hi, src)); cur[k:m] = [(c, lo, hi) for c in b]


def quotes(t):
    out = ''
    for c in t:
        if c in '\'"':
            op = not out or out[-1] in ' \n(‘“'
            c = ('‘' if op else '’') if c == "'" else ('“' if op else '”')
        out += c
    return out


PALI = ('바라나씨', '누빳싸나', '위빳싸나', '빤짜왁기', '쉐따웅꼰', '앋따낄라마타누요가', '담마짝깝빠왇따나')
SPELL = '오자·빠진 글자'
for x in json.load(open(R + '/tools/dl0087_fixes.json')):
    if x.get('op') == 'quotes':
        t = S(); u = quotes(t)
        for i, (a, b) in enumerate(zip(t, u)):
            if a != b: edit(i, i + 1, b, ('따옴표', '곧은 따옴표를 바르게'))
        continue
    a, b = x['a'], x['b']
    if b == '안정되자': c, g = '글 다듬기', '데이지용 한글 파일의 글'
    elif any(b.endswith(p) for p in PALI) and '후 ' not in b:
        c, g = '빠알리어·미얀마어 한글 표기', '표기 통일' if '교정 목록' not in x['g'] else '교정 목록 가'
    elif '띄어쓰기' in x['g']: c, g = '띄어쓰기', '교정 목록 나'
    else: c, g = SPELL, '교정 목록 가' if '교정 목록' in x['g'] else '운영자 요청' if '제목' in x['g'] else '교정 목록 다'
    at = [m.start() for m in re.finditer(re.escape(a), S())]; assert len(at) == x['n'], (a, at)
    for k in reversed(at):
        for tag, i1, i2, j1, j2 in reversed(difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()):
            if tag != 'equal': edit(k + i1, k + i2, b[j1:j2], (c, g))
assert sq(S()) == sq(MK.sub('', N + '\n')), '사이트 본문과 다름'
# 지금 본문의 글자마다 쪽
pg = []; p = ''
for part in re.split(r'(=== .*?===\n)', N + '\n'):
    m = re.match(r'=== (\S*) ?===', part)
    if m: p = m.group(1) or p
    else: pg += [p] * len(sq(part))
cum = [0]
for c in cur: cum.append(cum[-1] + (not c[0].isspace()))
PRI = [SPELL, '빠알리어·미얀마어 한글 표기', '글 다듬기', '띄어쓰기', '따옴표']
g = []
for lo, hi, s in sorted(ED):
    while lo and not O[lo - 1].isspace(): lo -= 1
    while hi < len(O) and not O[hi].isspace(): hi += 1
    if g and (lo < g[-1][1] or lo == g[-1][1] + 1 and O[lo - 1] == ' ' and '따옴표' not in (s[0], g[-1][2][-1][0])):
        g[-1][1] = max(hi, g[-1][1]); g[-1][2].append(s)
    else: g.append([lo, hi, [s]])
cl = lambda s: re.sub(r'\*\*|^## |^\^\^ |^:: |^>> ', '', s).strip()
rows = []
for lo, hi, ss in g:
    L, H = lo, hi
    if len(O[L:H]) < 9 and L and O[L - 1] == ' ':
        L -= 1
        while L and not O[L - 1].isspace(): L -= 1
    if len(O[L:H]) < 9 and H < len(O) and O[H] == ' ':
        H += 1
        while H < len(O) and not O[H].isspace(): H += 1
    ix = [i for i, c in enumerate(cur) if c[1] >= L and c[2] <= H]
    cs = sorted({s[0] for s in ss}, key=PRI.index)
    first = next(i for i in ix if cur[i][1] >= lo and not cur[i][0].isspace())
    rows.append(dict(cat=cs[0], page=pg[cum[first]], before=cl(O[L:H]), after=cl(''.join(cur[i][0] for i in range(ix[0], ix[-1] + 1))),
                     src=', '.join(sorted({s[1] for s in ss})), n=1))
rows.append(dict(cat=SPELL, page='책 소개 — 차례', before='담마짝까 (dhammacakka ․ 법륜)이란 무엇인가?', after='담마짝까 (dhammacakka ․ 법륜)란 무엇인가?', src='운영자 요청', n=1))
assert all(r['before'] != r['after'] and '\n' not in r['before'] for r in rows)
json.dump(rows, open(sys.argv[2], 'w'), ensure_ascii=False, indent=1)
print(len(rows), '곳 · 낱개 고침', len(ED), Counter(r['cat'] for r in rows))
