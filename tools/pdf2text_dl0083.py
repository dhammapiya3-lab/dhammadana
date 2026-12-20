"""『초전법륜경 初轉法輪經 (독송본)』(DL-0083, 활성 스님 해설·감수, 백도수 옮김, 고요한소리, 개정판 4쇄 2026) PDF → content/texts/DL-0083.json
  python3 tools/pdf2text_dl0083.py 책.pdf [--verify] [--wrap]

DL-0082 『초전법륜경』(초판 2쇄)을 독송용으로 새로 엮은 판 — 같은 글(Ⅲ 경 해설 = DL-0082 Ⅱ, Ⅱ 대역 = DL-0082 Ⅳ)을
큰 글씨로 다시 짜고 예경문·필수 자비경·Ⅰ 초전법륜경 독송·빠알리 발음표를 더함. 도구는 pdf2text_dl0082.py 를 바탕으로 함.

PDF 232쪽 (InDesign, 재단선 표시가 있는 인쇄용 PDF, 606.6×802.2pt). **PDF 쪽 = 인쇄 쪽 + 12** (쪽 아래 꼬리글 숫자 4~206).
쪽 이름: PDF 13~221 은 PDF 쪽 − 12 (꼬리글 없는 장 표지·법륜 구분 쪽·208~209 '필수 자비경이 설해진 배경' 쪽도 앞뒤 번호 사이라 그 번호).
앞쪽(PDF 1~11: 속표지·일러두기·차례·예경문·필수 자비경)과 저자 소개(223)·판권지(232)는 이름 없음.
홀수 PDF 쪽은 왼쪽 여백 136.1, 짝수 쪽은 107.7, 글 폭 367.5.
넣지 않은 것: 빈 쪽 4·12·14·64·66·70·160·162·210·212·222, 224~231 〈고요한소리〉 안내·후원 계좌·도서 목록(DL-0082 와 같게),
1쪽 아래 〈고요한소리〉 글자 그림, 장 표지 바탕색, 재단선·쪽 꼬리글.

장 13개: 속표지(PDF 1) · 일러두기(2) · 차례(3, `%% `) · 예경문(5) · 필수 자비경(6~11) · Ⅰ. 초전법륜경 독송(13~63)
· Ⅱ. 초전법륜경 빠알리-한글 대역對譯(65~159) · Ⅲ. 경 해설(161~209) · Ⅳ. 펴내는 글(211~219) · 필수 자비경이 설해진 배경(220~221)
· 해설·감수 활성 스님 · 옮긴이 백도수(223) · 판권지(232).  장 이름은 차례에 인쇄된 이름 그대로.
 - 장 표지(13·65·161·211): 금빛 법륜 그림(DL-0083-wheel-gold.png) + `^^ Ⅰ` + 가운데 줄들.
 - 법륜 구분 쪽(15·71·81·93·97·101·135·147·155·159·219): 회색 법륜 그림(DL-0083-wheel.png) + `:: **°°Dhammacakkappavattanasutta°°**`.
 - 예경문: 빠알리 줄(Times Bold)과 그 아래 한글 소리 줄을 묶음마다 한 문단(`:: ` 가운데, 줄마다 줄 바꿈), 한글 번역 묶음도 한 문단.
 - 필수 자비경: 6쪽 표제(그림 + `:: ` 줄, '필수 자비경*' 의 * 는 각주 [^*] — 풀이는 쪽 아래 '* 필수 자비경이 설해진 배경은…'),
   7~11쪽 게송 10수 → `++ **1. …**` 게송마다 한 문단, 인쇄된 줄마다 줄 바꿈.
 - Ⅰ 독송: 짝수 쪽 = 단락 번호 '01' → `## 01`, 빠알리 줄(Times 18.5)과 그 아래 한글 소리 줄 → 번호마다 한 문단(줄마다 줄 바꿈).
   홀수 쪽 = '01 | 세존께서 녹야원에 머무시다' → `## 01 | …`(두 줄 제목은 이음), 한글 경문(경기바탕 B 16.8) → `**…**` 한 문단.
   한글 경문 줄 바꿈: 다음 줄 첫 낱말이 앞 줄 끝 남은 자리에 들어갈 수 있었으면 일부러 바꾼 줄(줄 바꿈), 아니면 이음
   (줄 끝 빈칸 글자가 있으면 띄우고 없으면 붙임 — 낱말 가운데에서도 줄이 바뀜).
 - Ⅱ 대역: 67쪽 약어표(두 칸 상자 — 칸마다 위에서 아래로), 68쪽 빠알리어 발음 표(두 묶음 표 → 세 칸 표 하나, 왼쪽 묶음 다음 오른쪽 묶음,
   굵은 글자 그대로) + 아래 풀이, 69쪽 경 이름(`## Dhammacakkappavattanasutta` + `:: ` 두 줄),
   단락 번호 '01' → `## 01`, 빠알리 원문(Times Bold 17.6)과 한글 소리 줄 → 한 문단(줄마다 줄 바꿈, 빠알리 줄은 굵게),
   한글 번역(경기바탕 B 16.8) → `**…**`, 단어장(12.7, 표제어 굵게, 매달린 들여쓰기) → 표제어마다 한 문단, 늘 이음.
 - Ⅲ 경 해설·Ⅳ 펴내는 글: 본문 KoPubBatangPL 16.0, 첫 줄 들여쓰기(+11.3)나 벌어진 줄 사이로 새 문단.
   소제목 KoPubBatangPM 17.8 → `## `(두 줄 제목은 이음), '1) 고성제…'(KoPubDotumPB 14.8) → `## `.
   굵은 글(BatangPB) → **…**, 로마자 기울임(Times Italic) → °°…°°. 경 인용(경기바탕 B 14.8, 들여 쓴 묶음) → `++ **…**`.
   각주 25개: 본문 번호 Dotum 작은 숫자 → [^n], 짧은 구분선 아래 '번호⇥' 줄 → [^n]: …, 다음 쪽으로 넘어간 각주는 이어 붙임.
   각주 18 의 3계 26천 표는 그림(DL-0083-3gye26cheon.png, say 로 소리 글) — DL-0082 와 같은 방식. 펴내는 글 끝 서명 → `>> `.
 - 필수 자비경이 설해진 배경(208~209): '* …' 항목마다 한 문단(매달린 줄은 이음).
글자는 PDF 그대로. 탭·\x07 은 빈칸으로, 빈칸 여럿은 하나로(차례 빼고). 보이지 않는 줄 나눔 표시(U+00AD)는 뺌.
"""
import sys, re, json, os, collections
import fitz

