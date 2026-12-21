"""『빠릳따 — 열한 가지 보호경』(DL-0085, 아야 마나삐까 옮김, 빤디따라마 위빳싸나 명상센터, 초판 2쇄 2015) PDF → content/texts/DL-0085.json

쓰는 법 (2026-12-22):
  python3 tools/pdf2text_dl0085.py 책.pdf [--verify] [--debug]
  python3 tools/split_chapters.py --write
  --verify: 쪽마다 표시·빈칸을 뺀 본문 글자 = PDF 글자(꼬리글·뺀 것 말고)인지(다른 쪽 0 이어야 함)
           — 빠알리 부호는 따로 셈(윗줄 _ · 물결 ~ · 아래 점 · 윗점 = 본문의 ā ñ ṃ ṅ … 수)
  --debug : tools/out/dl0085/ 에 쪽마다 줄(자리·글꼴)과 줄 잇기 기록

PDF: InDesign 205쪽(371×516pt). **PDF 쪽 = 인쇄 쪽** (쪽 아래 꼬리글 숫자). 1~203쪽은 'N쪽', 판권(204)·제작 정보(205)는
  번호가 없고 뒤라 이름 없음. 빈 쪽 2·4, 새 그림만 있는 쪽 8·174·178 은 넣지 않음. 78쪽 꼬리글 '78' 이 두 번 찍혀 있음(뺌).
  11·69·77쪽 판 밖(x<0)에 놓인 숨은 제목 글은 뺌. 3쪽 예경문 위 점 무늬('. . .')는 꾸밈이라 뺌.

빠알리 로마자 글꼴 (Times New Roman·KBIZmjoM 의 로마자): 부호가 따로 찍힌 글자라 글자층이 'sa_vatthiya'·'ya .m'·
  'pun~n~a'·'sukh1' 처럼 나옴 → 자리로 되살림(get_texttrace — rawdict 는 겹친 글자를 빼므로 쓰지 않음):
  - 7pt '_' (제목은 11pt) 가 글자 위(바탕선이 2.5pt 넘게 위)에 있으면 앞 글자의 장음 → ā ī ū Ā
  - 7pt '~' 가 n 위에 있으면 ñ
  - '.' 이 바탕선보다 1.2~3.5pt 아래면 다음 글자의 아래 점 → ṃ ṇ ṭ ḍ ḷ, 3~9.5pt 위면 윗점 → ṅ
    (점 앞의 빈칸 글자는 자리를 옮기려 넣은 것이라 그 뒤 글자와 자리가 겹침 → 뺌)
  - 7pt '1' 은 점 없는 ı (위 '_' 와 합쳐 ī)
  - 보이지 않는 줄 나눔 표시(U+00AD)는 뺌.
  글자 사이 빈칸 글자가 없고 글자 크기의 0.3배 넘게 벌어진 곳은 빈칸(제목 '망갈라숟따 (Maṅgalasutta)' 등).

장: 속표지(1) · 예경문(3) · 발원문(5) · 차례(6~7) · 1 _ 열한 가지 보호경(9, 구분 쪽) · 경 12개(10~173 — 장 이름은
  쪽 위 경 제목 그대로, 10쪽은 위 꼬리표와 함께 '열한 가지 보호경 (빠릳따 11경) : 빠릳따빠리깜마 …') · 2 _ 회 향(175)
  · 회 향(176~177) · 3 _ 빠릳따 해설(179) · 빠릳따 해설(180~203, 절마다 읽기 목차 아랫단계) · 판권지(204~205).
경 쪽: 짝수 쪽 = 빠알리(한글 소리 줄 KBIZmjoB 10.5 굵게 + 로마자 줄), 홀수 쪽 = 번역(KBIZmjoR 10.5) — spread(양쪽 보기).
  게송 번호('4.'·'5-6.')로 시작하는 줄이나 줄 사이가 26pt 넘게 벌어진 곳에서 새 문단, 문단 안은 인쇄된 줄마다 줄 바꿈.
  쪽 위 경 제목(13pt 이상) → '## '(두 줄 제목은 이음), 경 끝 '…닏티땅. / …niṭṭhitaṃ.'(기울임) → '>> ' 한 문단(로마자 °°),
  홀수 쪽 '…경 마침.' → '>> **…**'. 굵게: 굵은 글꼴(KBIZmjoB·KBIZgoB·Bold) 글자 → **…**, 사이의 쉼표·마침표도 넣음.
176쪽 '노¹⁾' 의 위첨자 '1)' → 각주 [^1], 쪽 아래 '1. 노- : …' → [^1]: 노- : …
해설(180~203): 첫 줄 들여쓰기나 줄 사이 18pt 넘게 → 새 문단, 오른쪽 끝까지 찬 줄은 이음(줄 끝 빈칸 글자가 있으면 띄움,
  없으면 붙임 — 낱말 가운데에서 줄이 바뀜). 절 제목(13pt, 두 줄은 이음) → '## ', '1. 진리의 힘'(11pt 굵게) → '## ',
  제목 아래 '_ 경을 듣고자 …'(10pt 굵게) → '**…**'.
구분 쪽(175·179)의 오른쪽 맞춤 목록 → '>> ', 9쪽 경 목록은 왼쪽 정렬(운영자 요청 2026-12-22), 차례(6~7) → '%% '(쪽 번호 ' | ').
넣지 않은 그림: 새·나뭇잎·꽃 꾸밈, 구분 쪽 무늬 띠, 제목 앞 꽃 표시. 1쪽 부처님 그림은 넣음(DL-0085-buddha.png).
"""
import sys, os, re, json, collections, unicodedata
import fitz

