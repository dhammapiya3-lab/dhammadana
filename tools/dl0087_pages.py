#!/usr/bin/env python3
"""DL-0087 『담마짝까란 무엇인가?』 — 쪽 구분을 종이책대로 (운영자 요청, 2026-12-24).
  python3 tools/dl0087_pages.py [--write]     순서: pdf2text_dl0087.py → dl0087_fix.py → 이 도구 (두 번 돌려도 같음)
글자는 하나도 바꾸지 않고 쪽 표시와, 쪽을 넘는 문단의 나눔(cont)만 바꾼다. 쪽 경계는 tools/dl0087_pages.json
[책 쪽, 그 쪽 첫머리 글, 문단 가운데서 시작하면 1, (같은 글이 앞에도 있으면) 바로 앞 글] — 운영자가 준 데이지용 한글 파일(2005년 초판 2쇄 입력본)의 @@p 표시에서 옮김.
쪽 끝에서 잘린 낱말은 앞 쪽에 붙임(지침). 본문이 고쳐져 첫머리 글을 못 찾으면 멈춤 — json 의 그 줄을 새 글로 고친다."""
import json, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(R, 'content/texts/DL-0087.json')
J = json.load(open(F)); B = json.load(open(os.path.join(R, 'tools/dl0087_pages.json')))
letters = lambda s: re.sub(r'\s', '', re.sub(r'^===.*===$', '', s, flags=re.M))
x = re.split(r'^===.*===\n', J['body'], flags=re.M)[1:]
T = ''
for i, b in enumerate(x, 1): T += (' ' if str(i) in J.get('cont', {}) else '\n\n') + b.strip()
T = T.strip(); at = []; p = 0
for lab, head, mid, *pre in B:
    pre = pre[0] if pre else ''; k = T.find(pre + head, p)
    if k >= 0: k += len(pre)
    else: sys.exit(f'{lab}쪽 첫머리를 못 찾음: {head}')
    if k and T[k - 1] != (' ' if mid else '\n'): sys.exit(f'{lab}쪽 자리가 이상함: {T[k - 9:k + 9]!r}')
    at.append(k); p = k + 1
assert at[0] == 0
body = ''.join(f'=== {b[0]}쪽 ===\n\n{T[a:z].strip()}\n\n' for b, a, z in zip(B, at, at[1:] + [len(T)])).rstrip() + '\n'
assert letters(body) == letters(J['body']), '글자가 달라짐'
J['body'] = body; J['cont'] = {str(i): ' ' for i, b in enumerate(B, 1) if b[2]}
print('쪽', len(B), '· 문단 가운데서 시작하는 쪽', len(J['cont']), '· 글자', len(letters(body)), '같음')
if '--write' in sys.argv: json.dump(J, open(F, 'w'), ensure_ascii=False, indent=1); print('적용함')
