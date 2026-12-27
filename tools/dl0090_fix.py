#!/usr/bin/env python3
"""DL-0090 『의도』 교정 — 운영자가 확인한 것만 tools/dl0090_fixes.json 에 (n 곳 수, a 지금 글, b 고칠 글, g 근거).
  python3 tools/dl0090_fix.py [--write]     순서: pdf2text_dl0090.py → split_chapters.py → 이 도구
곳 수가 다르면 멈춤(0 이면 이미 고친 것), 두 번 돌려도 같음."""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(R, 'content/texts/DL-0090.json')
src = open(F, encoding='utf-8').read(); d = json.loads(src); t = d['body']; n = done = 0
for x in json.load(open(os.path.join(R, 'tools/dl0090_fixes.json'), encoding='utf-8')):
    k = t.count(x['a'])
    if k == 0 and t.count(x['b']) >= x['n']: done += x['n']; continue
    if k != x['n']: sys.exit(f"곳 수 다름: {x['a']} 목록 {x['n']} 본문 {k} — 아무것도 쓰지 않음")
    t = t.replace(x['a'], x['b']); n += k
d['body'] = t
print('고친 곳', n, '· 이미 고침', done)
if '--write' in sys.argv and n:
    open(F, 'w', encoding='utf-8').write(json.dumps(d, ensure_ascii=False, indent=2 if '\n  "' in src else 1) + ('\n' if src.endswith('\n') else ''))
    print('적용함')