PDF = sys.argv[1]
VERIFY = '--verify' in sys.argv
DEBUG = '--debug' in sys.argv
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ID, ED = 'DL-0085', '초판 2쇄'
D = fitz.open(PDF)
PW = D[0].rect.width
SKIP = {2, 4, 8, 174, 178}
NONAME = {204, 205}
def label(pn): return '' if pn in NONAME else f'{pn}쪽'
BUDDHA = '/uploads/DL-0085-buddha.png'

MAC = {'a': 'ā', 'i': 'ī', 'ı': 'ī', 'u': 'ū', 'A': 'Ā', 'I': 'Ī', 'U': 'Ū'}
DOTB = {'d': 'ḍ', 't': 'ṭ', 'n': 'ṇ', 'l': 'ḷ', 'm': 'ṃ', 'D': 'Ḍ', 'T': 'Ṭ', 'N': 'Ṇ', 'L': 'Ḷ', 'M': 'Ṃ'}
DOTA = {'n': 'ṅ', 'm': 'ṁ', 'N': 'Ṅ', 'M': 'Ṁ'}
TIL = {'n': 'ñ', 'N': 'Ñ'}
LOG = collections.Counter()
# 인쇄본 줄 사이가 넓지만 같은 게송인 곳 (38쪽 28번 게송 둘째 줄 — 쪽 그림으로 확인)
SAMEPARA = {(38, '붐마-니 ')}
# 교정 (운영자 결정, 2026-12-22) — 인쇄본 오자: (PDF 쪽, 인쇄본, 고친 글)
LEFTDIV = {9}   # 구분 쪽 가운데 왼쪽 정렬로 볼 쪽 (운영자 요청, 2026-12-22)
FIXES = [(172, 'Pubaṇhasuttaṃ', 'Pubbaṇhasuttaṃ'),
         (9, 'Mettasutta _자애경', 'Mettasutta _ 자애경'),
         (9, '보배경 _ 라따나숟따 Ratanasutta', '라따나숟따 Ratanasutta _ 보배경'),
         (90, 'anāthapiṇḍkassa', 'anāthapiṇḍikassa')]
JOINS = []


def islat(ch): return (ch.isascii() and ch.isalpha()) or ch == 'ı'
def isbold(f): return f.startswith('KBIZmjoB') or f.startswith('KBIZgoB') or 'Bold' in f
def latfont(f): return 'Times' in f or f.startswith('KBIZmjoM')


def glyphs(pn):
    out = []
    for t in D[pn - 1].get_texttrace():
        if t['type'] == 3: continue
        for c in t['chars']:
            x0, y0, x1, y1 = c[3]
            out.append(dict(i=len(out), c=chr(c[0]), font=t['font'], size=round(t['size'], 1), x=c[2][0], y=c[2][1],
                            x0=x0, x1=x1, y0=y0, y1=y1))
    return out


