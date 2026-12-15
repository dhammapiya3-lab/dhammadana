#!/usr/bin/env python3
"""『사마타 그리고 위빳사나』(DL-0073) 원서 대조용 영어 원서 글 뽑기 (운영자 요청, 2026-12-15)

원서 (판권 면 그대로): Knowing and Seeing (Fifth Revised Edition) — Talks and Questions&Answers at a Meditation
  Retreat in Taiwan, by the Pa-Auk Tawya Sayadaw. 'Pa-Auk Meditation Centre, Singapore 2019: a gift in the public
  domain, the material cannot be copyrighted.' (운영자가 준 PDF 332쪽 'PAS_01_Knowing_and_Seeing_5th_Rev_Ed_-_pamc_032019',
  Microsoft Word 2010 으로 만든 A5, 2019-02-13)
  쪽: PDF 쪽 = 인쇄 쪽 + 17 (인쇄 1쪽 = PDF 18쪽), 머리 쪽은 로마 숫자 = PDF 쪽 − 3 (xi쪽 = PDF 14쪽).
  PDF 4·5쪽(속표지·판권 면)은 쪽 번호가 없음 → 'PDF N쪽'만.

  python3 tools/parallel/en_dl0073.py 원서.pdf  →  tools/out/parallel/DL-0073.en.paras.json

글자:
- 이 PDF 는 옛 빠알리 글꼴 Times_CSX+ 의 글자 자리를 그대로 씀 → 찍힌 모양대로 유니코드로 바꿈(CSX):
  à ā · ã ī · å ū · ¤ ñ · ï ṅ · ñ ṭ · ó ḍ · õ ṇ · ë ḷ · § ṁ(위 점) · ü ṃ(아래 점) · â Ā · æ Ū · ¥ Ñ · ð Ṅ · ò Ṭ · ö Ṇ ·
  Ý – · ß “ · û ” · ` ‘ · ' ’ · Þ —(차례의 같음 표시 —"—) · 글꼴 안 글자 · → ·,  → •,  → §,
   → …,  → ©. 기호 글꼴:  •,  →,  ↑,  ↓,  ⇓,  ⇔.
  (쪽 그림과 하나씩 대조해 정함 — § 는 위 점 ṁ, ü 는 아래 점 ṃ 으로 찍혀 있어 둘을 나눔)
- 이 PDF 는 이탤릭 빠알리 낱말 상당수를 글자가 아닌 **그림**으로 찍고, 그 위에 숨은 글을 겹쳐 둠. 숨은 글이 그림의
  처음부터 있지 않은 곳(줄이 바뀌며 갈린 낱말 뒷조각, 줄 전체가 그림인 인용 등) 235곳은 글자층에 글이 없거나 모자람
  → 쪽 그림을 보고 옮겨 적은 tools/parallel/dl0073_en_fill.tsv 로 채움(그 자리에서 시작하는 이탤릭·짧은 조각은 빼고 바꿈).
  나머지 그림 낱말(약 1,800곳)은 숨은 글이 그림 처음부터 있어 그대로 씀(글자 인식으로 견주어 확인).
- 줄 끝 '-': 이 책 안에서 줄표 있는 꼴이 줄 가운데 쓰였으면 두고, 아니면 빼고 붙임(wordfreq·책 안 낱말로 판단).
  다음 줄이 '·' 로 시작하면(빠알리 겹낱말이 '·' 자리에서 갈림) 줄표를 뺌.
- 겹친 빈칸은 하나로. 'maraṇ·ā sanna·javana' 처럼 숨은 글이 앞에 빈칸을 단 곳은 SPACE_FIX 로 빈칸만 뺌.

문단:
- 줄 끝에 찍힌 작은(3.96pt) 빈칸 = Word 문단 끝 표시 → 문단 끝. 2pt 빈 줄 = 문단 사이. 큰 글씨 줄(머리말 등)도 문단을 나눔.
- 모두 대문자인 줄(작은 대문자 제목, 'QUESTIONS AND ANSWERS 1' 등)·'Talk N'·'Appendix N' → 'h' (붙어 있는 제목 줄은 한 제목).
- 쪽 아래 구분선(4pt 빈칸 긴 줄) 아래는 각주: 작은 숫자로 시작하는 줄 = 새 각주 'fn' '[^N]: …'(책 전체 이어 번호),
  번호 없이 시작하는 쪽 아래 글은 앞 각주에 이어 붙임(쪽을 넘어간 각주 — 지침 (라)). 본문의 작은 숫자 = [^N].
- PDF 4쪽 속표지 → 'h'·'p', 5쪽 판권 면 → 'pq', 6~12쪽 차례·표 차례 → 'toc', 16쪽 예경문(빠알리 | 영어 두 칸) → 줄마다 한 문단.
- 표(PDF 63·154~157·183·185·205·209쪽의 Table 1a~3a)는 넣지 않음 — 칸이 많고 낱말 그림이 많아 글로 옮기기 어렵고,
  한국어판도 표를 그림으로 둠. 표가 아닌 글은 그 쪽에서도 뽑음(TABLE_Y 아래·위).
- 'Index of Questions from Yogis'·'Main Index'(PDF 310~332쪽)는 넣지 않음(쪽 번호 목록).
"""
import sys, re, json, os, collections
import pymupdf
from wordfreq import zipf_frequency

