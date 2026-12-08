"""『거룩한 마음가짐 — 사무량심』(DL-0064, 냐나뽀니까 스님 지음, 강대자행 옮김, 고요한소리 보리수잎·다섯 2판 4쇄 2024) PDF → content/texts/DL-0064.json
  python3 tools/pdf2text_dl0064.py 책.pdf

『업-재생-윤회의 가르침』(DL-0063, 고요한소리 법륜) 도구를 바탕으로, 보리수잎 조판(작은 판형)에 맞춤.
PDF 86쪽 (InDesign 2024, 판권지: 초판 1쇄 1987, 2판 4쇄 2024). PDF 쪽 = 인쇄 쪽 + 1. 쪽 이름은 쪽 아래 인쇄된 번호(6~73쪽).
앞쪽: PDF 1 앞표지(넣지 않음), 2 속표지(보리수잎 바탕 그림은 넣지 않음, 'ㅣ' → '|'), 3 빈 쪽(넣지 않음), 4 원서 속표지(`>> `),
      5 일러두기, 6 차례(`%% ` — 경기바탕 B 줄은 굵게, 벌어진 줄 사이 `~`, 인쇄된 '。 27' 꼴은 그대로).
뒤쪽: PDF 75~82 〈고요한소리〉 안내·도서 목록은 넣지 않음(DL-0029·0037·0062·0063 과 같게), 83 판권지, 84·85 빈 쪽, 86 뒤표지(값) 넣지 않음.
본문 KoPubBatangLight 10.4, 줄 사이 21pt, 짝수 쪽 왼쪽 42.5 · 홀수 쪽 56.7, 글 너비 212.8, 첫 줄 들여쓰기 +11.4.
 - 장 제목 경기바탕 B 13.9(두 줄이면 한 제목으로) → 장. 소제목 KoPubBatangPB 11.4('1. 자애[慈 mettā]', 기본 글귀의 '1.') → `## `.
   장 제목 아래 부제(KoPubBatangPB 10.9 '- 네 가지 거룩한 마음가짐 -') → `:: **…**`.
 - 산문: 첫 줄 들여쓰기나 벌어진 줄 사이로 새 문단, 그 밖은 이어 붙임(글자층에 낱말 끝 빈칸이 들어 있어 그대로 이음).
 - 시처럼 줄마다 끊은 글(자애·연민·더불어 기뻐함 PDF 28~48 전부, 평온 50~51쪽 '세상이란, …' 연) → 줄마다 줄 바꿈, 벌어진 줄 사이로 연(문단)을 나눔.
   쪽을 넘는 연은 이어 붙임 — 쪽 끝에서 연이 끝난 곳은 STANZA_END(인쇄 쪽 번호)에.
 - 로마자 빠알리어는 글자를 기울여(글자 행렬 Tm 의 기울기) 찍었음 → °°…°°. 기울이지 않은 영어(PTS·concentration·insight·aversion·emotion)는 그대로.
각주 번호(KoPubDotumPB 6.9 위첨자) → [^n], 쪽 아래 각주(구분선 아래, 번호 KoPubDotumPB 7.9 + 8.4) → [^n]: …, 다음 쪽으로 넘어간 각주는 이어 붙임.
각주 안: 앞 줄이 꽉 찼으면 이어 붙이고, 짧으면 줄 바꿈(각주 5 의 초선·이선·삼선·사선).
"""
import sys, re, json, os, collections
import fitz

pdf = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, ED = 'DL-0064', '2판 4쇄'
src = fitz.open(pdf)
log = collections.Counter()
STANZA_END = {'32', '36', '38', '39', '44', '46'}   # 시 연이 쪽 끝에서 끝나는 인쇄 쪽 (다음 쪽 첫 줄은 새 연) — 32쪽은 쪽이 덜 참, 46쪽은 '이야말로 최상의 사랑/연민' 다음과 같은 짜임,
# 36·38·39·44쪽은 영어 원서(BPS Wheel 6, accesstoinsight)의 문단 나눔으로 확인 (2026-12-08)
SKEW = {}
FIXES = [('‘더불어 기뻐함’ 을 기울일', '‘더불어 기뻐함’을 기울일')]   # 15쪽 줄 끝 빈칸 — 운영자 결정 2026-12-08 (붙임)