def decode(pn):
    """글자 목록 → 부호를 합친 글자 목록 (뺀 부호 글자는 drop) + 부호 수"""
    G = glyphs(pn); acc = collections.Counter()
    for g in G:
        if g['c'] == '\xad': g['drop'] = 'shy'
        elif g['c'] == '1' and g['size'] < 8 and latfont(g['font']): g['c'] = 'ı'
    seq = [g for g in G if not g.get('drop')]
    def ovl(g, b): return min(g['x1'], b['x1'] + 0.8) - max(g['x0'], b['x0'] - 0.8) > 0
    def near(g):
        cx = (g['x0'] + g['x1']) / 2; best = None
        for b in seq:
            if b is g or not islat(b['c']) or (b['size'] < 8 and b['c'] != 'ı'): continue
            if not (b['x0'] - 0.6 <= cx <= b['x1'] + 0.6): continue
            dy = b['y'] - g['y']
            if abs(dy) > 12: continue
            sc = abs(cx - (b['x0'] + b['x1']) / 2) + abs(dy) * 0.3
            if best is None or sc < best[0]: best = (sc, b)
        return best[1] if best else None
    for i, g in enumerate(seq):
        ch = g['c']
        if not (ch in '_~' or (ch == '.' and latfont(g['font']))): continue
        cand = None
        if ch == '.':
            for h in seq[i + 1:i + 3]:
                if h['c'].strip(): cand = h; break
        else:
            for h in reversed(seq[max(0, i - 3):i]):
                if h['c'].strip(): cand = h; break
        if cand is None or not islat(cand['c']) or not ovl(g, cand) or abs(cand['y'] - g['y']) > 12:
            cand = near(g)
            if cand is None: continue
        dy = cand['y'] - g['y']
        k = None
        if ch == '_' and dy > 2.5: k = 'mac'
        elif ch == '~' and dy > 1.5: k = 'til'
        elif ch == '.' and -3.5 < dy < -1.2: k = 'db'
        elif ch == '.' and 3 < dy < 9.5: k = 'da'
        if k: cand.setdefault('acc', []).append(k); g['drop'] = k
    for g in G:
        for a in g.get('acc', []):
            m = {'mac': MAC, 'til': TIL, 'db': DOTB, 'da': DOTA}[a]
            if g['c'] in m: g['c'] = m[g['c']]; acc[a] += 1
            else: LOG['부호 못 붙임'] += 1; print('  ! 부호', pn, a, g['c'])
    return G, acc


def page_lines(pn):
    G, acc = decode(pn)
    G = [g for g in G if not g.get('drop')]
    lines = []
    word = lambda c: c.isalnum() or '가' <= c <= '힣'
    for g in sorted([g for g in G if word(g['c'])], key=lambda g: g['y']):
        for L in lines:
            if abs(L['y'] - g['y']) < 2.2: L['g'].append(g); break
        else: lines.append(dict(y=g['y'], g=[g]))
    for g in G:
        if word(g['c']): continue
        best = min(lines, key=lambda L: abs(L['y'] - g['y']), default=None)
        if best and abs(best['y'] - g['y']) < 5:
            # 한글 글꼴의 가운데로 올린 '.' (탐.진.치) → '·'
            if g['c'] == '.' and not latfont(g['font']) and best['y'] - g['y'] > 2.5: g['c'] = '·'; LOG['가운뎃점'] += 1
            best['g'].append(g)
        elif g['c'].strip(): lines.append(dict(y=g['y'], g=[g]))
    out = []
    for L in sorted(lines, key=lambda L: L['y']):
        gs = sorted(L['g'], key=lambda g: (round(g['x'], 1), g['i']))
        ns = [g for g in gs if g['c'].strip()]
        keep = []
        for g in gs:
            if not g['c'].strip() and any(min(g['x1'], h['x1']) - max(g['x0'], h['x0']) > 0.45 * (g['x1'] - g['x0']) for h in ns if not h['font'].startswith('Monotype')):
                continue
            keep.append(g)
        ns = [g for g in keep if g['c'].strip()]
        if not ns: continue
        L['g'] = keep; L['x0'] = ns[0]['x0']; L['x1'] = max(g['x1'] for g in ns)
        L['size'] = max(g['size'] for g in ns)
        L['tail'] = keep[-1]['c'] != ' ' and False
        L['endsp'] = not keep[-1]['c'].strip()
        out.append(L)
    return out, acc


