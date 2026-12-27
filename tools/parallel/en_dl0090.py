#!/usr/bin/env python3
"""『의도 — 업의 법칙에 관한 안내서』(DL-0090) 원서 대조용 영어 원서 글 뽑기 (운영자 요청, 2026-12-27)

원서 (판권 면 그대로): Volition — An Introduction to the Law of Kamma, by Sayadaw U Sīlānanda, edited by Anthony Billings & Maung Tin-Wa,
  transcription by Pat McMahan. An Inward Journey Book (IJ015/98), Inward Path Publisher, Penang, Malaysia. ISBN 983-9439-20-0.
  'First Edition: 1990 The Dhammacakkha Meditation Center, USA.' 'This Second Edition: 3,000 copies 1999.' © 1999 Sayadaw U Silananda, USA.
  (BuddhaNet 배포 PDF 44쪽, InDesign 2.0.2, 2003) **PDF 쪽 = 인쇄 쪽 + 2** (쪽 아래 마름모 안 숫자: PDF 3쪽 = iii, 4쪽 = 2 … 44쪽 = 42).

  python3 tools/parallel/en_dl0090.py 원서.pdf  →  tools/out/parallel/DL-0090.en.paras.json

- 빠알리 글꼴(PaliPalatino·PaliHelvetica)의 글자 자리를 찍힌 모양대로: à=ā ã=ī å=ū â=Ā ë=ḷ ñ=ṭ õ=ṇ ï=ṅ ¤=ñ ÿ=ṁ (쪽 그림으로 확인). 나머지 글자는 그대로
  (원서 오식 'Budhha'·'nowyou'·'Tanungpulu' 등도 인쇄된 대로).
- 문단: 본문 왼쪽 85pt, 들여 쓴 줄(105pt 넘게) = 새 문단, 줄 사이 28pt 넘게 벌어지면 새 문단. 큰 첫 글자(50pt)는 다음 두 줄과 한 문단.
  들여 쓴 묶음(BLOCK: 22·29쪽 인용, 38쪽 망고 비유)은 한 문단. 질문과 답변(PDF 24~27쪽)은 Q:·A: 와 줄 사이로만 나눔. 번호 목록은 항목마다 한 문단.
- 줄 끝 하이픈: 이 책 줄 가운데 쓰인 꼴·사전(wordfreq)으로 판단, KEEP 은 줄표를 둠.
- 원서 각주 2개 → 'fn' '[^1]:'·'[^2]:', 본문의 파란 위첨자 → [^1]·[^2]. 법륜 꾸밈(Wingdings ']') → 'sep' ☸.
- 넣지 않는 쪽: 1쪽 앞표지, 2쪽 판권 면, 7쪽 저자 사진과 다른 사람의 시, 40~44쪽 출판사의 다른 책 안내(모두 한국어판에 없음).
"""
import sys, re, json, os, collections
import pymupdf
from wordfreq import zipf_frequency
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = pymupdf.open(sys.argv[1])
SKIP = {1, 2, 7, 40, 41, 42, 43, 44}
QA = {24, 25, 26, 27}
BLOCK = [(22, 239, 371), (29, 349, 393), (38, 73, 249)]
NEWP = {(5, 185)}      # 짧은 줄 뒤 들여 쓰지 않은 새 문단
KEEP = {'know-ledge': 'knowledge', 'loving-kindness': 'loving-kindness', 'non-attachment': 'non-attachment'}
MAP = str.maketrans({'à': 'ā', 'ã': 'ī', 'å': 'ū', 'â': 'Ā', 'ë': 'ḷ', 'ñ': 'ṭ', 'õ': 'ṇ', 'ï': 'ṅ', '¤': 'ñ', 'ÿ': 'ṁ'})
PG = {}
for i in range(d.page_count):
    pn = i + 1
    if pn in SKIP: continue
    L = []; pg = None
    for b in d[i].get_text('dict', flags=pymupdf.TEXTFLAGS_TEXT)['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text'].strip()]
            if not sp: continue
            y = max(s['origin'][1] for s in sp if s['size'] > 13) if any(s['size'] > 13 for s in sp) else sp[0]['origin'][1]
            raw = ''
            for s in l['spans']:
                t = s['text']
                if 'Pali' in s['font']: t = t.translate(MAP)
                if re.fullmatch(r'\s*[12]\s*', t) and s['size'] < 14 and y < 700 and pn in (28, 31): t = f'[^{t.strip()}]' + (' ' if t.endswith(' ') else '')
                raw += t
            if y > 780: pg = raw.strip(); continue
            L.append([round(y), l['bbox'][0], max(s['size'] for s in sp), raw, sp[0]['font']])
    L.sort(key=lambda x: (x[0], x[1])); PG[pn] = (pg, L)
ALL = '\n'.join(re.sub(r'[-\xad]\s*$', '\x01', x[3]) for _, L in PG.values() for x in L)
JOIN = []