pdf = sys.argv[1]
VERIFY = '--verify' in sys.argv
WRAP = '--wrap' in sys.argv
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, ED = 'DL-0083', '개정판 4쇄'
src = fitz.open(pdf)
log = collections.Counter()
UP = os.path.join(REPO, 'public/uploads')
W = 367.5
OFF = 12
SEPS = {15, 71, 81, 93, 97, 101, 135, 147, 155, 159, 219}
DIVS = {13: 'Ⅰ. 초전법륜경 독송', 65: 'Ⅱ. 초전법륜경 빠알리-한글 대역對譯', 161: 'Ⅲ. 경 해설', 211: 'Ⅳ. 펴내는 글'}
BLANK = {4, 12, 14, 64, 66, 70, 160, 162, 210, 212, 222}
SKIP = BLANK | set(range(224, 232))
TABLE = None     # (PDF 쪽, Rect) 각주 18 의 3계 26천 표 — 아래에서 찾음
SAY_TABLE = ('3계 26천 표입니다. 위에서부터 아래로 읽습니다.\n'
             '무색계: 비상비비상처천(nevasññānāsaññāyatana), 무소유처천(akiñcaññāyatana), 식무변처천(viññāṇañcāyatana), 공무변처천(ākāsānañcāyatana).\n'
             '색계, 사선천: 색구경천(akaniṭṭha), 선견천(sudassin), 선현천(sudassa), 무열천(atappa), 무번천(aviha). 이 다섯이 오정거천입니다. 그리고 무상유정(asaññasatta), 광과천(vehapphala).\n'
             '색계, 삼선천: 변정천(subhakiṇṇa), 무량정천(appamāṇasubha), 소정천(parittasubha).\n'
             '색계, 이선천: 광음천(ābhassara), 무량광천(appamāṇābha), 소광천(parittābha).\n'
             '색계, 초선천: 대범천(mahābrahma), 범보천(brahmapurohita), 범중천(brahmapārisajja).\n'
             '욕계천상: 타화자재천(paranimmitavasavattī), 화락천(nimmāṇarati), 도솔천(tusita), 곧 지족천, 야마천(yāma), 삼십삼천(tāvatiṃsa), 곧 도리천, 사천왕천(cātummāharājikā).')

JFIX = [(51, '비구들이여,', '나는')]      # (PDF 쪽, 앞 줄 끝, 다음 줄 첫머리) 줄 끝 빈칸 글자가 없는데 낱말 사이인 곳
JNOFIX = []    # (PDF 쪽, 앞 줄 끝, 다음 줄 첫머리) 줄 끝 빈칸 글자가 있는데 낱말 가운데인 곳
PDFTXT = []


def Lm(n): return 136.1 if n % 2 else 107.7
def Rm(n): return Lm(n) + W


def is_ref(s):
    t = s['text']
    return 'Dotum' in s['font'] and s['size'] < 11.5 and t.strip().isdigit() and '\t' not in t and s['origin'][1] < 700


def vlines(n):
    """한 쪽의 줄: [y아래, x0, x1, spans, 가운데 y, 기준선]  (spans 에 chars 포함)"""
    L = []; S = []
    for b in src[n - 1].get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            sp = []
            for s in l['spans']:
                t = ''.join(c['c'] for c in s['chars'])
                if not t: continue
                s = dict(s); s['text'] = t; sp.append(s)
            if not ''.join(s['text'] for s in sp).strip(): continue
            x0, y0, x1, y1 = l['bbox']
            base = [round(s['origin'][1], 1) for s in sp if s['text'].strip() and not is_ref(s)]
            b0 = max(set(base), key=lambda v: sum(abs(v - q) < 1.5 for q in base)) if base else y1 - 3
            r = [b0 + 3, x0, x1, sp, b0 - 3, b0]
            (S if all(is_ref(s) or not s['text'].strip() for s in sp) else L).append(r)
    L.sort(key=lambda r: (round(r[5]), r[1]))
    out = []
    for r in L:
        if out and abs(out[-1][5] - r[5]) < 2.5:
            o = out[-1]; o[3] = o[3] + r[3]; o[1] = min(o[1], r[1]); o[2] = max(o[2], r[2])
        else: out.append(r)
    for r in S:
        o = min(out, key=lambda q: abs(q[5] - r[5]) + (0 if q[1] <= r[1] + 1 else 50))
        o[3] = o[3] + r[3]; o[2] = max(o[2], r[2])
    for o in out: o[3].sort(key=lambda s: s['bbox'][0])
    return out


def raw(r): return ''.join(s['text'] for s in r[3])


