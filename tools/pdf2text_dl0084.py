"""『다르마빨라 — 불교 중흥의 기수』(DL-0084, 상가라크쉬따 스님 지음, 류시화·이경숙 편역, 고요한소리 법륜·셋) PDF → content/texts/DL-0084.json
  python3 tools/pdf2text_dl0084.py 책.pdf [--verify] [--wrap]

『염수경』(DL-0062, 같은 고요한소리 법륜 조판) 도구를 바탕으로 함 — 경(절 번호) 규칙은 이 책에 없어 뺌.
PDF 146쪽 (InDesign, 판권지: 초판 1쇄 1989, 3판 3쇄 2024). PDF 쪽 = 인쇄 쪽 + 1 (PDF 1쪽은 앞표지 — 넣지 않음).
쪽 이름은 쪽 아래 인쇄된 번호(머리말 9쪽 ~ 조곡시 135쪽). 빈 쪽(PDF 5·9·13·113·115 — 인쇄 12·112·114쪽 등)은 넣지 않음.
앞쪽: PDF 2 속표지(법륜 그림 DL-0084-wheel.png, 'ㅣ' → '|', 아래 〈고요한소리〉 글자 그림은 뺌), 3 일러두기,
      4 원서 속표지(`>> `), 6 다르마빨라 사진(DL-0084-photo.jpg) + 사진 설명(`:: `), 7~8 차례(`%% `) — 쪽 번호 없음.
뒤쪽: PDF 137~143 〈고요한소리〉 안내·도서 목록, 144 빈 쪽은 넣지 않음(DL-0062·0082 와 같게), 145 판권지(위쪽 BPS 감사 글 포함), 146 뒤표지 넣지 않음.
본문 KoPubBatangLight 10.9, 줄 사이 22pt.
 - 첫 줄 들여쓰기(+11.3pt)나 벌어진 줄 사이로 문단 시작, 꽉 찬 줄 다음은 이어 붙임(줄 끝 빈칸 글자가 있으면 띄우고, 없으면 붙임).
 - 장 제목 경기바탕 B 13.9 → 장(머리말·I.·II. 부록·어록·《불교》지…), 그 아래 '담마빨라의 편지'·'담마빨라의 서거에 부쳐'·'조곡시'도
   같은 글꼴이지만 인쇄된 차례에서 《불교》지 장의 아랫단계라 `## ` 소제목(읽기 목차 아랫단계).
 - 소제목 KoPub돋움 PB 10.4 → `## `(읽기 목차 아랫단계). 장 제목 아래 가운데 줄(원어·부제) → `:: `.
 - 인용·찬송가(경기바탕 B 9.9) → `++ **…**`, 오른쪽에 찍힌 서명·출처·날짜 줄 → `>> `('옮긴이'는 굵게).
 - 부록 어록 '●'(3pt 점) 항목 → '● …' 문단(매달린 들여쓰기 줄은 이어 붙임).
 - 조곡시: 연 번호 '一.'~'四.' 와 시 줄은 줄마다 줄 바꿈, 연 사이(벌어진 줄 사이)는 새 문단.
각주 번호(KoPubDotumBold 6.9 위첨자) → [^n], 쪽 아래 각주(구분선 아래, 번호 KoPubDotumPB 7.9 + 8.4) → [^n]: …,
다음 쪽으로 넘어간 각주는 이어 붙임, 각주 안 덜 찬 줄 다음은 줄 바꿈.
로마자 기울임 → °°…°°.
글자는 PDF 그대로. 속표지의 'ㅣ'(구분 막대) → '|' (구분 막대 원칙).
--verify: 빈칸·표시를 뺀 본문 글자 = PDF 글자(넣은 쪽 범위)인지 대조.  --wrap: 줄을 이은 곳 목록 /tmp/dl84/wrap.tsv.
"""
import sys, re, json, os, collections
import fitz

