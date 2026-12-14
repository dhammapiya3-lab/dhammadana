"""원서 문단마다 PDF 쪽 채우기 — 화면에 '영어 원서 17쪽 (PDF 18쪽)'으로 보이게 (운영자 요청, 2026-12-14).

  python3 tools/parallel/pdf_pages.py [<ID> <말>] [--write]

규칙은 tools/parallel/pdf_pages.json (책마다 'PDF 쪽 = 인쇄 쪽 + N' 등 — 원서 PDF 에서 문단 첫머리 글로 찾아 확인한 것).
규칙이 없는 짝 자료(원서 글 도구가 처음부터 pdf 를 적은 것, VRI 빠알리처럼 PDF 가 없는 것)는 건드리지 않는다.
원서 글자·짝은 바꾸지 않고 orig[].pdf 와 unprinted 원서의 머리 값 pg_none 만 적는다. 두 번 돌려도 같다.
짝짓기(align.py)를 다시 돌리면 pdf 가 사라지므로 늘 fix_heads → ofn_fix → repair → mark_verse 다음에 이것도 돌린다.
"""
import sys, os, re, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RULES = json.load(open(os.path.join(HERE, 'pdf_pages.json')))
RV = {'i': 1, 'v': 5, 'x': 10, 'l': 50, 'c': 100}


def rval(s):
    s = s.lower(); n = 0
    for i, ch in enumerate(s):
        v = RV[ch]; n += -v if i + 1 < len(s) and RV[s[i + 1]] > v else v
    return n


def pdf_of(pg, rule):
    p = '' if pg is None else str(pg).strip()
    if re.fullmatch(r'\d+', p): return int(p) + rule.get('add', 0)
    if rule.get('p') and re.fullmatch(r'p\d+', p): return int(p[1:])
    if re.fullmatch(r'(?i)[ivxlc]+', p) and 'roman' in rule:
        r = rule['roman']
        if isinstance(r, dict): return r.get(p.upper(), r.get(p))
        if r == 'value': return rval(p)
        if r.startswith('+'): return rval(p) + int(r[1:])
    return None


def apply(key, write):
    rule = RULES[key]; f = os.path.join(ROOT, 'content', 'parallel', key + '.json')
    if not os.path.exists(f): print(key, '짝 자료 없음'); return
    D = json.load(open(f)); blank = list(rule.get('blank', [])); bi = 0
    changed = miss = 0
    for o in D['orig']:
        pg = o.get('pg'); p = '' if pg is None else str(pg).strip()
        if p == '':
            v = blank[bi] if bi < len(blank) else None; bi += 1
        else:
            v = pdf_of(p, rule)
        if v is None: miss += 1; continue
        if o.get('pdf') is None or str(o['pdf']) != str(v): o['pdf'] = v; changed += 1   # 같은 값이면 예전 모양(글자·숫자) 그대로
    if bi != len(blank): print(f'  ! {key}: 쪽 이름이 빈 문단 {bi}개 — 규칙의 blank {len(blank)}개와 다름(원서 글이 바뀌었으면 규칙을 다시 확인)')
    if rule.get('unprinted'):
        if not D.get('pg_none'): D['pg_none'] = True; changed += 1
    print(f'{key}: 원서 문단 {len(D["orig"])} · PDF 쪽 고침 {changed} · 정하지 못함 {miss}')
    if write and changed:
        s = json.dumps(D, ensure_ascii=False, separators=(',', ':'))
        open(f, 'w').write(s)


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; w = '--write' in sys.argv
    keys = [f'{a[0]}.{a[1]}'] if len(a) >= 2 else [k for k in RULES if not k.startswith('_')]
    for k in keys:
        if k in RULES: apply(k, w)
        else: print(k, '규칙 없음 — 건드리지 않음')