def chars(r):
    return [c for s in r[3] for c in s['chars']]


def last_ink(r):
    cs = [c for c in chars(r) if c['c'].strip()]
    return cs[-1]['bbox'][2] if cs else r[2]


def first_word_w(r):
    cs = chars(r)
    i = 0
    while i < len(cs) and not cs[i]['c'].strip(): i += 1
    j = i
    while j < len(cs) and cs[j]['c'].strip(): j += 1
    if j <= i: return 0
    return cs[j - 1]['bbox'][2] - cs[i]['bbox'][0]


def fits(prev, r, n):
    """다음 줄 첫 낱말이 앞 줄 끝에 들어갈 자리가 있었는지 (있으면 일부러 바꾼 줄)"""
    sz = max(s['size'] for s in r[3])
    m = Rm(n) - 0.25 * sz - (last_ink(prev) + 0.25 * sz + first_word_w(r))   # 꽉 찬 줄은 끝 빈칸 글자까지 Rm — 글자 끝은 Rm − 빈칸
    if m >= 0: return True
    # 재어 본 폭이 몇 pt 모자라도 문장·구절 끝(. ? ! , ’ ·)에서 끝난 줄은 일부러 바꾼 줄로 봄
    return m >= -6 and re.search(r'[.?!,’”\u00b7]\s*$', raw(prev).replace('\u2009', ' ')) is not None


def tspace(r):
    """줄 끝이 낱말 사이인지: 끝 빈칸 글자, 또는 강제 줄 바꿈(\\n) 앞이 빈칸·쉼표·마침표"""
    t = raw(r)
    if t.endswith('\n'): return bool(re.search(r'[ \t,.]\n$', t))
    return t.endswith((' ', '\t'))


def is_bold_font(f): return 'BatangPB' in f or 'Bold' in f or 'Gyeonggi' in f


def toks(r, allbold=False, noital=False, nobold=False):
    """줄 → 조각 [(글, 굵게, 기울임, 각주번호인지)]"""
    o = []
    for s in r[3]:
        t = re.sub('[\x07\r]', '', s['text']).replace('\n', '').replace('\t', ' ')   # 강제 줄 바꿈 글자는 빼고 잇는 법은 tspace 로
        if not t: continue
        if is_ref(s): o.append((f'[^{t.strip()}]', False, False, True)); log['각주 번호'] += 1; continue
        f = s['font']
        b = (not allbold) and (not nobold) and is_bold_font(f)
        i = (not noital) and ('Italic' in f or 'Ital' in f)
        o.append((t, b, i, False))
    return o


def render(T):
    """조각들 → 글 (**굵게** °°기울임°°)"""
    T = [x for x in T if x[0]]
    st = []
    for k, (t, b, i, ref) in enumerate(T):
        if ref: st.append((False, False)); continue
        if t == '\n': st.append(None); continue
        if not t.strip():
            pv = next(((T[j][1], T[j][2]) for j in range(k - 1, -1, -1) if T[j][0].strip() and T[j][0] != '\n' and not T[j][3]), None)
            nx = next(((T[j][1], T[j][2]) for j in range(k + 1, len(T)) if T[j][0].strip() and T[j][0] != '\n' and not T[j][3]), None)
            st.append(pv if pv is not None and pv == nx else (False, False)); continue
        st.append((b, i))
    runs = []
    for (t, *_), s in zip(T, st):
        if runs and runs[-1][0] == s and s is not None: runs[-1][1] += t
        else: runs.append([s, t])
    out = ''
    for s, t in runs:
        if s is None: out += '\n'; continue
        b, i = s
        if not (b or i) or not t.strip(): out += t; continue
        lead = t[:len(t) - len(t.lstrip())]; core = t.strip(); trail = t[len(t.rstrip()):]
        op = ('**' if b else '') + ('°°' if i else ''); cl = ('°°' if i else '') + ('**' if b else '')
        out += lead + op + core + cl + trail
    out = out.replace('°°°°', '').replace('****', '')
    return out


def clean(p):
    p = p.replace('\xad', '')
    p = re.sub(r'[ \t]+\n', '\n', p); p = re.sub(r'\n[ \t]+', '\n', p)
    p = re.sub(r'(?<=\S)[ \t]{2,}(?=\S)', ' ', p).strip()
    return p


def plain(r):
    return re.sub(r'\s+', ' ', raw(r).replace('\x07', '').replace('\t', ' ')).strip()


def render_img(n, rect, name, dpi=300):
    pix = src[n - 1].get_pixmap(dpi=dpi, clip=rect)
    pix.save(os.path.join(UP, name)); return '/uploads/' + name


PAGES = []
images = []
chapters = []   # (title, page index, para index or None)
subs = []       # (title, page index, at)
FN = {}


def newpage(lab='', n=None):
    P = {'lab': lab, 'paras': [], 'fns': [], 'after': [], 'n': n, 'kinds': {}}; PAGES.append(P); return P


def addtxt(n, rs):
    for r in rs: PDFTXT.append((n, raw(r)))


def lab_of(n):
    return f'{n - OFF}쪽' if 13 <= n <= 221 else ''


def body_lines(n):
    L = vlines(n)
    foot = [r for r in L if r[5] > 705]
    for r in foot:
        nums = re.findall(r'\d+', raw(r))
        if nums: assert int(nums[-1]) == n - OFF, (n, raw(r))
    return [r for r in L if r[5] <= 705]


