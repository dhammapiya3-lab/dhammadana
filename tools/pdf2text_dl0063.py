"""『업-재생-윤회의 가르침』(DL-0063, 아신 옷따마 지음, 홍윤선 옮김, 고요한소리 법륜·스물다섯 초판 4쇄 2026) PDF → content/texts/DL-0063.json
  python3 tools/pdf2text_dl0063.py 책.pdf

『염수경』(DL-0062, 같은 고요한소리 법륜 조판) 도구를 바탕으로 함.
PDF 138쪽 (InDesign, 판권지: 초판 1쇄 2023, 초판 4쇄 2026). PDF 쪽 = 인쇄 쪽 + 1 (PDF 1쪽은 앞표지 — 넣지 않음).
쪽 이름은 쪽 아래 인쇄된 번호(시작하며 7쪽 ~ 덧붙이는 말 126쪽). 저자 소개(PDF 128)는 번호가 인쇄되지 않았으나 차례에 '저자 소개 127' → 127쪽.
앞쪽: PDF 2 속표지(법륜 그림 DL-0063-wheel.png, 'ㅣ' → '|'), 3 원서 속표지(`>> `), 4 일러두기, 5~6 차례(`%% `), 7 빈 쪽 — 쪽 번호 없음.
뒤쪽: PDF 129~136 〈고요한소리〉 안내·도서 목록은 넣지 않음(DL-0029·0037·0062 와 같게), 137 판권지, 138 뒤표지(값) 넣지 않음.
본문 KoPubWorldBatangPL 10.9.
 - 첫 줄 들여쓰기(+12pt)나 벌어진 줄 사이로 문단 시작, 꽉 찬 줄 다음은 이어 붙임. '•' 항목 줄(77쪽)은 들여 써서 줄마다 새 문단.
 - 장 제목 경기바탕 B 13.9 → 장. 소제목 KoPubWorldDotumPM 11.4 → `## `.
 - 회색 상자 속 예화(KoPubWorldDotumPB 9.9, 34~ 쪽) → `++ **…**` (상자 하나 = 문단 하나, 상자 안 줄은 이어 붙임).
 - 게송(경기바탕 B 9.9, 126쪽) → `++ **…**` 줄마다.
 - 오른쪽에 찍힌 서명 줄(시작하며 끝) → `>> `. 굵은 글꼴(KoPubWorldBatangPB, TimesNewRoman Bold) → `**…**`, 기울임 로마자 → °°…°°.
그림: PDF 79 '마음과 물질 주식회사' 삽화(그림 위 글자는 그림에 들어 있음 — 본문에서 뺌) → DL-0063-company.png,
      PDF 96 표 '인간이 감지할 수 있는 범위'(선과 글자로 그린 표, 쪽 전체) → DL-0063-range.png, 표 아래 설명 줄(각주 번호 23)은 글로.
각주 번호(KoPubBatangPM 6.4 / 96쪽 표 안 KoPubWorldDotumPM 6.4) → [^n], 쪽 아래 각주(구분선 아래, 번호 PM 7.9 + 8.4) → [^n]: …,
다음 쪽으로 넘어간 각주는 이어 붙임, 각주 번호가 있는 쪽과 풀이가 있는 쪽이 다르면(23: 표 쪽 → 다음 쪽) 풀이를 번호가 있는 쪽 끝으로 옮김.
글자는 PDF 그대로 — 단, 작게 찍힌 첨자 숫자 둘은 첨자 글자로(SUPSUB: 51쪽 H₂O, 92쪽 10⁻¹⁶).
"""
import sys, re, json, os, collections
import fitz

pdf = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, ED = 'DL-0063', '초판 4쇄'
src = fitz.open(pdf)
log = collections.Counter()
UP = os.path.join(REPO, 'public/uploads')
FIG = {79: fitz.Rect(40.6, 43.6, 309.4, 219.2)}   # 삽화 자리(그림 + 그 위 글자)
TABLE = 96                                         # 쪽 전체가 표


def is_ref(s):
    return s['font'] in ('KoPubBatangPM', 'KoPubWorldDotumPM') and s['size'] < 7 and s['text'].strip().isdigit()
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
    return [o[:4] for o in out]


