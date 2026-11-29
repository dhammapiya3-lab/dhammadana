#!/usr/bin/env python3
"""『큰 스승의 가르침』(DL-0045) 원서 대조용 영어 원서 글 뽑기 (운영자 요청, 2026-11-29)

원서: Dhamma Discourses by Venerable Sayadaw U Jatila (Mahasi Meditation Centre, Yangon),
      compiled by U Hla Kyaing — First published Yangon 1998, reprint Buddhist Hermitage Lunas 2000,
      Revised Edition November 2006 (dhammadownload.com 스캔 PDF 363쪽, EPSON Scan — 글자층 없음)
      책 쪽 = PDF 쪽 - 15 (1쪽 = PDF 16). 본문 PDF 16~361, 362~363 후원자 명단은 넣지 않음.

글자 인식(작업 폴더에서): 쪽마다 300dpi 회색 그림 → tesseract eng psm 4 TSV (o3/NNN.tsv, NNN = PDF 쪽)
  다른 인식(400dpi psm 6, o4/NNN.txt)과 견주어 다른 곳은 쪽 그림으로 보고 고친 곳 목록
  tools/parallel/dl0045_en_fix.tsv ('PDF 쪽<TAB>찾을 글<TAB>바꿀 글') 에 적음 — 그 밖의 글자는 인식 그대로.

  python3 tools/parallel/en_dl0045.py <o3 폴더> → tools/out/parallel/DL-0045.en.paras.json

문단: 쪽 위 머리글(y<330)·쪽 아래 쪽 번호·워터마크는 뺌. 줄 사이가 1.45배 넘게 벌어지거나, 앞 줄이 짧고
  이 줄이 들여 쓰였거나, (1)·1. 같은 번호 항목으로 시작하면 새 문단. 짧은 줄 다음 왼쪽 끝 줄은 같은 문단 안 줄 바꿈.
  쪽이 넘어갈 때는 앞 쪽 끝 줄이 문장 부호로 끝나지 않으면 이어 붙임. 줄 끝 하이픈은 붙인 낱말이 영어에 있으면 붙임.
장 제목: 'DHAMMA N' 줄(인식이 'IT'·'XXVITI' 처럼 읽어도 차례대로 로마 숫자로) → h, 바로 아래 제목 줄들 → h.
"""
import csv, json, os, re, sys, unicodedata
from wordfreq import zipf_frequency

