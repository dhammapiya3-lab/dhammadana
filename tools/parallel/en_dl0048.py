#!/usr/bin/env python3
"""DL-0048『초전법륜경』 원서 글 뽑기 — A Discourse on the Wheel of Dhamma (The Venerable Mahāsi Sayādaw,
translated by U Ko Lay; first printed Rangoon December 1981, New Edition edited by Bhikkhu Pesala September 2021 —
Serif PagePlus PDF 244쪽, 본문 PDF 11~236 = 인쇄 1~226쪽(PDF 쪽 − 10), 앞쪽 PDF 5~10 = iii~viii, 237~244 찾아보기).

  python3 tools/parallel/en_dl0048.py 원서.pdf   →  tools/out/parallel/DL-0048.en.paras.json

조판: Pali 글꼴 11pt, 왼쪽 54pt — 첫 줄 들여쓰기(60pt 넘게)나 줄 사이 18pt 넘게 벌어지면 새 문단. 양쪽을 들여 쓴
인용 묶음(오른쪽 끝 360pt 안, 63~68pt 에서 시작)은 첫 줄이 66pt 안에서 시작하거나 줄 사이가 벌어지면 새 문단,
그 밖의 줄은 이어 붙임. 쪽이 넘어갈 때 첫 줄이 들여 쓰지 않았으면 앞 문단에 이어 붙임. 줄 끝 '-' 는 이은 낱말이
원서 안에 있거나 영어 낱말이면 붙이고 아니면 남김. 쪽 위 머리글(y 35 안)·쪽 아래 쪽 번호(11pt 숫자만)는 뺌.
제목: 굵은 14·16·18·24pt → 'h'(이어진 제목 줄은 하나로). 각주: 9pt, 쪽마다 1부터 — 'fn' '[^쪽.N]: …',
본문의 각주 번호(앞 글자보다 0.7pt 넘게 올라간 숫자, 윗첨자 숫자) → [^쪽.N]. 차례(PDF 5~8) → 'toc', 판권·속표지·
편집자 머리말(PDF 1~10) → 'pq'. 글자는 PDF 글자 그대로(줄 끝 하이픈·각주 번호 모양만 다름).
"""
import json, os, re, sys
import fitz
try:
    from wordfreq import zipf_frequency
except Exception:
    zipf_frequency = None

PDF = sys.argv[1]
OUT = os.path.join(os.path.dirname(__file__), '..', 'out', 'parallel', 'DL-0048.en.paras.json')
doc = fitz.open(PDF)
SUP = str.maketrans('⁰¹²³⁴⁵⁶⁷⁸⁹', '0123456789')
ROMAN = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii', 'ix', 'x']

def pgname(pi):  # pi 0-based
    if pi >= 10: return str(pi - 9)
    return ROMAN[pi - 2] if pi >= 2 else ''

def lines_of(page):
    out = []
    for b in page.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            chars = []
            for s in l['spans']:
                for c in s['chars']:
                    chars.append((c, s))
            if not chars: continue
            txt = ''.join(c['c'] for c, s in chars)
            if not txt.strip(): continue
            out.append({'y': l['bbox'][1], 'y1': l['bbox'][3], 'x0': l['bbox'][0], 'x1': l['bbox'][2], 'chars': chars,
                        'size': max(round(s['size']) for c, s in chars if c['c'].strip()),
                        'bold': all('Bold' in s['font'] for c, s in chars if c['c'].strip())})
    out.sort(key=lambda r: (round(r['y']), r['x0']))
    m = []                       # 같은 높이에 따로 놓인 줄 조각은 한 줄로
    for r in out:
        if m and abs(r['y'] - m[-1]['y']) < 2 and r['x0'] >= m[-1]['x1'] - 1 and r['size'] == m[-1]['size'] and r['size'] > 10:
            q = m[-1]; q['chars'] = q['chars'] + r['chars']; q['x1'] = r['x1']; q['bold'] = q['bold'] and r['bold']
        else: m.append(r)
    return m