def fn_line_y(n):
    """각주 구분선(왼쪽 끝 짧은 가로줄)의 높이 — 없으면 None"""
    ys = [d['rect'].y0 for d in src[n - 1].get_drawings()
          if d['rect'].height < 1 and 30 < d['rect'].width < 45 and d['rect'].y0 > 150]
    return min(ys) if ys else None


def text_of(spans, refs=True, gap=False, bold=True):
    """조각 → 글. 각주 번호 [^n], 기울임 °°…°°, 굵게 **…**. gap: 떨어져 놓인 조각 사이에 빈칸(판권지 표)"""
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
    o = o.replace('°°°°', '').replace('****', '')
    return o


def kind(r, fy=None):
    sp = [s for s in r[3] if s['text'].strip() and not is_ref(s)]
    if not sp: return 'B'
    if fy is not None and r[0] - 3 > fy: return 'F'
    big = max([s for s in sp if not s['font'].startswith('TimesNewRoman')] or sp, key=lambda s: len(s['text'].strip()))
    f, z = big['font'], round(big['size'], 1)
    if f.startswith('GyeonggiBatangB') and z >= 13: return 'H1'
    if f == 'KoPubWorldDotumPM' and z >= 11: return 'H2'
    kor = [s['size'] for s in sp if not s['font'].startswith('TimesNewRoman')]
    if max(kor or [s['size'] for s in sp]) < 8.6: return 'F'
    if f == 'KoPubWorldDotumPB' and 9.5 < z < 10.5: return 'X'          # 회색 상자 예화
    if f.startswith('GyeonggiBatangB') and 9.5 < z < 10.5: return 'Q'   # 게송
    return 'B'


def render(n, rect, name, dpi=300):
    pix = src[n - 1].get_pixmap(dpi=dpi, clip=rect)
    path = os.path.join(UP, name); pix.save(path); return '/uploads/' + name


SAY = {f'/uploads/{BK}-range.png': '인간이 감지할 수 있는 범위 표입니다. 인간이 감지할 수 있는 다양한 주파수의 전자기파 범위와 각기 다른 ‘주파수’의 윤회하는 존재의 범위 비교.\n'
         '왼쪽 칸은 전자기파, 파장의 길이와 물질의 대략적 크기 비교입니다. 위에서부터 아래로 읽습니다.\n'
         '우주선, 10의 마이너스 16승 밀리미터, 아원자입자 이하. 감마선, 10의 마이너스 14승 밀리미터, 10의 마이너스 12승 밀리미터, 10의 마이너스 10승 밀리미터, 원자핵. '
         '엑스선, 10의 마이너스 7승 밀리미터, 원자. 자외선, 10의 마이너스 4승 밀리미터, 유전자. 가시광선, 5 곱하기 10의 마이너스 4승 밀리미터, 세포. '
         '적외선, 10의 마이너스 3승 밀리미터, 먼지 입자. 마이크로선, 0.1밀리미터, 모래알. 레이더, 5밀리미터, 쌀알. FM라디오, 3미터, 방. TV, 5미터, 오두막. '
         'AM라디오 단파, 50미터, 건물. AM라디오 중파, 500미터, 경기장, 축구장.\n'
         '오른쪽 칸은 윤회 서른하나의 존재계입니다. 위에서부터 아래로 읽습니다.\n'
         '무색계 4: 비상비비상처천, 무소유처천, 식무변처천, 공무변처천.\n'
         '색계, 사선: 오정거천인 색구경천, 선견천, 선현천, 무열천, 무번천 5. 무상유정 1. 광과천. 삼선: 변정천, 무량정천, 소정천. 이선: 광음천, 무량광천, 소광천. 초선: 대범천, 범보천, 범중천. 광과천부터 범중천까지 10.\n'
         '욕계 천상: 타화자재천, 화락천, 도솔천, 야마천 4. 삼십삼천(도리천), 사천왕천 2.\n'
         '인간 1.\n'
         '악처: 축생 1, 아귀 1, 아수라 1, 지옥 1.'}