O3 = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
FIXF = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'dl0045_en_fix.tsv')
OUT = os.path.join(HERE, '..', 'out', 'parallel', 'DL-0045.en.paras.json')
FIX = []
if os.path.exists(FIXF):
    for l in open(FIXF, encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        p = l.rstrip('\n').split('\t')
        FIX.append((int(p[0]), p[1], p[2]))

ROMAN = ['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII', 'XIV', 'XV', 'XVI', 'XVII', 'XVIII',
         'XIX', 'XX', 'XXI', 'XXII', 'XXIII', 'XXIV', 'XXV', 'XXVI', 'XXVII']

# 차례(PDF 8·9) — 인쇄된 줄 그대로(쪽 그림으로 확인해 옮겨 적음)
TOC = [(8, 'Acknowledgement i-ii'), (8, "Compiler's Preface iii-v"),
       (8, '1 Mahasi Vipassana Meditation Method 1'), (8, "2 Dos and Don'ts for Meditators 15"),
       (8, '3 The Most Important Matter in Life 28'), (8, '4 Contemplation of All Phenomena from The Six Sense Doors 42'),
       (8, '5 Your Body is the Place to search for The Dhamma 55'), (8, '6 Four Types of People 68'),
       (8, '7 Dhamma Talk on Sampajanna 76'), (8, '8 The Benefits of Meditation 89'),
       (8, '9 Importance of Balanced Faculties in Meditation 106'), (8, '10 The Basic Principles for All Buddhists 119'),
       (8, '11 Three Kinds of Persons 133'), (8, '12 Five Qualities of a Meditator 146'),
       (9, '13 Full Results occur only when time is ripe 160'), (9, '14 Silavanta Sutta 173'),
       (9, '15 Four Great Elements 188'), (9, '16 Those who can differentiate “Cause and Effect" is a cula sotapanna 200'),
       (9, '17 Dhamma Theraphy for human illnesses 213'), (9, '18 The Four Paths of Preference (PT.I) 221'),
       (9, '19 The Four Paths of Preference (PT.II) 234'), (9, '20 The Four Paths of Preference (PT.III) 249'),
       (9, '21 The Four Paths of Preference (PT.IV) 259'), (9, '22 Sila Visuddhi (Purification of Conduct) 271'),
       (9, '23 Citta Visuddhi (Purification of Mind) 281'), (9, '24 Ditthi Visuddhi (Purification of Vision) 294'),
       (9, '25 Kankhavitarana Visuddhi (Purification of Transcending Doubt) 309'), (9, '26 Three kinds of Magga 324'),
       (9, '27 The Four Auspicious Wheels 336')]
ROMPG = {1: 'i', 2: 'ii', 3: 'iii', 4: 'iv', 5: 'v'}


WFIX = {}
for l in open(os.path.join(HERE, 'dl0045_en_wfix.tsv'), encoding='utf-8'):
    if l.startswith('#') or not l.strip(): continue
    fp, wi, old, new = l.rstrip('\n').split('\t')
    WFIX[(int(fp), int(wi))] = (old, new)


PALI = set(unicodedata.normalize('NFD', l.strip()).encode('ascii', 'ignore').decode().lower()
           for l in open(os.path.join(HERE, '..', '..', 'public', 'data', 'pali-words.txt'), encoding='utf-8') if l.strip())


def known(w):
    lw = w.lower()
    return lw in PALI or (lw.endswith('s') and lw[:-1] in PALI) or zipf_frequency(lw, 'en') >= 2.5


def slashfix(t):
    """기울임 l·i 를 '/' 로 읽은 낱말(si/a → sila, k//esa → kilesa) — 빠알리 낱말 목록·영어 낱말에 있는 꼴만"""
    m = re.match(r'^([^A-Za-z/]*)([A-Za-z/]+)([^A-Za-z/]*)$', t)
    if not m: return t
    a, w, z = m.groups()
    n = w.count('/')
    if n > 3: return t
    import itertools
    for reps in itertools.product(['l', 'i', 'il', 'li'] if '//' in w else ['l', 'i'], repeat=w.count('//') or n):
        c = w
        for r in reps: c = c.replace('//' if '//' in w else '/', r, 1)
        if '/' not in c and known(c): return a + c + z
    return t


def lines(n):
    rows = list(csv.DictReader(open(f'{O3}/{n:03d}.tsv', encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
    L = {}
    wi = -1
    for r in rows:
        if r['level'] == '5' and (r['text'] or '').strip():
            if int(r['top']) > 330 and 'dhammadownload' not in r['text']:
                wi += 1
                t = r['text'].strip()
                if (n, wi) in WFIX:
                    old, new = WFIX[(n, wi)]
                    assert old == r['text'], (n, wi, old, r['text'])
                    t = '' if new == 'DEL' else new
                else:
                    if re.fullmatch(r'[_|~]+', t): t = ''          # 줄 둘레 얼룩
                    t = re.sub(r'(?<=\w)_+$', '', t)
                    if '/' in t: t = slashfix(t)
                if not t: continue
                r['text'] = t
            k = (int(r['block_num']), int(r['par_num']), int(r['line_num']))
            L.setdefault(k, []).append(r)
    out = []
    for k, ws in L.items():
        ws.sort(key=lambda w: int(w['left']))
        out.append(dict(x0=min(int(w['left']) for w in ws), y0=min(int(w['top']) for w in ws),
                        x1=max(int(w['left']) + int(w['width']) for w in ws),
                        t=' '.join(w['text'] for w in ws)))
    out.sort(key=lambda l: (l['y0'], l['x0']))
    # 같은 줄 높이(위끝 차이 30 안)에 따로 읽힌 조각(왼쪽 여백의 '3)'·'a)' 항목 번호 등)은 x 차례로 한 줄로
    m = []
    for l in out:
        if m and abs(l['y0'] - m[-1]['y0']) < 30 and (l['x0'] >= m[-1]['x1'] - 5 or l['x1'] <= m[-1]['x0'] + 5):
            a, b = (m[-1], l) if l['x0'] >= m[-1]['x1'] - 5 else (l, m[-1])
            m[-1] = dict(x0=a['x0'], y0=min(a['y0'], b['y0']), x1=b['x1'], t=a['t'] + ' ' + b['t'])
        else: m.append(l)
    return [l for l in m if 'dhammadownload' not in l['t']]


def fixline(n, t):
    for (fp, a, b) in FIX:
        if fp == n and a in t: t = t.replace(a, b)
    return t


def joinw(a, b):
    """앞 줄 a 끝과 다음 줄 b 를 잇기 — 줄 끝 하이픈은 붙인 낱말이 있으면 붙임"""
    if a.endswith('-') and not a.endswith(' -'):
        m1 = re.search(r'([A-Za-z]+)-$', a); m2 = re.match(r'([A-Za-z]+)', b)
        if m1 and m2:
            j = (m1.group(1) + m2.group(1)).lower()
            if zipf_frequency(j, 'en') >= 2.0 and zipf_frequency(m1.group(1).lower(), 'en') < zipf_frequency(j, 'en') + 2.5:
                return a[:-1] + b
        return a + b
    return a + ' ' + b


ITEM = re.compile(r'^(\(\d+\)|\d+[.)]\s|\(?[a-z]\)\s|\([ivx]+\)\s|[•*]\s)')
paras = []
chap = 0
cur = None


def flush():
    global cur
    if cur and cur['t'].strip(): paras.append(cur)
    cur = None


# 앞쪽: 차례·감사의 말·편찬자 서문 — 한국어판에 없는 감사의 말·서문은 pq
for (pg, t) in TOC:
    paras.append({'pg': 'contents', 'pdf': pg, 'k': 'toc', 't': t})

for n in range(10, 362):
    L = lines(n)
    if not L: continue
    body = [l for l in L if l['y0'] > 330]
    pnum = None
    if body and re.fullmatch(r'[0-9ivxl]{1,4}', body[-1]['t'].strip()) and body[-1]['y0'] > 2150:
        pnum = body[-1]['t'].strip(); body = body[:-1]
    if not body: continue
    front = n < 16
    pg = ROMPG.get(n - 9, str(n)) if front else str(n - 15)
    kind = 'pq' if front else 'p'
    left = sorted(l['x0'] for l in body)[len(body) // 4]
    right = max(l['x1'] for l in body)
    i = 0
    if not front and re.match(r'^[“"]?DHAMMA\b', body[0]['t']):
        flush(); chap += 1
        paras.append({'pg': pg, 'pdf': n, 'k': 'h', 't': 'DHAMMA ' + ROMAN[chap - 1]})
        i = 1; tt = []
        while i < len(body) and (not tt or body[i]['y0'] - body[i - 1]['y0'] < 110) and body[i]['x0'] > left + 60:
            tt.append(fixline(n, body[i]['t'])); i += 1
        paras.append({'pg': pg, 'pdf': n, 'k': 'h', 't': ' '.join(tt)})
    prev = None
    for l in body[i:]:
        t = fixline(n, l['t']).strip()
        if not t: continue
        new = False
        if prev is None:
            if cur is None: new = True
            else:
                pt = cur['t'].rstrip()
                # 쪽이 넘어감: 앞 쪽 끝이 문장 부호로 끝나면 새 문단, 아니면 이어 붙임
                if re.search(r'[.?!:;]["”’)]?$|[.?!]["”’]\)?$', pt) or ITEM.match(t): new = True   # 문장이 안 끝났으면 들여 써 있어도 이어 붙임
        else:
            gap = l['y0'] - prev['y0']
            short = prev['x1'] < right - 150
            if gap > 108: new = True
            elif ITEM.match(t): new = True
            elif l['x0'] > left + 100 and short and not (re.match(r'[a-z(]', t) and not ITEM.match(t) and not re.search(r'[.?!:;]["”’)]?$', prev['t'].strip())): new = True   # 매달린 들여쓰기('(iii) … penetration of the' / 'minds of others)')는 이어 붙임
        if new:
            flush(); cur = {'pg': pg, 'pdf': n, 'k': kind, 't': t}
        else:
            if prev is not None and prev['x1'] < right - 150 and not cur['t'].endswith('-') and not (re.match(r'[a-z(]', t) and not ITEM.match(t) and not re.search(r'[.?!:;,]"?$|[.?!]["”’)]$', prev['t'].strip())):
                cur['t'] = cur['t'] + '\n' + t
            else:
                cur['t'] = joinw(cur['t'], t)
        prev = l
flush()
for p in paras:
    p['t'] = re.sub(r'[ \t]+', ' ', p['t']).strip()
    # 기울인 빠알리 낱말 뒤 'and'·'by' 등이 붙어 읽힌 것(namaand → nama and)
    p['t'] = re.sub(r'\b([A-Za-z]{3,}?)(and|by|which|will|is)\b',
                    lambda m: m.group(1) + ' ' + m.group(2) if m.group(1).lower() in PALI and zipf_frequency(m.group(0).lower(), 'en') < 1 else m.group(0), p['t'])
    # 인쇄본은 둥근 따옴표 — 인식이 곧은 따옴표로 읽은 것을 자리대로
    p['t'] = re.sub(r"(?<=\w)'(?=\w)", '’', p['t'])
    p['t'] = re.sub(r'(^|[\s(\[—–-])"', r'\1“', p['t']); p['t'] = p['t'].replace('"', '”')
    p['t'] = re.sub(r"(^|[\s(\[—–-])'", r'\1‘', p['t']); p['t'] = p['t'].replace("'", '’')
    p['t'] = re.sub(r'(^|\s)([“‘]) (?=\w)', r'\1\2', p['t'])   # 여는 따옴표 뒤 빈칸(“ Vipassana”)
    # 문단 단위 고칠 곳 (두 줄에 걸친 것)
    for (fp, a, b) in FIX:
        if p.get('pdf') == fp and a in p['t'] and not (a in b and b in p['t']): p['t'] = p['t'].replace(a, b)
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(paras, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print('원서 문단', len(paras), '제목', sum(p['k'] == 'h' for p in paras), '장', chap, '→', os.path.normpath(OUT))