args = [a for a in sys.argv[1:] if not a.startswith('--')]
VERIFY = '--verify' in sys.argv; WRAP = '--wrap' in sys.argv
pdf = args[0]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, ED = 'DL-0084', '3판 3쇄'
src = fitz.open(pdf)
log = collections.Counter()
UP = os.path.join(REPO, 'public/uploads')
WRAPS = []
# 운영자 결정으로 고친 글자 (찾을 글, 바꿀 글) — 2026-12-20 각주 14 닫는 괄호(본문 87쪽 '〈마하망갈라경 Mahā Maṅgala Sutta〉' 와 같게)
FIX_TXT = [('《비밀교의°°The Secrete Doctrine°°》', '《비밀교의°°The Secret Doctrine°°》'),   # 각주 3 오자 (운영자 결정 2026-12-20)
           ('〈마하망갈라경 °°Mahā Maṅgala Sutta°° 大吉祥經:', '〈마하망갈라경 °°Mahā Maṅgala Sutta°°〉 大吉祥經:')]
# 쪽을 넘어 이어지는 문단·줄 이음을 손으로 바로잡는 곳 (쪽 이름, 첫머리, 'new'|'join')
FIX_PARA = []


def is_ref(s): return s['font'].startswith('KoPubDotumBold') and s['size'] < 7.5 and s['text'].strip().isdigit()
def is_ital(s): return bool(s['flags'] & 2) and s['text'].strip() and not is_ref(s)
def is_bullet(s): return s['text'].strip() == '●' and s['size'] < 5


