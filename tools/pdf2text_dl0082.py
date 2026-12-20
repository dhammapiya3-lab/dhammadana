"""『초전법륜경 初轉法輪經』(DL-0082, 활성 스님 해설·감수, 백도수 옮김, 고요한소리 금구의 말씀·둘, 초판 2쇄 2023) PDF → content/texts/DL-0082.json
  python3 tools/pdf2text_dl0082.py 책.pdf [--verify] [--wrap]

PDF 194쪽 (InDesign CC, 재단선 표시가 있는 인쇄용 PDF). **PDF 쪽 = 인쇄 쪽** (쪽 위 머리글 숫자 11~182).
쪽 이름: 머리글 숫자가 있는 쪽은 그 숫자, 머리글이 없는 쪽(장 표지 9·19·73·97 는 머리글 있음, 법륜 구분 쪽 17·71·95·100·111…)은
앞뒤 번호 사이면 PDF 쪽 번호. 앞쪽(속표지·일러두기·차례)·뒤쪽(183 마지막 구분 쪽·185 저자 소개·194 판권지)은 이름 없음.
넣지 않은 것: PDF 1 반표제(속표지와 겹침), 2·4·8·10·18·20·72·74·96·98·184 빈 쪽, 3쪽 〈고요한소리〉 글자 그림,
186~193 〈고요한소리〉 안내·도서 목록(DL-0062·0081 과 같게), 재단선·쪽 머리글.

장 9개: 속표지(PDF 3) · 일러두기(5) · 차례(6~7, `%% `) · Ⅰ 펴내는 글(9~17) · Ⅱ 경 해설(19~71) · Ⅲ 초전법륜경(73~95)
· Ⅳ 빠알리-한글 대역對譯(97~183) · 해설‧감수 활성 스님 · 옮긴이 백도수(185) · 판권지(194).
 - 장 표지(9·19·73·97): 금빛 법륜 그림(DL-0082-wheel-gold.png) + `^^ Ⅰ` `^^ 펴내는 글` (19쪽은 `:: 활성 스님`).
 - 법륜 구분 쪽(17·71·95·100·111·117…183): 쪽 이름만 두고 그림·'Dhammacakkappavattanasutta' 줄은 넣지 않음(운영자 요청 2026-12-20).
 - 본문 KoPubBatangLight 11.9, 첫 줄 들여쓰기(+11.4)나 벌어진 줄 사이로 새 문단. 소제목 KoPubBatangPM 12.4 → `## `(두 줄 제목은 이음).
   굵은 글(KoPubBatangPB) → **…**, 로마자 기울임(Times Italic) → °°…°°.
 - Ⅰ·Ⅱ 의 경 인용(경기바탕 B, 11.4 들여 쓴 묶음) → `++ **…**`, 덜 찬 줄 다음은 줄 바꿈(3전12행상 줄들).
 - 줄 잇기: 꽉 찬 줄 다음 줄은 이어 붙임 — 줄 끝에 빈칸 글자가 있으면 띄우고 없으면 붙임(InDesign 이 낱말 가운데에서도 줄을 바꿈).
 - Ⅲ: 단락 번호 '01' 줄 → `## 01`, 한글 경문(경기바탕 B 12.9) → `**…**` 문단.
 - Ⅳ: 99쪽 약어표(두 칸 상자 — 칸마다 위에서 아래로, 빈 줄로 묶음), 101쪽 경 이름 `## Dhammacakkappavattanasutta` + `**초전법륜경**`,
   빠알리 원문(Times Bold 12.9, '01' 번호로 시작) → `**01 Evaṃ …**` 문단, 한글 번역 → `**…**`, 단어장(9.9, 표제어 Times Bold) → 표제어마다 한 문단
   (`**evaṃ:** ind. adv. 이와 같이.` — 단어장의 로마자는 바로 선 글씨라 °° 없음). 읽기 목차에 '01'~'20' 아랫단계(at)로 › 가 멈추게.
 - 각주 25개(Ⅰ·Ⅱ): 본문 번호 KoPubDotumPB 7.9 → [^n], 쪽 아래 구분선 아래 '번호⇥' 줄 → [^n]: …, 다음 쪽으로 넘어간 각주는 이어 붙임.
   각주 18(61쪽 '3계界 26천天')의 표는 그림(DL-0082-3gye26cheon.png, say 로 소리 글)으로 각주 바로 뒤에, 그 아래 출처 줄.
 - 펴내는 글 끝 '〈고요한소리〉 편집실' → `>> `.
글자는 PDF 그대로. 탭·\x07 은 빈칸으로, 빈칸 여럿은 하나로(차례 빼고).
"""
import sys, re, json, os, collections
import fitz

