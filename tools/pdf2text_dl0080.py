"""『구도의 마음, 자유 — 까알라아마 경』(DL-0080, 소마 스님 영역, 현음 스님 옮김, 고요한소리 법륜·둘 3판 3쇄 2025) PDF → content/texts/DL-0080.json
  python3 tools/pdf2text_dl0080.py 책.pdf [--verify]
  python3 tools/split_chapters.py --write
  --verify: 표시·빈칸을 뺀 본문 글자 = PDF 글자(머리글·꼬리글·뺀 쪽 말고)인지 견줌

『업-재생-윤회의 가르침』(DL-0063, 같은 고요한소리 법륜 조판) 도구를 바탕으로 함.
PDF 74쪽 (InDesign 2025, 360×527pt). PDF 쪽 = 인쇄 쪽 + 1 (PDF 1 앞표지 — 넣지 않음). 쪽 이름은 쪽 아래 번호(6~62쪽),
저자 소개(PDF 64)는 번호가 인쇄되지 않았으나 차례 '저자 소개 63' → 63쪽.
앞쪽: PDF 2 속표지(법륜 그림 DL-0080-wheel.png, 'ㅣ' → '|', 아래 〈고요한소리〉 글자 그림은 넣지 않음), 3 빈 쪽(넣지 않음),
  4 원서 속표지(`>> `), 5 일러두기, 6 차례(`%% `, 벌어진 줄 사이 `~`, 경기바탕 B 줄 굵게).
뒤쪽: PDF 65~72 〈고요한소리〉 안내·도서 목록은 넣지 않음(DL-0029·0037·0062·0063 과 같게), 73 판권지, 74 뒤표지(값) 넣지 않음.
본문(PDF 7~30, 6~29쪽) KoPubBatangLight 11, 양쪽 맞춤. PDF 홀수 쪽 왼쪽 48.2·짝수 쪽 62.4, 글 너비 252.6.
 - 장 제목 경기바탕 B 13.9 → 장. 소제목 KoPubBatangPB 11.3~11.4 → `## ` + 읽기 목차 아랫단계.
 - 머리말: 첫 줄 들여쓰기(+11.3)·벌어진 줄 사이로 새 문단, 꽉 찬 줄은 이어 붙임.
 - 관련 있는 경전 말씀(경기바탕 B 10 인용, 줄 사이 20) → `++ **…**` 줄 사이 40 으로 묶음을 나눔, 덜 찬 줄 다음은 줄 바꿈.
   오른쪽에 찍힌 출전 줄(경기바탕 R) → `>> `.
 - 경(구도의 마음, 자유): 번호 항목(1.~18.)은 매달린 들여쓰기 — `hang: true` 로 '1.' 문단 둘째 줄부터 들여 씀.
   항목 안에서 새 줄로 시작한 말(덜 찬 줄 다음 — “해롭습니다. 존자시여!” 등)은 `|| ` 새 문단(번호 뒤 자리만큼 들여 씀).
   경 제목 아래 '까알라아마 경'·'- 부처님께서 … -' → `:: `.
부록(PDF 31~63, 30~62쪽) SourceSerif 10.7, 왼쪽 맞춤(오른쪽 들쭉날쭉) — 문단은 줄 사이(18.8 → 37.6)·번호로 나눔,
  쪽을 넘는 문단은 아래 PB(쪽 그림으로 하나씩 정함). 줄은 빈칸 하나로 이음. 부록 이름표(쪽 위 '부록 Ⅰ 영어 원문')는 장 이름.
  큰 제목 'KĀLĀMA SUTTA' 15.6 → `:: **…**`, 12.0·11.9 제목 → `## `, 오른쪽 출전 '[Saṃyuttanikāya, …]' → `>> `.
  항목 안의 새 문단은 `|| `.
각주: 본문 번호 KoPubDotumBold 6.9~7.0 → [^n], 쪽 아래(구분선 아래) 번호 KoPubDotumPB 7.9 + 탭 → [^n]: …, 쪽을 넘은 각주는 이어 붙임.
굵게: KoPubBatangPB(소제목 말고)·경기바탕 B 인용 → **…**, 기울임 로마자(TimesNewRoman Italic·SourceSerif Ital) → °°…°°.
글자는 PDF 그대로.
"""
import sys, re, json, os, collections, unicodedata
import fitz