def is_italic_line(t): return bool(re.search(r'닏티|niṭṭhit', t))


def render(L, italic=False):
    """줄 → 글(굵게·기울임 표시, 빈칸 하나로)"""
    gs = L['g']; parts = []; prev = None
    for g in gs:
        if prev is not None and g['c'].strip() and prev['c'].strip():
            gap = g['x0'] - prev['x1']
            if gap > 0.3 * min(g['size'], prev['size']): parts.append((' ', None))
        parts.append((g['c'], g))
        prev = g
    # 굵게 묶음: 굵은 글자 사이의 굵지 않은 문장부호·빈칸도 굵게
    flags = []
    for ch, g in parts:
        if g is None or not ch.strip(): flags.append(None)
        elif isbold(g['font']): flags.append(True)
        elif not (ch.isalnum() or '가' <= ch <= '힣'): flags.append(None)
        elif ch.isdigit(): flags.append('d')
        else: flags.append(False)
    # None 은 앞뒤가 모두 굵으면 굵게
    n = len(flags)
    for i in range(n):        # 굵은 글자 사이 숫자(2010년)는 굵게
        if flags[i] == 'd':
            l = next((flags[j] for j in range(i - 1, -1, -1) if flags[j] not in (None, 'd')), None)
            r = next((flags[j] for j in range(i + 1, n) if flags[j] not in (None, 'd')), None)
            flags[i] = bool(l and r)
    res = list(flags)
    for i in range(n):
        if flags[i] is None:
            l = next((flags[j] for j in range(i - 1, -1, -1) if flags[j] is not None), None)
            r = next((flags[j] for j in range(i + 1, n) if flags[j] is not None), None)
            res[i] = bool(l and (r or r is None and parts[i][0].strip())) or bool(l is None and r and parts[i][0].strip())
    runs = []
    for (ch, g), bb in zip(parts, res):
        if runs and runs[-1][0] == bb: runs[-1][1] += ch
        else: runs.append([bb, ch])
    s = ''
    for bb, t in runs:
        if bb and t.strip():
            m = re.match(r'^(\s*)(.*?)(\s*)$', t, re.S)
            s += m.group(1) + '**' + m.group(2) + '**' + m.group(3)
        else: s += t
    s = re.sub(r'\*\*(\s*)\*\*', r'\1', s)
    s = re.sub(r'\*\*([^\w가-힣*]+)\*\*', r'\1', s)      # 문장부호만 굵은 것(줄 끝 '-')은 그대로
    s = re.sub(r'\s+', ' ', s).strip()
    if italic and not re.search(r'[가-힣]', s): s = '°°' + s + '°°'
    return s


def is_foot(L): return L['y'] > 458 or L['x1'] < 0 or L['x0'] > PW


CH = []          # (PDF 쪽, 장 이름)
SUBS = []        # (PDF 쪽, at)