pdf = sys.argv[1]
VERIFY = '--verify' in sys.argv
WRAP = '--wrap' in sys.argv
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, ED = 'DL-0082', '초판 2쇄'
src = fitz.open(pdf)
log = collections.Counter()
UP = os.path.join(REPO, 'public/uploads')
W = 249.5          # 본문 줄 폭
SEPS = {17, 71, 95, 100, 111, 117, 125, 129, 133, 145, 159, 171, 179, 183}   # 법륜 구분 쪽
DIVS = {9: 'Ⅰ 펴내는 글', 19: 'Ⅱ 경 해설', 73: 'Ⅲ 초전법륜경', 97: 'Ⅳ 빠알리-한글 대역對譯'}
SKIP = {1, 2, 4, 8, 10, 18, 20, 72, 74, 96, 98, 184} | set(range(186, 194))
TABLE = (61, fitz.Rect(99, 214, 350, 489))   # 각주 18 의 3계 26천 표
SAY_TABLE = ('3계 26천 표입니다. 위에서부터 아래로 읽습니다.\n'
             '무색계: 비상비비상처천(nevasññānāsaññāyatana), 무소유처천(akiñcaññāyatana), 식무변처천(viññāṇañcāyatana), 공무변처천(ākāsānañcāyatana).\n'
             '색계, 사선천: 색구경천(akaniṭṭha), 선견천(sudassin), 선현천(sudassa), 무열천(atappa), 무번천(aviha). 이 다섯이 오정거천입니다. 그리고 무상유정(asaññasatta), 광과천(vehapphala).\n'
             '색계, 삼선천: 변정천(subhakiṇṇa), 무량정천(appamāṇasubha), 소정천(parittasubha).\n'
             '색계, 이선천: 광음천(ābhassara), 무량광천(appamāṇābha), 소광천(parittābha).\n'
             '색계, 초선천: 대범천(mahābrahma), 범보천(brahmapurohita), 범중천(brahmapārisajja).\n'
             '욕계천상: 타화자재천(paranimmitavasavattī), 화락천(nimmāṇarati), 도솔천(tusita), 곧 지족천, 야마천(yāma), 삼십삼천(tāvatiṃsa), 곧 도리천, 사천왕천(cātummāharājikā).')

# 줄 끝에 빈칸 글자가 없는데 낱말 사이인 곳 (줄 잇기 전부를 읽어 찾음) — (PDF 쪽, 앞 줄 끝, 다음 줄 첫머리)
JFIX = [(53, '진리는', '닦아야')]
PDFTXT = []   # (pdf 쪽, 글) — 대조용: 본문에 넣은 줄의 글자


def is_ref(s):
    return 'Dotum' in s['font'] and s['size'] < 8.5 and s['text'].strip().isdigit() and '\t' not in s['text']


def Lm(n): return 99.2 if n % 2 else 85.0


