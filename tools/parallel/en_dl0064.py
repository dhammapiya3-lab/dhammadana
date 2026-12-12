#!/usr/bin/env python3
"""『거룩한 마음가짐』(DL-0064) 원서 대조용 영어 원서 글 뽑기 (운영자 요청, 2026-12-13)

원서 (판권 면 그대로): The Four Sublime States, by Nyanaponika Thera — Contemplation on Love, Compassion,
  Sympathetic Joy, and Equanimity. An Inward Journey Book (IJ030/99), Published by Inward Path, Penang, Malaysia.
  'First published by Buddhist Publication Society (BPS) Kandy, Sri Lanka (1958) as Wheel Publication No. 6.'
  'This edition (1999) is published by Inward Path, Penang for free distribution with kind permission from BPS',
  Copyright © 1999 Buddhist Publication Society. (BuddhaNet 배포 PDF 30쪽, InDesign 2.0.2, 2003 — 운영자가 준 파일)
  PDF 쪽 = 인쇄 쪽 (쪽 아래 숫자, 5~30쪽).

  python3 tools/parallel/en_dl0064.py 원서.pdf  →  tools/out/parallel/DL-0064.en.paras.json

- 이 PDF 의 이음 글자(ligature) Th·ch·ck·ft·tt 는 글자층에 따로 된 글자가 없어 PyMuPDF 가 다른 글자 자리(ĕ Ė ė Ğ Ī Ĵ)로
  돌려줌 → 그 자리를 원래 두 글자로 되돌림(LIG). PDF 에 찍힌 모양과 같은 글자이고, 나머지 글자는 그대로.
- 문단: 본문 왼쪽 71pt, 들여 쓴 첫 줄(97pt 넘게) = 새 문단. 큰 첫 글자(drop cap, 40pt 넘는 글자)는 다음 줄 글 앞에 붙이고,
  그 뒤 들여 쓴 둘째 줄까지 같은 문단(이 책의 큰 첫 글자는 늘 두 줄 높이). 140pt 넘게 들여 쓴 줄 묶음(7쪽 네 마음가짐 목록, 8쪽 자애경 게송)은
  한 문단, 줄마다 줄 바꿈. 줄 사이는 글자 밑줄(baseline)로 잼. 쪽이 넘어갈 때 첫 줄이 들여 쓰지 않았으면 앞 문단에 이어 붙임.
- 줄 끝 '-': 이 책 안에서 줄표 있는 꼴('loving-kindness')이 줄 가운데 쓰였으면 줄표를 두고, 아니면 빼고 붙임
  'non-'(non-exclusive·non-self)과 사전에 없는 빠알리 겹낱말(sīma-sambheda)도 줄표를 둠. 그 밖은 빼고 붙임('im-portant' → important).
- 굵은 글꼴 줄 → 'h' (같은 크기 줄이 이어지면 한 제목: 'I love (mettā)'). '~ DīGHA NIKĀYA 13 ~'·'~ UDĀNA 8:4' 출처 줄 → 'p'.
- 6쪽 차례 → 'toc' ('제목 쪽', 점선만 뺌). 2·3쪽 판권·속표지 → 'h'/'p', 5쪽 출판사 머리글·지은이 소개와
  30쪽 'The Simile of the Saw'(출판사가 빈 쪽에 넣었다고 밝힌 글 — 한국어판에 없음) → 'pq'. 1쪽 표지·4쪽 빈 쪽은 넣지 않음.
  30쪽 꽃 장식(Լ 자리) 과 5쪽 '●' 구분은 'sep'.
"""
import sys, re, json, os, collections
import pymupdf
from wordfreq import zipf_frequency

pdf = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = pymupdf.open(pdf)
SKIP = {1, 4}
PQ = {5, 30}
FRONT = {2, 3}
TOC_PAGE = 6
LIG = {'ĕ': 'Th', 'Ė': 'ch', 'ė': 'ck', 'Ğ': 'ft', 'Ī': 'tt', 'Ĵ': 'tt'}


def lig(t): return ''.join(LIG.get(c, c) for c in t)


# 1) 줄 모으기
LINES = []   # (pn, pg, [line dict])
ALLTXT = []
for i in range(d.page_count):
    pn = i + 1
    if pn in SKIP: continue
    L = []; pg = str(pn)
    for b in d[i].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text'] != '']
            raw = lig(''.join(s['text'] for s in sp))
            if not raw.strip(): continue
            ne = [s for s in sp if s['text'].strip()]
            font = ne[0]['font']; size = max(round(s['size'], 1) for s in ne)
            if l['bbox'][1] > 760 and re.fullmatch(r'\s*\d+\s*', raw): pg = raw.strip(); continue
            bb = list(l['bbox']); bb[1] = max(s['origin'][1] for s in ne)   # 위 끝 대신 글자 밑줄(baseline) — 발음 부호 때문에 줄 위 끝이 들쭉날쭉함
            L.append({'top': l['bbox'][1], 'bb': bb, 't': raw, 'font': font, 'size': size,
                      'bold': all('Bold' in s['font'] for s in ne)})
    L.sort(key=lambda x: (round(x['top'] if x['size'] >= 40 else x['bb'][1]), x['bb'][0]))   # 큰 첫 글자는 위 끝으로 — 그 문단 첫 줄보다 앞에
    G = []   # 같은 높이 조각은 한 줄로
    for x in L:
        if G and abs(G[-1]['bb'][1] - x['bb'][1]) < 3 and x['size'] < 40 and G[-1]['size'] < 40:
            G[-1]['t'] += ('' if G[-1]['t'].endswith(' ') else ' ') + x['t']; G[-1]['bb'][2] = max(G[-1]['bb'][2], x['bb'][2])
        else: G.append(x)
    LINES.append((pn, pg, G))
    ALLTXT.append(' '.join(x['t'] for x in G))