def skew_origins(n):
    if n not in SKEW:
        p = src[n - 1]; H = p.rect.height
        c = b''.join(src.xref_stream(x) for x in p.get_contents()).decode('latin1')
        SKEW[n] = [(float(v[4]), H - float(v[5])) for v in (m.group(1).split() for m in re.finditer(r'([-\d. ]+) Tm', c))
                   if len(v) == 6 and float(v[2]) != 0]
    return SKEW[n]


def is_ref(s):
    return s['font'].startswith('KoPubDotumPB') and s['size'] < 7.5 and s['text'].strip().isdigit()
def is_bold(s): return 'PB' in s['font'] or 'Bold' in s['font'] or s['font'].startswith('GyeonggiBatangB')


def is_ital(s, n):
    if 'Times' not in s['font'] or not s['text'].strip(): return False
    ox, oy = s['origin']
    return any(abs(oy - y) < 1.5 and ox - 1.5 <= x <= ox + 4 for x, y in skew_origins(n))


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
    if max(s['size'] for s in sp) < 9.5: return 'F'
    if f.startswith('GyeonggiBatangB') and 9.5 < z < 10.5: return 'Q'   # 인용 게송(〈자애의 경〉 10~11쪽)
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
    if py is not None and r[0] - py > 30: tl.append('~')
    py = r[0]
    m = re.match(r'(.*?)\s*。\s*(\d+)$', t)
    if f['font'].startswith('GyeonggiBatangB'):
        if m: tl.append(f'- **{m.group(1)}** 。 {m.group(2)}')
        else:
            m = re.match(r'(.*?)\s*(\d+)$', t); tl.append(f'**{m.group(1).strip()}** | {m.group(2)}')
    else: tl.append(f'{m.group(1)} 。 {m.group(2)}')
P['paras'] = ['%% ' + '\n'.join(tl)]
chapters.append(('차례', 3, 0))

# ---------- 본문 (PDF 7~74) ----------
def lastP():
    return next((Q for Q in reversed(PAGES[:-1]) if Q['paras']), None)


