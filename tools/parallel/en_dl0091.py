#!/usr/bin/env python3
"""『아름다운 마음의 행복』(DL-0091) 원서 대조용 영어 원서 글 뽑기 (운영자 요청, 2026-12-28)

원서 (판권 면 그대로): “The Happiness of a Beautiful Mind”, Dīpaṅkara Therī. Copyright © 2014 by Dīpaṅkara Therī.
  Publisher: The Very Quiet Studio (Singapore). E-Book: First Edition 2014, Second Edition 2017, ISBN 978-981-11-3367-1 (EBook). PDF 278쪽(InDesign CS6, 2017-04-18).
  **PDF 쪽 = 인쇄 쪽 + 14** (PDF 15쪽 = 1쪽 … 267쪽 = 253쪽), 앞쪽은 로마 숫자: PDF 7~12쪽 = I~VI. 숫자가 인쇄되지 않은 쪽은 pg 를 비움.

  python3 tools/parallel/en_dl0091.py 원서.pdf [-v]  →  tools/out/parallel/DL-0091.en.paras.json

- 문단: 홀수 쪽 왼쪽 65.2pt·짝수 쪽 58.4pt, 11pt 들여 쓴 줄이나 줄 사이가 17pt 넘게 벌어진 줄 = 새 문단. 쪽 첫 줄이 들여 쓰지 않은 줄이면 앞 쪽 문단에 이어 붙임.
- 16pt 기울임 = 소제목(h), 20pt = 장 제목(h, 'Chapter N' 은 앞에 함께), 12.5pt '*' = 질문(q 도 본문 p), 장 첫머리 회색 상자(Cambria, 큰 첫 글자) = 본문 p 한 문단.
- 긴 줄표는 작은 '-' 를 크게 늘여 찍은 것(글자 크기 19pt 넘게) → 찍힌 모양대로 '—'. 보통 '-' 는 그대로. 줄 끝에서 나눈 낱말은 195쪽 소제목 'Ele-ments' 하나뿐(나머지 줄 끝 '-' 는 모두 self-control 같은 겹낱말) → 줄표를 두고 빈칸 없이 이음.
- 용어 풀이(PDF 257~267쪽): 낱말 + 풀이 = 'gl'(낱말⏎풀이, term), 큰 글자 A·B… 는 'h'.
- 속표지(PDF 3쪽)는 그림이라 쪽 그림을 보고 옮겨 적음. 넣지 않은 쪽: 1쪽 앞표지, 4·13·14·110·188·238·269쪽 사진, 237~256쪽 사진첩(사진 설명), 270·276쪽 판권 면(펴낸 곳·연락처), 278쪽 뒤표지(그림 — 275쪽 경 번역과 같은 글).
- 글자는 원서 그대로(인쇄된 오식 'helpd'·'arahaŋ' 등도).
"""
import sys, re, json, os, collections
import pymupdf
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = pymupdf.open(sys.argv[1])
SKIP = {1, 2, 3, 4, 13, 14, 110, 188, 269, 270, 276, 277, 278} | set(range(237, 257))
P = [{'pg': '', 'pdf': 3, 'k': 'h', 't': 'The Happiness of a Beautiful Mind'}, {'pg': '', 'pdf': 3, 'k': 'p', 't': 'Dīpaṅkara Therī'},
     {'pg': '', 'pdf': 3, 'k': 'p', 't': 'Published by The Very Quiet Studio'}]
RAW = []; HY = []
def join(a, b):
    a = a.rstrip()
    if a.endswith('Nutriment Ele-'): return a[:-1] + b.lstrip()   # 소제목에서 하나뿐인 줄 끝 나눔
    if re.search(r'[-—]$', a): HY.append(a[-25:] + ' | ' + b[:20]); return a + b.lstrip()
    if re.search(r'[\u4e00-\u9fff]$', a) and re.match(r'[\u4e00-\u9fff]', b): return a + b
    return a + ' ' + b.lstrip()
