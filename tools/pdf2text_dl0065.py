"""『사후세계의 갈림길 — 임종시에 보이는 다섯 가지 환상』(DL-0065, 라스뜨라빨 지음, 우철환 옮김, 고요한소리 보리수잎·서른여섯 2판 2쇄 2025) PDF → content/texts/DL-0065.json
  python3 tools/pdf2text_dl0065.py 책.pdf

『거룩한 마음가짐』(DL-0064, 같은 보리수잎 조판) 도구를 바탕으로 함.
PDF 50쪽 (InDesign 20.0, 판권지: 초판 1쇄 2000년 10월 20일, 2판 2쇄 2025년 6월 30일). PDF 쪽 = 인쇄 쪽 + 1. 쪽 이름은 쪽 아래 인쇄된 번호(7~37쪽).
앞쪽: PDF 1 앞표지(넣지 않음), 2 속표지(보리수잎 바탕 그림·고요한소리 글씨 그림은 넣지 않음, 'ㅣ' → '|'), 3 빈 쪽(넣지 않음), 4 원서 속표지(`>> `, 굵은 글꼴은 `**`),
      5 일러두기, 6 차례(`%% ` — 경기바탕 B 줄은 굵게 `제목 | 쪽`, 벌어진 줄 사이 `~`, 인쇄된 '저자 소개 。 39' 꼴은 그대로), 7 빈 쪽(넣지 않음).
본문 PDF 8~38(7~37쪽), PDF 39 빈 쪽(38쪽 — 번호는 인쇄되지 않았으나 37·39 사이라 '38쪽'으로 둠, 글 없음),
PDF 40 저자 소개(번호가 인쇄되지 않았으나 차례에 '저자 소개 。 39' → 39쪽).
뒤쪽: PDF 41~48 〈고요한소리〉 안내·도서 목록은 넣지 않음(DL-0062·0063·0064 와 같게), 49 판권지, 50 뒤표지(값) 넣지 않음.
본문 KoPubBatangLight 10.4, 줄 사이 21pt, 짝수 PDF 쪽(홀수 인쇄 쪽) 왼쪽 56.7 · 홀수 PDF 쪽 42.5, 글 너비 212.8, 첫 줄 들여쓰기 +11.4.
 - 장 제목 경기바탕 B 13.9 → 장('들어가는 말'·'임종시에 보이는 다섯 가지 환상'). 소제목은 없음.
 - 산문: 첫 줄 들여쓰기나 벌어진 줄 사이로 새 문단, 그 밖은 이어 붙임(글자층에 낱말 끝 빈칸이 들어 있어 그대로 이음). 쪽을 넘는 문단은 앞 쪽에 이어 붙임.
 - 18쪽 괄호 글 '(후일 내가 … 것이었다.)' 은 작은 글자(9.0)로 인쇄되었으나 문단 가운데에 이어지는 글 → 같은 문단에 그대로(글자 크기 표시는 하지 않음).
 - 11~12쪽 즈나니쉬와르 큰스님의 게송(경기바탕 B 10.0, 들여 씀) → `++ **…**` 줄마다, 쪽을 넘어 한 묶음.
 - 8쪽 '라스뜨라빨 합장'(오른쪽 맞춤, KoPubWorldBatangPM — Medium 이라 굵게 하지 않음) → `>> `.
 - 33쪽 가운데 '＊ ＊ ＊' → `:: ＊ ＊ ＊` (전각 별표는 인쇄본 그대로).
 - 로마자 빠알리어는 이탤릭 글꼴(TimesNewRomanPS-Italic) → °°…°°. 각주 3 의 kamma-nimitta 는 바로 선 글꼴로 인쇄되어 그대로 둠.
 - 34쪽 줄 끝 '[有身見' + 다음 줄 'sakkāya-diṭṭhi]' 는 글자층에 빈칸이 없으나 책 안 꼴('[疑心 vicikicchā]'·'[戒禁取 sīlabbata-parāmāsa]')대로 한 칸 띄움.
각주 번호(KoPubDotumPB 6.9 위첨자) → [^n], 쪽 아래 각주(구분선 아래, 번호 KoPubDotumPB 7.9 + 8.4) → [^n]: …, 다음 쪽으로 넘어간 각주는 이어 붙임.
"""
import sys, re, json, os, collections
import fitz