def verse_page(pn, lines):
    """경 쪽(짝수 빠알리 / 홀수 번역), 회향"""
    paras = []; cur = None; prev = None; heads = []
    i = 0
    fn = []
    while i < len(lines):
        L = lines[i]; t = ''.join(g['c'] for g in L['g']).strip()
        # 176쪽 위첨자 각주 표시 '1)'
        if re.fullmatch(r'\d\)', t) and L['size'] >= 11:
            fn.append((L, t[0])); i += 1; continue
        # 제목 (13pt 이상, 쪽 위)
        if L['size'] >= 12 and L['y'] < 160:
            h = [L]
            while i + 1 < len(lines) and lines[i + 1]['size'] >= 12 and lines[i + 1]['y'] - lines[i]['y'] < 22 \
                    and not re.match(r'\d+\)$', ''.join(g['c'] for g in lines[i + 1]['g']).strip()):
                i += 1; h.append(lines[i])
            txt = re.sub(r'\*\*', '', ' '.join(render(x) for x in h))
            txt = re.sub(r'\s+', ' ', txt).replace(' _', ' _').strip()
            txt = re.sub(r'\s+', ' ', txt.replace('회  향', '회 향'))
            paras.append('## ' + txt); heads.append(txt); cur = None; prev = h[-1]; i += 1; continue
        # 쪽 아래 각주 글
        if pn == 176 and re.match(r'1\.\s', t) and L['y'] > 400:
            body = render(L)
            body = re.sub(r'^\*\*1\.\s*', '**', body)
            paras.append(('FN', f'[^1]: {body}')); i += 1; continue
        txt = render(L, is_italic_line(t))
        for (F, num) in fn:     # 각주 표시를 이 줄의 그 자리에
            if F['y'] < L['y'] and L['y'] - F['y'] < 8:
                x = F['x0']; pos = 0; acc = ''
                plain = ''.join(g['c'] for g in L['g'])
                k = max((j for j, g in enumerate(L['g']) if g['x1'] <= x + 1), default=-1)
                frag = ''.join(g['c'] for g in L['g'][:k + 1]).strip()
                # 렌더한 글에서 frag 끝을 찾음(굵게 표시 무시)
                flat = txt.replace('**', ''); j = flat.find(re.sub(r'\s+', ' ', frag)) + len(re.sub(r'\s+', ' ', frag))
                # flat 의 j 자리를 txt 자리로
                c = 0; q = 0
                while c < j and q < len(txt):
                    if txt.startswith('**', q): q += 2; continue
                    q += 1; c += 1
                rest = txt[q:]
                if rest.startswith(' ') and not plain[len(''.join(g['c'] for g in L['g'][:k + 1])):].startswith(' '): rest = rest[1:]
                txt = txt[:q] + f'[^{num}]' + rest
                LOG['각주 표시'] += 1
        fn = [f for f in fn if not (f[0]['y'] < L['y'] and L['y'] - f[0]['y'] < 8)]
        right = L['x1'] > 250 and L['x0'] > 150 and (pn % 2 == 1 and '마침' in t or is_italic_line(t))
        num = bool(re.match(r'\d+(\s*-\s*\d+)?\.', t)) and L['x0'] < 82
        gap = (L['y'] - prev['y']) if prev is not None else 999
        if right:
            if cur is not None and cur[0] == 'R' and gap < 12: cur[1].append(txt)
            else: cur = ['R', [txt]]; paras.append(cur)
        elif cur is None or cur[0] != 'V' or num or (gap > 26 and (pn, t[:5]) not in SAMEPARA):
            cur = ['V', [txt]]; paras.append(cur)
        else: cur[1].append(txt)
        prev = L; i += 1
    out = []
    for p in paras:
        if isinstance(p, str): out.append(p)
        elif isinstance(p, tuple): out.append(p[1])
        elif p[0] == 'R': out.append('>> ' + '\n'.join(p[1]))
        else: out.append('\n'.join(p[1]))
    return out, heads


def prose_page(pn, lines):
    """해설 180~203"""
    left = min(L['x0'] for L in lines if L['size'] < 10.5) if any(L['size'] < 10.5 for L in lines) else 70.9
    right = max(L['x1'] for L in lines if L['size'] < 10.5) if any(L['size'] < 10.5 for L in lines) else 292
    paras = []; cur = None; prev = None; i = 0; heads = []
    while i < len(lines):
        L = lines[i]; t = ''.join(g['c'] for g in L['g']).strip()
        if L['size'] >= 12:
            h = [L]
            while i + 1 < len(lines) and lines[i + 1]['size'] >= 12 and lines[i + 1]['y'] - lines[i]['y'] < 22:
                i += 1; h.append(lines[i])
            txt = re.sub(r'\s+', ' ', ' '.join(render(x).replace('**', '') for x in h)).strip()
            paras.append('## ' + txt); heads.append(txt); cur = None; prev = h[-1]; i += 1; continue
        bold_all = all(isbold(g['font']) for g in L['g'] if g['c'].strip() and (g['c'].isalnum() or '가' <= g['c'] <= '힣'))
        if bold_all and L['size'] >= 11:           # '1. 진리의 힘'
            txt = render(L).replace('**', '')
            paras.append('## ' + txt); heads.append(txt); cur = None; prev = L; i += 1; continue
        if bold_all and t.startswith('_'):        # 제목 아래 '_ 경을 듣고자 …' (두 줄이면 한 문단)
            sub = [render(L)]
            while i + 1 < len(lines) and lines[i + 1]['y'] - lines[i]['y'] < 20 and \
                    all(isbold(g['font']) for g in lines[i + 1]['g'] if g['c'].strip()):
                i += 1; sub.append(render(lines[i]))
            paras.append('\n'.join(sub)); cur = None; prev = lines[i]; i += 1; continue
        txt = render(L)
        gap = (L['y'] - prev['y']) if prev is not None else 999
        indent = L['x0'] > left + 4
        short = prev is not None and prev['x1'] < right - 12      # 앞 줄이 덜 참 → 새 문단
        if cur is None or gap > 18 or indent or short:
            cur = [txt]; paras.append(cur); full = L['x1'] > right - 3
        else:
            sep = ' ' if prev['endsp'] or re.search(r'[.!?]$', cur[-1]) else ''
            if not sep: JOINS.append((pn, cur[-1][-12:], txt[:12]))
            cur[-1] = cur[-1] + sep + txt
        cur_full = L['x1'] > right - 3
        if not cur_full and cur is not None: cur = None if False else cur
        prev = L; i += 1
    return [p if isinstance(p, str) else ' '.join(p) for p in paras], heads