# 작은 글자로 찍힌 위·아래 첨자 숫자 — 글자가 본문과 같은 크기면 뜻이 달라지므로 첨자 글자로 (DL-0024 ²³ 처럼)
SUPSUB = [('H2O', 'H₂O'),                          # 51쪽 아래 첨자
          ('10-16 밀리미터', '10⁻¹⁶ 밀리미터')]      # 92쪽 위 첨자
PAGES = []   # {'lab','paras','fns'}
images = []
chapters = []  # (title, page index, para index)
SUBS = []      # 소제목 (title, page index, para index)
FN = {}
FN_PAGE = {}
last_fn = None


def newpage(lab=''):
    P = {'lab': lab, 'paras': [], 'fns': []}; PAGES.append(P); return P


# ---------- 앞쪽 ----------
P = newpage()
R0 = fitz.Rect()
for d in src[1].get_drawings():
    if 60 < d['rect'].y0 and d['rect'].y1 < 150: R0 |= d['rect']
wheel = render(2, R0 + (-4, -4, 4, 4), f'{BK}-wheel.png', 400); images.append(wheel)
L = vlines(2)
P['paras'] = [':: ' + text_of(L[0][3]).strip(), '![#법륜](%s)' % wheel, '^^ ' + text_of(L[1][3]).strip(),
              ':: ' + re.sub(r'\s*ㅣ\s*', ' | ', text_of(L[2][3]).strip())]
chapters.append(('속표지', 0, 0))

P = newpage()
P['paras'] = ['>> ' + text_of(r[3]).strip() for r in vlines(3)]
chapters.append(('원서 속표지', 1, 0))

P = newpage()
items = []
for r in vlines(4):
    if 'Dotum' in r[3][0]['font']: continue   # '일러두기' 제목 줄은 장 제목으로
    t = text_of(r[3])
    if t.startswith('*'): items.append(re.sub(r'^\*\s+', '* ', t))
    else: items[-1] += t
P['paras'] = [re.sub(r'\s+$', '', x) for x in items]
chapters.append(('일러두기', 2, 0))

P = newpage()
tl = []; py = None
for n in (5, 6):
    py = None
    for r in vlines(n):
        t = re.sub(r'\s+', ' ', text_of(r[3], refs=False, bold=False)).strip()
        if t == '차 례': continue
        m = re.match(r'(.*?)\s*。?\s*(\d+)$', t)
        name, pg = m.group(1).strip(), m.group(2)
        f = [s for s in r[3] if s['text'].strip()][0]
        if py is not None and r[0] - py > 25 and tl: tl.append('~')
        if f['font'].startswith('GyeonggiBatangB'): tl.append(f'**{name}** | {pg}')
        else: tl.append(f'- {name} | {pg}')
        py = r[0]
P['paras'] = ['%% ' + '\n'.join(tl)]
chapters.append(('차례', 3, 0))

# ---------- 본문 ----------
def lastP():
    return next((Q for Q in reversed(PAGES[:-1]) if Q['paras'] and not Q.get('table')), None)


def add(P, k, t):
    P['paras'].append(t); P.setdefault('kinds', {})[len(P['paras']) - 1] = k
    return len(P['paras']) - 1