VERSE_PAGES = set(range(28, 49))
QP = set()   # 인용 게송 문단 (쪽 순번, 문단 순번)
verse_on = False
prev_last = None   # 앞 쪽 마지막 본문 줄: (mode, 꽉 찼는지)
prev_fn_full = False
JOINS = []
for n in range(7, 75):
    P = newpage(); pi = len(PAGES) - 1
    if n == 49: verse_on = False
    Lm = 42.5 if n % 2 == 1 else 56.7
    R = Lm + 212.8
    body = []; lab = ''
    for r in vlines(n):
        if r[0] > 375:
            nums = [s['text'].strip() for s in r[3] if s['text'].strip().isdigit()]
            if nums: lab = str(int(nums[-1]))
            continue
        body.append(r)
    P['lab'] = lab + '쪽'
    cur = None; prev = None; fprev = None; mode = None; pmode = None
    hbuf = None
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
            if hbuf is not None and r[0] - prev[0] < 25:   # 두 줄 장 제목
                P['paras'][hbuf] = P['paras'][hbuf].rstrip() + ' ' + title; chapters[-1] = (chapters[-1][0].rstrip() + ' ' + title, pi, hbuf)
            else:
                hbuf = add(P, '## ' + title); chapters.append((title, pi, hbuf))
            cur = None; prev = r; verse_on = False; continue
        hbuf = None
        if k == 'H2':
            title = re.sub(r'\s+', ' ', t).strip()
            j = add(P, '## ' + title)
            if not re.fullmatch(r'\d+\.', title): SUBS.append((title, pi, j))
            verse_on = n in VERSE_PAGES   # 4. 평온 첫 연(48쪽)까지 시, 49쪽부터 산문
            cur = None; prev = r; continue
        if k == 'SUB':
            add(P, ':: **' + re.sub(r'\s+', ' ', t).strip() + '**'); cur = None; prev = r; continue
        if r[1] - Lm > 60 and R - r[2] < 12:   # 오른쪽에 찍힌 출처 줄(《장부》 13경·《우다아나》 8:4) → >>
            add(P, '>> ' + (('**' + t.strip() + '**') if k == 'Q' else t.strip())); log['오른쪽 줄(>>)'] += 1
            cur = None; prev = r; pmode = '>'; continue
        if t.lstrip().startswith('세상이란, 중생들이'): verse_on = True
        gap = r[0] - prev[0] if prev is not None else None
        indent = r[1] - Lm > 8
        mode = 'Q' if k == 'Q' else 'V' if verse_on else 'B'
        if cur is None and prev is None and prev_last and lastP():
            if mode == 'Q' and prev_last[0] == 'Q':
                LP = lastP(); LP['paras'][-1] = LP['paras'][-1].rstrip(' ') + '\n' + t.strip()
                JOINS.append((lab, 'Q', t[:20])); cur = 'prev'; prev = r; pmode = mode; continue
            # 쪽 첫 줄: 앞 쪽 문단에 이어지는가
            if mode == 'V' and prev_last[0] == 'V' and str(int(lab) - 1) not in STANZA_END:
                LP = lastP(); LP['paras'][-1] = LP['paras'][-1].rstrip(' ') + '\n' + t.strip()
                JOINS.append((lab, 'V', t[:20])); log['쪽을 넘어 이은 연'] += 1
                cur = 'prev'; prev = r; pmode = mode; continue
            if mode == 'B' and prev_last[0] == 'B' and not indent:
                LP = lastP()
                LP['paras'][-1] = LP['paras'][-1] + t if prev_last[1] else LP['paras'][-1].rstrip(' ') + '\n' + t
                JOINS.append((lab, 'B' if prev_last[1] else 'B짧음', t[:20])); log['쪽을 넘어 이어 붙인 문단'] += 1
                cur = 'prev'; prev = r; pmode = mode; continue
        newp = (gap is not None and gap > 30) or cur is None or (mode == 'B' and indent) or mode != pmode
        pmode = mode
        if not newp:
            if mode == 'V': sep = '\n'
            else: sep = '' if prev[2] > R - 14 else '\n'   # 산문·인용: 꽉 찬 줄은 이어 붙임(《우다아나》 인용), 짧은 줄은 줄 바꿈(〈자애의 경〉 게송)
            if sep: t = t.strip(); log['문단 안 줄 바꿈(' + mode + ')'] += 1
            if cur == 'prev':
                LP = lastP(); LP['paras'][-1] = (LP['paras'][-1].rstrip(' ') + sep + t) if sep else LP['paras'][-1] + t
            else:
                P['paras'][cur] = (P['paras'][cur].rstrip(' ') + sep + t) if sep else P['paras'][cur] + t
            prev = r
            if mode == 'V' and t.strip().startswith('그것은 얼마나 절실한'): verse_on = False
            continue
        cur = add(P, t.strip() if mode in 'VQ' else t.lstrip(' '))
        if mode == 'Q': QP.add((pi, cur))
        prev = r
        if mode == 'V' and t.strip().startswith('그것은 얼마나 절실한'): verse_on = False
    content = [r for r in body if kind(r) in 'BQ']
    prev_last = (mode, content[-1][2] > R - 14) if content and cur is not None else None
    fl = [r for r in body if kind(r) == 'F']
    prev_fn_full = bool(fl) and fl[-1][2] > R - 14

# ---------- 판권지 (PDF 83) ----------
P = newpage(); pi = len(PAGES) - 1
chapters.append(('판권지', pi, 0))
prevy = None
rows = sorted(vlines(83), key=lambda r: r[0])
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
        for x, y in FIXES: p = p.replace(x, y)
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