def divider_page(pn, lines):
    paras = []; cur = None; prev = None; title = None
    for L in lines:
        if L['size'] >= 13 and title is None and L['y'] < 345 and re.match(r'\d _', ''.join(g['c'] for g in L['g']).strip()):
            title = re.sub(r'\s+', ' ', render(L).replace('**', '').replace('회  향', '회 향')).strip()
            paras.append('## ' + title); prev = L; cur = None; continue
        txt = render(L).replace('**', '')
        gap = (L['y'] - prev['y']) if prev is not None else 999
        if cur is not None and gap < 15: cur.append(txt)
        else: cur = [txt]; paras.append(cur)
        prev = L
    pre = '' if pn in LEFTDIV else '>> '
    return [pre + '\n'.join(p) if isinstance(p, list) else p for p in paras], title


def toc_page(pn, lines):
    paras = []; rows = []; prev = None
    for L in lines:
        t = ''.join(g['c'] for g in L['g']).strip()
        txt = render(L)
        if pn == 6 and L['y'] < 120:            # '빠 릳 따 Paritta'
            paras.append(re.sub(r'(Paritta)', r'°°\1°°', txt)); continue
        if re.match(r'\d _', t):
            if rows: rows.append('~')
            rows.append('**' + re.sub(r'\s+', ' ', txt.replace('**', '')).strip() + '**'); prev = L; continue
        plain = txt.replace('**', '')
        m = re.match(r'(.*?)\s+(\d+)$', plain)
        gap = (L['y'] - prev['y']) if prev is not None else 999
        if rows and rows[-1].startswith('- ') and gap < 14 and plain.startswith('_'):
            # 둘째 줄(부제) — 앞 줄에 이음, 쪽 번호가 이 줄에 있으면 그 번호
            body, pg = (m.group(1), m.group(2)) if m else (plain, None)
            r = rows[-1]
            if ' | ' in r:
                a, b = r.rsplit(' | ', 1); rows[-1] = f'{a} {body} | {b}'
            else: rows[-1] = f'{r[2:] and r} {body}' + (f' | {pg}' if pg else '')
        else:
            body, pg = (m.group(1), m.group(2)) if m else (plain, None)
            rows.append('- ' + body + (f' | {pg}' if pg else ''))
        prev = L
    rows = [re.sub(r'^- - ', '- ', r) for r in rows]
    paras.append('%% ' + '\n'.join(rows))
    return paras


def simple_page(pn, lines, center=False, gapnew=22):
    paras = []; cur = None; prev = None
    for L in lines:
        txt = render(L)
        gap = (L['y'] - prev['y']) if prev is not None else 999
        if cur is not None and gap < gapnew: cur.append(txt)
        else: cur = [txt]; paras.append(cur)
        prev = L
    return [(':: ' if center else '') + '\n'.join(p) for p in paras]