# ---------- 그림 ----------
gx = src[12].get_images(full=True)
gx = max(gx, key=lambda g: g[2] * g[3] if g[1] else 0)
pm = fitz.Pixmap(src, gx[0]); mk = fitz.Pixmap(src, gx[1])
if pm.n - pm.alpha != 3: pm = fitz.Pixmap(fitz.csRGB, pm)
pm = fitz.Pixmap(pm, mk)
pm.save(os.path.join(UP, f'{BK}-wheel-gold.png')); GOLD = f'/uploads/{BK}-wheel-gold.png'
R0 = fitz.Rect()
for d in src[14].get_drawings():
    r = d['rect']
    if 100 < r.x0 and r.x1 < 520 and 100 < r.y0 and r.y1 < 360: R0 |= r
GREY = render_img(15, R0 + (-3, -3, 3, 3), f'{BK}-wheel.png', 400)
images += [GOLD, GREY]

# 각주 18 의 3계 26천 표: 각주가 있는 쪽에서 그림 선이 모인 곳
for n in range(163, 210):
    t = src[n - 1].get_text()
    if '3계界 26천天' in t and '비상비비상처천' in t:
        rs = [d['rect'] for d in src[n - 1].get_drawings() if d['rect'].x0 > 150 and d['rect'].y0 > 120 and d['rect'].height < 400 and d['rect'].width < 380]
        Rt = fitz.Rect(min(r.x0 for r in rs), min(r.y0 for r in rs), max(r.x1 for r in rs), max(r.y1 for r in rs))
        Rt.x0 = Lm(n) + 2
        TABLE = (n, Rt)
        break
assert TABLE, '3계 26천 표를 찾지 못함'
TBL = render_img(TABLE[0], TABLE[1] + (-2, -2, 2, 2), f'{BK}-3gye26cheon.png', 300); images.append(TBL)

# ---------- 속표지 (PDF 1) ----------
P = newpage(n=1)
L = vlines(1); addtxt(1, L)
for r in sorted(L, key=lambda r: r[5]):
    t = clean(render(toks(r)))
    z = max(s['size'] for s in r[3])
    P['paras'].append(('^^ ' if z > 40 else ':: ') + t)
chapters.append(('속표지', 0, None))

# ---------- 일러두기 (PDF 2) ----------
P = newpage(n=2)
items = []
for r in vlines(2):
    t = raw(r); PDFTXT.append((2, t))
    if 'Dotum' in r[3][0]['font']: continue      # '일러두기' → 장 이름
    tk = toks(r)
    if t.lstrip().startswith('*'): items.append([tk, r])
    else:
        pr = items[-1][1]; full = pr[2] > 464
        sep = (' ' if tspace(pr) else '') if full else '\n'
        items[-1][0] += [(sep, False, False, False)] + tk; items[-1][1] = r
P['paras'] = [re.sub(r'^\*\s+', '* ', clean(render(x[0]))) for x in items]
chapters.append(('일러두기', 1, None))

# ---------- 차례 (PDF 3) ----------
P = newpage(n=3)
tl = []; prevy = None
for r in vlines(3):
    PDFTXT.append((3, raw(r)))
    t = plain(r)
    if t == '차례': continue
    if prevy is not None and r[5] - prevy > 35: tl.append('~')
    prevy = r[5]
    m = re.match(r'(.*?)\s+(\d+)$', t)
    head, pg = (m.group(1), m.group(2)) if m else (t, None)
    if 'Gyeonggi' in r[3][0]['font']:
        tl.append(f'**{head}**' + (f' | {pg}' if pg else ''))
    else:
        lev = '-- ' if r[1] > 155 else '- '
        tl.append(lev + head + (f' | {pg}' if pg else ''))
P['paras'] = ['%% ' + '\n'.join(tl)]
chapters.append(('차례', 2, None))

# ---------- 예경문 (PDF 5) ----------
P = newpage(n=5)
grp = []; prevy = None
for r in vlines(5):
    PDFTXT.append((5, raw(r)))
    if r[3][0]['size'] > 20 and 'Gyeonggi' in r[3][0]['font']: continue    # '예경문' → 장 이름
    if prevy is not None and r[5] - prevy > 40:
        P['paras'].append(':: ' + '\n'.join(grp)); grp = []
    pron = 'BatangPL' in r[3][0]['font']
    grp.append(clean(render(toks(r, nobold=pron)))); prevy = r[5]
P['paras'].append(':: ' + '\n'.join(grp))
chapters.append(('예경문', 3, None))

# ---------- 필수 자비경 (PDF 6~11) ----------
P = newpage(n=6); pi = len(PAGES) - 1
P['paras'].append(f'![#법륜]({GOLD})')
for r in vlines(6):
    PDFTXT.append((6, raw(r)))
    if r[3][0]['size'] < 12:
        FN['*'] = [(re.sub(r'^\*\s*', '', plain(r)), False, False, False)]; P['fns'].append('*'); continue
    if raw(r).rstrip().endswith('*'):
        tk = toks(r); tk[-1] = (tk[-1][0].rstrip()[:-1],) + tk[-1][1:]
        t = clean(render(tk)) + '[^*]'
    else: t = clean(render(toks(r)))
    P['paras'].append(':: ' + t)
chapters.append(('필수 자비경', pi, None))
for n in range(7, 12):
    P = newpage(n=n)
    cur = None; prevy = None
    for r in vlines(n):
        PDFTXT.append((n, raw(r)))
        t = clean(render(toks(r, allbold=True)))
        if re.match(r'\d+\.(\s|$)', t):
            P['paras'].append([re.sub(r'^(\d+\.)\s*', r'\1 ', t)]); cur = P['paras'][-1]; continue
        cur.append(t)
    P['paras'] = ['++ **' + '**\n**'.join(p) + '**' for p in P['paras']]
    P['paras'] = [re.sub(r'^\+\+ \*\*(\d+\.) ', r'++ **\1 ', p) for p in P['paras']]