ALL = ' '.join(ALLTXT)


def join(a, b):
    if not a: return b
    a = a.rstrip()
    m = re.search(r'([A-Za-zĀāĪīŪūṃṁṅñṭḍṇḷ]+)-$', a)
    if m:
        w1 = m.group(1); w2 = re.match(r'[A-Za-zĀāĪīŪūṃṁṅñṭḍṇḷ]*', b).group(0)
        hy = w1 + '-' + w2; so = w1 + w2
        inner = len(re.findall(r'(?<![A-Za-z])' + re.escape(hy) + r'(?![A-Za-z])', ALL))   # 줄 가운데 줄표 꼴
        solid = len(re.findall(r'(?<![A-Za-z-])' + re.escape(so) + r'(?![A-Za-z])', ALL))
        if inner and inner >= solid: return a + b
        if w1.lower() == 'non': return a + b                      # non-exclusive·non-self
        if solid or zipf_frequency(so.lower(), 'en') > 0: return a[:-1] + b
        return a + b                                              # sīma-sambheda (빠알리 겹낱말)
    return a + ' ' + b


paras = []; cur = None
for pn, pg, G in LINES:
    drop = None; first = True; prev = None
    for x in G:
        t = re.sub(r'[ \t ]+', ' ', x['t']).strip()
        bb = x['bb']
        if pn == TOC_PAGE:
            if x['bold'] and t == 'CONTENTS': cur = {'pg': pg, 'k': 'h', 't': t}
            else:
                t = re.sub(r'\s*\.{3,}\s*', ' ', t).strip()
                cur = {'pg': pg, 'k': 'toc', 't': t}
            paras.append(cur); prev = x; first = False; continue
        if t in ('Լ', '●'):
            cur = {'pg': pg, 'k': 'sep', 't': t}; paras.append(cur); prev = x; first = False; continue
        if x['size'] >= 40 and len(t) == 1 and pn not in FRONT:   # 큰 첫 글자
            drop = {'n': 1, 'c': t}; continue   # 이 책의 큰 첫 글자는 늘 두 줄 높이
        if pn in FRONT:
            k = 'h' if x['bold'] and x['size'] >= 18 else 'p'
            if cur and cur['pg'] == pg and prev is not None and bb[1] - prev['bb'][1] < 26 and cur['k'] == k and k == 'p' and abs(bb[0] - prev['bb'][0]) < 5:
                cur['t'] = join(cur['t'], t)
            elif cur and cur['pg'] == pg and prev is not None and cur['k'] == 'h' and k == 'h' and prev['size'] == x['size'] and bb[1] - prev['bb'][1] < 30:
                cur['t'] += ' ' + t
            else:
                cur = {'pg': pg, 'k': k, 't': t}; paras.append(cur)
            prev = x; first = False; continue
        kind = 'pq' if pn in PQ else 'p'
        if t.startswith('~ ') or t.startswith('* As there'):
            cur = {'pg': pg, 'k': kind, 't': t}; paras.append(cur); prev = x; first = False; continue
        if x['bold'] and kind == 'p' or (x['bold'] and x['size'] >= 18 and kind == 'pq' and not t.startswith('~')):
            if cur and cur['k'] == 'h' and cur['pg'] == pg and prev is not None and prev['bold'] and prev['size'] == x['size'] and bb[1] - prev['bb'][1] < 40:
                cur['t'] = cur['t'] + ' ' + t
            else:
                cur = {'pg': pg, 'k': 'h', 't': t}; paras.append(cur)
            prev = x; first = False; continue
        if drop is not None and 'c' in drop:   # 큰 첫 글자 뒤 첫 줄
            t = drop.pop('c') + t
            cur = {'pg': pg, 'k': kind, 't': t, 'ind': False}; paras.append(cur); prev = x; first = False; continue
        if drop is not None and drop['n'] > 0 and 90 < bb[0] < 140:
            drop['n'] -= 1; cur['t'] = join(cur['t'], t); prev = x; continue
        if drop is not None: drop['n'] = 0
        verse = bb[0] >= 140
        if verse:
            if cur is not None and cur.get('verse') and prev is not None and bb[1] - prev['bb'][1] < 26:
                cur['t'] += '\n' + t
            else:
                cur = {'pg': pg, 'k': kind, 't': t, 'verse': 1}; paras.append(cur)
            prev = x; first = False; continue
        ind = bb[0] >= 90
        if first:
            newp = ind or cur is None or cur['k'] != kind or cur.get('verse')
        else:
            newp = ind or cur is None or cur['k'] != kind or cur.get('verse') or (bb[1] - prev['bb'][1] > 30)
        if newp:
            cur = {'pg': pg, 'k': kind, 't': t}; paras.append(cur)
        else:
            cur['t'] = join(cur['t'], t)
        prev = x; first = False
for p in paras:
    p.pop('ind', None); p.pop('verse', None)
    p['t'] = re.sub(r' +', ' ', p['t']).strip()
out = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(out, exist_ok=True)
json.dump(paras, open(os.path.join(out, 'DL-0064.en.paras.json'), 'w'), ensure_ascii=False, indent=0)
print(len(paras), '문단', dict(collections.Counter(p['k'] for p in paras)))