def build():
    pages = []; acc_tot = collections.Counter()
    sut_heads = {}
    for pn in range(1, D.page_count + 1):
        if pn in SKIP: continue
        lines, acc = page_lines(pn)
        acc_tot += acc
        lines = [L for L in lines if not is_foot(L)]
        if pn == 3: lines = [L for L in lines if ''.join(g['c'] for g in L['g']).strip().strip('. ')]
        if DEBUG:
            os.makedirs(os.path.join(REPO, 'tools/out/dl0085'), exist_ok=True)
            with open(os.path.join(REPO, f'tools/out/dl0085/{pn:03d}.txt'), 'w') as f:
                for L in lines:
                    f.write(f"{L['y']:.1f} {L['x0']:.1f}-{L['x1']:.1f} {L['size']} {L['g'][0]['font'][:10]} | {render(L)}\n")
        if pn == 1:
            ps = [f'![#부처님]({BUDDHA})']
            for L in lines:
                t = render(L)
                if 'Paritta' in t and 'kamma' not in t: ps.append('^^ °°' + t.replace(' ', '') + '°°')
                elif 'kamma' in t: ps.append(':: °°' + t + '°°')
                else: ps.append(':: ' + t)
            CH.append((pn, '속표지'))
        elif pn == 3:
            ps = [':: ' + '\n'.join(render(L) for L in lines[:-1]), ':: ' + render(lines[-1])]; CH.append((pn, '예경문'))
        elif pn == 5:
            ps = simple_page(pn, lines); CH.append((pn, '발원문'))
        elif pn in (6, 7):
            ps = toc_page(pn, lines)
            if pn == 6: CH.append((pn, '차례'))
        elif pn in (9, 175, 179):
            ps, title = divider_page(pn, lines); CH.append((pn, title))
        elif pn == 204:
            ps = simple_page(pn, lines, gapnew=24); CH.append((pn, '판권지'))
        elif pn == 205:
            ps = [':: ' + '\n'.join(render(L) for L in lines if L['y'] < 300),
                  '\n'.join(render(L) for L in lines if L['y'] >= 300)]
        elif 180 <= pn <= 203:
            ps, heads = prose_page(pn, lines)
            for h in heads:
                if pn == 180 and h == '빠릳따 해설': CH.append((pn, h))
                else: SUBS.append((pn, h))
        else:
            ps, heads = verse_page(pn, lines)
            if heads:
                if pn == 10:
                    CH.append((pn, f'{heads[0]} : {heads[1]}'))
                elif pn == 176: CH.append((pn, heads[0]))
                else: CH.append((pn, heads[0]))
        for fp, a, b in FIXES:
            if fp == pn:
                n = sum(p.count(a) for p in ps)
                if n != 1: sys.exit(f'교정 자리를 못 찾음: {pn}쪽 {a} ({n})')
                ps = [p.replace(a, b) for p in ps]; LOG['교정'] += 1
        pages.append((pn, ps))
    return pages, acc_tot


def _norm(s):
    s = re.sub(r'\[\^[\w-]+\]', '', s)
    s = re.sub(r'^(## |\^\^ |:: |>> |\+\+ |\|\| |%% |-+ )', '', s)
    s = s.replace('**', '').replace('°°', '')
    return re.sub(r'[\s　.,;:!?“”‘’"\'()\[\]「」『』·․ㆍ\-–—~_|]', '', s)


LY_N = ['']