# ---------- 본문 ----------
def sect(n):
    return 'I' if n < 65 else 'II' if n < 161 else 'III' if n < 211 else 'IV' if n < 220 else 'NOTE'


def fn_line_y(n):
    ys = [d['rect'].y0 for d in src[n - 1].get_drawings()
          if d['rect'].height < 1 and 40 < d['rect'].width < 60 and Lm(n) - 2 < d['rect'].x0 < Lm(n) + 2 and 150 < d['rect'].y0 < 700]
    return min(ys) if ys else None


def kind(n, r, fy, prevk):
    sp = [s for s in r[3] if s['text'].strip() and not is_ref(s)]
    f0 = sp[0]; f, z = f0['font'], round(f0['size'], 1)
    fonts = ' '.join(s['font'] for s in sp)
    zmax = max(round(s['size'], 1) for s in sp)
    t = raw(r)
    sc = sect(n)
    if fy is not None and r[5] > fy: return 'F'
    if sc in ('III', 'IV', 'NOTE'):
        if 'BatangPM' in f and z > 15: return 'H'
        if 'DotumPB' in f and z > 13 and re.match(r'\s*\d\) ', t): return 'H'
        if any('Gyeonggi' in s['font'] for s in sp): return 'Q'
        if sc == 'IV' and r[1] - Lm(n) > 150: return 'S'
        return 'B'
    if sc == 'I':
        if 'BatangPB' in f and z > 14:
            return 'N' if re.fullmatch(r'\s*\d\d\s*', t) else 'H'
        if 'Times' in f and z > 17: return 'P'
        if 'BatangPL' in f and prevk == 'P': return 'R'
        if 'Gyeonggi' in fonts: return 'K'
        raise SystemExit(f'모르는 줄 {n} {f} {z} {t!r}')
    # II
    if n == 69:
        if 'Gyeonggi' in f and z > 20: return 'TC'
        if zmax > 20 and 'Times' in f: return 'T'
        if 'BatangPL' in f and z > 14: return 'TC'
        if 'Gyeonggi' in f and z > 20: return 'TC'
    if 'Gyeonggi' in f and re.fullmatch(r'\s*\d\d\s*', t): return 'N'
    if 'Times' in f and 'Bold' in f and z > 16: return 'P'
    if 'BatangPL' in f and prevk == 'P': return 'R'
    if any('Gyeonggi' in s['font'] and s['size'] > 15 for s in sp): return 'K'
    if zmax < 13.2: return 'G'
    raise SystemExit(f'모르는 줄 {n} {f} {z} {t!r}')


WRAPS = []
prev_fn = None   # (fn 번호, 마지막 줄, 쪽)


def cell_text(cs):
    """표 칸 글자들 → 굵게 표시가 든 글 (줄이 바뀌면 빈칸 하나)"""
    cs = sorted(cs, key=lambda c: (round(c['oy'] / 3), c['bbox'][0]))
    T = []; py = None
    for c in cs:
        if py is not None and abs(c['oy'] - py) > 3: T.append((' ', False, False, False))
        T.append((c['c'], 'Bold' in c['font'], False, False)); py = c['oy']
    return re.sub(r'\s+', ' ', render(T)).strip()


def pron_table(n, P, pi):
    pg = src[n - 1]
    allc = []
    for b in pg.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    c = dict(c); c['font'] = s['font']; c['oy'] = s['origin'][1]; allc.append(c)
    hs = sorted(set(round(d['rect'].y0, 1) for d in pg.get_drawings() if d['rect'].height < 1.5 and d['rect'].width > 20))
    vs = sorted(set(round(d['rect'].x0, 1) for d in pg.get_drawings() if d['rect'].width < 1.5 and d['rect'].height > 20))
    vs = sorted(set(round(v) for v in vs))      # 108 142 179 276(277) 310 352 470
    cols = [108, 142, 179, 277, 310, 352, 470]
    top, bot = hs[0], hs[-1]
    inbox = [c for c in allc if top - 1 < (c['bbox'][1] + c['bbox'][3]) / 2 < bot + 1]
    outside = [c for c in allc if c not in inbox]
    rows = list(zip(hs[:-1], hs[1:]))
    grid = [[[] for _ in range(6)] for _ in rows]
    for c in inbox:
        cx = (c['bbox'][0] + c['bbox'][2]) / 2; cy = (c['bbox'][1] + c['bbox'][3]) / 2
        ri = next(i for i, (a, b_) in enumerate(rows) if a - 0.5 <= cy < b_ + 0.5)
        ci = next(i for i in range(6) if cols[i] - 1 <= cx < cols[i + 1] + 1)
        grid[ri][ci].append(c)
    G = [[cell_text(x) for x in row] for row in grid]
    head = G[0]
    assert head[0] == head[3] and head[1] == head[4] and head[2] == head[5], head
    lines = ['| ' + ' | '.join(h.replace('**', '') for h in head[:3]) + ' |', '|---|---|---|']
    for half in (0, 3):
        for row in G[1:]:
            if any(row[half:half + 3]): lines.append('| ' + ' | '.join(row[half:half + 3]) + ' |')
    # 표 위 제목 · 표 아래 풀이
    L = body_lines(n)
    PDFTXT.append((n, ''.join(c['c'] for c in inbox)))
    for r in L:
        if r[5] < top - 3:
            PDFTXT.append((n, raw(r)))
            t = clean(render(toks(r, nobold=True)))
            P['paras'].append('## ' + t); subs.append((t, pi, t)); P['kinds'][len(P['paras']) - 1] = 'X'
    P['paras'].append('\n'.join(lines)); P['kinds'][len(P['paras']) - 1] = 'X'
    items = []
    for r in L:
        if r[5] <= bot + 3: continue
        PDFTXT.append((n, raw(r)))
        tk = toks(r)
        if raw(r).lstrip().startswith('*'): items.append([tk, r])
        else:
            pr = items[-1][1]; full = pr[2] > Rm(n) - 16
            sep = (' ' if tspace(pr) else '') if full else '\n'
            if full: WRAPS.append((P['lab'], sep, render(toks(pr))[-12:], render(tk)[:12]))
            items[-1][0] += [(sep, False, False, False)] + tk; items[-1][1] = r
    for x in items:
        P['paras'].append(re.sub(r'^\*\s+', '* ', clean(render(x[0])))); P['kinds'][len(P['paras']) - 1] = 'X'


