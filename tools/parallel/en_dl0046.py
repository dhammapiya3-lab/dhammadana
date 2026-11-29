#!/usr/bin/env python3
"""『어디서 와서 어디로 가는가』(DL-0046) 원서 대조용 영어 원서 글 뽑기 (운영자 요청, 2026-11-29)

원서: The Doctrine of Paticcasamuppada (The Law of Dependent Origination) by U Than Daing,
      Published on behalf of the Society for the Propagation of Vipassana (Mogok Sayadaw's way),
      Printed by Than Htike Yadanar Offset — Preface by Ven. U Thittila (dated 30th September 1967),
      Reviewer's Notes (Second Edition, 1966) by U Sway Tin (December 11, 1995).
      dhammadownload.com 스캔 PDF 168쪽 (FUJITSU fi-4120C, 글자층 없음).
      인쇄 쪽: 서문 i~vii = PDF 19~25, 들어가는 말·본문 (1)~(142) = PDF 27~168 (쪽 = PDF − 26), 용어집 (135)~ = PDF 161~.

글자 인식(작업 폴더에서): 쪽마다 400dpi 회색 그림 → tesseract eng psm 6 TSV (o4/NNN.tsv, NNN = PDF 쪽)
  300dpi psm 4 (o3/NNN.tsv) 와 낱말마다 견주어, o4 낱말이 영어·빠알리에 없는데 o3 낱말이 있으면 o3 것을 씀.
  빠알리 낱말의 부호를 인식이 '4'(ā)·'fi'(ñ)·'ii'(ū) 로 읽은 꼴은 DPD 낱말 목록에 있는 꼴로 되살림 —
  부호 없이 읽힌 낱말(인쇄본에 부호가 있어도)은 그대로 둠. 고친 곳 목록 tools/parallel/dl0046_en_fix.tsv
  ('PDF 쪽<TAB>찾을 글<TAB>바꿀 글').

  python3 tools/parallel/en_dl0046.py <작업 폴더(o3·o4 가 있는 곳)> → tools/out/parallel/DL-0046.en.paras.json
"""
import csv, difflib, json, os, re, sys, unicodedata
from wordfreq import zipf_frequency

W = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out', 'parallel', 'DL-0046.en.paras.json')
FIXF = os.path.join(HERE, 'dl0046_en_fix.tsv')
FIX = []
if os.path.exists(FIXF):
    for l in open(FIXF, encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        p = l.rstrip('\n').split('\t')
        FIX.append((int(p[0]), p[1], p[2]))

PW = [unicodedata.normalize('NFC', l.strip()) for l in open(os.path.join(HERE, '..', '..', 'public', 'data', 'pali-words.txt'), encoding='utf-8') if l.strip()]
PALI_D = set(w.lower() for w in PW)
PALI_A = set(unicodedata.normalize('NFD', w).encode('ascii', 'ignore').decode().lower() for w in PW)


def known(w):
    lw = w.lower().strip(".,;:!?()[]“”\"'’‘-")
    if not lw: return True
    if re.fullmatch(r'[\d().,\-–]+', lw): return True
    return lw in PALI_D or lw in PALI_A or zipf_frequency(lw, 'en') >= 2.0 or (lw.endswith('s') and (lw[:-1] in PALI_A or lw[:-1] in PALI_D))


def palifix(tok):
    """인식이 부호를 숫자·글자로 읽은 빠알리 낱말 → 부호 있는 꼴 (DPD 낱말 목록에 있을 때만)"""
    m = re.match(r'^([^A-Za-z]*)([A-Za-z0-9ãâàáäîïüúéèñ]+)([^A-Za-z0-9]*)$', tok)
    if not m: return tok
    a, w, z = m.groups()
    if known(w) and not re.search(r'[0-9ãâàáäîïüú]', w): return tok
    if not re.search(r'[A-Za-z]', w): return tok
    cands = {w}
    for _ in range(3):
        nxt = set()
        for c in cands:
            for x, y in (('4', 'ā'), ('ã', 'ā'), ('â', 'ā'), ('à', 'ā'), ('á', 'ā'), ('ä', 'ā'), ('fifi', 'ññ'), ('fi', 'ñ'), ('fl', 'ñ'), ('ii', 'ū'),
                         ('î', 'ī'), ('ï', 'ī'), ('ü', 'ū'), ('ú', 'ū'), ('é', 'ā')):
                if x in c: nxt.add(c.replace(x, y, 1))
        cands |= nxt
    best = None
    for c in sorted(cands, key=len):
        if c != w and c.lower() in PALI_D and not re.search(r'\d', c):
            best = c; break
    if best is None and not known(w):
        # 'Ripa' 처럼 ū 를 i 하나로 읽은 꼴
        for i, ch in enumerate(w):
            if ch in 'iu':
                c = w[:i] + 'ū' + w[i + 1:]
                if c.lower() in PALI_D: best = c; break
    if best is None and not known(w) and re.search(r'[4ãâàáäüú]|fi|fl|ii', w) and re.search(r'[A-Za-z]{2}', w):
        # DPD 에 없는 겹낱말(Paticcasamupp4da)도 부호 자리는 되살림
        c = re.sub(r'(?<=[A-Za-z])4|[ãâàáä]', 'ā', w)
        c = c.replace('fifi', 'ññ').replace('fi', 'ñ').replace('fl', 'ñ').replace('ii', 'ū').replace('ü', 'ū').replace('ú', 'ū')
        if c != w and not re.search(r'\d', c): best = c
    return a + best + z if best else tok


ENFIX_LOG = []


def enfix(tok, n=0):
    """영어 낱말을 인식이 'in'→'m'·'ri'→'n'·'i'→'1' 로 읽은 꼴(behmd·ansmg·Doctnne·1s) → 영어 낱말 (영어에 없는 낱말만)"""
    m = re.match(r'^([^A-Za-z0-9]*)([A-Za-z0-9]+)([^A-Za-z0-9]*)$', tok)
    if not m: return tok
    a, w, z = m.groups()
    lw = w.lower()
    if known(w) or len(w) < 2 or re.fullmatch(r'\d+', w) or lw in ('plished',): return tok   # 줄 끝 하이픈 조각(accom-plished)은 그대로
    cands = {lw}
    for _ in range(2):
        nxt = set()
        for c in cands:
            for x, y in (('m', 'in'), ('n', 'ri'), ('rn', 'm'), ('1', 'i'), ('1', 'l'), ('l', 'i'), ('ii', 'u'), ('tf', 'of'), ('0', 'o')):
                i = c.find(x)
                while i >= 0:
                    nxt.add(c[:i] + y + c[i + len(x):]); i = c.find(x, i + 1)
        cands |= nxt
    best = max((c for c in cands if c != lw and not re.search(r'\d', c)), key=lambda c: zipf_frequency(c, 'en'), default=None)
    if best and zipf_frequency(best, 'en') >= 2.8:
        out = best.capitalize() if w[0].isupper() else best
        ENFIX_LOG.append((n, w, out))
        return a + out + z
    return tok


def words(path):
    rows = list(csv.DictReader(open(path, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
    return [r for r in rows if r['level'] == '5' and (r['text'] or '').strip()]


def lines(n):
    p4 = f'{W}/o4/{n:03d}.tsv'
    if not os.path.exists(p4): return [], 1
    w4 = words(p4)
    sc = 300 / 400
    p3 = f'{W}/o3/{n:03d}.tsv'
    w3 = words(p3) if os.path.exists(p3) else []
    # o4 낱말이 모르는 말이면 같은 자리 o3 낱말(아는 말)로
    t4 = [w['text'] for w in w4]; t3 = [w['text'] for w in w3]
    sm = difflib.SequenceMatcher(None, t4, t3, autojunk=False)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'replace' and i2 - i1 == j2 - j1:
            for k in range(i2 - i1):
                a, b = w4[i1 + k]['text'], t3[j1 + k]
                if not known(a) and known(b) and not re.search(r'[0-9ãâàáäîïüúñ]|fi', a): w4[i1 + k]['text'] = b
    L = {}
    for r in w4:
        if 'dhammadownload' in r['text'] or int(r['top']) < 120: continue
        k = (int(r['block_num']), int(r['par_num']), int(r['line_num']))
        L.setdefault(k, []).append(r)
    out = []
    for k, ws in L.items():
        ws = [w for w in ws if not re.fullmatch(r'[|®«]+|[;,.\'"]', w['text'])] or ws   # 가운데 접힘 자리 얼룩('|')
        if not ws: continue
        ws.sort(key=lambda w: int(w['left']))
        out.append(dict(x0=min(int(w['left']) for w in ws), y0=min(int(w['top']) for w in ws),
                        x1=max(int(w['left']) + int(w['width']) for w in ws), ws=ws))
    out.sort(key=lambda l: (l['y0'], l['x0']))
    return out, 1


ROM = ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii']
ITEM = re.compile(r'^(\(\d+\)|\d+\s?[.)]\s|\(?[a-z]\)\s|\([ivx]+\)\s|[•*]\s|(First|Second|Third)\s?:)')
END = re.compile(r'[.?!:;]["”’)]?$|[.?!]["”’]\)?$')


def joinw(a, b):
    if a.endswith('-') and not a.endswith(' -'):
        m1 = re.search(r'([A-Za-zāīūñ]+)-$', a); m2 = re.match(r'([A-Za-zāīūñ]+)', b)
        if m1 and m2:
            j = (m1.group(1) + m2.group(1)).lower()
            if zipf_frequency(j, 'en') >= 1.5 or j in PALI_D or j in PALI_A:
                return a[:-1] + b
        return a + b
    return a + ' ' + b


paras = []
cur = None


def flush():
    global cur
    if cur and cur['t'].strip(): paras.append(cur)
    cur = None


def add(pg, pdf, k, t):
    flush(); paras.append({'pg': pg, 'pdf': pdf, 'k': k, 't': t})


# 앞쪽 — 쪽 그림을 보고 옮겨 적음
add('', 5, 'p', 'Venerable Mogok Saya Daw\nBaddanta Vimala')
add('', 7, 'pq', 'One of Sayadaw’s Eyes that still remains in Mogok. Both Eyes were untouched by fire during the Cremation Ceremony.')
add('', 7, 'pq', 'Dathuns formed from Sayadaw’s Bones, Sinews, Blood and Flesh.')
add('', 9, 'h', 'THE DOCTRINE OF PATICCASAMUPPĀDA\n(THE LAW OF DEPENDENT ORIGINATION)')
add('', 9, 'p', 'Exposition and Practical Application to Emancipate\nFrom the Round of Rebirths (Samsāra)')
add('', 9, 'p', 'By\nU THAN DAING.')
add('', 9, 'pq', 'Preface by Ven. U Thittila Sayadaw, Aggamahapandita.')
add('', 10, 'p', 'Published on behalf of the Society by\nSociety For the Propagation of Vipassana\n(Mogok Sayadaw’s way)\nPrinted by …..\nThan Htike Yadanar Offset (05131)\nNo- 84 , 50th Street,\nPazundaung T/ S')
TOC = [('Preface', 'i'), ('Introduction', '1'),
       ('CHAPTER I What is Paticcasamuppāda?', '10'), ('CHAPTER II Sections, Links, Factors and Periods', '14'),
       ('CHAPTER III Khandha Paticcasamuppāda (Present Aspect)', '18'),
       ('CHAPTER IV How Cycle of Paticcasamuppāda starts revolving from Vedanā', '25'),
       ('CHAPTER V Revolving of Paticcasamuppāda from the beginning', '29'),
       ('CHAPTER VI Revolving of Paticcasamuppāda from the end', '31'),
       ('CHAPTER VII Paticcasamuppāda Samsāra is revolving all the time where there is absence of Vipassana Meditation', '32'),
       ('CHAPTER VIII The Doctrine of Paticcasamuppāda shown in direct way. (Anuloma)', '35'),
       ('CHAPTER IX The Circling of Paticcasamuppāda because of Avijjā and Tahna at the source or as the Root Cause', '42'),
       ('CHAPTER X How to dismantle and Break the Spokes, Hub, Axis, Wheel Rod and Rim of the Wheel of Paticcasamuppāda. Reference is invited to the Diagram 2', '46'),
       ('CHAPTER XI Those who follow the way of Paticcasamuppāda follow the way of the Blind', '50'),
       ('CHAPTER XII Paticcasamuppāda in Reverse Order', '58'),
       ('CHAPTER XIII Sakkāya Ditthi. The Cause and Consequences', '66'),
       ('CHAPTER XIV Sakkāya Ditthi and How it arises (Culla Vedalla Sutta, Mūlapannāsa)', '70'),
       ('Yamaka Sutta (Samyutta Nikāya)', '72'), ('Channa Thera', '76'), ('Sati monk and how he harboured the wrong views', '78'),
       ('CHAPTER XV Vipassana meditation', '82'), ('Satipatthāna', '83'),
       ('CHAPTER XVI The Importance of Cittānupassanā', '86'), ('CHAPTER XVII How to Eliminate Micchā Ditthi', '90'),
       ('CHAPTER XVIII Sassata Ditthi (Eternalist Wrong View) and Uccheda Ditthi. (Annihilationist Wrong View) and How they can be eliminated', '94'),
       ('CHAPTER XIX Cittānupassanā (Contemplation on Mind)', '99'),
       ('CHAPTER XX A Certain Puthujjana Monk and the Four Arahats', '112'),
       ('CHAPTER XXI Vedanākkhandha and Paticcasamuppāda', '120'),
       ('Vedanānupassanā (Meditation on Vedanā)', '124'),
       ('The Effect of Vedanā on the Puthujjana and on the Arahat', '128'),
       ('Is the swaying motion of the Body compatible with the Practice of Vipassana Meditation?', '132'),
       ('Glossary', '135')]
for t, p in TOC:
    paras.append({'pg': 'contents', 'pdf': 15 if TOC.index((t, p)) < 9 else (16 if TOC.index((t, p)) < 19 else 17), 'k': 'toc', 't': f'{t} {p}'})

for n in list(range(11, 15)) + [19, 20, 22, 21, 23, 24, 25] + list(range(27, 169)):   # 스캔에서 서문 iii·iv 쪽이 바뀌어 있음 (PDF 22 = iii, PDF 21 = iv)
    L, _ = lines(n)
    if not L: continue
    # 쪽 아래 쪽 번호·얼룩 줄은 뺌
    while L and L[-1]['y0'] > 2850 and (L[-1]['x1'] - L[-1]['x0']) < 400: L = L[:-1]
    while L and re.fullmatch(r'[\W_a-z]{0,12}', ' '.join(w['text'] for w in L[-1]['ws'])) and L[-1]['y0'] > 2500: L = L[:-1]
    if not L: continue
    xs = sorted(l['x0'] for l in L)
    left = xs[len(xs) // 4]
    right = sorted(l['x1'] for l in L)[-max(1, len(L) // 4)]
    mid = (left + right) / 2
    front = n < 15
    pg = '' if front else ({19: 'i', 20: 'ii', 22: 'iii', 21: 'iv', 23: 'v', 24: 'vi', 25: 'vii'}[n] if n < 26 else str(n - 26))
    kind = 'pq' if front else 'p'
    gaps = [b['y0'] - a['y0'] for a, b in zip(L, L[1:])]
    mg = sorted(gaps)[len(gaps) // 2] if gaps else 72
    # 쪽 아래 각주 (앞 줄과 사이가 넓고 '*'·'1.' 로 시작)
    fnat = None
    # 표시('*') 없이 구분선 아래 작은 글씨로 찍힌 각주 — 쪽 그림으로 확인한 곳
    FNSTART = {34: '(1) Here it means', 77: 'Good deeds always', 92: '4 Apayabhumi', 111: 'Footnote', 115: 'Footnote', 123: 'ntending Yogis', 146: 'It is generally believed that ache'}
    if n in FNSTART:
        fnat = next(i for i, l in enumerate(L) if FNSTART[n] in ' '.join(w['text'] for w in l['ws']))
    for i in range(len(L) - 1, 0, -1):
        t = ' '.join(w['text'] for w in L[i]['ws'])
        if n in FNSTART: break
        if (re.match(r'^\*', t.lstrip('|;,. ')) or (n == 37 and re.match(r'^[1l]\s?\.\s', t))) and L[i]['y0'] - L[i - 1]['y0'] > mg * 1.1 and L[i]['y0'] > 2300:
            fnat = i
    prev = None
    for i, l in enumerate(L):
        ws = [w for w in l['ws'] if not (int(w['left']) + int(w['width']) < left - 15 and re.fullmatch(r'[|;,.®:\'"]+', w['text']))]
        ws = [w for w in ws if not re.fullmatch(r'\|', w['text'])]
        if not ws: continue
        t = ' '.join(enfix(palifix(w['text']), n) for w in ws).strip()
        for (fp, a, b) in FIX:
            if fp == n and a in t: t = t.replace(a, b)
        if not t: continue
        x0 = min(int(w['left']) for w in ws); x1 = max(int(w['left']) + int(w['width']) for w in ws)
        if fnat is not None and i >= fnat:
            if i == fnat or re.match(r'^(\*|[1l]\s?\.\s)', t):
                flush(); cur = {'pg': pg, 'pdf': n, 'k': 'fn', 't': re.sub(r'^l\s?\.', '1.', t)}
            else: cur['t'] = joinw(cur['t'], t)
            prev = l; continue
        letters = re.sub(r'[^A-Za-z]', '', t)
        caps = letters and sum(c.isupper() for c in letters) / len(letters) > .75 and len(letters) > 4
        centered = abs((x0 + x1) / 2 - mid) < 110 and x0 > left + 120 and x1 < right - 120
        head = not front and ((caps and (',' not in t or t.startswith('CHAPTER'))) or (centered and len(t) < 70 and not END.search(t) and not ITEM.match(t) and re.match(r'[A-Z]', t)))
        if re.fullmatch(r'[\W_a-zA-Z0-9]{0,4}[-—.]{2,}\s*[()0Q]*\)?\s*[-—.+a-z]{2,}', t) or (len(re.sub(r'[^A-Za-z]', '', t)) < 6 and re.search(r'-{2,}', t)):
            flush(); paras.append({'pg': pg, 'pdf': n, 'k': 'sep', 't': '* * *'}); prev = l; continue
        if head and re.fullmatch(r'[(\[]?\d+[)\]]?', t): head = False
        if head:
            if cur and cur['k'] == 'h' and prev is not None and l['y0'] - prev['y0'] < mg * 1.8:
                cur['t'] = cur['t'] + ' ' + t
            else:
                flush(); cur = {'pg': pg, 'pdf': n, 'k': 'h', 't': t}
            prev = l; continue
        new = False
        if prev is None or (cur and cur['k'] in ('h', 'fn')):
            if cur is None or cur['k'] in ('h', 'fn'): new = True
            else:
                pt = cur['t'].rstrip()
                if END.search(pt) or ITEM.match(t) or (x0 > left + 120 and END.search(pt)): new = True
        else:
            gap = l['y0'] - prev['y0']
            short = prev['x1'] < right - 120
            if gap > mg * 1.45: new = True
            elif ITEM.match(t): new = True
            elif x0 > left + 120 and (short or END.search(cur['t'])): new = True
            elif re.match(r'^(Answer|Question)\s?:', t): new = True
        if new:
            flush(); cur = {'pg': pg, 'pdf': n, 'k': kind, 't': t}
        else:
            if prev is not None and prev['x1'] < right - 200 and not cur['t'].endswith('-') and not re.match(r'[a-z(]', t):
                cur['t'] = cur['t'] + '\n' + t
            else:
                cur['t'] = joinw(cur['t'], t)
        prev = l
flush()
# 'CHAPTER N' 줄과 바로 아래 제목은 한 제목으로 (CHAPTER XIX 처럼 제목이 보통 문단으로 읽힌 것도)
RN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI']
m2 = []; ch = 0
for p in paras:
    if p['k'] == 'h' and re.match(r'^CHAPTER\b', p['t']):
        ch += 1
        rest = re.sub(r'^CHAPTER\s*\S*\s*', '', p['t'])
        p['t'] = 'CHAPTER ' + RN[ch - 1] + (' ' + rest if rest else '')
        m2.append(p); continue
    if m2 and m2[-1]['k'] == 'h' and re.fullmatch(r'CHAPTER [IVX]+', m2[-1]['t']) and p['k'] in ('h', 'p'):
        m2[-1]['t'] += ' ' + p['t']; continue
    m2.append(p)
paras = m2
# 제목 바로 아래 짧은 대문자 줄·괄호 줄은 제목에 이음, 얼룩 구분 줄은 sep
m2 = []
for p in paras:
    lt = re.sub(r'[^A-Za-z]', '', p['t'])
    if p['k'] != 'toc' and len(lt) < 8 and re.search(r'-{3,}', p['t']):
        p = {**p, 'k': 'sep', 't': '* * *'}
    if m2 and m2[-1]['k'] == 'h' and p['k'] in ('h', 'p') and len(p['t']) < 70 and (
            p['t'].startswith('(') or (lt and sum(c.isupper() for c in lt) / len(lt) > .75)) and not m2[-1]['t'].endswith('.'):
        m2[-1]['t'] += ' ' + p['t']; continue
    if p['k'] == 'h' and ',' in p['t'] and not p['t'].startswith('CHAPTER'): p = {**p, 'k': 'p'}
    m2.append(p)
paras = m2
for p in paras:
    t = re.sub(r'[ \t]+', ' ', p['t']).strip()
    t = re.sub(r'(?<![\w.])[1lL]\.e\.', 'i.e.', t)   # 인식이 i.e. 를 1.e.·Le. 로 읽은 것
    t = re.sub(r'\b1s\b', 'is', t); t = re.sub(r'\b(if)(it|he|the|we|one)\b', r'\1 \2', t, flags=re.I)   # 인식 버릇: is → 1s, 'if it' 붙음
    t = re.sub(r'\bwhcih\b', 'which', t); t = re.sub(r'\bof(all|a)\b', r'of \1', t)
    t = re.sub(r"(?<=\w)'(?=\w)", '’', t)
    t = re.sub(r'(^|[\s(\[—–-])"', r'\1“', t); t = t.replace('"', '”')
    t = re.sub(r"(^|[\s(\[—–-])'", r'\1‘', t); t = t.replace("'", '’')
    t = re.sub(r'(^|\s)([“‘]) (?=\w)', r'\1\2', t)
    for (fp, a, b) in FIX:
        if p.get('pdf') == fp and a in t and not (a in b and b in t): t = t.replace(a, b)
    p['t'] = t
paras = [p for p in paras if p['t']]
# 용어집(PDF 161~)은 인쇄된 줄 하나가 낱말 하나 — 줄마다 따로 문단으로 (한국어판 용어집도 낱말마다 한 문단)
m2 = []
for p in paras:
    if p.get('pdf', 0) >= 161 and p['k'] == 'p' and '\n' in p['t']:
        for x in p['t'].split('\n'):
            if x.strip(): m2.append({**p, 't': x.strip()})
    else: m2.append(p)
paras = m2
os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(os.path.join(os.path.dirname(OUT), 'DL-0046.en.enfix.tsv'), 'w', encoding='utf-8') as f:
    for r in ENFIX_LOG: f.write('\t'.join(map(str, r)) + '\n')
json.dump(paras, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('원서 문단', len(paras), '제목', sum(p['k'] == 'h' for p in paras), '각주', sum(p['k'] == 'fn' for p in paras), '→', os.path.normpath(OUT))