pdf = sys.argv[1]
VERIFY = '--verify' in sys.argv
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, ED = 'DL-0080', '3판 3쇄'
src = fitz.open(pdf)
log = collections.Counter()
UP = os.path.join(REPO, 'public/uploads')
APPX = range(31, 64)      # 부록 (영어·빠알리)
SUTTA = range(13, 31)     # 경 본문
QUOTE = (11, 12)          # 관련 있는 경전 말씀
# 부록에서 쪽 첫 줄이 앞 쪽 문단에 이어지는지 (쪽 그림으로 확인): PDF 쪽 → True 이음 / False 새 문단
PB = {}


def is_ref(s):
    return s['font'].startswith('KoPubDotumBold') and s['size'] < 7.5 and s['text'].strip().isdigit()
def is_ital(s): return bool(s['flags'] & 2) and s['text'].strip() and not is_ref(s)
def is_bold(s): return ('BatangPB' in s['font'] or 'Bold' in s['font']) and s['text'].strip() != ''


def vlines(n, skip=None):
    """한 쪽의 줄(같은 높이 조각은 한 줄로). [y아래, x0, x1, spans] — 각주 번호(위첨자)만 있는 조각은 가장 가까운 줄에 붙임"""
    L = []; S = []
    for b in src[n - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text']]
            if not ''.join(s['text'] for s in sp).strip(): continue
            x0, y0, x1, y1 = l['bbox']
            if skip is not None and fitz.Rect(l['bbox']).intersects(skip): continue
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
        # 줄 글자의 x 는 왼쪽 끝 조각
        o[1] = min(s['bbox'][0] for s in o[3] if s['text'].strip())
    return [o[:4] for o in out]


def fn_line_y(n):
    ys = [d['rect'].y0 for d in src[n - 1].get_drawings()
          if d['rect'].height < 1 and 30 < d['rect'].width < 45 and d['rect'].y0 > 150]
    return min(ys) if ys else None


def text_of(spans, refs=True, gap=False, bold=True):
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
        st = (bool(is_ital(s)), bool(bold and is_bold(s)))
        if not t.strip(): seg += t; continue
        if st != sty: flush(); sty = st
        seg += t
    flush()
    return o.replace('°°°°', '').replace('****', '')


def kind(r, fy=None):
    sp = [s for s in r[3] if s['text'].strip() and not is_ref(s)]
    if not sp: return 'B'
    if fy is not None and r[0] - 3 > fy: return 'F'
    big = max(sp, key=lambda s: len(s['text'].strip()))
    f, z = big['font'], round(big['size'], 1)
    if f.startswith('GyeonggiBatangB') and z >= 13: return 'H1'
    if f.startswith('KoPubBatangPB') and z >= 11: return 'H2'
    if f.startswith('SourceSerif') and z >= 15: return 'T'
    if f.startswith('SourceSerif') and z >= 11.5: return 'H2'
    if f.startswith('GyeonggiBatang'): return 'Q'
    return 'B'


def render(n, rect, name, dpi=400):
    pix = src[n - 1].get_pixmap(dpi=dpi, clip=rect)
    path = os.path.join(UP, name); pix.save(path); return '/uploads/' + name


PAGES = []   # {'lab','paras','fns','pdf'}
images = []
chapters = []  # (title, page index, para index)
SUBS = []
FN = {}
FN_PAGE = {}
last_fn = None
KEEP = []      # (PDF 쪽, 줄) 글자 대조에 넣을 줄


def newpage(lab='', n=None):
    P = {'lab': lab, 'paras': [], 'fns': [], 'pdf': n}; PAGES.append(P); return P


# ---------- 앞쪽 ----------
P = newpage(n=2)
R0 = fitz.Rect()
for d in src[1].get_drawings():
    if 60 < d['rect'].y0 and d['rect'].y1 < 150: R0 |= d['rect']
wheel = render(2, R0 + (-4, -4, 4, 4), f'{BK}-wheel.png'); images.append(wheel)
L = vlines(2); KEEP += [(2, r) for r in L]
P['paras'] = [':: ' + text_of(L[0][3]).strip(), '![#법륜](%s)' % wheel, '^^ ' + text_of(L[1][3]).strip(),
              ':: **' + text_of(L[2][3]).strip() + '**', ':: ' + text_of(L[3][3]).strip(),
              ':: ' + re.sub(r'\s*ㅣ\s*', ' | ', re.sub(r'\s+', ' ', text_of(L[4][3]).strip()))]
chapters.append(('속표지', 0, 0))

P = newpage(n=4)
L = vlines(4); KEEP += [(4, r) for r in L]
P['paras'] = ['>> ' + text_of(r[3]).strip() for r in L]
chapters.append(('원서 속표지', 1, 0))

P = newpage(n=5)
items = []
for r in vlines(5):
    if 'Dotum' in r[3][0]['font']: continue   # '일러두기' 제목 줄은 장 제목으로
    KEEP.append((5, r))
    t = text_of(r[3])
    if t.startswith('*'): items.append(re.sub(r'^\*\s+', '* ', t))
    else: items[-1] += t
P['paras'] = [re.sub(r'\s+$', '', x) for x in items]
chapters.append(('일러두기', 2, 0))

P = newpage(n=6)
tl = []; py = None
for r in vlines(6):
    t = re.sub(r'\s+', ' ', text_of(r[3], refs=False, bold=False)).strip()
    if t == '차례': continue
    KEEP.append((6, r))
    m = re.match(r'(.*?)\s*。?\s*(\d+)$', t)
    name, pg = m.group(1).strip(), m.group(2)
    name = re.sub(r'^(부록 I+)(?=[^I\s])', r'\1 ', name)
    f = [s for s in r[3] if s['text'].strip()][0]
    if py is not None and r[0] - py > 30 and tl: tl.append('~')
    if f['font'].startswith('GyeonggiBatangB'): tl.append(f'**{name}** | {pg}')
    else: tl.append(f'{name} | {pg}')
    py = r[0]
P['paras'] = ['%% ' + '\n'.join(tl)]
chapters.append(('차례', 3, 0))


# ---------- 본문 ----------
def lastP():
    return next((Q for Q in reversed(PAGES[:-1]) if Q['paras']), None)


def add(P, k, t):
    P['paras'].append(t); P.setdefault('kinds', {})[len(P['paras']) - 1] = k
    return len(P['paras']) - 1


JOINS = []
prev_last = None     # (kind, full, endy, in_item)
prev_fn_full = False
in_item = False
for n in list(range(7, 31)) + list(APPX) + [64]:
    fy = fn_line_y(n)
    lab = ''
    P = newpage(n=n)
    pi = len(PAGES) - 1
    Lm = 48.2 if n % 2 == 1 else 62.4
    R = Lm + 252.6
    appx = n in APPX
    L = vlines(n)
    body = []
    head_lab = None
    for r in L:
        if r[0] > 480:
            nums = [s['text'].strip() for s in r[3] if s['text'].strip().isdigit()]
            if nums: lab = str(int(nums[-1]))
            continue
        if appx and r[0] < 66 and any(s['font'].startswith('KoPubDotumBold') for s in r[3]):
            head_lab = r; continue    # 부록 이름표
        body.append(r)
    if n == 64: lab = '63'
    P['lab'] = lab + '쪽' if lab else ''
    KEEP += [(n, r) for r in body]
    if n == 64:   # 저자 소개
        chapters.append(('저자 소개', pi, 0))
        for r in body:
            t = text_of(r[3]).strip()
            if t == '**저자 소개**': KEEP.remove((n, r)); continue
            if t == '**저서**': add(P, 'H2', '## 저서'); continue
            if r[1] > 80: add(P, 'C', t)
            elif r[3][0]['font'].startswith('TimesNewRoman'): add(P, 'C', t)
            elif P['paras'] and not P['paras'][-1].startswith('##') and P.get('kinds', {}).get(len(P['paras']) - 1) == 'B':
                P['paras'][-1] += text_of(r[3])
            else: add(P, 'B', text_of(r[3]))
        prev_last = None
        continue
    if head_lab is not None:
        title = '부록 Ⅰ 영어 원문' if n == 31 else '부록 Ⅱ KĀLĀMA SUTTA'
        j = add(P, 'H1', '## ' + title); chapters.append((title, pi, j)); in_item = False
        KEEP.append((n, head_lab))
    cur = None; cur_kind = None; prev = None; fprev = None
    for r in body:
        k = kind(r, fy)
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
        gap = r[0] - prev[0] if prev is not None else None
        if k == 'H1':
            title = re.sub(r'\*\*', '', re.sub(r'\s+', ' ', t).strip())
            j = add(P, k, '## ' + title); chapters.append((title, pi, j)); cur = None; in_item = False
            prev = r; continue
        if k == 'H2':
            h = re.sub(r'\*\*', '', re.sub(r'\s+', ' ', t).strip())
            if prev is not None and P.get('kinds', {}).get(len(P['paras']) - 1) == 'H2' and gap < 30:
                P['paras'][-1] += ' ' + h; SUBS[-1] = (SUBS[-1][0] + ' ' + h,) + SUBS[-1][1:]   # 두 줄 제목
            else:
                j = add(P, k, '## ' + h); SUBS.append((h, pi, j))
            cur = None; cur_kind = k; in_item = False; prev = r; continue
        if k == 'T' and n == 51: prev = r; KEEP.remove((n, r)); continue   # 장 이름 '부록 Ⅱ KĀLĀMA SUTTA' 로
        if k == 'T':
            add(P, 'C', ':: **' + t.strip() + '**'); cur = None; prev = r; log['부록 큰 제목'] += 1; continue
        mid = (r[1] + r[2]) / 2
        # 가운데 줄: 경 제목 아래·부록 제목 아래 부제
        if r[1] - Lm > 25 and abs(mid - (Lm + R) / 2) < 6 and r[2] < R - 25 and (n in (13, 31)) and len(P['paras']) <= 3:
            tt = t.strip()
            if k == 'Q': tt = '**' + tt.replace('**', '') + '**'
            add(P, 'C', ':: ' + tt); cur = None; prev = r; log['가운데 줄'] += 1; continue
        # 오른쪽에 찍힌 출전 줄 → >>
        if r[1] - Lm > 60 and r[2] > R - 20 and (k == 'Q' and not r[3][0]['font'].startswith('GyeonggiBatangB') or k == 'B'):
            if prev is not None and P['paras'] and P['paras'][-1].startswith('>> ') and gap < 16:
                P['paras'][-1] += '\n' + t.strip()
            else:
                add(P, 'C', '>> ' + t.strip()); log['오른쪽 줄(>>)'] += 1
            cur = None; prev = r; continue
        full = (lambda q: q[2] > R - 20)
        num = re.match(r'\s*(?:\*\*)?\d+\.\s', t) and r[1] - Lm < 3
        if appx:
            short = prev is not None and prev[2] < R - 90       # 오른쪽이 크게 빈 줄 다음 = 줄을 일부러 바꾼 곳
            if short: log['부록 짧은 줄 다음 새 문단'] += 1
            newp = num or short or (gap is not None and gap > 26) or (cur is not None and cur_kind != k)
        elif k == 'Q':
            newp = (gap is not None and gap > 26) or (cur is not None and cur_kind != k)
        elif n in SUTTA:
            ptx = text_of(prev[3], refs=False).strip() if prev is not None else ''
            qstart = t.lstrip()[:1] in '“‘' and re.search(r'[.!?”’]$', re.sub(r'[*°]', '', ptx)) and \
                (r[1] < prev[1] - 2 or ptx[:1] in '“‘')
            # 말을 여는 자리(번호 뒤 첫 자리)로 내어 쓴 줄 = 새 말 (28쪽 ' 까알라아마인들이여, 이 성스러운…' — 따옴표 없이 시작)
            if not qstart and prev is not None and not num and r[1] < prev[1] - 2 and prev[1] - Lm > 8:
                qstart = True; log['내어 쓴 줄 새 말'] += 1
            if qstart and prev is not None and full(prev): log['꽉 찬 줄 다음 새 말(“‘)'] += 1
            newp = num or (gap is not None and gap > 30) or (prev is not None and not full(prev)) or qstart or (cur is not None and cur_kind != k)
        else:
            newp = (r[1] - Lm > 8) or (gap is not None and gap > 30) or (cur is not None and cur_kind != k)
        if num: in_item = True
        if not newp and cur is not None:
            cl, ci = cur
            if appx: sep = '' if cl[ci].endswith((' ', '-')) else ' '
            else: sep = '' if full(prev) else '\n'
            if sep == '\n': log['문단 안 줄 바꿈'] += 1; t = t.lstrip()
            cl[ci] = (cl[ci].rstrip(' ') + sep + t) if sep == '\n' else cl[ci] + sep + t
            prev = r; continue
        if cur is None and prev is None and prev_last and prev_last[0] == k and lastP() and not num:
            join = PB.get(n, prev_last[1]) if appx else prev_last[1]
            if join:
                LP = lastP()
                if appx: LP['paras'][-1] = LP['paras'][-1] + ('' if LP['paras'][-1].endswith((' ', '-')) else ' ') + t
                else: LP['paras'][-1] = LP['paras'][-1] + t
                log['쪽을 넘어 이어 붙인 문단'] += 1; JOINS.append((P['lab'], LP['paras'][-1][-len(t)-25:-len(t)], t[:30]))
                cur = (LP['paras'], len(LP['paras']) - 1); cur_kind = k; prev = r; continue
        tt = t.lstrip(' ') if k == 'B' else t
        if k == 'B' and in_item and not num and r[1] - Lm > 8: tt = '|| ' + tt; log['항목 안 새 문단(||)'] += 1
        cur = (P['paras'], add(P, k, tt)); cur_kind = k
        prev = r
    content = [r for r in body if kind(r, fy) not in ('F',)]
    if content:
        lr = content[-1]
        prev_last = (kind(lr, fy), lr[2] > R - 20 if not appx else (lr[0] > 440 and lr[2] > R - 90), lr[0])
        if lr[1] - Lm > 60 and lr[2] > R - 20: prev_last = ('C', False, 0)
    else: prev_last = None
    fl = [r for r in body if kind(r, fy) == 'F']
    prev_fn_full = bool(fl) and fl[-1][2] > R - 14

# ---------- 판권지 (PDF 73) ----------
P = newpage(n=73); pi = len(PAGES) - 1
chapters.append(('판권지', pi, 0))
prevy = None
rows = sorted(vlines(73), key=lambda r: r[0])
KEEP += [(73, r) for r in rows]
for r in rows:
    t = re.sub(r'[ \t]+', ' ', text_of(r[3], gap=True, bold=False)).strip()
    if not t: continue
    big = max(r[3], key=lambda s: s['size'])
    if big['size'] > 12: t = '**' + t + '**'
    if r[3][0]['font'].startswith('TimesNewRoman') and prevy is not None and r[0] - prevy < 14 and P['paras']:
        P['paras'][-1] += '\n' + t   # 영어 판권 글 넉 줄은 한 문단
    elif r[1] > 70 and prevy is not None and r[0] - prevy < 16 and P['paras'] and not P['paras'][-1].startswith('**'):
        P['paras'][-1] += '\n' + t   # 연락처 둘째 줄부터는 앞 줄에 이어 (같은 칸)
    else:
        add(P, 'C', t)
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
missing = sorted(set(REFPAGE) ^ set(FN), key=int)
if missing: print('  !! 번호·풀이 짝 없음', missing)

for P in PAGES:
    kinds = P.get('kinds', {})
    for j, p in enumerate(P['paras']):
        p = re.sub(r'[  ]+$', '', p).replace('\xad', '')
        p = re.sub(r'[  ]+\n', '\n', p)
        if not p.startswith('%% '): p = re.sub(r'(?<=\S)[ ]{2,}(?=\S)', ' ', p)
        p = p.replace('°° °°', ' ').replace('** **', ' ').replace('°°-°°', '-')
        if kinds.get(j) == 'Q':
            p = '++ ' + '\n'.join('**' + x.strip().replace('**', '') + '**' for x in p.strip().split('\n'))
        P['paras'][j] = p
    for f in P['fns']:
        FN[f] = FN[f].replace('°° °°', ' ').replace('** **', ' ').replace('°°-°°', '-')
        P['paras'].append(f'[^{f}]: ' + re.sub(r'[  ]+(\n|$)', r'\1', re.sub(r'(?<=\S)[ ]{2,}(?=\S)', ' ', FN[f])).strip())

toc = []
for t, pi, j, sub in sorted([c + (False,) for c in chapters] + [c + (True,) for c in SUBS], key=lambda c: (c[1], c[2])):
    title = re.sub(r'\[\^\d+\]', '', t).replace('**', '').strip()
    at = re.sub(r'^## ', '', PAGES[pi]['paras'][j]).split('°°')[0][:20] if j > 0 else None
    toc.append(dict(title=title, page=pi + 1, sub=sub, **({'at': at} if at else {})))

body = ''
for P in PAGES:
    body += (f"=== {P['lab']} ===" if P['lab'] else '=== ===') + '\n\n' + '\n\n'.join(P['paras']) + '\n\n'
body = body.rstrip() + '\n'
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'hang': True, 'toc': toc, 'images': [{'image': u, 'caption': ''} for u in images], 'body': body},
          open(out, 'w'), ensure_ascii=False, indent=1)