JOINS = []
prev_last = None   # (kind, x1, R)
prev_fn_full = False
for n in range(8, 129):
    fy = fn_line_y(n)
    lab = ''
    if n == 128: lab = '127'
    P = newpage()
    pi = len(PAGES) - 1
    Lm = 62.4 if n % 2 == 0 else 48.2
    R = Lm + 249.4
    if n == TABLE:
        # 쪽 전체가 표 — 그림으로, 표 아래 설명 줄만 글로
        allL = vlines(n)
        for r in allL:
            if r[0] > 470:
                nums = [s['text'].strip() for s in r[3] if s['text'].strip().isdigit()]
                if nums: lab = str(int(nums[-1]))
        cap = [r for r in allL if '위 표에서' in ''.join(s['text'] for s in r[3])]
        cy = min(r[0] - 12 for r in cap)
        img = render(n, fitz.Rect(42, 40, 335, cy + 1), f'{BK}-range.png', 300); images.append(img)
        add(P, 'IMG', '![표: 인간이 감지할 수 있는 범위](%s)' % img)
        add(P, 'B', ':: ' + re.sub(r'\s+(?=\[\^\d+\])', '', text_of(sum((r[3] for r in cap), [])).strip()))
        P['lab'] = lab + '쪽'; P['table'] = True
        continue   # 표 쪽 앞뒤로 이어지는 문단(94쪽 → 96쪽)은 표 앞 쪽 문단에 이어 붙임 (prev_last 그대로)
    L = vlines(n, skip=FIG.get(n))
    body = []
    for r in L:
        if r[0] > 470:
            nums = [s['text'].strip() for s in r[3] if s['text'].strip().isdigit()]
            if nums: lab = str(int(nums[-1]))
            continue
        body.append(r)
    P['lab'] = lab + '쪽' if lab else ''
    if n == 128:   # 저자 소개
        chapters.append(('저자 소개', pi, 0))
        for r in body:
            t = text_of(r[3], bold=False).strip()
            if t == '저자 소개': continue
            if r[3][0]['size'] > 9: add(P, 'C', '**' + t + '**')
            elif P['paras'] and not P['paras'][-1].startswith('**'): P['paras'][-1] += text_of(r[3])
            else: add(P, 'B', text_of(r[3]))
        prev_last = None
        continue
    if n in FIG:
        img = render(n, FIG[n], f'{BK}-company.png', 300); images.append(img)
        add(P, 'IMG', '![#마음과 물질 주식회사 그림](%s)' % img)
    cur = None; cur_kind = None; prev = None; fprev = None
    for r in body:
        k = kind(r, fy)
        if k == 'F':
            t = text_of(r[3], refs=False)
            m = re.match(r'(\d+)\s+', t)
            if r[3][0]['font'] == 'KoPubBatangPM' and m:
                last_fn = m.group(1); FN[last_fn] = t[m.end():]; FN_PAGE[last_fn] = pi; P['fns'].append(last_fn)
            else:
                if fprev is None:
                    log['다음 쪽으로 넘어간 각주'] += 1
                    sep = '' if prev_fn_full else '\n'
                else:
                    sep = '' if (fprev[2] > R - 14 and r[0] - fprev[0] < 14) else '\n'
                    if sep and r[0] - fprev[0] < 14 and not re.search(r'[.)」”’:]\s*$', FN[last_fn]) \
                            and not re.match(r'\s*\[원주\]', t): sep = ''; log['각주 안 이음(로마자 줄)'] += 1
                # 문장이 끝난 뒤 기울임 로마자로 시작하는 줄(4 게송의 빠알리 원문)은 인쇄본처럼 새 줄
                if not sep and re.search(r'[.)」”’]\s*$', FN[last_fn]) and t.lstrip().startswith('°°'): sep = '\n'
                if sep: log['각주 안 줄 바꿈'] += 1; t = t.lstrip()
                FN[last_fn] = (FN[last_fn].rstrip(' ') + sep + t) if sep else FN[last_fn] + t
            fprev = r
            continue
        t = text_of(r[3])
        if k == 'H1':
            title = re.sub(r'\*\*', '', re.sub(r'\s+(?=\[\^)', '', re.sub(r'\s+', ' ', t).strip()))
            j = add(P, k, '## ' + title); chapters.append((title, pi, j)); cur = None
            prev = r; continue
        if k == 'H2':
            j = add(P, k, '## ' + re.sub(r'\s+', ' ', t).strip()); SUBS.append((re.sub(r'\s+', ' ', t).strip(), pi, j)); cur = None; cur_kind = k; prev = r; continue
        gap = r[0] - prev[0] if prev is not None else None
        # 오른쪽에 찍힌 서명 줄 → >>
        if r[1] - Lm > 60 and r[2] > R - 20 and k == 'B':
            add(P, 'C', '>> ' + t.strip()); log['오른쪽 줄(>>)'] += 1; cur = None; prev = r; continue
        indent = r[1] - Lm > 8
        lead = 22 if k == 'B' else 20.5
        newp = (indent and k == 'B') or (gap is not None and gap > lead + 4) or (cur is not None and cur_kind != k)
        cont_ok = not indent or k != 'B'
        if not newp and cur is not None:
            if k == 'X': sep = ''
            elif k == 'Q': sep = '\n'
            else: sep = '' if prev[2] > R - 20 else '\n'
            if sep: log['문단 안 줄 바꿈'] += 1; t = t.lstrip()
            if cur == 'prev': LP = lastP(); LP['paras'][-1] = (LP['paras'][-1].rstrip(' ') + sep + t) if sep else LP['paras'][-1] + t
            else: P['paras'][cur] = (P['paras'][cur].rstrip(' ') + sep + t) if sep else P['paras'][cur] + t
            prev = r; continue
        if cur is None and prev is None and prev_last and prev_last[0] == k and cont_ok and lastP():
            full = prev_last[1] > prev_last[2] - (20 if k == 'B' else 14) or k == 'X'
            if full:
                LP = lastP(); LP['paras'][-1] = LP['paras'][-1] + t
                log['쪽을 넘어 이어 붙인 문단'] += 1; JOINS.append((P['lab'], '', t[:30]))
                cur = 'prev'; cur_kind = k; prev = r; continue
        cur = add(P, k, t.lstrip(' ') if k == 'B' else t); cur_kind = k
        prev = r
    content = [r for r in body if kind(r, fy) != 'F']
    prev_last = (kind(content[-1], fy), content[-1][2], R) if content else None
    if content and content[-1][1] - Lm > 60 and content[-1][2] > R - 20: prev_last = ('C', 0, R)
    fl = [r for r in body if kind(r, fy) == 'F']
    prev_fn_full = bool(fl) and fl[-1][2] > R - 14