pdf = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, ED = 'DL-0065', '2판 2쇄'
src = fitz.open(pdf)
log = collections.Counter()
def is_ref(s):
    return s['font'].startswith('KoPubDotumPB') and s['size'] < 7.5 and s['text'].strip().isdigit()
def is_bold(s): return 'PB' in s['font'] or 'Bold' in s['font'] or s['font'].startswith('GyeonggiBatangB')


def is_ital(s, n):
    return ('Italic' in s['font'] or s['font'].endswith('-It')) and bool(s['text'].strip())


def vlines(n):
    """한 쪽의 줄(같은 높이 조각은 한 줄로). [y아래, x0, x1, spans, y가운데] — 각주 번호(위첨자)만 있는 조각은 가장 가까운 줄에 붙임"""
    L = []; S = []
    for b in src[n - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [dict(s, n=n) for s in l['spans'] if s['text']]
            if not ''.join(s['text'] for s in sp).strip(): continue
            x0, y0, x1, y1 = l['bbox']
            base = [s['origin'][1] for s in sp if s['text'].strip() and not is_ref(s)]
            if base:
                b0 = max(base, key=base.count) if len(set(base)) > 1 else base[0]
                y1 = b0 + 3; y0 = b0 - 9
            r = [y1, x0, x1, sp, (y0 + y1) / 2]
            (S if all(is_ref(s) or not s['text'].strip() for s in sp) else L).append(r)
    L.sort(key=lambda r: r[4])
    out = []
    for r in L:
        if out and abs(out[-1][4] - r[4]) < 3:
            o = out[-1]; o[3] = o[3] + r[3]; o[1] = min(o[1], r[1]); o[2] = max(o[2], r[2]); o[0] = max(o[0], r[0])
        else: out.append(r)
    for r in S:
        if not out: out.append(r); continue
        o = min(out, key=lambda q: abs(q[4] - r[4]) + (0 if q[1] <= r[1] + 1 else 50))
        o[3] = o[3] + r[3]; o[2] = max(o[2], r[2])
    for o in out:
        o[3].sort(key=lambda s: s['bbox'][0])
    return out


def text_of(spans, refs=True, gap=False, bold=False):
    """조각 → 글. 각주 번호 [^n], 기울임 °°…°°, 굵게 **…**(bold=True 일 때만). gap: 떨어져 놓인 조각 사이에 빈칸(판권지 표)"""
    o = ''; seg = ''; sty = (False, False); px = None
    def flush():
        nonlocal o, seg
        if seg:
            a = seg[:len(seg) - len(seg.lstrip())]; z = seg[len(seg.rstrip()):]; m = seg.strip()
            if m:
                if sty[0]: m = '°°' + m + '°°'
                if sty[1]: m = '**' + m + '**'
                o += a + m + z
            else: o += seg
            seg = ''
    for s in spans:
        t = re.sub('[\x07\r]', '', s['text']).replace('\n', ' ').replace('\t', ' ')
        if gap and px is not None and s['bbox'][0] - px > 3 and not (o + seg).endswith(' ') and not t.startswith(' '):
            t = ' ' + t
        px = s['bbox'][2]
        if refs and is_ref(s):
            flush(); sty = (False, False); o += f'[^{t.strip()}]'; log['각주 번호'] += 1; continue
        st = (is_ital(s, s['n']), bool(bold and is_bold(s)))
        if not t.strip(): seg += t; continue
        if st != sty: flush(); sty = st
        seg += t
    flush()
    return o.replace('°°°°', '').replace('****', '')


def kind(r):
    sp = [s for s in r[3] if s['text'].strip() and not is_ref(s)]
    if not sp: return 'B'
    big = max([s for s in sp if 'Times' not in s['font']] or sp, key=lambda s: len(s['text'].strip()))
    f, z = big['font'], round(big['size'], 1)
    if f.startswith('GyeonggiBatangB') and z >= 13: return 'H1'
    if f.startswith('KoPubBatangPB') and 11 <= z < 12: return 'H2'
    if f.startswith('KoPubBatangPB') and 10.5 <= z < 11: return 'SUB'
    if max(s['size'] for s in sp) < 8.9: return 'F'
    if f.startswith('GyeonggiBatangB') and 9.5 < z < 10.5: return 'Q'   # 11~12쪽 게송
    return 'B'


PAGES = []   # {'lab','paras','fns'}
images = []
chapters = []  # (title, page index, para index)
SUBS = []      # 읽기 목차 아랫단계 (title, page index, para index)
FN = {}
FN_PAGE = {}
last_fn = None


def newpage(lab=''):
    P = {'lab': lab, 'paras': [], 'fns': []}; PAGES.append(P); return P


def add(P, t):
    P['paras'].append(t); return len(P['paras']) - 1


# ---------- 앞쪽 ----------
P = newpage()
L = vlines(2)
P['paras'] = [':: ' + text_of(L[0][3]).strip(), '^^ ' + text_of(L[1][3]).strip(), ':: **' + text_of(L[2][3]).strip() + '**',
              ':: ' + re.sub(r'\s*ㅣ\s*', ' | ', re.sub(r'\s+', ' ', text_of(L[3][3]).strip()))]
chapters.append(('속표지', 0, 0))

P = newpage()
P['paras'] = ['>> ' + text_of(r[3], bold=True).strip() for r in vlines(4)]
chapters.append(('원서 속표지', 1, 0))

P = newpage()
items = []
for r in vlines(5):
    if 'Dotum' in r[3][0]['font']: continue   # '일러두기' 제목 줄은 장 제목으로
    t = text_of(r[3])
    if t.startswith('*'): items.append(re.sub(r'^\*\s+', '* ', t))
    else: items[-1] += t
P['paras'] = [re.sub(r'\s+$', '', x) for x in items]
chapters.append(('일러두기', 2, 0))

P = newpage()
tl = []; py = None
for r in vlines(6):
    t = re.sub(r'\s+', ' ', text_of(r[3], refs=False)).strip()
    if t == '차 례': continue
    f = [s for s in r[3] if s['text'].strip()][0]
    if py is not None and r[0] - py > 45: tl.append('~')
    py = r[0]
    m = re.match(r'(.*?)\s*。\s*(\d+)$', t)
    if f['font'].startswith('GyeonggiBatangB'):
        if m: tl.append(f'- **{m.group(1)}** 。 {m.group(2)}')
        else:
            m = re.match(r'(.*?)\s*(\d+)$', t); tl.append(f'**{m.group(1).strip()}** | {m.group(2)}')
    else: tl.append(f'{m.group(1)} 。 {m.group(2)}')
P['paras'] = ['%% ' + '\n'.join(tl)]
chapters.append(('차례', 3, 0))

# ---------- 본문 (PDF 8~39) ----------
def lastP():
    return next((Q for Q in reversed(PAGES[:-1]) if Q['paras']), None)


QP = set()   # 게송 문단 (쪽 순번, 문단 순번)
prev_last = None   # 앞 쪽 마지막 본문 줄: (mode, 꽉 찼는지)
prev_fn_full = False
JOINS = []
for n in range(8, 40):
    P = newpage(); pi = len(PAGES) - 1
    Lm = 56.7 if n % 2 == 0 else 42.5
    R = Lm + 212.8
    body = []; lab = ''
    for r in vlines(n):
        if r[0] > 375:
            nums = [s['text'].strip() for s in r[3] if s['text'].strip().isdigit()]
            if nums: lab = str(int(nums[-1]))
            continue
        body.append(r)
    if lab and lab != str(n - 1): raise SystemExit(f'PDF {n} 쪽 번호 {lab} — 인쇄 쪽 = PDF 쪽 - 1 이 아님')
    P['lab'] = str(n - 1) + '쪽'
    if not lab: log['번호가 인쇄되지 않은 쪽(번호 넣음)'] += 1
    cur = None; prev = None; fprev = None; mode = None; pmode = None
    for r in body:
        k = kind(r)
        if k == 'F':
            t = text_of(r[3], refs=False)
            m = re.match(r'(\d+)\s+', t)
            if r[3][0]['font'].startswith('KoPubDotumPB') and m:
                last_fn = m.group(1); FN[last_fn] = t[m.end():]; FN_PAGE[last_fn] = pi; P['fns'].append(last_fn)
            else:
                if fprev is None:
                    log['다음 쪽으로 넘어간 각주'] += 1
                    sep = '' if prev_fn_full else '\n'
                else:
                    sep = '' if fprev[2] > R - 14 else '\n'
                if sep: log['각주 안 줄 바꿈'] += 1; t = t.lstrip()
                FN[last_fn] = (FN[last_fn].rstrip(' ') + sep + t) if sep else FN[last_fn] + t
            fprev = r
            continue
        t = text_of(r[3])
        if k == 'H1':
            title = re.sub(r'\s+', ' ', t).strip()
            j = add(P, '## ' + title); chapters.append((title, pi, j))
            cur = None; prev = r; continue
        if re.fullmatch(r'[＊*\s]+', t) and r[1] - Lm > 60:   # 33쪽 가운데 ＊ ＊ ＊
            add(P, ':: ' + re.sub(r'\s+', ' ', t).strip()); log['가운데 별표 줄'] += 1
            cur = None; prev = r; pmode = 'C'; continue
        if r[1] - Lm > 60 and R - r[2] < 12:   # 오른쪽에 찍힌 서명 줄(라스뜨라빨 합장) → >>
            add(P, '>> ' + t.strip()); log['오른쪽 줄(>>)'] += 1
            cur = None; prev = r; pmode = '>'; continue
        gap = r[0] - prev[0] if prev is not None else None
        indent = r[1] - Lm > 8
        mode = 'Q' if k == 'Q' else 'B'
        if cur is None and prev is None and prev_last and lastP():
            if mode == 'Q' and prev_last[0] == 'Q':
                LP = lastP(); LP['paras'][-1] = LP['paras'][-1].rstrip(' ') + '\n' + t.strip()
                JOINS.append((P['lab'], 'Q', t[:20])); log['쪽을 넘어 이은 게송'] += 1
                cur = 'prev'; prev = r; pmode = mode; continue
            if mode == 'B' and prev_last[0] == 'B' and not indent:
                LP = lastP()
                LP['paras'][-1] = LP['paras'][-1] + t if prev_last[1] else LP['paras'][-1].rstrip(' ') + '\n' + t
                JOINS.append((P['lab'], 'B' if prev_last[1] else 'B짧음', t[:20])); log['쪽을 넘어 이어 붙인 문단'] += 1
                cur = 'prev'; prev = r; pmode = mode; continue
        newp = (gap is not None and gap > 30) or cur is None or (mode == 'B' and indent) or mode != pmode
        pmode = mode
        if not newp:
            sep = '' if (mode == 'B' and prev[2] > R - 14) else '\n'   # 산문: 꽉 찬 줄은 이어 붙임, 게송·짧은 줄은 줄 바꿈
            if sep: t = t.strip(); log['문단 안 줄 바꿈(' + mode + ')'] += 1
            if not sep:
                prevt = (lastP()['paras'][-1] if cur == 'prev' else P['paras'][cur])
                if re.search(r'[\u4e00-\u9fff]$', prevt) and re.match(r'(°°)?[A-Za-zāīūṃṅñṭḍṇḷ]', t):
                    t = ' ' + t; log['한자 줄 끝 + 로마자 줄 첫머리 빈칸'] += 1   # 34쪽 '[有身見' / 'sakkāya-diṭṭhi]' — 책 안 꼴 '[疑心 vicikicchā]'
            if cur == 'prev':
                LP = lastP(); LP['paras'][-1] = (LP['paras'][-1].rstrip(' ') + sep + t) if sep else LP['paras'][-1] + t
            else:
                P['paras'][cur] = (P['paras'][cur].rstrip(' ') + sep + t) if sep else P['paras'][cur] + t
            prev = r
            continue
        cur = add(P, t.strip() if mode == 'Q' else t.lstrip(' '))
        if mode == 'Q': QP.add((pi, cur))
        prev = r
    content = [r for r in body if kind(r) in 'BQ']
    prev_last = (mode, content[-1][2] > R - 14) if content and cur is not None else None
    fl = [r for r in body if kind(r) == 'F']
    prev_fn_full = bool(fl) and fl[-1][2] > R - 14

# ---------- 저자 소개 (PDF 40, 39쪽) ----------
P = newpage('39쪽'); pi = len(PAGES) - 1
chapters.append(('저자 소개', pi, 0))
add(P, '## 저자 소개')
R = 56.7 + 212.8
cur = None; prev = None
for r in vlines(40):
    t = text_of(r[3])
    if t.strip() == '저자 소개': continue
    if r[3][0]['font'].startswith('KoPubBatangPM'):   # 이름 줄
        add(P, t.strip()); cur = None; prev = r; continue
    if cur is None: cur = add(P, t.lstrip(' '))
    else:
        sep = '' if prev[2] > R - 14 else '\n'
        P['paras'][cur] = (P['paras'][cur].rstrip(' ') + sep + t.strip()) if sep else P['paras'][cur] + t
    prev = r

# ---------- 판권지 (PDF 49) ----------
P = newpage(); pi = len(PAGES) - 1
chapters.append(('판권지', pi, 0))
prevy = None
rows = sorted(vlines(49), key=lambda r: r[0])
for r in rows:
    t = re.sub(r'[ \t]+', ' ', text_of(r[3], gap=True)).strip()
    if not t: continue
    big = max(r[3], key=lambda s: s['size'])
    if big['size'] > 12: t = '**' + t + '**'
    if r[3][0]['font'].startswith('TimesNewRoman') and prevy is not None and r[0] - prevy < 14 and P['paras']:
        P['paras'][-1] += '\n' + t   # 영어 판권 글 넉 줄은 한 문단
    elif r[1] > 60 and prevy is not None and r[0] - prevy < 16 and P['paras'] and not P['paras'][-1].startswith('**'):
        P['paras'][-1] += '\n' + t   # 연락처 둘째 줄부터·값은 앞 줄에 이어 (같은 칸)
    else:
        add(P, t)
    prevy = r[0]

# ---------- 마무리 ----------
REFPAGE = {}
for i, P in enumerate(PAGES):
    for p in P['paras']:
        for m in re.finditer(r'\[\^(\d+)\]', p): REFPAGE.setdefault(m.group(1), []).append(i)
for f, ii in REFPAGE.items():
    j = FN_PAGE.get(f)
    if j is not None and j not in ii:
        PAGES[j]['fns'].remove(f); PAGES[ii[0]]['fns'].append(f); log['풀이를 번호 쪽으로 옮긴 각주'] += 1
        print('  각주', f, '풀이를', PAGES[j]['lab'], '→', PAGES[ii[0]]['lab'])

for P in PAGES:
    for j, p in enumerate(P['paras']):
        p = re.sub(r'[  ]+$', '', p).replace('\xad', '')
        p = re.sub(r'[  ]+\n', '\n', p)
        if not p.startswith('%% '): p = re.sub(r'(?<=\S)[ ]{2,}(?=\S)', ' ', p)
        p = p.replace('°° °°', ' ').replace('** **', ' ').replace('°°°°', '')   # 줄 끝에서 나뉜 기울임 로마자 이음(52쪽 kamma-paṭisaraṇa)
        if (PAGES.index(P), j) in QP:
            p = '++ ' + '\n'.join('**' + x.strip() + '**' for x in p.strip().split('\n')); log['인용 게송 ++'] += 1
        P['paras'][j] = p
    for f in P['fns']:
        FN[f] = FN[f].replace('°° °°', ' ')
        P['paras'].append(f'[^{f}]: ' + re.sub(r'[  ]+(\n|$)', r'\1', re.sub(r'(?<=\S)[ ]{2,}(?=\S)', ' ', FN[f])).strip())

toc = []
for t, pi, j, sub in sorted([c + (False,) for c in chapters] + [c + (True,) for c in SUBS], key=lambda c: (c[1], c[2])):
    title = re.sub(r'\[\^\d+\]', '', t).replace('**', '').replace('°°', '').strip()
    at = re.sub(r'^## ', '', PAGES[pi]['paras'][j]).split('°°')[0][:20] if j > 0 else None
    toc.append(dict(title=title, page=pi + 1, sub=sub, **({'at': at} if at else {})))

body = ''
for P in PAGES:
    body += (f"=== {P['lab']} ===" if P['lab'] else '=== ===') + '\n\n' + '\n\n'.join(P['paras']) + '\n\n'
body = body.rstrip() + '\n'
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [{'image': u, 'caption': ''} for u in images], 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
[print('  쪽 넘어 이음', j) for j in JOINS]
print(dict(log), '쪽', len(PAGES), '장', len(chapters), '각주', len(FN), '→', out)