[print('  쪽 넘어 이음', j) for j in JOINS]
print(dict(log), '쪽', len(PAGES), '장', len(chapters), '각주', len(FN), '→', out)

if VERIFY:
    def sq(s): return re.sub(r'\s', '', unicodedata.normalize('NFC', s))
    pdf_t = ''
    for n, r in sorted(KEEP, key=lambda x: (x[0], x[1][0])):
        pdf_t += ''.join(s['text'] for s in r[3])
    pdf_t = sq(pdf_t)
    b = re.sub(r'^=== .*? ===$', '', body, flags=re.M)
    b = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', b)
    b = re.sub(r'^(?:\^\^|::|>>|\+\+|%%|\|\||##) ', '', b, flags=re.M)
    b = re.sub(r'\n(?:>>|::) ', '\n', b)
    b = re.sub(r'\[\^(\d+)\]:?', r'\1', b)
    b = b.replace('**', '').replace('°°', '').replace(' | ', '').replace('\n~\n', '\n')
    b = sq(b)
    # 문자 모음으로 견줌(각주 자리·장 이름이 옮겨 가므로 순서 대신 글자 수)
    ca, cb = collections.Counter(pdf_t), collections.Counter(b)
    print('  PDF 에만:', dict((ca - cb).most_common(40)))
    print('  본문에만:', dict((cb - ca).most_common(40)))