def lineys(text, idx):
    """양쪽으로 보기 줄 맞춤 자료 (운영자 요청, 2026-12-22 — 『테라와다 불교의범』과 같은 방식):
    {쪽 순번: [[문단마다 줄의 인쇄본 높이(pt)…]…]} — app.js sprAlign 이 왼쪽·오른쪽 줄 높이를 맞춤."""
    import difflib
    parts = re.split(r'^=== *(.*?) *===$', text, flags=re.M)
    pn_of = {k: pn for pn, k in idx.items()}
    ly = {}; found = total = 0
    for n in range(1, len(parts) // 2 + 1):
        pn = pn_of.get(n)
        if pn is None: continue
        lines, _ = page_lines(pn)
        P = [(round(L['y'], 1), _norm(render(L))) for L in lines if not is_foot(L)]
        P = [x for x in P if x[1]]
        ptr = 0; res = []
        for para in [q for q in (x.strip() for x in re.split(r'\n\s*\n', parts[2 * n])) if q]:
            ys = []
            for line in para.split('\n'):
                a = _norm(line)
                if not a or line.startswith('![') or line.startswith('[^'): ys.append(None); continue
                total += 1; hit = None
                for j in range(ptr, min(len(P), ptr + 40)):
                    b = P[j][1]; k = min(6, len(a), len(b))
                    if a[:k] == b[:k] or difflib.SequenceMatcher(None, a[:20], b[:20]).ratio() > 0.72: hit = j; break
                if hit is None: ys.append(None); continue
                ys.append(P[hit][0]); ptr = hit + 1; found += 1
            res.append(ys)
        if any(y is not None for r in res for y in r): ly[str(n)] = res
    LY_N[0] = f'{found}/{total}'
    return ly


def main():
    pages, acc_tot = build()
    body = []; toc = []; idx = {}
    for k, (pn, ps) in enumerate(pages, 1):
        idx[pn] = k
        fns = [p for p in ps if p.startswith('[^')]
        ps = [p for p in ps if not p.startswith('[^')] + fns
        body.append(f'=== {label(pn)} ===')
        body.append('\n\n'.join(ps))
    for pn, t in CH: toc.append({'title': t, 'page': idx[pn], 'sub': False})
    for pn, h in SUBS:
        toc.append({'title': '  ' + h, 'page': idx[pn], 'sub': True, 'at': h})
    toc.sort(key=lambda x: (x['page'], x['sub']))
    text = '\n'.join(body).rstrip() + '\n'
    out = {'book': ID, 'edition': ED, 'spread': True, 'toc': toc,
           'images': [{'image': BUDDHA, 'caption': ''}], 'body': text}
    keep = dict(LOG); out['ly'] = lineys(text, idx); LOG.clear(); LOG.update(keep); LOG['줄 높이'] = LY_N[0]
    p = os.path.join(REPO, 'content/texts', ID + '.json')
    old = json.load(open(p)) if os.path.exists(p) else {}
    for k in ('say', 'audio_fix', 'p_site', 'fn_site'):
        if k in old: out[k] = old[k]
    json.dump(out, open(p, 'w'), ensure_ascii=False, indent=2)
    print('쪽', len(pages), '장', len(CH), '절', len(SUBS), '부호', dict(acc_tot), dict(LOG))
    if DEBUG:
        with open(os.path.join(REPO, 'tools/out/dl0085/joins.tsv'), 'w') as f:
            for j in JOINS: f.write('\t'.join(map(str, j)) + '\n')
    if VERIFY: verify(text, pages)


def skel(s):
    out = []
    for ch in s:
        if not ch.strip(): continue
        if '가' <= ch <= '힣': out.append(ch); continue
        out.extend(c for c in unicodedata.normalize('NFD', ch) if not unicodedata.combining(c))
    return out


def verify(text, pages):
    bad = 0
    segs = re.split(r'(?m)^=== .*? ===$', text)[1:]
    for (pn, _), seg in zip(pages, segs):
        s = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', seg)
        s = re.sub(r'\[\^\d+\]:?', '', s)
        s = re.sub(r'(?m)^(?:## |\^\^ |:: |>> |%% )', '', s)
        s = re.sub(r'(?m)^~$', '', s)
        s = re.sub(r'(?m)^- ', '', s) if pn in (6, 7) else s
        s = s.replace(' | ', ' ').replace('**', '').replace('°°', '').replace('·', '.')
        got = collections.Counter(skel(s))
        G, acc = decode(pn)
        foot = {id(g) for g in G if g['y'] > 458 or g['x1'] < 0 or g['x0'] > PW or (pn == 3 and g['c'] == '.' and g['y'] < 230)}
        want = collections.Counter()
        for g in G:
            if g.get('drop') or id(g) in foot or not g['c'].strip(): continue
            for ch in skel(g['c'].replace('ı', 'i')): want[ch] += 1
        want['.'] += want.pop('·', 0)
        if pn == 176: want.subtract({'1': 2, ')': 1, '.': 1})
        for fp, a, b in FIXES:
            if fp == pn: want.update(skel(b)); want.subtract(skel(a))
        want = +want
        if got != want:
            bad += 1
            print(f'  ✗ {pn}쪽', dict(got - want), dict(want - got))
        # 부호 수
        nacc = collections.Counter()
        for ch in unicodedata.normalize('NFD', ''.join(c for c in s if not '가' <= c <= '힣')):
            if ch == '\u0304': nacc['mac'] += 1
            elif ch == '\u0303': nacc['til'] += 1
            elif ch == '\u0323': nacc['db'] += 1
            elif ch == '\u0307': nacc['da'] += 1
        if +nacc != +acc:
            bad += 1; print(f'  ✗ {pn}쪽 부호', dict(nacc), dict(acc))
    print('원문 대조:', '다른 쪽 0 ✓' if not bad else f'다른 쪽 {bad}')


if __name__ == '__main__':
    main()
