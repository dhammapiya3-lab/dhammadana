#!/usr/bin/env python3
"""DL-0055『마하시 사야도의 12연기』 원서 글 뽑기 — A Discourse on Dependent Origination (Venerable Mahāsi Sayādaw,
translated by U Aye Maung, edited by Bhikkhu Pesala; first published by Buddhasāsana Nuggaha Organization March 1982,
Online Edition August 2013, Association for Insight Meditation — Serif PagePlus PDF 154쪽, A5).
쪽: PDF 5~10 = iii~viii(편집자 머리말·차례·사진), 본문 PDF 11~148 = 인쇄 1~138쪽(PDF 쪽 − 10), PDF 149~ 찾아보기·책 목록(뺌).

  python3 tools/parallel/en_dl0055.py 원서.pdf   →  tools/out/parallel/DL-0055.en.paras.json

조판: Pali 글꼴 11pt, 왼쪽 36pt — 첫 줄 들여쓰기(50pt 넘게)나 줄 사이 3.5pt 넘게 벌어지면 새 문단. 장 첫머리 큰 첫 글자
(40pt 넘는 한 글자)는 다음 줄 앞에 붙이고, 그 옆으로 들여 쓴 줄(55~80pt)은 같은 문단. 번호 항목('1. …', 42pt)·
'●' 항목은 줄마다 새 문단, 매달린 둘째 줄(54·65pt — 앞 줄이 끝까지 찼을 때)은 이어 붙임. 쪽 위 머리글(y 45 안)·
장 첫 쪽 아래 쪽 번호는 뺌. 제목: 굵은 13·14·16·24pt → 'h'. 각주: 'Τ'·'Υ'(이 글꼴의 위첨자 ¹·²)로 시작하는 쪽 아래 9·10pt 글 → 'fn'
'[^p쪽-N]: …', 본문의 표시 → [^p쪽-N]; 다음 쪽으로 넘어간 각주('¹ contd.')는 앞 각주 끝에 이어 붙임. 오른쪽 칸의 인식과정 그림(35·37쪽 Vīthi Citta·Manodvāravīthi —
x 270 넘게) → 'pq'. 글꼴의 합자(PUA tt·tr·fr·ft·ty·fy·ttr·fh·fth·tty, ﬁ ﬂ ﬀ ﬃ ﬄ)는 글자로 풂 — 그 밖의 글자는 PDF 그대로.
"""
import json, os, re, sys
import fitz
try:
    from wordfreq import zipf_frequency
except Exception:
    zipf_frequency = None

PDF = sys.argv[1]
OUT = os.path.join(os.path.dirname(__file__), '..', 'out', 'parallel', 'DL-0055.en.paras.json')
doc = fitz.open(PDF)
LIG = {'': 'tt', '': 'tr', '': 'fr', '': 'ft', '': 'ty', '': 'fy', '': 'ttr',
       '': 'fh', '': 'fth', '': 'tty', 'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬀ': 'ff', 'ﬃ': 'ffi', 'ﬄ': 'ffl'}
ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x']

def pgname(pi):
    if pi >= 10: return str(pi - 9)
    return ROMAN[pi - 2] if pi >= 2 else ''

def lines_of(page):
    out = []
    for b in page.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            chars = [(c, s) for s in l['spans'] for c in s['chars']]
            txt = ''.join(c['c'] for c, s in chars)
            if not txt.strip(): continue
            vis = [(c, s) for c, s in chars if c['c'].strip()]
            out.append({'y': l['bbox'][1], 'y1': l['bbox'][3], 'x0': min(c['bbox'][0] for c, s in vis), 'x1': l['bbox'][2],
                        'chars': chars, 'size': max(s['size'] for c, s in vis),
                        'bold': all('Bold' in s['font'] for c, s in vis),
                        'times': any('Times' in s['font'] for c, s in vis)})
    out.sort(key=lambda r: (round(r['y']), r['x0']))
    return out

def text_of(L, pg):
    t = ''
    for c, s in L['chars']:
        ch = c['c']
        if ch in 'ΤΥ': t += '[^p%s-%d]' % (pg, 'ΤΥ'.index(ch) + 1); continue   # 이 글꼴의 Τ·Υ 는 위첨자 ¹·²
        t += LIG.get(ch, ch)
    return t

paras = []; cur = None
def close():
    global cur
    if cur and cur['t'].strip():
        cur['t'] = re.sub(r'[  ]{2,}', ' ', cur['t']).strip()
        paras.append(cur)
    cur = None

WORDS = set(); HWORDS = set()
for p in doc:
    tx = ''.join(LIG.get(ch, ch) for ch in p.get_text())
    WORDS.update(w.lower() for w in re.findall(r"[A-Za-zÀ-žḀ-ỿ]+", tx))
    HWORDS.update(w.lower() for w in re.findall(r"[A-Za-zÀ-žḀ-ỿ]+-[A-Za-zÀ-žḀ-ỿ]+", tx))
