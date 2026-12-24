#!/usr/bin/env python3
"""DL-0086 『위빳싸나 수행방법 • 수행보고 방법 길라잡이』 교정 — 운영자가 확인한 것만 tools/dl0086_fixes.json 에.
  python3 tools/dl0086_fix.py [--write]     (pdf2text_dl0086.py → split_chapters.py 다음에 늘 돌림)
목록은 위에서부터 차례로 적용. 한 줄: p {쪽: 곳 수}, a 지금 글, b 고칠 글, g 근거 / op quotes = 따옴표 모양(여는·닫는).
곳 수가 다르면 멈춤. 이미 고친 쪽은 건너뜀(두 번 돌려도 같음). 읽기 목차(toc)의 제목·at 도 같은 쪽이면 함께 고침.
책 소개(content/books) 목차·소개 글은 이 도구가 고치지 않음."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(R, 'content/texts/DL-0086.json')
d = json.load(open(F))
if '=== 94쪽 ===' in d['body']: sys.exit('본문이 종이책 쪽입니다 — 먼저 python3 tools/dl0086_pages.py --a4 --write (끝나면 --book --write)')
parts = re.split(r'(=== \d+쪽 ===\n)', d['body'])
idx = {re.search(r'\d+', parts[i]).group(): i + 1 for i in range(1, len(parts), 2)}

def quotes(t):
    out = ''
    for i, c in enumerate(t):
        if c in '\'‘’"“”':
            p = out[-1:]; op = not p or p in ' \n(‘“*'
            c = ('‘' if op else '’') if c in '\'‘’' else ('“' if op else '”')
        out += c
    return out

bad = n = done = q = 0
for x in json.load(open(os.path.join(R, 'tools/dl0086_fixes.json'))):
    if x.get('op') == 'quotes':
        for i in idx.values():
            t = quotes(parts[i]); q += sum(a != b for a, b in zip(parts[i], t)); parts[i] = t
        for e in d['toc']:
            for f in ('title', 'at'):
                if f in e: e[f] = quotes(e[f])
        continue
    a, b = x['a'], x['b']
    for p, c in x['p'].items():
        t = parts[idx[p]]; k = t.count(a) - t.count(b) * b.count(a)
        if k == 0: done += c; continue
        if k != c: print('!! 곳 수 다름', p, a, '목록', c, '본문', k); bad += 1; continue
        parts[idx[p]] = t.replace(a, b); n += c
        a2, b2 = a.replace('## ', ''), b.replace('## ', '')
        for e in d['toc']:
            if str(e['page']) == p:
                for f in ('title', 'at'):
                    if f in e: e[f] = e[f].replace(a2, b2)
if bad: sys.exit('멈춤 — 아무것도 쓰지 않음')
d['body'] = ''.join(parts)
for e in d['toc']:
    t = re.sub(r'\*', '', parts[idx[str(e['page'])]])
    if e.get('at') and e['at'] not in t: sys.exit('목차 at 못 찾음: ' + e['at'])
print('고친 곳', n, '· 따옴표 모양', q, '· 이미 고침', done)
if '--write' in sys.argv and n + q: json.dump(d, open(F, 'w'), ensure_ascii=False, indent=1); print('적용함')