def join(a, b):
    a = a.rstrip()
    m = re.search(r'([^\W\d_]+)([-\xad])$', a)
    if m:
        w1, w2 = m.group(1), re.match(r'[^\W\d_]*', b).group(0)
        hy, so = w1 + '-' + w2, w1 + w2
        inner = len(re.findall(r'(?<!\w)' + re.escape(hy) + r'(?!\w)', ALL)); solid = len(re.findall(r'(?<!\w)' + re.escape(so) + r'(?!\w)', ALL))
        if hy in KEEP: r = KEEP[hy] == hy
        elif m.group(2) == '\xad' or solid: r = False
        elif inner: r = True
        else: r = zipf_frequency(so.lower(), 'en') < 1.5
        # 빠알리 이름·낱말(Dhamma-nanda·Abhi-dhamma·mana-sikāra·ceta-sikas·bha-vanga)은 줄 끝에서 나뉜 것 → 붙임
        if so in ('Dhammananda', 'Abhidhamma', 'manasikāra', 'cetasikas', 'bhavanga', 'Bimbisara', 'kammas'): r = False
        JOIN.append((hy, 'KEEP' if r else so))
        return (a if r else a[:-1]) + b
    if re.search(r'\d-$', a): return a + b          # (16-17)
    return a + ' ' + b


P = []; cur = None
def new(pg, pn, k, t):
    global cur
    cur = {'pg': pg, 'pdf': pn, 'k': k, 't': t}; P.append(cur)
for pn, (pg, L) in PG.items():
    prev = None; drop = None; dn = 0; fnp = None
    for y, x, size, raw, font in L:
        t = re.sub(r'[ \t]+', ' ', raw).strip()
        if pn == 3:
            if t.startswith('cover design'): continue
            if t.startswith('AN INWARD') or size < 13: new(pg, pn, 'p', t); continue
            new(pg, pn, 'h' if size >= 21 and not t.startswith('by') else 'p', t); continue
        if 'Wingdings' in font: new(pg, pn, 'sep', '☸'); prev = None; continue
        if pn == 4:
            new(pg, pn, 'h' if size > 25 else 'toc', re.sub(r'\s*\.{3,}\s*', ' ', t)); continue
        if 'Helvetica' in font and size > 25: new(pg, pn, 'h', t); prev = None; continue
        if y > 730 and 14.5 < size < 15.5: fnp = {'pg': pg, 'pdf': pn, 'k': 'fn', 't': re.sub(r'^(\d) ?', r'[^\1]: ', t)}; continue
        if size > 40:
            drop = t; continue
        # 큰 첫 글자는 밑줄이 둘째 줄과 같아 첫 줄보다 뒤에 옴 → 첫 줄 앞에 붙임
        block = next((b for b in BLOCK if b[0] == pn and b[1] <= y <= b[2]), None)
        gap = y - prev if prev is not None else 0
        if (pn in (5, 8, 28, 34)) and y in (141, 142):
            new(pg, pn, 'p', t); dn = 1
        elif dn: cur['t'] = join(cur['t'], t); dn = 0
        elif block: (new(pg, pn, 'p', t) if y == block[1] else cur.update(t=join(cur['t'], t)))
        elif pn in QA:
            if cur['k'] != 'p' or re.match(r'[QA]:', t) or gap > 28: new(pg, pn, 'p', t)
            else: cur['t'] = join(cur['t'], t)
        elif pn in (20,) and 129 < x < 140: cur['t'] = join(cur['t'], t)
        elif cur is None or cur['k'] != 'p' or x > 105 or gap > 28 or (pn, y) in NEWP: new(pg, pn, 'p', t)
        else: cur['t'] = join(cur['t'], t)
        prev = y
    if drop:   # 이 쪽 첫 본문 문단 앞에
        q = next(p for p in P if p['pdf'] == pn and p['k'] == 'p')
        q['t'] = drop + (' ' if drop == 'I' else '') + q['t']
    if fnp: P.append(fnp)
for p in P: p['t'] = re.sub(r' +', ' ', p['t'].replace('\xad', '')).strip()
out = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(out, exist_ok=True)
json.dump(P, open(os.path.join(out, 'DL-0090.en.paras.json'), 'w'), ensure_ascii=False, indent=0)
print(len(P), '문단', dict(collections.Counter(p['k'] for p in P)))
# 글자 대조: 빈칸·줄 끝 하이픈·차례 점선·위첨자 표시 말고 PDF 글자와 같은지
sq = lambda s: re.sub(r'[\s\-\xad]|\.{3,}|\[\^(\d)\]:?', lambda m: m.group(1) or '', s)
a = collections.Counter(sq(''.join(p['t'] for p in P)).replace('☸', ''))
b = collections.Counter(sq(' '.join(x[3] for _, L in PG.values() for x in L if 'Wingdings' not in x[4] and not x[3].startswith('cover design'))))
print('글자 대조 — 모자람', dict(b - a), '남음', dict(a - b))
if '-v' in sys.argv:
    for x in JOIN: print(*x)