HYPH = []
def zf(w): return zipf_frequency(w, 'en') if zipf_frequency else 0
def join(a, b):
    a = a.rstrip('  '); b = b.lstrip()
    if a.endswith('-') and not a.endswith('--') and re.search(r'[A-Za-zÀ-žḀ-ỿ]-$', a):
        w1 = re.search(r"([A-Za-zÀ-žḀ-ỿ]+)-$", a).group(1); m = re.match(r"([A-Za-zÀ-žḀ-ỿ]+)", b)
        if m:
            w2 = m.group(1); w = (w1 + w2).lower(); h = (w1 + '-' + w2).lower()
            if h in HWORDS: ok = False
            elif w in WORDS or zf(w) > 1.5: ok = True
            elif zf(w1) > 3 and zf(w2) > 3 and not re.search(r'[^\x00-\x7f]', h): ok = False
            else: ok = True
            HYPH.append((w1 + '-' + w2, 'join' if ok else 'keep'))
            return a[:-1] + b if ok else a + b
    return a + ' ' + b

ITEM = re.compile(r'(\d+[.)]|●|•)\s*\S')
for pi in range(len(doc)):
    if pi >= 148: break                        # 찾아보기·책 목록
    page = doc[pi]; pg = pgname(pi)
    L = lines_of(page)
    if pi < 10:                                # 앞쪽 — 표지·판권·편집자 머리말·차례·사진
        close()
        if 6 <= pi <= 8:
            for l in L:
                t = re.sub(r'\.{3,}\s*[ivx\d]*\s*$', '', text_of(l, pg)).strip()
                if t and t != 'Contents' and not re.fullmatch(r'[ivx]+|Contents\s*[ivx]*|[ivx]+\s*Contents', t):
                    paras.append({'pg': pg, 'k': 'toc', 't': t})
        else:
            buf = [text_of(l, pg).strip() for l in L if l['y'] > 45 or pi < 4]
            buf = [b for b in buf if b and not re.fullmatch(r'[ivx]+', b)]
            if buf: paras.append({'pg': pg, 'k': 'pq', 't': ' '.join(buf)})
        continue
    L = [l for l in L if l['y'] > 45 or l['size'] > 12]                         # 쪽 위 머리글
    L = [l for l in L if not (l['y'] > 545 and l['size'] < 11.5 + .1 and re.fullmatch(r'\s*\d+\s*', text_of(l, pg)) and l['size'] >= 10.5)]
    fig = [l for l in L if l['x0'] >= 270 and (l['times'] or l['bold']) and l['size'] <= 11.5]
    fns = [l for l in L if l['size'] < 10.5 and l['y'] > 440 and not l['times']]
    body = [l for l in L if l not in fig and l not in fns]
    first = True; prev = None; cap = ''; capzone = False
    for l in body:
        t = text_of(l, pg)
        if not t.strip(): continue
        if l['size'] > 40 and len(t.strip()) == 1:          # 큰 첫 글자
            close(); cap = t.strip(); capzone = True; continue
        if l['bold'] and l['size'] >= 12.5:
            if cur and cur['k'] == 'h' and prev is not None and l['y'] - prev['y1'] < 12 and prev['bold'] and abs(prev['size'] - l['size']) < .5:
                cur['t'] += ' ' + t.strip()
            else:
                close(); cur = {'pg': pg, 'k': 'h', 't': t.strip()}
            prev = l; first = False; continue
        if cap:
            close(); cur = {'pg': pg, 'k': 'p', 't': cap + t.strip()}; cap = ''
            prev = l; first = False; continue
        s = t.strip(); x = l['x0']
        if capzone and 55 <= x <= 80: new = False
        else:
            capzone = False
            item = bool(ITEM.match(s)) and x < 60
            full = prev is not None and prev['x1'] > 370 or (prev is not None and prev['x1'] > 270 and prev['x1'] < 300 and pi in (44, 46))
            if cur is None or cur['k'] == 'h': new = True
            elif item: new = True
            elif first:
                if cur['k'] == 'p' and not re.search(r'[.!?:;”’"\)\]]\s*$', cur['t']): new = False
                else: new = x >= 50
            else:
                gap = l['y'] - prev['y1']
                if gap > 3.5: new = True
                elif ITEM.match(cur['t']) and 52 <= x <= 70 and full: new = False     # 항목의 매달린 둘째 줄
                else: new = x >= 50
        if new:
            close(); cur = {'pg': pg, 'k': 'p', 't': s}
        else:
            cur['t'] = join(cur['t'], s)
        prev = l; first = False
    close()
    if fig:
        paras.append({'pg': pg, 'k': 'pq', 't': '\n'.join(text_of(l, pg).strip() for l in fig)})
    fcur = None
    for l in fns:
        t = text_of(l, pg).strip()
        if t.startswith('[^p'):
            fcur = {'pg': pg, 'k': 'fn', 't': t.replace(']', ']:', 1)}; paras.append(fcur)
        elif fcur is not None:
            fcur['t'] = join(fcur['t'], t)
        else:                                   # 앞 쪽 각주가 넘어온 것('¹ contd.') — 앞 쪽 마지막 각주 끝에 이어 붙임
            prevfn = next(p for p in reversed(paras) if p['k'] == 'fn')
            prevfn['t'] = join(prevfn['t'], re.sub(r'^[¹²³]\s*contd\.\s*', '', t)); fcur = prevfn
close()
for p in paras: p['t'] = re.sub(r'[  ]{2,}', ' ', p['t']).strip()
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(paras, open(OUT, 'w'), ensure_ascii=False, indent=0)
open(OUT.replace('.paras.json', '.hyph.tsv'), 'w').write('\n'.join('%s\t%s' % h for h in HYPH) + '\n')
from collections import Counter
print(len(paras), Counter(p['k'] for p in paras), '하이픈', Counter(h[1] for h in HYPH))