def vlines(n):
    """한 쪽의 줄(같은 높이 조각은 한 줄로): [y아래, x0, x1, spans, 가운데 y, 기준선]"""
    L = []; S = []
    for b in src[n - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text']]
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


def fn_line_y(n):
    ys = [d['rect'].y0 for d in src[n - 1].get_drawings()
          if d['rect'].height < 1 and 30 < d['rect'].width < 45 and 80 < d['rect'].x0 < 110 and 120 < d['rect'].y0 < 560]
    return min(ys) if ys else None


def toks(r, allbold=False, noital=False):
    """줄 → 조각 [(글, 굵게, 기울임, 각주번호인지)]"""
    o = []
    for s in r[3]:
        t = re.sub('[\x07\r]', '', s['text']).replace('\n', ' ').replace('\t', ' ')
        if not t: continue
        if is_ref(s): o.append((f'[^{t.strip()}]', False, False, True)); log['각주 번호'] += 1; continue
        f = s['font']
        b = (not allbold) and ('BatangPB' in f or 'Bold' in f)
        i = (not noital) and ('Italic' in f or 'Ital' in f)
        o.append((t, b, i, False))
    return o


def render(T):
    """조각들 → 글 (**굵게** °°기울임°°)"""
    T = [x for x in T if x[0]]
    # 빈칸만인 조각은 앞뒤 꾸밈이 같으면 그 꾸밈으로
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


def render_img(n, rect, name, dpi=300):
    pix = src[n - 1].get_pixmap(dpi=dpi, clip=rect)
    pix.save(os.path.join(UP, name)); return '/uploads/' + name


PAGES = []
images = []
chapters = []   # (title, page index, para index or None)
subs = []       # (title, page index, at)
FN = {}


def newpage(lab='', n=None):
    P = {'lab': lab, 'paras': [], 'fns': [], 'after': [], 'n': n}; PAGES.append(P); return P


def addtxt(n, rs):
    for r in rs: PDFTXT.append((n, raw(r)))


# ---------- 그림 ----------
gx = src[8].get_images(full=True)[0]
pm = fitz.Pixmap(src, gx[0]); mk = fitz.Pixmap(src, gx[1])
pm = fitz.Pixmap(fitz.csRGB, pm); pm = fitz.Pixmap(pm, mk)
pm.save(os.path.join(UP, f'{BK}-wheel-gold.png')); GOLD = f'/uploads/{BK}-wheel-gold.png'
R0 = fitz.Rect()
for d in src[16].get_drawings():
    r = d['rect']
    if 60 < r.x0 and r.x1 < 380 and 60 < r.y0 and r.y1 < 540: R0 |= r
GREY = render_img(17, R0 + (-3, -3, 3, 3), f'{BK}-wheel.png', 400)
images += [GOLD]
TBL = render_img(TABLE[0], TABLE[1], f'{BK}-3gye26cheon.png', 300); images.append(TBL)

# ---------- 앞쪽 ----------
P = newpage(n=3)
L = vlines(3); addtxt(3, L)
P['paras'] = [':: ' + render(toks(L[0])).strip(), '^^ ' + render(toks(L[1])).strip(), ':: ' + render(toks(L[2])).strip(),
              ':: ' + render(toks(L[3])).strip(), ':: ' + render(toks(L[4])).strip()]
chapters.append(('속표지', 0, None))

P = newpage(n=5)
items = []
for r in vlines(5):
    t = raw(r)
    if 'Dotum' in r[3][0]['font']: PDFTXT.append((5, t)); continue   # '일러두기' → 장 이름
    PDFTXT.append((5, t))
    tk = toks(r)
    if t.lstrip().startswith('*'): items.append([tk, r])
    else:
        pr = items[-1][1]; full = pr[2] > 99.2 + W - 6
        sep = (' ' if raw(pr).endswith((' ', '\t')) else '') if full else '\n'
        items[-1][0] += [(sep, False, False, False)] + tk; items[-1][1] = r
P['paras'] = [re.sub(r'^\*\s+', '* ', render(x[0]).strip()) for x in items]
chapters.append(('일러두기', 1, None))

P = newpage(n=6)
tl = []
for n in (6, 7):
    prevy = None
    for r in vlines(n):
        t = re.sub(r'\s+', ' ', raw(r).replace('\x07', '')).strip()
        PDFTXT.append((n, raw(r)))
        if t == '차 례': continue
        if prevy is not None and r[5] - prevy > 30: tl.append('~')
        if n == 7 and prevy is None: tl.append('~')
        prevy = r[5]
        if 'Gyeonggi' in r[3][0]['font']:
            m = re.match(r'(.*?)\s*[—\s]+\s*(\d+)$', t)
            tl.append(f'**{m.group(1).strip()}** | {m.group(2)}')
        else:
            lev = '-- ' if r[1] > 103 else '- '
            tl.append(lev + t)
P['paras'] = ['%% ' + '\n'.join(tl)]
chapters.append(('차례', 2, None))


# ---------- 본문 ----------
def sect(n):
    return 'I' if n < 19 else 'II' if n < 73 else 'III' if n < 97 else 'IV'


WRAPS = []


def kind(n, r, fy):
    sp = [s for s in r[3] if s['text'].strip() and not is_ref(s)]
    f0 = sp[0]; f, z = f0['font'], round(f0['size'], 1)
    if fy is not None and r[5] > fy: return 'F'
    if 'BatangPM' in f and z > 12: return 'H'
    sc = sect(n)
    if sc in ('I', 'II'):
        if 'Gyeonggi' in f and 10.5 < z < 11.5 and re.match(r'\s*\d\) ', raw(r)): return 'H'   # '1) 고성제…' 소제목
        if 'Gyeonggi' in f: return 'Q'
        if z < 9.5 and r[1] - Lm(n) > 100: return 'S'
        return 'B'
    if sc == 'III':
        return 'N' if re.fullmatch(r'\s*\d\d\s*', raw(r)) else 'K'
    # IV
    z = max(round(x['size'], 1) for x in sp)
    if z > 12:
        if 'Times' in f and not any('Gyeonggi' in x['font'] for x in sp):
            return 'P' if re.match(r'\s*\d\d\s', raw(r)) else ('T' if raw(r).strip() == 'Dhammacakkappavattanasutta' else 'Pc')
        return 'T2' if n == 101 else 'K'
    return 'G'


GAP = {'B': 30, 'Q': 30, 'K': 30, 'S': 30}
cur_ch = None
prev_fn = None   # (fn 번호, 마지막 줄)
for n in range(9, 184):
    if n in SKIP: continue
    L = vlines(n)
    hdr = [r for r in L if r[0] < 92]
    body = [r for r in L if r[0] >= 92]
    lab = ''
    for r in hdr:
        nums = re.findall(r'\d+', raw(r))
        if nums: lab = nums[-1]
    if lab: assert int(lab) == n, (n, lab)
    if not lab and 9 <= n <= 182: lab = str(n)
    P = newpage(lab + '쪽' if lab else '', n); pi = len(PAGES) - 1
    if n in DIVS:
        addtxt(n, body)
        P['paras'] = ([f'![#법륜]({GOLD})'] if n == 97 else []) + [(   # 법륜 그림은 Ⅳ 표지(약어표 위)에만 (운영자 요청 2026-12-20)
            '^^ ' + render(toks(r, allbold=True)).strip()) if r[3][0]['size'] > 15 else
            (':: **' + render(toks(r, allbold=True)).strip().strip('*') + '**') for r in body]   # 19쪽 '활성 스님' — 경기바탕 B(굵은 글꼴)라 굵게 (운영자 요청 2026-12-20)
        chapters.append((DIVS[n], pi, None)); continue
    if n in SEPS:
        addtxt(n, body)
        assert len(body) == 1 and raw(body[0]).strip() == 'Dhammacakkappavattanasutta', n
        P['paras'] = []; continue   # 법륜 구분 쪽: 그림·Dhammacakkappavattanasutta 줄은 넣지 않음 (운영자 요청 2026-12-20 '반복되는 이거는 지워줘')
    if n == 99:   # 약어표 — 두 칸 상자, 칸마다 위에서 아래로
        addtxt(n, body)
        lab0 = [r for r in body if 'Dotum' in r[3][0]['font']]
        P['paras'].append('## 약어표'); subs.append(('약어표', pi, '약어표'))
        cells = []
        for b_ in src[n - 1].get_text('dict')['blocks']:
            for l in b_.get('lines', []):
                if l['bbox'][3] < 92 or not ''.join(x['text'] for x in l['spans']).strip(): continue
                if 'Dotum' in l['spans'][0]['font']: continue
                bo = l['spans'][-1]['origin'][1]
                cells.append([bo + 3, l['bbox'][0], l['bbox'][2], l['spans'], bo - 3, bo])
        for col in ((100, 220), (220, 360)):
            rs = sorted([r for r in cells if col[0] <= r[1] < col[1]], key=lambda r: r[5])
            grp = []; py = None
            for r in rs:
                t = re.sub(r'\s+', ' ', render(toks(r))).strip()
                if py is not None and r[5] - py > 20: P['paras'].append('\n'.join(grp)); grp = []
                grp.append(t); py = r[5]
            P['paras'].append('\n'.join(grp))
        continue
    fy = fn_line_y(n) if n <= 70 else None
    Lx = Lm(n)
    cur = None; ck = None; prev = None
    for r in body:
        if n == TABLE[0] and TABLE[1].contains(fitz.Point(r[1] + 1, r[5])): continue   # 표 안 글 → 그림
        PDFTXT.append((n, raw(r)))
        k = kind(n, r, fy)
        rt = raw(r)
        if k == 'F':
            m = re.match(r'\s*(\d+)\t', rt)
            if m:
                tk = toks(r)
                # 맨 앞 번호 조각 떼기
                tk[0] = (re.sub(r'^\s*\d+\s*', '', tk[0][0]),) + tk[0][1:]
                fid = m.group(1); FN[fid] = tk; P['fns'].append(fid); prev_fn = (fid, r, n); log['각주'] += 1
            else:
                if n == TABLE[0] and r[5] > TABLE[1].y1:   # 표 아래 출처 줄
                    P.setdefault('tsrc', []).append(r); continue
                fid, pr, pn = prev_fn
                full = pr[2] > Lm(pn) + W - 6
                sep = (' ' if raw(pr).endswith((' ', '\t')) else '') if full else '\n'
                if pn != n: log['다음 쪽으로 넘어간 각주'] += 1
                FN[fid] += [(sep, False, False, False)] + toks(r); prev_fn = (fid, r, n)
            continue
        allb = k in ('Q', 'K', 'P', 'Pc', 'T', 'T2', 'N')
        tk = toks(r, allbold=allb, noital=(k == 'G'))
        if k == 'H':
            if ck == 'H' and cur is not None:
                P['paras'][cur] += [(' ', False, False, False)] + tk; prev = r; continue
            P['paras'].append(tk); cur = len(P['paras']) - 1; ck = 'H'; P.setdefault('kinds', {})[cur] = 'H'; prev = r; continue
        gap = r[5] - prev[5] if prev is not None else None
        if k in ('B', 'S'):
            newp = r[1] - Lx > 8 or ck != k or (gap is not None and gap > GAP[k])
            if k == 'S': newp = True
        elif k in ('Q', 'K'):
            newp = ck != k or (gap is not None and gap > 30)
        elif k == 'G':
            newp = r[1] - Lx < 28 or ck != 'G'
        elif k == 'P':
            newp = True
        elif k == 'Pc':
            newp = ck != 'P'; k = 'P'
        else:
            newp = True
        if not newp and cur is not None:
            full = prev[2] > Lx + W - 6
            tsp = raw(prev).endswith((' ', '\t'))
            if k == 'P': sep = ' '; full = True                      # 빠알리 원문: 낱말 사이에서만 줄이 바뀜
            elif k == 'G': sep = ' ' if tsp else ''; full = True     # 단어장: 오른쪽이 들쭉날쭉 — 매달린 줄은 늘 이음
            else: sep = (' ' if tsp else '') if full else '\n'
            if any(n == a and raw(prev).rstrip().endswith(b_) and raw(r).lstrip().startswith(c) for a, b_, c in JFIX): sep = ' '; log['손 목록 띄움'] += 1
            if k == 'Q' and n in (52, 53) and re.search(r'다\.\)?\s*$', raw(prev)): sep = '\n'; full = False   # 3전12행상: 문장마다 줄
            if full: WRAPS.append((P['lab'], sep, render(toks(prev))[-12:], render(tk)[:12]))
            else: log['문단 안 줄 바꿈'] += 1
            P['paras'][cur] += [(sep, False, False, False)] + tk
            prev = r; continue
        P['paras'].append(tk); cur = len(P['paras']) - 1; ck = k
        P.setdefault('kinds', {})[cur] = k
        prev = r
    if n == TABLE[0]:
        rs = P.pop('tsrc')
        P['after'] = [f'![#3계 26천 표]({TBL})', re.sub(r'[ \t]*\n[ \t]*', '\n', re.sub(r'(?<=\S)[ \t]{2,}(?=\S)', ' ', render(toks(rs[0]) + [('\n', 0, 0, 0)] + toks(rs[1])))).strip()]

# ---------- 저자·옮긴이 소개 (PDF 185) ----------
P = newpage(n=185); pi = len(PAGES) - 1
grp = None
for r in vlines(185):
    PDFTXT.append((185, raw(r)))
    if 'BatangPM' in r[3][0]['font']:
        t = re.sub(r'\s+', ' ', render(toks(r))).strip()
        P['paras'].append(t); chapters.append((re.sub(r'\*\*', '', t), pi, len(P['paras']) - 1)); grp = None; continue
    t = render(toks(r)).strip()
    if grp is None: P['paras'].append(t); grp = len(P['paras']) - 1
    else: P['paras'][grp] += '\n' + t

# ---------- 판권지 (PDF 194) ----------
P = newpage(n=194); pi = len(PAGES) - 1
chapters.append(('판권지', pi, None))
prevy = None
for r in vlines(194):
    PDFTXT.append((194, raw(r)))
    t = re.sub(r'[ \t\u2009]+', ' ', ''.join(s['text'] for s in r[3])).replace('\x07', '').strip()
    t = re.sub(r'\s+', ' ', t)
    lab0 = 'Dotum' in r[3][0]['font']
    if r[3][0]['size'] > 12: t = '**' + t + '**'
    if not lab0 and r[1] > 110 and prevy is not None and r[5] - prevy < 14 and P['paras']:
        P['paras'][-1] += '\n' + t
    else: P['paras'].append(t)
    prevy = r[5]

# ---------- 마무리 ----------
out_pages = []
for P in PAGES:
    kinds = P.get('kinds', {})
    res = []
    for j, p in enumerate(P['paras']):
        k = kinds.get(j)
        if isinstance(p, list): p = render(p)
        p = p.replace('\xad', '')
        if not p.startswith('%% '):
            p = re.sub(r'[ \t]+\n', '\n', p); p = re.sub(r'\n[ \t]+', '\n', p)
            p = re.sub(r'(?<=\S)[ \t]{2,}(?=\S)', ' ', p).strip()
            p = re.sub(r'\[\^(\d+)\]\s+(?=\[\^)', r'[^\1]', p)
        if k == 'H':
            p = '## ' + p; title = p[3:]
            subs.append((title, len(out_pages), title[:20]))
        elif k == 'N':
            p = '## ' + p.strip()
        elif k in ('Q',):
            p = '++ **' + p.replace('\n', '**\n**') + '**'
        elif k in ('K', 'P', 'T2'):
            if k == 'P':
                p = re.sub(r'^(\d\d)\s+', r'\1 ', p)
                subs.append((p[:2], len(out_pages), p[:12]))
            p = '**' + p.replace('\n', '**\n**') + '**'
        elif k == 'T':
            p = '## ' + p; subs.append((p[3:], len(out_pages), p[3:]))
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
for t, pi, at in subs: order.append((pi, 1, 1, dict(title=('    ' if re.match(r'\d\) ', t) else '  ') + t, page=pi + 1, sub=True, at=at)))
toc = [x[3] for x in sorted(order, key=lambda x: (x[0], x[2], x[1]))]
# 아랫단계는 같은 쪽 안 문단 차례대로
def pidx(e):
    if not e.get('at'): return -1
    ps = out_pages[e['page'] - 1]
    key = re.sub(r'\s|\*\*', '', e['at'])
    return next((k for k, s in enumerate(ps) if re.sub(r'\s|\*\*|^## ', '', s).startswith(key)), 999)
toc.sort(key=lambda e: (e['page'], pidx(e)))

body = ''
for P, ps in zip(PAGES, out_pages):
    body += (f"=== {P['lab']} ===" if P['lab'] else '=== ===') + '\n\n' + '\n\n'.join(ps) + '\n\n'
body = body.rstrip() + '\n'

if VERIFY:
    def strip_md(s):
        s = re.sub(r'^=== .* ===$|^=== ===$', '', s, flags=re.M)
        s = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', s)
        s = re.sub(r'^(## |\^\^ |:: |>> |\+\+ |%% |-- |- )', '', s, flags=re.M)
        s = re.sub(r'\[\^(\d+)\]:?', r'\1', s)
        s = re.sub(r'^~$', '', s, flags=re.M); s = s.replace('**', '').replace('°°', '').replace(' | ', '')
        return re.sub(r'\s', '', s)
    a = collections.Counter(re.sub(r'[\s\x07]', '', ''.join(t for _, t in PDFTXT)).replace('—', ''))
    b = collections.Counter(strip_md(body).replace('—', ''))
    print('PDF 글자', sum(a.values()), '본문 글자', sum(b.values()))
    print('PDF 에만:', dict(a - b)); print('본문에만:', dict(b - a))
    # 차례(쪽마다) 대조 — 각주를 뺀 본문 순서
if WRAP:
    with open('/tmp/dl82/wrap.tsv', 'w') as f:
        for w in WRAPS: f.write('\t'.join(w) + '\n')

out = os.path.join(REPO, 'content/texts', f'{BK}.json')
say = {TBL: SAY_TABLE}
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [{'image': u, 'caption': ''} for u in images], 'say': say, 'word_list': True, 'body': body},
          open(out, 'w'), ensure_ascii=False, indent=1)
print(dict(log), '쪽', len(PAGES), '장', len(chapters), '각주', len(FN), '줄 잇기', len(WRAPS), '→', out)