def text_of(L, pg, body=True):
    """글자 → 글, 올라간 숫자는 각주 번호 [^쪽.N]"""
    t = ''; chars = L['chars']
    base = None
    for c, s in chars:
        if c['c'].strip() and not c['c'].isdigit():
            base = c['bbox'][1]; break
    i = 0
    while i < len(chars):
        c, s = chars[i]; ch = c['c']
        if body and (ch in '⁰¹²³⁴⁵⁶⁷⁸⁹' or (ch.isdigit() and base is not None and c['bbox'][1] < base - 0.7 and t.strip())):
            j = i; num = ''
            while j < len(chars) and (chars[j][0]['c'] in '⁰¹²³⁴⁵⁶⁷⁸⁹' or (chars[j][0]['c'].isdigit() and chars[j][0]['bbox'][1] < base - 0.7)):
                num += chars[j][0]['c'].translate(SUP); j += 1
            t += '[^%s.%s]' % (pg, num); i = j; continue
        t += ch; i += 1
    return t

paras = []
cur = None
def close():
    global cur
    if cur and cur['t'].strip():
        cur['t'] = re.sub(r'[  ]{2,}', ' ', cur['t']).strip()
        paras.append(cur)
    cur = None

WORDS = set(); HWORDS = set()
for p in doc:
    tx = p.get_text()
    WORDS.update(w.lower() for w in re.findall(r"[A-Za-zÀ-ž\u1e00-\u1eff]+", tx))
    HWORDS.update(w.lower() for w in re.findall(r"[A-Za-zÀ-ž\u1e00-\u1eff]+-[A-Za-zÀ-ž\u1e00-\u1eff]+", tx))
HYPH = []
def zf(w): return zipf_frequency(w, 'en') if zipf_frequency else 0
def join(a, b):
    a = a.rstrip(' \u00a0'); b = b.lstrip()
    if a.endswith('-') and not a.endswith('--') and re.search(r'[A-Za-zÀ-ž\u1e00-\u1eff]-$', a):
        w1 = re.search(r"([A-Za-zÀ-ž\u1e00-\u1eff]+)-$", a).group(1); m = re.match(r"([A-Za-zÀ-ž\u1e00-\u1eff]+)", b)
        if m:
            w2 = m.group(1); w = (w1 + w2).lower(); h = (w1 + '-' + w2).lower()
            if h in HWORDS: ok = False                       # 원서 안 줄 가운데에 줄표 꼴이 있음
            elif w in WORDS or zf(w) > 1.5: ok = True
            elif zf(w1) > 3 and zf(w2) > 3 and w1[0].islower() is not None and not re.search(r'[^\x00-\x7f]', h): ok = False   # 영어 겹낱말
            else: ok = True
            HYPH.append((w1 + '-' + w2, 'join' if ok else 'keep'))
            return a[:-1] + b if ok else a + b
    return a + ' ' + b

TOCT = set()
for _pi in range(4, 8):
    for _l in doc[_pi].get_text().split('\n'):
        _t = re.sub(r'\.{3,}\s*\d*\s*$', '', _l).strip()
        if _t: TOCT.add(_t)
