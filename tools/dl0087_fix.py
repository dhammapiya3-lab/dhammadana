#!/usr/bin/env python3
"""DL-0087 『담마짝까란 무엇인가?』 교정 — 운영자가 확인한 것만 tools/dl0087_fixes.json 에.
  python3 tools/dl0087_fix.py [--write]     순서: pdf2text_dl0087.py → 이 도구 → dl0087_pages.py
한 줄: n 책 전체 곳 수, a 지금 글, b 고칠 글, g 근거 / op quotes = 곧은 따옴표를 여는·닫는 모양으로.
위에서부터 차례로. 곳 수가 다르면 멈춤(0 이면 이미 고친 것), 두 번 돌려도 같음. 쪽 구분과 상관없이 돌아감."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(R, 'content/texts/DL-0087.json')
d = json.load(open(F)); t = d['body']; n = done = q = 0


def quotes(t):
    out = ''
    for c in t:
        if c in '\'"':      # 곧은 것만 — 이미 굽은 따옴표는 그대로
            op = not out or out[-1] in ' \n(‘“'
            c = ('‘' if op else '’') if c == "'" else ('“' if op else '”')
        out += c
    return out


for x in json.load(open(os.path.join(R, 'tools/dl0087_fixes.json'))):
    if x.get('op') == 'quotes':
        u = quotes(t); q += sum(a != b for a, b in zip(t, u)); t = u; continue
    for e in d['toc']:      # 읽기 목차의 장 제목도 같이
        if x['a'] in e['title']: e['title'] = e['title'].replace(x['a'], x['b']); n += 1
    k = t.count(x['a'])
    if k == 0: done += x['n']; continue
    if k != x['n']: sys.exit(f"곳 수 다름: {x['a']} 목록 {x['n']} 본문 {k} — 아무것도 쓰지 않음")
    t = t.replace(x['a'], x['b']); n += k
d['body'] = t
print('고친 곳', n, '· 따옴표', q, '· 이미 고침', done)
if '--write' in sys.argv and n + q: json.dump(d, open(F, 'w'), ensure_ascii=False, indent=1); print('적용함')