pdf = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
d = pymupdf.open(pdf)

MAP = {'à': 'ā', 'ã': 'ī', 'å': 'ū', '¤': 'ñ', 'ï': 'ṅ', 'ñ': 'ṭ', 'ó': 'ḍ', 'õ': 'ṇ', 'ë': 'ḷ', '§': 'ṁ', 'ü': 'ṃ',
       'â': 'Ā', 'æ': 'Ū', '¥': 'Ñ', 'ð': 'Ṅ', 'ò': 'Ṭ', 'ö': 'Ṇ', 'Ý': '–', 'ß': '“', 'û': '”', '`': '‘', "'": '’', 'Þ': '—',
       '': '·', '': '·', '': '•', '': '§', '': '…', '': '©'}
SYM = {'': '•', '': '→', '': '↑', '': '↓', '': '⇓', '': '⇔', '': '•', '∙': '·'}
SPACE_FIX = [('maraṇ·ā sanna·javana', 'maraṇ·āsanna·javana'),
             ('nimitta.This way', 'nimitta. This way'), ('easily.If', 'easily. If'), ('character.Thus,', 'character. Thus,'),
             ('(MaggaSacca)', '(Magga·Sacca)'), ('theVisuddhi·Magga', 'the Visuddhi·Magga')]   # 글자층에 빈칸·가운뎃점이 빠진 곳(쪽 그림에는 찍혀 있음 — 'theNoble'(PDF 262쪽)은 인쇄도 붙어 있어 그대로)

FIRST, LAST = 4, 309                      # 310~ 찾아보기
SKIP = {13, 17, 289, 299, 305, 309}       # 빈 쪽(확인 후 아래에서 다시 거름)
TABLE_PAGES = {154, 155, 156, 157, 209}   # 쪽 전체가 표
# 표가 쪽 일부인 곳: (PDF 쪽, 위 y, 아래 y) — 이 사이 줄은 뺌
TABLE_Y = {}


def roman(n):
    out = ''
    for v, s in ((10, 'x'), (9, 'ix'), (5, 'v'), (4, 'iv'), (1, 'i')):
        while n >= v: out += s; n -= v
    return out


def pg_of(pn):
    if pn >= 18: return str(pn - 17)
    if pn >= 6: return roman(pn - 3)
    return ''


def conv(s, font):
    if 'CSX' in font or font.startswith('Arial'):
        s = ''.join(MAP.get(c, c) for c in s)
    return ''.join(SYM.get(c, c) for c in s)


FILL = collections.defaultdict(list)
for l in open(os.path.join(REPO, 'tools/parallel/dl0073_en_fill.tsv'), encoding='utf-8'):
    if l.startswith('#') or not l.strip('\n'): continue
    pn, x0, x1, y1, t = l.rstrip('\n').split('\t', 4)
    FILL[int(pn)].append((float(x0), float(x1), float(y1), t))