fn_cur = None
for pi in range(len(doc)):
    if pi >= 236: break                       # 찾아보기
    page = doc[pi]; pg = pgname(pi)
    L = [l for l in lines_of(page) if l['y'] > 35 or pi < 4 or l['size'] > 12]
    if pi < 10:                               # 앞쪽
        k = 'toc' if 4 <= pi <= 7 else 'pq'
        close()
        if k == 'toc':
            for l in L:
                t = text_of(l, pg, False).strip()
                if t and t != 'Contents' and not re.fullmatch(r'[ivx]+', t): paras.append({'pg': pg, 'k': 'toc', 't': t})
        else:
            buf = []
            for l in L:
                t = text_of(l, pg, False).strip()
                if t and not re.fullmatch(r'[ivx]+', t): buf.append(t)
            if buf: paras.append({'pg': pg, 'k': 'pq', 't': ' '.join(buf)})
        continue
    body = [l for l in L if not (l['size'] == 11 and re.fullmatch(r'\d+', text_of(l, pg, False).strip()) and l['y'] > 530)]
    fns = [l for l in body if l['size'] == 9]
    body = [l for l in body if l['size'] != 9]
    first = True; prev = None
    for l in body:
        t = text_of(l, pg)
        if not t.strip(): continue
        if l['bold'] and (l['size'] >= 14 or (l['size'] == 11 and t.strip() in TOCT)):
            if cur and cur['k'] == 'h' and prev is not None and l['y'] - prev['y1'] < 12 and prev['bold']:
                cur['t'] += ' ' + t.strip()
            else:
                close(); cur = {'pg': pg, 'k': 'h', 't': t.strip()}
            prev = l; first = False; continue
        quote = l['x0'] >= 62 and l['x1'] <= 361
        hang = 78 <= l['x0'] <= 92 and not re.match(r'\(?\d+[.)]|[a-z][.)]\s|•', t.strip())   # 번호 항목의 매달린 둘째 줄(83pt)
        new = False
        if cur is None or cur['k'] == 'h': new = True
        elif first:
            # 쪽이 넘어감: 매달린 줄이거나 앞 문단이 문장 중간에서 끝났으면 들여쓰기와 상관없이 이어 붙임
            if cur['k'] == 'p' and hang: new = False
            elif cur['k'] == 'p' and not re.search(r'[.!?:;”’"\)\]]\s*$|[.!?]\s*(\[\^[^\]]+\])+\s*$', cur['t']): new = False
            else: new = l['x0'] >= 60 or cur.get('q') != quote and quote
        else:
            gap = l['y'] - prev['y1']
            if gap > 3.5: new = True
            elif t.lstrip().startswith('•') or re.match(r'\d+\. [A-Z]', t.strip()): new = True
            elif hang and 64 <= prev['x0'] <= 92: new = False
            elif cur['t'].lstrip().startswith('•') and 62 <= l['x0'] <= 75 and prev['x1'] > 340: new = False   # 글머리표 항목의 둘째 줄
            elif cur.get('q') == 1 and not quote and l['x0'] < 60 and cur.get('nl', 1) == 1: new = False; cur['q'] = 0   # 그림 옆에서 좁아진 첫 줄을 인용으로 잘못 봄
            elif quote != bool(cur.get('q')): new = True
            elif quote: new = l['x0'] < 66
            else: new = l['x0'] >= 60
        if cur is not None and not new: cur['nl'] = cur.get('nl', 1) + 1
        if new:
            close(); cur = {'pg': pg, 'k': 'p', 't': t.strip()}
            if quote: cur['q'] = 1
        elif cur.get('q') and prev is not None and prev['x1'] < 330 and not first:
            cur['t'] = cur['t'].rstrip() + '\n' + t.strip()     # 게송 줄
        else:
            cur['t'] = join(cur['t'], t.strip())
        prev = l; first = False
    # 각주
    for l in fns:
        t = text_of(l, pg, False).translate(SUP).strip()
        # 한 줄에 여러 각주가 나란히('1 A.i.145.  2 M.i.162.')
        parts = re.split(r'(?:(?<=^)|(?<=\s\s)|(?<=\.\s))(?=\d+ [A-Z“‘(\w])', t) if re.match(r'\d+ ', t) else [t]
        for part in parts:
            part = part.strip()
            if not part: continue
            m = re.match(r'(\d+) (.*)', part)
            if m and (fn_cur is None or fn_cur['pg'] != pg or int(m.group(1)) == fn_cur['n'] + 1 or int(m.group(1)) == 1):
                fn_cur = {'pg': pg, 'k': 'fn', 'n': int(m.group(1)), 't': '[^%s.%s]: %s' % (pg, m.group(1), m.group(2))}
                paras.append(fn_cur)
            elif fn_cur is not None:
                fn_cur['t'] = join(fn_cur['t'], part)
close()
for p in paras: p.pop('q', None); p.pop('n', None); p.pop('nl', None)
for p in paras: p['t'] = re.sub(r'[  ]{2,}', ' ', p['t']).strip()
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(paras, open(OUT, 'w'), ensure_ascii=False, indent=0)
open(OUT.replace('.paras.json', '.hyph.tsv'), 'w').write('\n'.join('%s\t%s' % h for h in HYPH) + '\n')
from collections import Counter
print(len(paras), Counter(p['k'] for p in paras), '하이픈', Counter(h[1] for h in HYPH))