def vlines(n):
    """한 쪽의 줄(같은 높이 조각은 한 줄로). [y아래, x0, x1, spans] — 각주 번호(위첨자)·'●'만 있는 조각은 가장 가까운 줄에 붙임"""
    L = []; S = []; B = []
    for b in src[n - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text']]
            if not ''.join(s['text'] for s in sp).strip(): continue
            x0, y0, x1, y1 = l['bbox']
            base = [s['origin'][1] for s in sp if s['text'].strip() and not is_ref(s) and not is_bullet(s)]
            if base:
                b0 = max(base, key=base.count) if len(set(base)) > 1 else base[0]
                y1 = b0 + 3; y0 = b0 - 9
            r = [y1, x0, x1, sp, (y0 + y1) / 2]
            vis = [s for s in sp if s['text'].strip()]
            if all(is_bullet(s) for s in vis): B.append(r)
            elif all(is_ref(s) for s in vis): S.append(r)
            else: L.append(r)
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
    for r in B:   # '●' 는 바로 오른쪽 줄 첫머리로
        o = min(out, key=lambda q: abs(q[4] - r[4]))
        o[3] = r[3] + o[3]; o[1] = min(o[1], r[1])
    for o in out:
        o[3].sort(key=lambda s: s['bbox'][0])
    return [o[:4] for o in out]


def fn_line_y(n):
    """각주 구분선(왼쪽 끝 짧은 가로줄)의 높이 — 없으면 None"""
    ys = [d['rect'].y0 for d in src[n - 1].get_drawings()
          if d['rect'].height < 1 and 30 < d['rect'].width < 45 and d['rect'].y0 > 150]
    return min(ys) if ys else None


def text_of(spans, refs=True, gap=False):
    """조각 → 글. 각주 번호 [^n], 기울임 °°…°°. gap: 떨어져 놓인 조각 사이에 빈칸(판권지 표)"""
    o = ''; it = ''; px = None
    def flush():
        nonlocal o, it
        if it:
            a = it[:len(it) - len(it.lstrip())]; z = it[len(it.rstrip()):]
            o += a + '°°' + it.strip() + '°°' + z; it = ''
    for s in spans:
        t = re.sub('[\x07\r]', '', s['text']).replace('\n', ' ').replace('\t', ' ')
        if gap and px is not None and s['bbox'][0] - px > 3 and not (o + it).endswith(' ') and not t.startswith(' '):
            t = ' ' + t
        px = s['bbox'][2]
        if refs and is_ref(s):
            flush(); o += f'[^{t.strip()}]'; log['각주 번호'] += 1
        elif is_ital(s): it += t
        else:
            if it and not t.strip(): it += t; continue
            flush(); o += t
    flush()
    o = re.sub(r'●\s*', '● ', o)
    return o


def kind(r, fy=None):
    sp = [s for s in r[3] if s['text'].strip() and not is_ref(s) and not is_bullet(s)]
    if not sp: return 'B'
    if fy is not None and r[0] - 3 > fy: return 'F'
    big = max([s for s in sp if not s['font'].startswith('TimesNewRoman')] or sp, key=lambda s: len(s['text'].strip()))
    f, z = big['font'], round(big['size'], 1)
    if f.startswith('GyeonggiBatangB') and z >= 13: return 'H1'
    if f.startswith('KoPubDotumPB') and z >= 10: return 'H2'
    kor = [s['size'] for s in sp if not s['font'].startswith('TimesNewRoman')]
    if max(kor or [s['size'] for s in sp]) < 8.6: return 'F'
    if any(s['font'].startswith('GyeonggiBatangB') for s in sp if len(s['text'].strip()) > 1): return 'Q'
    return 'B'


def render(n, rect, name, dpi=300):
    pix = src[n - 1].get_pixmap(dpi=dpi, clip=rect)
    path = os.path.join(UP, name)
    if name.endswith('.jpg'): pix.save(path, jpg_quality=88)
    else: pix.save(path)
    return '/uploads/' + name


PAGES = []   # {'lab','paras','fns','pdf'}
images = []
chapters = []  # (title, page index, para index, sub)
FN = {}
last_fn = None


def newpage(lab='', pdfn=None):
    P = {'lab': lab, 'paras': [], 'fns': [], 'pdf': pdfn}; PAGES.append(P); return P


# ---------- 앞쪽 ----------
P = newpage(pdfn=2)
R0 = fitz.Rect()
for d in src[1].get_drawings():
    if d['rect'].y1 < 170: R0 |= d['rect']
wheel = render(2, R0 + (-4, -4, 4, 4), f'{BK}-wheel.png', 400); images.append(wheel)
L = vlines(2)
P['paras'] = [':: ' + text_of(L[0][3]).strip(), '![#법륜](%s)' % wheel, '^^ ' + text_of(L[1][3]).strip(),
              ':: ' + text_of(L[2][3]).strip(), ':: ' + re.sub(r'\s*ㅣ\s*', ' | ', text_of(L[3][3]).strip())]
chapters.append(('속표지', 0, 0, False))

P = newpage(pdfn=3)
items = []
for r in vlines(3):
    if 'Dotum' in r[3][0]['font']: continue   # '일러두기' 제목 줄은 장 제목으로
    items.append(text_of(r[3]).strip())
P['paras'] = items
chapters.append(('일러두기', 1, 0, False))

P = newpage(pdfn=4)
P['paras'] = ['>> ' + ('**%s**' % text_of(r[3]).strip() if 'Bold' in r[3][0]['font'] else text_of(r[3]).strip()) for r in vlines(4)]
chapters.append(('원서 속표지', 2, 0, False))

P = newpage(pdfn=6)
im = [b for b in src[5].get_text('dict')['blocks'] if b['type'] == 1][0]
photo = render(6, fitz.Rect(im['bbox']) + (-1, -1, 1, 1), f'{BK}-photo.jpg', 200); images.append(photo)
P['paras'] = ['![#다르마빨라 사진](%s)' % photo] + \
    [':: ' + ('**%s**' % text_of(r[3]).strip() if r[3][0]['flags'] & 16 else text_of(r[3]).strip()) for r in vlines(6)]

P = newpage(pdfn=7)
tl = []
for n in (7, 8):
    for r in vlines(n):
        t = re.sub(r'\s+', ' ', text_of(r[3], refs=False)).strip()
        if t == '차 례': continue
        m = re.match(r'(.*?)\s*(\d+)$', t)
        name, pg = (m.group(1).strip(), m.group(2)) if m else (t, None)
        f = [s for s in r[3] if s['text'].strip()][0]
        tail = f' | {pg}' if pg else ''
        if f['font'].startswith('GyeonggiBatangB'):
            if tl: tl.append('~')
            tl.append(f'**{name}**{tail}')
        elif name.startswith('- '): tl.append(f'-- {name}{tail}')
        else: tl.append(f'- {name}{tail}')
P['paras'] = ['%% ' + '\n'.join(tl)]
chapters.append(('차례', 4, 0, False))

# ---------- 본문 ----------
def lastP():
    return next((Q for Q in reversed(PAGES[:-1]) if Q['paras']), None)


def add(P, k, t):
    P['paras'].append(t); P.setdefault('kinds', {})[len(P['paras']) - 1] = k
    return len(P['paras']) - 1


SUBH1 = ('담마빨라', '조곡시')   # 경기바탕 13.9 이지만 《불교》지 장의 아랫단계
BLANK = {5, 9, 13, 113, 115}
VTXT = []    # 대조용: 넣은 쪽의 PDF 글자
prev_last = None   # (kind, x1, R)
poem = False   # 조곡시: 줄마다 줄 바꿈, '一.'~'四.' 연 번호는 새 문단
prev_fn_full = False
for n in range(10, 137):
    if n in BLANK:
        assert not src[n - 1].get_text().strip(); continue
    L = vlines(n)
    fy = fn_line_y(n)
    lab = ''
    body = []
    for r in L:
        if r[0] > 470:
            nums = [s['text'].strip() for s in r[3] if s['text'].strip().isdigit()]
            if nums: lab = str(int(nums[-1]))
            continue
        body.append(r)
        VTXT.append(''.join(s['text'] for s in r[3]))
    P = newpage(lab + '쪽' if lab else '', n)
    pi = len(PAGES) - 1
    Lm = 62.4 if n % 2 == 0 else 48.2
    R = Lm + 249.4
    C = Lm + 124.7
    cur = None; cur_kind = None; prev = None; fprev = None
    for r in body:
        k = kind(r, fy)
        if k == 'F':
            t = text_of(r[3], refs=False)
            m = re.match(r'(\d+)\s+', t)
            if r[3][0]['font'].startswith('KoPubDotumPB') and m:
                last_fn = m.group(1); FN[last_fn] = t[m.end():]; P['fns'].append(last_fn)
            else:
                if fprev is None:
                    log['다음 쪽으로 넘어간 각주'] += 1
                    sep = '' if prev_fn_full else '\n'
                else:
                    sep = '' if (fprev[2] > R - 14 and r[0] - fprev[0] < 14) else '\n'
                if sep: log['각주 안 줄 바꿈'] += 1; t = t.lstrip()
                FN[last_fn] = (FN[last_fn].rstrip(' ') + sep + t) if sep else FN[last_fn] + t
            fprev = r
            continue
        t = text_of(r[3])
        if k == 'H1':
            title = re.sub(r'\s+(?=\[\^)', '', re.sub(r'\s+', ' ', t).strip())
            sub = title.startswith(SUBH1)
            poem = title.startswith('조곡시')
            j = add(P, k, '## ' + title); chapters.append((title, pi, j, sub)); cur = None
            prev = r; continue
        if k == 'H2':
            title = re.sub(r'\s+', ' ', t).strip()
            j = add(P, k, '## ' + title); chapters.append((title, pi, j, True)); cur = None
            log['소제목'] += 1; prev = r; continue
        gap = r[0] - prev[0] if prev is not None else None
        # 장 제목 아래 가운데 줄(원어·부제)
        if prev is not None and P.get('kinds', {}).get(len(P['paras']) - 1) in ('H1', 'X') and r[1] - Lm > 30 \
                and abs((r[1] + r[2]) / 2 - C) < 8:
            add(P, 'X', ':: ' + t.strip()); log['가운데 줄(::)'] += 1; cur = None; prev = r; continue
        # 오른쪽에 찍힌 서명·출처·날짜 줄 → >>
        if r[1] - Lm > 40 and r[2] > R - 20 and k in ('B', 'Q'):
            bold = any(('PB' in s['font'] or s['flags'] & 16) for s in r[3] if s['text'].strip() and not is_ref(s))
            add(P, 'C', '>> ' + ('**%s**' % t.strip() if bold else t.strip())); log['오른쪽 줄(>>)'] += 1; cur = None; prev = r; continue
        indent = r[1] - Lm > 8
        lead = 22 if k == 'B' else 20.5
        stz = poem and re.match(r'\s*[一二三四五六七八九十]+\.', t) is not None
        newp = (indent and k == 'B') or (gap is not None and gap > lead + 4) or (cur is not None and cur_kind != k) \
            or t.lstrip().startswith('● ') or stz
        cont_ok = not (indent and k == 'B') and not t.lstrip().startswith('● ') and not stz
        fx = next((w for a, b, w in FIX_PARA if a == P['lab'] and t.lstrip().startswith(b)), None)
        if fx == 'new': newp = True; cont_ok = False; log['손으로 새 문단'] += 1
        if not newp and cur is not None:
            full = prev[2] > R - (20 if k == 'B' else 14) and not poem
            sep = '' if full else '\n'
            if sep: log['문단 안 줄 바꿈'] += 1; t = t.lstrip()
            else: WRAPS.append((P['lab'], ''.join(s['text'] for s in prev[3])[-12:], t[:12]))
            if cur == 'prev': LP = lastP(); LP['paras'][-1] = (LP['paras'][-1].rstrip(' ') + sep + t) if sep else LP['paras'][-1] + t
            else: P['paras'][cur] = (P['paras'][cur].rstrip(' ') + sep + t) if sep else P['paras'][cur] + t
            prev = r; continue
        if cur is None and prev is None and prev_last and prev_last[0] == k and cont_ok and lastP():
            full = prev_last[1] > prev_last[2] - (20 if k == 'B' else 14) and not poem
            if full or k == 'Q' or poem:
                sep = '' if full else '\n'
                if sep: t = t.lstrip()
                LP = lastP(); LP['paras'][-1] = (LP['paras'][-1].rstrip(' ') + sep + t) if sep else LP['paras'][-1] + t
                log['쪽을 넘어 이어 붙인 문단'] += 1
                if not sep: WRAPS.append((P['lab'], '(쪽 넘음) ' + LP['paras'][-1][-len(t) - 12:-len(t)], t[:12]))
                cur = 'prev'; cur_kind = k; prev = r; continue
        cur = add(P, k, t.lstrip(' ') if k == 'B' else t); cur_kind = k
        prev = r
    content = [r for r in body if kind(r, fy) not in ('F',)]
    prev_last = (kind(content[-1], fy), content[-1][2], R) if content else None
    if content and content[-1][1] - Lm > 40 and content[-1][2] > R - 20: prev_last = ('C', 0, R)
    fl = [r for r in body if kind(r, fy) == 'F']
    prev_fn_full = bool(fl) and fl[-1][2] > R - 14

# ---------- 판권지 (PDF 145) ----------
P = newpage(pdfn=145); pi = len(PAGES) - 1
chapters.append(('판권지', pi, 0, False))
prevy = None
for r in vlines(145):
    VTXT.append(''.join(s['text'] for s in r[3]))
    t = re.sub(r'[ \t]+', ' ', text_of(r[3], gap=True)).strip()
    if not t: continue
    big = max(r[3], key=lambda s: s['size'])
    if big['size'] > 12: t = '**' + t + '**'
    x1st = min(s['bbox'][0] for s in r[3] if s['text'].strip())
    if r[3][0]['font'].startswith('TimesNewRoman') and prevy is not None and r[0] - prevy < 14 and P['paras']:
        P['paras'][-1] += '\n' + t   # 영어 감사 글 넉 줄은 한 문단
    elif x1st > 70 and prevy is not None and r[0] - prevy < 14 and not P['paras'][-1].startswith('**'):
        P['paras'][-1] += '\n' + t   # 연락처 둘째 줄부터·값은 앞 줄에 이어 (같은 칸)
    else:
        add(P, 'C', t)
    prevy = r[0]

# ---------- 마무리 ----------
for P in PAGES:
    kinds = P.get('kinds', {})
    for j, p in enumerate(P['paras']):
        p = re.sub(r'[  ]+$', '', p).replace('\xad', '')
        p = re.sub(r'[  ]+\n', '\n', p)
        if not p.startswith('%% '): p = re.sub(r'(?<=\S)[ ]{2,}(?=\S)', ' ', p)
        p = p.replace('°° °°', ' ').replace('°°-°°', '-')   # 줄·붙임표로 갈린 기울임 하나로
        if kinds.get(j) == 'Q': p = '++ **' + p.strip().replace('\n', '**\n**') + '**'
        P['paras'][j] = p
    for f in P['fns']:
        for a, b in FIX_TXT:
            if a in FN[f]: FN[f] = FN[f].replace(a, b); log['고친 글자(운영자 결정)'] += 1
        P['paras'].append(f'[^{f}]: ' + re.sub(r'[  ]+(\n|$)', r'\1', re.sub(r'(?<=\S)[ ]{2,}(?=\S)', ' ', FN[f])).strip())

toc = []
for t, pi, j, sub in chapters:
    title = re.sub(r'\[\^\d+\]', '', t).replace('°°', '').strip()
    at = re.sub(r'^## ', '', PAGES[pi]['paras'][j]).split('°°')[0].split('[^')[0][:20] if j > 0 else None
    toc.append(dict(title=title, page=pi + 1, sub=sub, **({'at': at} if at else {})))

body = ''
for P in PAGES:
    body += (f"=== {P['lab']} ===" if P['lab'] else '=== ===') + '\n\n' + '\n\n'.join(P['paras']) + '\n\n'
body = body.rstrip() + '\n'
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [{'image': u, 'caption': ''} for u in images], 'body': body},
          open(out, 'w'), ensure_ascii=False, indent=1)