for n in range(13, 222):
    if n in SKIP: continue
    body = body_lines(n)
    P = newpage(lab_of(n), n); pi = len(PAGES) - 1
    if n in DIVS:
        addtxt(n, body)
        P['paras'] = [f'![#법륜]({GOLD})'] + [('^^ ' if r[3][0]['size'] > 30 else ':: ') + clean(render(toks(r))) for r in body]
        chapters.append((DIVS[n], pi, None)); continue
    if n in SEPS:
        addtxt(n, body)
        assert len(body) == 1 and raw(body[0]).strip() == 'Dhammacakkappavattanasutta', n
        P['paras'] = [f'![#법륜]({GREY})', ':: **°°Dhammacakkappavattanasutta°°**'] if n == 219 else []; continue   # 법륜 구분 쪽: 그림·Dhammacakkappavattanasutta 줄은 펴내는 글 끝(PDF 219)에만 (운영자 요청 2026-12-20)
    if n == 67:   # 약어표 — 두 칸 상자, 칸마다 위에서 아래로
        addtxt(n, body)
        P['paras'].append('## 약어표'); subs.append(('약어표', pi, '약어표')); P['kinds'][0] = 'X'
        cells = []
        for b_ in src[n - 1].get_text('rawdict')['blocks']:
            for l in b_.get('lines', []):
                sp = []
                for s_ in l['spans']:
                    t_ = ''.join(c['c'] for c in s_['chars'])
                    if t_: s_ = dict(s_); s_['text'] = t_; sp.append(s_)
                if not ''.join(x['text'] for x in sp).strip() or 'Dotum' in sp[0]['font']: continue
                bo = sp[-1]['origin'][1]
                if bo > 705: continue
                cells.append([bo + 3, l['bbox'][0], l['bbox'][2], sp, bo - 3, bo])
        for col in ((130, 300), (300, 520)):
            rs = sorted([r for r in cells if col[0] <= r[1] < col[1]], key=lambda r: r[5])
            grp = []; py = None
            for r in rs:
                t = re.sub(r'\s+', ' ', render(toks(r))).strip()
                if py is not None and r[5] - py > 25:
                    P['paras'].append('\n'.join(grp)); P['kinds'][len(P['paras']) - 1] = 'X'; grp = []
                grp.append(t); py = r[5]
            P['paras'].append('\n'.join(grp)); P['kinds'][len(P['paras']) - 1] = 'X'
        continue
    if n == 68:
        pron_table(n, P, pi); continue
    if n in (220, 221):
        if n == 220: chapters.append(('필수 자비경이 설해진 배경', pi, None))
        items = []
        for r in sorted(body, key=lambda r: r[5]):
            PDFTXT.append((n, raw(r)))
            if r[3][0]['size'] > 15:
                P['paras'].append('## ' + plain(r)); P['kinds'][len(P['paras']) - 1] = 'X'; continue
            tk = toks(r)
            if raw(r).lstrip().startswith('*'): items.append([tk, r])
            else:
                pr = items[-1][1]; full = pr[2] > Rm(n) - 8
                sep = (' ' if tspace(pr) else '') if full else '\n'
                if full: WRAPS.append((P['lab'], sep, render(toks(pr))[-12:], render(tk)[:12]))
                items[-1][0] += [(sep, False, False, False)] + tk; items[-1][1] = r
        for x in items:
            P['paras'].append(re.sub(r'^\*\s+', '* ', clean(render(x[0])))); P['kinds'][len(P['paras']) - 1] = 'X'
        continue
    sc = sect(n)
    fy = fn_line_y(n)
    Lx = Lm(n)
    cur = None; ck = None; prev = None
    for r in body:
        if n == TABLE[0] and TABLE[1].contains(fitz.Point(r[1] + 1, r[5])): continue   # 표 안 글 → 그림
        PDFTXT.append((n, raw(r)))
        k = kind(n, r, fy, ck if prev is not None and r[5] - prev[5] < 28 else None)
        rt = raw(r)
        if k == 'F':
            m = re.match(r'\s*(\d+)\t', rt)
            if m:
                tk = toks(r)
                if tk[0][3]: tk = tk[1:]; log['각주 번호(풀이 앞) 뺌'] += 1
                tk[0] = (re.sub(r'^\s*\d+\s*', '', tk[0][0]),) + tk[0][1:]
                fid = m.group(1); FN[fid] = tk; P['fns'].append(fid); prev_fn = (fid, r, n); log['각주'] += 1
            else:
                if n == TABLE[0] and r[5] > TABLE[1].y1:   # 표 아래 출처 줄
                    P.setdefault('tsrc', []).append(r); continue
                fid, pr, pn = prev_fn
                full = (pr[2] > Rm(pn) - 8 or not fits(pr, r, pn)) and not raw(pr).endswith('\n')   # 오른쪽이 들쭉날쭉한 각주(빠알리 인용)도 다음 낱말이 안 들어가면 이음
                sep = (' ' if tspace(pr) else '') if full else '\n'
                if pn != n: log['다음 쪽으로 넘어간 각주'] += 1
                if full: WRAPS.append((P['lab'], sep, render(toks(pr))[-12:], render(toks(r))[:12]))
                FN[fid] += [(sep, False, False, False)] + toks(r); prev_fn = (fid, r, n)
            continue
        if sc == 'III' and prev_fn and prev_fn[2] == n - 1 and k == 'B' and cur is None and False: pass
        allb = k in ('Q', 'K', 'N', 'T')
        tk = toks(r, allbold=allb, noital=(k == 'G'), nobold=(k == 'R'))
        if k in ('H',):
            if ck == 'H' and cur is not None and r[5] - prev[5] < 40:
                pr = prev; sep = ' ' if tspace(pr) else ''
                P['paras'][cur] += [(sep, False, False, False)] + tk; prev = r; continue
            P['paras'].append(tk); cur = len(P['paras']) - 1; ck = 'H'; P['kinds'][cur] = 'H'; prev = r; continue
        gap = r[5] - prev[5] if prev is not None else None
        if k in ('B', 'S'):
            newp = r[1] - Lx > 8 or ck != k or (gap is not None and gap > 40)
            if k == 'S': newp = True
        elif k == 'Q':
            newp = ck != k or (gap is not None and gap > 40)
        elif k == 'K':
            newp = ck != k or (gap is not None and gap > (80 if sc == 'I' else 45))
        elif k == 'G':
            newp = r[1] - Lx < 6 or ck != 'G'
        elif k == 'P':
            newp = ck not in ('P', 'R') or (gap is not None and gap > 45)
        elif k == 'R':
            newp = False
        else:
            newp = True
        if not newp and cur is not None:
            tsp = tspace(prev)
            if k in ('P', 'R'):
                sep = '\n'; full = False
            elif k == 'G':
                sep = ' ' if tsp else ''; full = True
            elif sc == 'I' and k == 'K':
                full = not fits(prev, r, n)
                sep = (' ' if tsp else '') if full else '\n'
            else:
                full = prev[2] > Rm(n) - 8
                sep = (' ' if tsp else '') if full else '\n'
            if full and any(n == a and raw(prev).rstrip().endswith(b_) and raw(r).lstrip().startswith(c) for a, b_, c in JFIX): sep = ' '; log['손 목록 띄움'] += 1
            if full and any(n == a and raw(prev).rstrip().endswith(b_) and raw(r).lstrip().startswith(c) for a, b_, c in JNOFIX): sep = ''; log['손 목록 붙임'] += 1
            if k == 'Q' and n in (193, 194) and re.search(r'다\.\)?\s*$', raw(prev).replace('\x07', '')) and not re.search(r'\d\s*$', raw(prev)):
                sep = '\n'; full = False; log['3전12행상 문장마다 줄'] += 1   # 3전12행상: 문장마다 줄 (DL-0082 와 같게)
            if full: WRAPS.append((P['lab'], sep, render(toks(prev))[-12:], render(tk)[:12]))
            else: log['문단 안 줄 바꿈'] += 1
            P['paras'][cur] += [(sep, False, False, False)] + tk
            prev = r; ck = k if k != 'R' else 'R'; continue
        P['paras'].append(tk); cur = len(P['paras']) - 1; ck = k
        P['kinds'][cur] = k if k != 'R' else 'P'
        prev = r
    if n == TABLE[0]:
        rs = P.pop('tsrc')
        P['after'] = [f'![#3계 26천 표]({TBL})', clean(render(toks(rs[0]) + [('\n', 0, 0, 0)] + toks(rs[1])))]