def spans(pn):
    p = d[pn - 1]; sp = []
    for b in p.get_text('dict', flags=pymupdf.TEXTFLAGS_TEXT)['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                if not s['text']: continue
                sz = s['size']
                if sz > 14 and 'CSX' in s['font']: sz = 9.0      # 가로로 눌린 숨은 글(크기가 크게 나옴)
                sp.append(dict(x0=s['bbox'][0], x1=s['bbox'][2], y=s['origin'][1], size=sz, font=s['font'],
                               t=conv(s['text'], s['font']), it='Italic' in s['font'], bold='Bold' in s['font'],
                               ov=s['size'] > 14))
    for x0, x1, y1, t in FILL.get(pn, []):
        sp = [s for s in sp if not (y1 - 4.5 <= s['y'] <= y1 + 1.5 and x0 - 1.5 <= s['x0'] < x1 - 0.5
                                     and s['t'].strip() and (s['it'] or s['x1'] <= x1 + 4))]
        if t: sp.append(dict(x0=x0, x1=x1, y=y1 - 2.4, size=9.0, font='fill', t=t, it=True, bold=False, ov=True))
    return sp


def rows_of(pn):
    sp = spans(pn)
    norm = [s for s in sp if s['size'] > 7.2]; small = [s for s in sp if s['size'] <= 7.2]
    norm.sort(key=lambda s: s['y'])
    rows = []
    for s in norm:
        if not s['t'].strip() and s['size'] <= 4.5: continue
        if rows and s['y'] - rows[-1]['y'] <= 3.2: rows[-1]['sp'].append(s)
        else: rows.append(dict(y=s['y'], sp=[s]))
    marks = []
    for s in small:
        if not s['t'].strip():
            if 3.5 <= s['size'] <= 4.5: marks.append(('sep' if s['x1'] - s['x0'] > 60 else 'end', s))
            elif s['size'] < 3: marks.append(('gap', s))
            continue
        best = None
        for r in rows:
            dy = r['y'] - s['y']
            if -1 <= dy <= 7.5 and (best is None or dy < best[0]): best = (dy, r)
        if best: best[1]['sp'].append(s)
        else: rows.append(dict(y=s['y'], sp=[s]))
    for s in norm:   # 4pt 넘는 빈칸 줄(문단 끝 표시가 9pt 등으로 찍힌 곳)은 줄로 두지 않음
        pass
    rows.sort(key=lambda r: r['y'])
    for r in rows:
        r['sp'].sort(key=lambda s: s['x0'])
        r['x0'] = r['sp'][0]['x0']; r['x1'] = max(s['x1'] for s in r['sp'])
        big = [s['size'] for s in r['sp'] if s['size'] > 7.2]
        r['size'] = max(big) if big else 0
        r['end'] = False; r['gap_before'] = False
    sepy = None
    for kind, s in marks:
        if kind == 'sep' and s['x1'] - s['x0'] > 100 and s['y'] > 120: sepy = s['y'] if sepy is None else min(sepy, s['y'])
    for kind, s in marks:
        if kind == 'end':
            for r in rows:
                if abs(r['y'] - s['y']) < 1.5 and s['x0'] >= r['x1'] - 3: r['end'] = True
        elif kind == 'gap':
            for r in rows:
                if r['y'] > s['y']: r['gap_before'] = True; break
    return rows, sepy


def rtext(r):
    out = ''; prev = None
    for s in r['sp']:
        t = s['t']
        if prev is not None and out and t and not out[-1].isspace() and not t[0].isspace():
            a, b = out[-1], t[0]; gap = s['x0'] - prev['x1']
            sp_ = False
            if re.match(r'[\w’”.,;:]', a) and b in '(‘“': sp_ = True            # 'word(pali)' → 'word (pali)'
            elif gap > 2.5 and a == ')' and re.match(r'\w', b): sp_ = True
            elif gap > 0.5 and a in '.?!' and re.match(r'[A-Z‘“]', b) and re.search(r'[a-zāīūṁṃṇṭḍ)’”]\.$', out): sp_ = True
            elif (gap > 2.5 and not s['it'] and not prev['it'] and not s['ov'] and not prev['ov'] and s['size'] > 7.2 and prev['size'] > 7.2
                  and re.match(r'\w', a) and re.match(r'\w', b)): sp_ = True
            if gap > 8 and s['size'] > 7.2 and not prev['ov'] and not s['ov'] and not re.match(r'[.,;:)’”\]]', b): sp_ = True
            if sp_: out += ' '
        m = re.fullmatch(r'\s*(\d+)(/[A-Z])?\s*', t) if s['size'] <= 7.2 else None
        if m: t = '[^' + m.group(1) + ']' + (m.group(2) or '')
        out += t; prev = s
    return out


ITEM = re.compile(r'\s*(\d+\)|\[\d+\])\s')
LEAD = re.compile(r'\s*(?:\. ?){3,}\.?\s*')


def columns(r, left):
    """두 칸 목록 줄('1) Right View . . . (Sammā·Diṭṭhi)   5) Right Livelihood . . .') → (왼쪽 글, 오른쪽 글) 또는 None"""
    sp = r['sp']
    k = next((i for i, x in enumerate(sp) if x['x0'] >= left + 120 and ITEM.match(x['t'] + ' ')), None)
    if k is None:
        if r['x0'] >= left + 120 and ITEM.match(rtext(r) + ' ') and LEAD.search(rtext(r)): return ('', rtext(r))
        return None
    a = rtext(dict(sp=sp[:k])); b = rtext(dict(sp=sp[k:]))
    if not ITEM.match(a + ' ') or not (LEAD.search(a) or LEAD.search(b)): return None
    return (a, b)


UP = re.compile(r'[^A-Za-zĀāĪīŪūṀṁṂṃṄṅÑñṬṭḌḍṆṇḶḷ]')


def is_head(r, t):
    if r['size'] < 7.5: return False
    if re.fullmatch(r'(Talk|Appendix) \d+', t): return True
    s = re.sub(r'\[\^\d+\]', '', t)
    L = UP.sub('', s)
    if len(L) < 4 or L != L.upper(): return False
    if re.fullmatch(r'[IVX ]+', s.strip()): return False
    return True


# 1) 쪽마다 줄
PAGES = []
ALLTXT = []
for pn in range(FIRST, LAST + 1):
    if pn in SKIP or pn in TABLE_PAGES: continue
    rows, sepy = rows_of(pn)
    rows = [r for r in rows if r['y'] > 40 and rtext(r).strip()]
    for a, b in TABLE_Y.get(pn, []):
        rows = [r for r in rows if not (a <= r['y'] <= b)]
    PAGES.append((pn, rows, sepy))
    ALLTXT.append(' '.join(rtext(r) for r in rows))
ALL = ' '.join(ALLTXT)
WCH = r'A-Za-zĀāĪīŪūṀṁṂṃṄṅÑñṬṭḌḍṆṇḶḷ'


def join(a, b):
    if not a: return b
    a = a.rstrip(); b = b.lstrip()
    if not b: return a
    m = re.search(r'([' + WCH + r'·]+)-$', a)
    if m and not a.endswith(' -'):
        if b.startswith('·'): return a[:-1] + b
        w1 = m.group(1).split('·')[-1]; w2 = re.match(r'[' + WCH + r']*', b).group(0)
        if not w1 or not w2: return a + b
        hy = w1 + '-' + w2; so = w1 + w2
        inner = len(re.findall(r'(?<![' + WCH + r'])' + re.escape(hy) + r'(?![' + WCH + r'])', ALL))
        solid = len(re.findall(r'(?<![' + WCH + r'-])' + re.escape(so) + r'(?![' + WCH + r'])', ALL))
        if inner and inner >= solid: return a + b
        if w1.lower() in ('non', 'self', 'well', 'ill', 'sub', 'semi', 'four', 'two', 'three', 'five', 'six', 'eight', 'ten'):
            return a + b
        if solid or zipf_frequency(so.lower(), 'en') > 1.5: return a[:-1] + b
        if zipf_frequency(w1.lower(), 'en') > 3 and zipf_frequency(w2.lower(), 'en') > 3: return a + b
        return a[:-1] + b
    if a.endswith('—') or a.endswith('/'): return a + b
    return a + ' ' + b


paras = []; cur = None; fcur = None; prev_end = True; last_y = 0
COLS = ([], [])


def flush_cols(pn):
    # 두 칸 목록: 왼쪽 칸 항목 다음 오른쪽 칸 항목 (읽는 차례), 점선(. . .)은 빈칸 하나로
    if not COLS[0] and not COLS[1]: return
    for t in COLS[0] + COLS[1]:
        new(pn, 'p', re.sub(r' \.(?= \()', '', re.sub(r' {2,}', ' ', LEAD.sub(' ', t))).strip())
    COLS[0].clear(); COLS[1].clear()



def new(pn, k, t):
    global cur
    cur = {'pg': pg_of(pn), 'pdf': pn, 'k': k, 't': t}; paras.append(cur); return cur


for pn, rows, sepy in PAGES:
    global_dummy = None
    body = [r for r in rows if sepy is None or r['y'] < sepy]
    foot = [r for r in rows if sepy is not None and r['y'] > sepy]
    first = True
    xs = collections.Counter(round(r['x0']) for r in body if r['size'] > 10)
    left = xs.most_common(1)[0][0] if xs else 58
    rs = sorted(r['x1'] for r in body if r['size'] > 10)
    right = rs[int(len(rs) * 0.9)] if rs else 380
    prev_r = None
    for r in body:
        t = rtext(r).strip()
        if pn == 4:
            k = 'h' if r['size'] <= 9.5 and 'Knowing' in t or 'Fifth' in t else 'p'
            if k == 'h' and cur and cur['k'] == 'h' and cur['pdf'] == 4: cur['t'] += ' ' + t
            elif k == 'p' and cur and cur['k'] == 'p' and cur['pdf'] == 4 and not t.startswith('A G I F T'): cur['t'] = join(cur['t'], t)
            else: new(pn, k, t)
            continue
        if pn == 5:
            t = re.sub(r'\s+', ' ', t)
            if r['y'] < 290:   # 판 목록은 줄마다
                if cur and cur['pdf'] == 5: cur['t'] += '\n' + t
                else: new(pn, 'pq', t)
                prev_end = True; continue
            if cur and cur['pdf'] == 5 and not prev_end and not r['gap_before'] and not t.startswith('A G I F T'):
                cur['t'] = join(cur['t'], t)
            else: new(pn, 'pq', t)
            prev_end = r['end']
            continue
        if 6 <= pn <= 12:
            if is_head(r, t) or t in ('page',):
                if t != 'page': new(pn, 'h', t)
                continue
            t = re.sub(r'(\s*\.){3,}\s*', ' ', t).strip()
            t = re.sub(r'\s{2,}', ' ', t)
            new(pn, 'toc', t); continue
        if pn == 16:
            new(pn, 'p', re.sub(r'\s{2,}', ' ', t)); continue
        col = columns(r, left) if pn not in (16,) else None
        if col is not None or (COLS and ITEM.match(t + ' ') and LEAD.search(t)):
            if col is None: col = (t, '')
            if col[0].strip(): COLS[0].append(col[0])
            if col[1].strip(): COLS[1].append(col[1])
            prev_end = True; prev_r = r; continue
        flush_cols(pn)
        if is_head(r, t):
            if cur and cur['k'] == 'h' and cur['pdf'] == pn and r['y'] - last_y < 22 and not r['gap_before']:
                cur['t'] += ' ' + t
            else: new(pn, 'h', t)
            last_y = r['y']; prev_end = True; first = False; prev_r = r; continue
        indent = 5.5 <= r['x0'] - left <= 8.5 and prev_r is not None and prev_r['x1'] < right - 30 \
            and not rtext(prev_r).rstrip().endswith('-')
        start = (cur is None or cur['k'] != 'p' or prev_end or r['gap_before'] or indent)
        if start: new(pn, 'p', t)
        else: cur['t'] = join(cur['t'], t)
        prev_end = r['end']; last_y = r['y']; first = False; prev_r = r
    flush_cols(pn)
    for r in foot:
        t = rtext(r).strip()
        m = re.match(r'\[\^(\d+)\]\s*(.*)', t)
        if m and r['sp'][0]['size'] <= 7.2:
            fcur = {'pg': pg_of(pn), 'pdf': pn, 'k': 'fn', 't': '[^%s]: %s' % (m.group(1), m.group(2))}
            paras.append(fcur)
        elif fcur is not None:
            fcur['t'] = join(fcur['t'], t)

for p in paras:
    p['t'] = re.sub(r'[  ]+', ' ', p['t']).strip()
    for a, b in SPACE_FIX: p['t'] = p['t'].replace(a, b)
    p['t'] = re.sub(r'\s+(\[\^\d+\])', r'\1', p['t'])   # 각주 표시 앞 빈칸(숨은 글 끝 빈칸)
paras = [p for p in paras if p['t']]
# 한국어판에 없는 부분 → pq (짝짓기에서 뺌): 머리말(Foreword, First Edition — 대만 비구니의 글, PDF 14~15쪽),
# 마흔 가지 명상 주제·편집자 주·약어·용어 풀이·연락처 (PDF 290쪽~)
for p in paras:
    if p['k'] in ('p', 'h') and (p['pdf'] in (14, 15) or p['pdf'] >= 290): p['k'] = 'pq'
# 표 1a 의 덧붙인 풀이(PDF 64쪽 'Further Notes for Table 1a' ~ 본문이 다시 시작하는 'With the attainment' 앞) — 한국어판 법문 1 에 없음
_on = False
for p in paras:
    if p['pdf'] == 64 and p['t'].startswith('Further Notes for Table 1a'): _on = True
    if p['pdf'] == 64 and p['t'].startswith('With the attainment of the fourth'): _on = False
    if _on and p['k'] == 'p': p['k'] = 'pq'
out = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(out, exist_ok=True)
json.dump(paras, open(os.path.join(out, 'DL-0073.en.paras.json'), 'w'), ensure_ascii=False, indent=0)
print(len(paras), '문단', dict(collections.Counter(p['k'] for p in paras)))