print(dict(log), '쪽', len(PAGES), '장', sum(1 for c in chapters if not c[3]), '소제목', sum(1 for c in chapters if c[3]), '각주', len(FN), '→', out)

if WRAP:
    os.makedirs('/tmp/dl84', exist_ok=True)
    with open('/tmp/dl84/wrap.tsv', 'w') as f:
        for w in WRAPS: f.write('\t'.join(w) + '\n')
    print('줄 이음', len(WRAPS), '→ /tmp/dl84/wrap.tsv')

if VERIFY:
    def core(s): return re.sub(r'[\s\x07]', '', s)
    pdfc = ''
    for n in [2, 3, 4, 6, 7, 8]:
        for r in vlines(n): pdfc += ''.join(s['text'] for s in r[3])
    pdfc += ''.join(VTXT)
    b = re.sub(r'^===.*===$', '', body, flags=re.M)
    b = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', b)
    b = re.sub(r'\[\^(\d+)\]:', r'\1', b)
    b = re.sub(r'\[\^(\d+)\]', r'\1', b)
    b = re.sub(r'^(%% |:: |>> |\^\^ |## |\+\+ )', '', b, flags=re.M)
    b = re.sub(r'^(-- |- |~$)', '', b, flags=re.M)
    b = b.replace('**', '').replace('°°', '').replace(' | ', '').replace('|', '')
    A = collections.Counter(core(b)); Bc = collections.Counter(core(pdfc.replace('ㅣ', '')))
    print('본문 글자', sum(A.values()), 'PDF 글자', sum(Bc.values()))
    print('본문에만', dict((A - Bc).most_common(20)))
    print('PDF 에만', dict((Bc - A).most_common(20)))