# ---------- 저자·옮긴이 소개 (PDF 223) ----------
P = newpage(n=223); pi = len(PAGES) - 1
grp = None
for r in vlines(223):
    PDFTXT.append((223, raw(r)))
    if 'BatangPM' in r[3][0]['font']:
        t = clean(render(toks(r)))
        P['paras'].append(t); chapters.append((re.sub(r'\*\*', '', t), pi, len(P['paras']) - 1)); grp = None; continue
    t = clean(render(toks(r)))
    if grp is None: P['paras'].append(t); grp = len(P['paras']) - 1
    else: P['paras'][grp] += '\n' + t

# ---------- 판권지 (PDF 232) ----------
P = newpage(n=232); pi = len(PAGES) - 1
chapters.append(('판권지', pi, None))
prevy = None
for r in sorted(vlines(232), key=lambda r: r[5]):
    PDFTXT.append((232, raw(r)))
    t = re.sub(r'[ \t\u2009]+', ' ', raw(r)).replace('\x07', '').strip()
    t = re.sub(r'\s+', ' ', t)
    lab0 = 'Dotum' in r[3][0]['font']
    if 'Gyeonggi' in r[3][0]['font'] and r[3][0]['size'] > 12: t = '**' + t + '**'
    if P['paras'] and '발행' in t and '발행' in P['paras'][-1].split('\n')[-1]:
        P['paras'][-1] += '\n' + t
    elif not lab0 and r[1] > 140 and prevy is not None and r[5] - prevy < 16 and P['paras']:
        P['paras'][-1] += '\n' + t
    else: P['paras'].append(t)
    prevy = r[5]