for i in range(d.page_count):
    pn = i + 1
    if pn in SKIP: continue
    L = []; pg = ''
    for b in d[i].get_text('dict', flags=pymupdf.TEXTFLAGS_TEXT)['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text'].strip()]
            if not sp: continue
            y = sp[0]['origin'][1]; x = l['bbox'][0]
            t = ''
            for s in l['spans']: t += s['text'].replace('-', '—') if s['size'] > 19 and s['size'] not in (20.0,) and '-' in s['text'] else s['text']
            sz = sorted((len(s['text']), s['size']) for s in sp)[-1][1]
            if y > 610 and sz < 9: pg = t.strip(); continue
            if y < 60 and sz <= 10.1: continue      # 쪽 머리글
            RAW.append(t)
            # 위첨자(50th·1st)·같은 줄 조각은 앞 조각에 이어 붙임
            if L and abs(L[-1]['y'] - y) < 6 and x >= L[-1]['x2'] - 6 and not (257 <= pn <= 267):
                L[-1]['t'] += t; L[-1]['x2'] = l['bbox'][2]; continue
            L.append({'y': y, 'x': x, 'x2': l['bbox'][2], 's': round(sz, 1), 't': t, 'f': sp[0]['font']})
    base = 65.2 if pn % 2 else 58.4; prev = None; first = True; drop = None
    def new(k, t, **e): P.append({'pg': pg, 'pdf': pn, 'k': k, 't': t, **e})
    for l in L:
        t = re.sub(r'\t', ' ', l['t']); y, x, s = l['y'], l['x'], l['s']; gap = y - prev if prev is not None else 99
        cur = P[-1]
        if pn == 5:
            if y in (L[0]['y'],) or gap > 40: new('p', t.strip())
            else: cur['t'] += '\n' + t.strip()
        elif pn in (11, 12):
            if s == 20: new('h', t.strip())
            else: new('toc', re.sub(r'\s*\.{3,}\s*', ' ', re.sub(r'\s+', ' ', t)).strip())
        elif pn in (6, 270, 276): 
            if pn == 6 and gap < 16 and not re.match(r'(It is made|Please|All rights)', t) or pn == 270 and re.match(r'\s{2,}', l['t']) or pn == 276 and re.match(r'(by the|consulted)', t): cur['t'] = join(cur['t'], re.sub(r'\s+', ' ', t).strip())
            else: new('p', re.sub(r'\s+', ' ', t).strip())
        elif pn in (272, 273, 274, 275):
            if s == 20 or y < 220: new('h' if s == 20 else 'p', t.strip())
            elif pn >= 274 and re.match(r'\d\d', t) : new('p', t.strip())
            elif pn >= 274: cur['t'] = join(cur['t'], t)
            elif gap > 23 or re.match(r'(sādhu|Good)', t) or first: new('p', t.strip())
            else: cur['t'] += '\n' + t.strip()
            if y > 220: first = False
        elif 257 <= pn <= 267:
            if s in (18, 20): new('h', t.strip())
            elif x < base + 2:
                m = re.match(r'(.*?)\t\s*(.*)$', l['t'])
                a, b = (m.group(1), m.group(2)) if m else (l['t'], '')
                new('gl', a.strip() + '\n' + b.strip(), term=a.strip())
            else:
                q = cur if cur['k'] == 'gl' else P[-1]
                q['t'] = q['t'] + t.strip() if q['t'].endswith('\n') else join(q['t'], t)
        elif pn == 268:
            if s == 20: new('h', t.strip())
            elif x < base + 2: new('p', t.strip())
            else: cur['t'] = join(cur['t'], t)
        elif t.startswith('Chapter ') and s == 12: chap = t.strip()
        elif s == 20: new('h', (chap + ' ' if pn >= 15 and pn < 237 else '') + t.strip()); prev = None; continue
        elif s == 45: drop = t.strip(); continue
        elif 'Cambria' in l['f']:
            if drop: new('p', drop + t.strip()); drop = None
            else: cur['t'] = join(cur['t'], t)
        elif s in (16.0, 27.7) or (s > 15 and 'Italic' in l['f'] and s < 20 and l['t'].strip() and pn == 148 and y > 470 and y < 480):
            if cur['k'] == 'h' and gap < 22 and cur['pdf'] == pn: cur['t'] = join(cur['t'], t)
            else: new('h', t.strip())
        elif s == 12.5:
            if re.match(r'\s*\*', l['t']): new('p', re.sub(r'\s+', ' ', t).strip(), q=1)
            else: cur['t'] = join(cur['t'], t)
        else:
            ind = base + 5 < x < base + 14
            if pn in (7, 8, 271): start = gap > 17 or cur['pdf'] != pn or x > 100 and pn == 7 or x > 160
            else: start = ind or cur['k'] != 'p' or cur.get('q') or (gap > 17 and not first)
            if pn == 8 and 240 < y < 300: start = y < 252
            if start: new('p', t.strip())
            else: cur['t'] = join(cur['t'], t)
        if not (pn in (272, 273)): first = False
        prev = y
for p in P: p['t'] = '\n'.join(re.sub(r' +', ' ', x).strip() for x in p['t'].replace('\xa0', ' ').split('\n')); p.pop('q', None)
out = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(out, exist_ok=True)
json.dump(P, open(os.path.join(out, 'DL-0091.en.paras.json'), 'w'), ensure_ascii=False, indent=0)
print(len(P), '문단', dict(collections.Counter(p['k'] for p in P)))
sq = lambda s: re.sub(r'\s|\.{3,}|—|-', '', s)
a = collections.Counter(sq(''.join(p['t'] for p in P[3:]))); b = collections.Counter(sq(''.join(RAW)))
print('글자 대조 — 모자람', dict(b - a), '남음', dict(a - b))
if '-v' in sys.argv: print('\n'.join(HY))
