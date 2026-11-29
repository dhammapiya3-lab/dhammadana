#!/usr/bin/env python3
"""『빠릿따 독송예경문』(DL-0032) 원서 Daily Chants (3rd Edition, Pa-Auk Tawya, 2023) 글 뽑기.
python3 tools/parallel/en_dl0032.py 원서.pdf → tools/out/parallel/DL-0032.en.paras.json
글자층 그대로(Times New Roman). 굵은 12.9pt = 빠알리 줄, 보통 11.1pt = 영어 번역 줄.
빠알리 줄(묶음) + 뒤 영어 줄 = 원서 문단 하나(k 'pv' — t = 빠알리 줄마다 **…** + 영어).
낱말 사이 빈칸이 글자로 없는 곳(ṁ 뒤 등)은 글자 사이가 1pt 넘게 벌어지면 빈칸.
쪽 이름 = 쪽 위 숫자(앞쪽 i~v 는 로마 숫자)."""
import sys, json, re, fitz, os
F = sys.argv[1]
d = fitz.open(F)
OUT = 'tools/out/parallel/DL-0032.en.paras.json'
def roman(n):
    return ['i','ii','iii','iv','v','vi','vii','viii'][n-1]
paras = []
cur = None
def flush():
    global cur
    if cur:
        paras.append(cur)
    cur = None
def lines_of(pg):
    out = []
    for b in pg.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    out.append((round(l['bbox'][1]), c, s['font'], round(s['size'], 1)))
    # 줄로 묶기: 같은 y(±2)
    rows = {}
    for y, c, f, sz in out:
        k = None
        for yy in rows:
            if abs(yy - y) <= 2: k = yy; break
        rows.setdefault(y if k is None else k, []).append((c, f, sz))
    res = []
    for y in sorted(rows):
        cs = sorted(rows[y], key=lambda t: t[0]['bbox'][0])
        txt = ''; prev = None; fonts = {}
        for c, f, sz in cs:
            if sz < 8.5 and c['c'].isdigit():
                continue  # 위첨자 주 번호
            if prev is not None:
                gap = c['bbox'][0] - prev['bbox'][2]
                if gap > 1.0 and not txt.endswith(' ') and c['c'] != ' ':
                    txt += ' '
            txt += c['c']
            if c['c'].strip():
                fonts[(f, sz)] = fonts.get((f, sz), 0) + 1
            prev = c
        txt = re.sub(r'\s+', ' ', txt).strip()
        if not txt: continue
        f, sz = max(fonts, key=fonts.get)
        x0 = cs[0][0]['bbox'][0]
        res.append((y, x0, txt, f, sz))
    return res
for i in range(d.page_count):
    pno = i + 1
    if pno < 9 or pno > 319: continue   # 표지·차례·찾아보기·판권은 따로
    pg = d[i]
    L = lines_of(pg)
    # 쪽 위 머리글·쪽 번호
    name = str(pno - 10) if pno >= 11 else roman(pno - 4)
    body = []
    for y, x, t, f, sz in L:
        if y < 25:
            continue
        body.append((y, x, t, f, sz))
    for y, x, t, f, sz in body:
        bold = 'Bold' in f
        if sz >= 14:
            kind = 'h'
        elif bold and sz >= 12.5:
            kind = 'P'
        elif sz >= 12.5 and not bold:
            kind = 'h2'
        elif sz < 10.5:
            kind = 'n'
        else:
            kind = 'E'
        if kind in ('h', 'h2'):
            if cur and cur['k'] == 'h' and cur.get('_h') == kind and cur['pdf'] == pno and t not in ('Introductory Verses', 'The Safeguard') and cur['t'] not in ('Introductory Verses', 'The Safeguard'):
                cur['t'] += ' ' + t; continue
            flush(); cur = {'pg': name, 'k': 'h', 't': t, 'pdf': pno, '_h': kind}; continue
        if kind == 'n':
            if cur and cur['k'] == 'fn': cur['t'] += ' ' + t; continue
            flush(); cur = {'pg': name, 'k': 'fn', 't': t, 'pdf': pno}; continue
        if kind == 'P':
            if cur and cur['k'] == 'pv' and not cur['_e']:
                cur['_p'].append(t); continue
            flush(); cur = {'pg': name, 'k': 'pv', '_p': [t], '_e': [], 'pdf': pno}; continue
        # 영어
        if cur and cur['k'] == 'pv':
            cur['_e'].append(t); continue
        if cur and cur['k'] == 'p':
            cur['t'] += ' ' + t; continue
        flush(); cur = {'pg': name, 'k': 'p', 't': t, 'pdf': pno}
flush()
for p in paras:
    if p['k'] in ('p', 'h', 'fn') and 't' in p: p['t'] = p['t'].replace('*', '∗')
    if p['k'] == 'fn' and re.fullmatch(r'∗+', p['t']): p['k'] = 'sep'
    if p['k'] == 'p' and re.fullmatch(r'Day [A-Z][a-z]+(-[A-Z][a-z]+)?', p.get('t', '')): p['k'] = 'h'
paras = [p for p in paras if not (p['k'] == 'p' and 'pali' not in p and re.fullmatch(r'[.\s]*', p['t']))]
def joinl(ls):
    out = ''
    for l in ls:
        if not out: out = l
        elif out.endswith('-') and not out.endswith(' -'): out = out[:-1] + l
        else: out += ' ' + l
    return out
for p in paras:
    p.pop('_h', None)
    if p['k'] == 'pv':
        pv = joinl(p.pop('_p')); en = joinl(p.pop('_e'))
        pv = pv.replace('*', '∗'); en = en.replace('*', '∗')
        p['pali'] = pv; p['en'] = en
        p['t'] = '**' + pv + '**' + ('\n' + en if en else '')
        if not en: p['k'] = 'pv'
        p['k'] = 'p'
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(paras, open(OUT, 'w'), ensure_ascii=False, indent=0)
print(len(paras), 'paras')