# ---------- 마무리 ----------
def wrapb(p):
    out = []
    for l in p.split('\n'):
        m = re.match(r'^(\s*)(.*?)(\s*)$', l)
        out.append(m.group(1) + ('**' + m.group(2) + '**' if m.group(2) else '') + m.group(3))
    return '\n'.join(out)


out_pages = []
for P in PAGES:
    kinds = P.get('kinds', {})
    res = []
    for j, p in enumerate(P['paras']):
        k = kinds.get(j)
        if isinstance(p, list) and p and isinstance(p[0], tuple): p = render(p)
        if not p.startswith('%% ') and k != 'X':
            p = clean(p)
            p = re.sub(r'\[\^(\d+)\]\s+(?=\[\^)', r'[^\1]', p)
        if k == 'H':
            p = '## ' + p.replace('**', ''); title = p[3:]
            subs.append((title, len(out_pages), title[:20]))
        elif k == 'N':
            p = '## ' + p.replace('**', '').strip()
            if sect(P['n']) == 'II': subs.append((p[3:], len(out_pages), p[3:]))
        elif k == 'T':
            p = '## ' + p.replace('**', ''); subs.append((p[3:], len(out_pages), p[3:]))
        elif k == 'TC':
            p = ':: ' + p
        elif k == 'Q':
            p = '++ ' + wrapb(p)
        elif k in ('K', 'P'):
            ls = p.split('\n')
            if k == 'P':
                # 빠알리 줄(굵게 — Ⅱ)과 한글 소리 줄이 번갈아 옴: 꾸밈은 줄마다 그대로
                p = '\n'.join(ls)
            else:
                p = wrapb(p)
        elif k == 'S':
            p = '>> ' + p
        res.append(p)
    for f in P['fns']:
        res.append(f'[^{f}]: ' + re.sub(r'(?<=\S)[ ]{2,}(?=\S)', ' ', re.sub(r'[ ]*\n[ ]*', '\n', render(FN[f]))).strip())
    res += P['after']
    out_pages.append(res)

# 목차
order = []
for t, pi, j in chapters: order.append((pi, 0 if j is None else j, 0, dict(title=t, page=pi + 1, sub=False, **({'at': re.sub(r'\*\*', '', out_pages[pi][j])[:20]} if j else {}))))
for t, pi, at in subs: order.append((pi, 1, 1, dict(title=('    ' if re.match(r'\d\) ', t) else '  ') + t.replace('°°', ''), page=pi + 1, sub=True, at=at)))
toc = [x[3] for x in sorted(order, key=lambda x: (x[0], x[2], x[1]))]
def pidx(e):
    if not e.get('at'): return -1
    ps = out_pages[e['page'] - 1]
    key = re.sub(r'\s|\*\*', '', e['at'])
    return next((k for k, s in enumerate(ps) if re.sub(r'\s|\*\*|^## ', '', s).startswith(key)), 999)
toc.sort(key=lambda e: (e['page'], 0 if not e['sub'] else 1, pidx(e)) if not e.get('at') else (e['page'], 1, pidx(e)))

body = ''
for P, ps in zip(PAGES, out_pages):
    body += (f"=== {P['lab']} ===" if P['lab'] else '=== ===') + '\n\n' + '\n\n'.join(ps) + '\n\n'
body = body.rstrip() + '\n'

if VERIFY:
    def strip_md(s):
        s = re.sub(r'^=== .* ===$|^=== ===$', '', s, flags=re.M)
        s = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', s)
        s = re.sub(r'^(## |\^\^ |:: |>> |\+\+ |%% |-- |- )', '', s, flags=re.M)
        s = re.sub(r'^\|---\|---\|---\|$', '', s, flags=re.M)
        s = re.sub(r'\[\^(\d+|\*)\]:?', r'\1', s)
        s = re.sub(r'^~$', '', s, flags=re.M); s = s.replace('**', '').replace('°°', '')
        s = re.sub(r' \| (?=\d+$)', '', s, flags=re.M)
        s = '\n'.join(re.sub(r'^\| | \|$', '', re.sub(r' \| ', '', l)) if l.startswith('| ') else l for l in s.split('\n'))
        return re.sub(r'\s', '', s)
    a = collections.Counter(re.sub(r'[\s\x07\xad]', '', ''.join(t for _, t in PDFTXT)))
    b = collections.Counter(strip_md(body))
    print('PDF 글자', sum(a.values()), '본문 글자', sum(b.values()))
    print('PDF 에만:', dict(a - b)); print('본문에만:', dict(b - a))
    print('표', TABLE)
    import difflib
    A = re.sub(r'[\s\x07\xad]', '', ''.join(t for _, t in PDFTXT)); B = strip_md(body)
    sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
    if '--diff' in sys.argv:
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op != 'equal': print(op, repr(A[max(0, i1 - 15):i2 + 5]), '→', repr(B[j1:j2]))
if WRAP:
    os.makedirs('/tmp/dl83', exist_ok=True)
    with open('/tmp/dl83/wrap.tsv', 'w') as f:
        for w in WRAPS: f.write('\t'.join(map(str, w)) + '\n')

out = os.path.join(REPO, 'content/texts', f'{BK}.json')
say = {TBL: SAY_TABLE}
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [{'image': u, 'caption': ''} for u in images], 'say': say, 'word_list': True, 'body': body},
          open(out, 'w'), ensure_ascii=False, indent=1)
print(dict(log), '쪽', len(PAGES), '장', len(chapters), '각주', len(FN), '줄 잇기', len(WRAPS), '→', out)
