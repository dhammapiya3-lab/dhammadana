#!/usr/bin/env python3
"""python3 md.py rows.json — Docs 용 묶음별 표. 같은 (고치기 전, 고친 뒤)는 한 줄로."""
import json, sys
R = json.load(open(sys.argv[1])); C = []
for r in R:
    if r['cat'] not in C: C.append(r['cat'])
for c in ['오자·빠진 글자', '빠알리어·미얀마어 한글 표기', '글 다듬기', '띄어쓰기', '따옴표']:
    g = {}
    for r in R:
        if r['cat'] == c: g.setdefault((r['before'], r['after']), []).append(r['page'])
    print(f'## {c} — {sum(map(len, g.values()))}곳\n\n| 쪽 | 고치기 전 | 고친 뒤 |\n| --- | --- | --- |')
    for (a, b), p in g.items():
        q = list(dict.fromkeys(p)); print(f"| {', '.join(q)}{f' ({len(p)}곳)' if len(p) > 1 else ''} | {a} | {b} |")
    print()