# ---------- 판권지 (PDF 137) ----------
P = newpage(); pi = len(PAGES) - 1
chapters.append(('판권지', pi, 0))
prevy = None
rows = sorted(vlines(137), key=lambda r: r[0])
for r in rows:
    t = re.sub(r'[ \t]+', ' ', text_of(r[3], gap=True, bold=False)).strip()
    if not t: continue
    big = max(r[3], key=lambda s: s['size'])
    if big['size'] > 12: t = '**' + t + '**'
    if r[3][0]['font'].startswith('TimesNewRoman') and prevy is not None and r[0] - prevy < 14 and P['paras']:
        P['paras'][-1] += '\n' + t   # 영어 판권 글 넉 줄은 한 문단
    elif r[1] > 70 and prevy is not None and r[0] - prevy < 16 and P['paras'] and not P['paras'][-1].startswith('**'):
        P['paras'][-1] += '\n' + t   # 연락처 둘째 줄부터·값은 앞 줄에 이어 (같은 칸)
    else:
        add(P, 'C', t)
    prevy = r[0]

# ---------- 마무리 ----------
# 각주 풀이를 번호가 있는 쪽으로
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
    kinds = P.get('kinds', {})
    for j, p in enumerate(P['paras']):
        p = re.sub(r'[  ]+$', '', p).replace('\xad', '')
        p = re.sub(r'[  ]+\n', '\n', p)
        if not p.startswith('%% '): p = re.sub(r'(?<=\S)[ ]{2,}(?=\S)', ' ', p)
        p = p.replace('°° °°', ' ').replace('** **', ' ').replace('°°-°°', '-')
        for a, c in SUPSUB:
            if a in p: p = p.replace(a, c); log['위·아래 첨자'] += 1
        if kinds.get(j) in ('Q', 'X'):
            p = '++ ' + '\n'.join('**' + x.strip().replace('**', '') + '**' for x in p.strip().split('\n'))
        P['paras'][j] = p
    for f in P['fns']:
        FN[f] = FN[f].replace('°° °°', ' ').replace('** **', ' ').replace('°°-°°', '-')
        if f == '18' and '것을주목할' in FN[f]: FN[f] = FN[f].replace('것을주목할', '것을 주목할'); log['띄어쓰기(운영자 결정)'] += 1   # 70쪽 줄 바꿈 자리 — 운영자 결정 2026-12-08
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
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [{'image': u, 'caption': ''} for u in images], 'say': SAY, 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
[print('  쪽 넘어 이음', j) for j in JOINS]
print(dict(log), '쪽', len(PAGES), '장', len(chapters), '각주', len(FN), '→', out)
