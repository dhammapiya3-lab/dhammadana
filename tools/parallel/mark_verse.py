#!/usr/bin/env python3
"""원서 게송·인용 줄에 게송 표시(v) 붙이기 (운영자 요청, 2026-12-05 — 지침 '원서 대조 짝 검사' (다)·④)

    python3 tools/parallel/mark_verse.py <책 ID> <말> [--write]     (책을 빼면 모든 원서 대조)

짧은 줄(70자 이하) 여럿으로 된 원서 본문 문단(k p)으로 번호·글머리표 목록이 아닌 것 = 게송·인용 → v:1
→ 화면에서 법복색·왼쪽 막대로 본문과 구분(app.js par-pv·ps-ov). 짝(문장 짝)은 그대로 — 표시만.
잠언집처럼 본문 문단 거의 모두(30% 넘게)가 짧은 줄인 책(DL-0005)은 하지 않음. 게송이 아닌데 짧은 줄인 문단은 tools/parallel/verse_skip.tsv 에 적어 뺌.
align.py 도 같은 규칙(isverse)으로 처음부터 v 를 붙임 — 짝짓기를 다시 돌렸으면 이 도구를 다시 돌려 뺄 문단을 적용.
"""
import json, re, sys, os, glob

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def isverse(o):
    if o.get('k') != 'p': return False
    L = [l for l in o['t'].split('\n') if l.strip()]
    return len(L) >= 2 and all(len(l) <= 70 for l in L) and not any(re.match(r'\s*(\([0-9၀-၉]+\)|[0-9၀-၉]+[\.။)]|[–•✻\-*])', l) for l in L)


def skips(b, lang):
    p = f'{ROOT}/tools/parallel/verse_skip.tsv'
    return [l.rstrip('\n').split('\t', 1)[1] for l in open(p, encoding='utf-8') if l.startswith(f'{b}.{lang}\t')] if os.path.exists(p) else []


def run(path, write):
    b, lang = os.path.basename(path).split('.')[:2]
    d = json.load(open(path)); O = d['orig']; sk = skips(b, lang)
    cand = [i for i, o in enumerate(O) if isverse(o)]
    if len(cand) > 0.3 * sum(1 for o in O if o.get('k') == 'p'): return b, lang, 0, 0
    n = m = 0
    for i, o in enumerate(O):
        skip = any(h in o['t'][:200] for h in sk)
        want = i in cand and not skip
        if want and not o.get('v'): o['v'] = 1; n += 1
        elif skip and o.get('v'): o.pop('v'); m += 1
    if write and (n or m): json.dump(d, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
    return b, lang, n, m


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; W = '--write' in sys.argv
    paths = [f'{ROOT}/content/parallel/{a[0]}.{a[1]}.json'] if len(a) >= 2 else sorted(p for p in glob.glob(f'{ROOT}/content/parallel/*.json') if not p.endswith('.spread.json'))
    for p in paths:
        b, lang, n, m = run(p, W)
        if n or m: print(f'{b} {lang}: 게송 표시 더함 {n}, 뺌 {m}' + ('' if W else ' (미리 보기)'))
