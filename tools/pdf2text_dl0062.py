"""『염수경 — 상응부 느낌편』(DL-0062, 냐나뽀니까 스님 엮음, 규혜 스님 옮김, 고요한소리 법륜·열둘) PDF → content/texts/DL-0062.json
  python3 tools/pdf2text_dl0062.py 책.pdf

『사아리뿟따 이야기』(DL-0037, 같은 고요한소리 법륜 조판) 도구를 바탕으로 함.
PDF 156쪽 (InDesign, 판권지: 1판 1쇄 1996, 2판 5쇄 2026). PDF 쪽 = 인쇄 쪽 + 1 (PDF 1쪽은 앞표지 — 넣지 않음).
쪽 이름은 쪽 아래 인쇄된 번호(머리말 6쪽 ~ 아비담마에서 본 느낌의 위치 144쪽).
앞쪽: PDF 2 속표지(법륜 그림 DL-0062-wheel.png), 3 원서 속표지(`>> `), 4 일러두기, 5~6 차례(`%% `) — 쪽 번호 없음.
뒤쪽: PDF 146 빈 쪽, 147~154 〈고요한소리〉 안내·도서 목록은 넣지 않음(DL-0029·0037 과 같게), 155 판권지, 156 뒤표지(값) 넣지 않음.
본문 KoPubBatangLight 10.9.
 - 머리말·들어가는 말·부록: 첫 줄 들여쓰기(+11.3pt)나 벌어진 줄 사이(빈 줄)로 문단 시작, 꽉 찬 줄 다음은 이어 붙임.
 - 경(1~29): 절 번호 'N.⇥'(PTS 절 번호)가 왼쪽 끝에서 시작하고 둘째 줄부터 번호 뒤에 맞춰 들여 씀(매달린 들여쓰기) →
   번호 줄이 새 문단, 들여 쓴 줄은 같은 문단(앞 줄이 꽉 찼으면 이어 붙이고 짧으면(게송) 줄 바꿈),
   줄 첫머리 빈칸 두 칸('  즐거운 느낌…')은 절 안의 새 문단, 벌어진 줄 사이(게송 연 사이)도 새 문단.
 - 장 제목 경기바탕 B 13.9 → 장. 인용·게송(경기바탕 B 9.9) → `++ **…**`, 오른쪽에 찍힌 서명·출처 줄 → `>> `.
각주 번호(KoPubBatangPM 6.4) → [^n], 쪽 아래 각주(구분선 아래, 번호 PM 7.9 + 8.4) → [^n]: …, 다음 쪽으로 넘어간 각주는 이어 붙임,
각주 안에서 짧은 줄 뒤(‘16 빠알리어는 anusaya.’ / ‘[역주] …’)는 줄 바꿈.
로마자 기울임(일러두기: 로마자 빠알리어는 이탤릭체) → °°…°°.
글자는 PDF 그대로. 속표지의 'ㅣ'(구분 막대) → '|' (구분 막대 원칙). 줄 끝 하이픈은 FIX_HY 에 적은 곳만 붙임.
"""
import sys, re, json, os, collections
import fitz

pdf = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, ED = 'DL-0062', '2판 5쇄'
src = fitz.open(pdf)
log = collections.Counter()
UP = os.path.join(REPO, 'public/uploads')

# 줄 끝(또는 줄 첫머리)에서 나뉜 로마자 낱말 — 책 표기대로 붙임 (인쇄본 쪽, 앞 글, 뒤 글)
FIX_HY = [('Contem-', 'plation', 'Contemplation'),        # 머리말 8쪽 영어 책 제목
          ('°°vedanā°° -°°paccayā', None, '°°vedanā-paccayā')]   # 142쪽 [受緣愛 vedanā / -paccayā-taṇhā] — 같은 쪽 phassa-paccayā-vedanā 처럼
# 쪽 첫 줄이 새 게송 연인 곳 (쪽 맨 위라 줄 사이로는 알 수 없음 — 앞 연이 마침표로 끝나고 연이 4·5줄 짜임) (쪽, 첫머리)
STANZA = [('28쪽', '그리고 저 괴롭지도')]


def is_ref(s): return s['font'] == 'KoPubBatangPM' and s['size'] < 7 and s['text'].strip().isdigit()
def is_ital(s): return bool(s['flags'] & 2) and s['text'].strip() and not is_ref(s)


def vlines(n):
    """한 쪽의 줄(같은 높이 조각은 한 줄로). [y아래, x0, x1, spans] — 각주 번호(위첨자)만 있는 조각은 가장 가까운 줄에 붙임"""
    L = []; S = []
    for b in src[n - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            sp = [s for s in l['spans'] if s['text']]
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
    return o


def kind(r, fy=None):
    sp = [s for s in r[3] if s['text'].strip() and not is_ref(s)]
    if not sp: return 'B'
    if fy is not None and r[0] - 3 > fy: return 'F'
    big = max([s for s in sp if not s['font'].startswith('TimesNewRoman')] or sp, key=lambda s: len(s['text'].strip()))
    f, z = big['font'], round(big['size'], 1)
    if f.startswith('GyeonggiBatangB') and z >= 13: return 'H1'
    kor = [s['size'] for s in sp if not s['font'].startswith('TimesNewRoman')]
    if max(kor or [s['size'] for s in sp]) < 8.6: return 'F'
    if any(s['font'].startswith('GyeonggiBatangB') for s in sp if len(s['text'].strip()) > 1): return 'Q'
    if all(s['font'].startswith('GyeonggiBatangR') or s['font'] == 'KoPubBatangPM' for s in sp): return 'S'  # 서명 줄
    return 'B'


def render(n, rect, name, dpi=300):
    pix = src[n - 1].get_pixmap(dpi=dpi, clip=rect)
    path = os.path.join(UP, name); pix.save(path); return '/uploads/' + name


PAGES = []   # {'lab','paras','fns'}
images = []
chapters = []  # (title, page index, para index)
FN = {}
last_fn = None


def newpage(lab=''):
    P = {'lab': lab, 'paras': [], 'fns': []}; PAGES.append(P); return P


# ---------- 앞쪽 ----------
P = newpage()
R0 = fitz.Rect()
for d in src[1].get_drawings():
    if d['rect'].y1 < 170: R0 |= d['rect']
wheel = render(2, R0 + (-4, -4, 4, 4), f'{BK}-wheel.png', 400); images.append(wheel)
L = vlines(2)
P['paras'] = ['![#법륜](%s)' % wheel, ':: ' + text_of(L[0][3]).strip(), '^^ ' + text_of(L[1][3]).strip(),
              ':: ' + text_of(L[2][3]).strip(), ':: ' + re.sub(r'\s*ㅣ\s*', ' | ', text_of(L[3][3]).strip())]
chapters.append(('속표지', 0, 0))

P = newpage()
P['paras'] = ['>> ' + ('**%s**' % text_of(r[3]).strip() if 'Bold' in r[3][0]['font'] else text_of(r[3]).strip()) for r in vlines(3)]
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
tl = []
for n in (5, 6):
    for r in vlines(n):
        t = re.sub(r'\s+', ' ', text_of(r[3], refs=False)).strip()
        if t == '차 례': continue
        if t.startswith('부록 '):
            tl += ['~', '**부록**']; t = t[3:]
        m = re.match(r'(.*?)\s*(\d+)$', t)
        name, pg = m.group(1).strip(), m.group(2)
        f = [s for s in r[3] if s['text'].strip()][0]
        if f['font'].startswith('GyeonggiBatangB'):
            if name.startswith('1. '): tl.append('~')
            tl.append(f'**{name}** | {pg}')
        elif tl and (tl[-1] == '**부록**' or tl[-1].startswith('- ')):
            tl.append(f'- {name} | {pg}')
        else: tl.append(f'{name} | {pg}')
P['paras'] = ['%% ' + '\n'.join(tl)]
chapters.append(('차례', 3, 0))

# ---------- 본문 ----------
def lastP():
    return next((Q for Q in reversed(PAGES[:-1]) if Q['paras']), None)


def add(P, k, t):
    P['paras'].append(t); P.setdefault('kinds', {})[len(P['paras']) - 1] = k
    return len(P['paras']) - 1


def is_num(r):
    """경의 절 번호 줄 'N.⇥…'"""
    t0 = ''.join(s['text'] for s in r[3]).replace('\x07', '')
    if re.match(r'\d+(?:∼\d+)?\. ?\t', t0): return True
    return r[1] - Lm < 2 and re.match(r'\d+(?:∼\d+)?\. (?=\S)', t0) is not None   # '5∼8. 비구들이여'·'3. 비구들이여' (탭 없음)


def lead_sp(r):
    """줄 첫머리 빈칸 두 칸(절 안의 새 문단)"""
    t0 = ''.join(s['text'] for s in r[3])
    return re.match(r'[\t ]*\x07 {2}| {2}', t0) is not None


mode = 'prose'
JOINS = []
prev_last = None   # (kind, x1, R)
prev_fn_full = False
for n in range(7, 146):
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
    P = newpage(lab + '쪽' if lab else '')
    pi = len(PAGES) - 1
    Lm = 62.4 if n % 2 == 0 else 48.2
    R = Lm + 249.4
    cur = None; cur_kind = None; prev = None; fprev = None
    for r in body:
        k = kind(r, fy)
        if k == 'F':
            t = text_of(r[3], refs=False)
            m = re.match(r'(\d+)\s+', t)
            if r[3][0]['font'] == 'KoPubBatangPM' and m:
                last_fn = m.group(1); FN[last_fn] = t[m.end():]; P['fns'].append(last_fn)
            else:
                if fprev is None:
                    log['다음 쪽으로 넘어간 각주'] += 1
                    sep = '' if prev_fn_full else '\n'
                else:
                    sep = '' if (fprev[2] > R - 14 and r[0] - fprev[0] < 14) else '\n'
                    # 로마자 낱말이 길어 일찍 끊긴 줄(문장 중간)은 줄 바꿈이 아님 — 문장이 끝났거나 '[역주]'로 시작할 때만
                    if sep and r[0] - fprev[0] < 14 and not re.search(r'[.)」”’:]\s*$', FN[last_fn]) \
                            and not re.match(r'\s*\[역주\]', t): sep = ''; log['각주 안 이음(로마자 줄)'] += 1
                if sep: log['각주 안 줄 바꿈'] += 1; t = t.lstrip()
                FN[last_fn] = (FN[last_fn].rstrip(' ') + sep + t) if sep else FN[last_fn] + t
            fprev = r
            continue
        t = text_of(r[3])
        if k == 'H1':
            title = re.sub(r'\s+(?=\[\^)', '', re.sub(r'\s+', ' ', t).strip())
            j = add(P, k, '## ' + title); chapters.append((title, pi, j)); cur = None
            mode = 'sutta' if re.match(r'\d+\. ', title) else 'prose'
            prev = r; continue
        gap = r[0] - prev[0] if prev is not None else None
        # 오른쪽에 찍힌 서명·출처 줄 → >>
        if r[1] - Lm > 60 and r[2] > R - 20 and k in ('B', 'S', 'Q'):
            add(P, 'C', '>> ' + t.strip()); log['오른쪽 줄(>>)'] += 1; cur = None; prev = r; continue
        indent = r[1] - Lm > 8
        lead = 22 if k == 'B' else 20.5
        if mode == 'sutta' and k == 'B':
            newp = is_num(r) or lead_sp(r) or (gap is not None and gap > lead + 4) or cur_kind not in (None, 'B') \
                or (cur is None and prev is not None)
            cont_ok = not is_num(r) and not lead_sp(r)
        else:
            newp = (indent and k == 'B') or (gap is not None and gap > lead + 4) or (cur is not None and cur_kind != k)
            cont_ok = not indent or k != 'B'
        if not newp and cur is not None:
            sep = '' if prev[2] > R - (20 if k == 'B' else 14) else '\n'
            if sep: log['문단 안 줄 바꿈'] += 1; t = t.lstrip()
            if cur == 'prev': LP = lastP(); LP['paras'][-1] = (LP['paras'][-1].rstrip(' ') + sep + t) if sep else LP['paras'][-1] + t
            else: P['paras'][cur] = (P['paras'][cur].rstrip(' ') + sep + t) if sep else P['paras'][cur] + t
            prev = r; continue
        if (P['lab'], re.sub(r'^[\s]+', '', t)[:10]) in [(a, b[:10]) for a, b in STANZA]: cont_ok = False; log['새 연(손으로)'] += 1
        if cur is None and prev is None and prev_last and prev_last[0] == k and cont_ok and lastP():
            full = prev_last[1] > prev_last[2] - (20 if k == 'B' else 14)
            if full or (mode == 'sutta' and k == 'B'):
                sep = '' if full else '\n'
                if sep: t = t.lstrip()
                LP = lastP(); LP['paras'][-1] = (LP['paras'][-1].rstrip(' ') + sep + t) if sep else LP['paras'][-1] + t
                log['쪽을 넘어 이어 붙인 문단'] += 1; JOINS.append((P['lab'], sep, t[:30]))
                if sep: log['쪽을 넘어 줄 바꿈으로 이음'] += 1
                cur = 'prev'; cur_kind = k; prev = r; continue
        if lead_sp(r): log['절 안 새 문단(빈칸 두 칸)'] += 1
        cur = add(P, k, t.lstrip(' ') if k == 'B' else t); cur_kind = k
        prev = r
    content = [r for r in body if kind(r, fy) != 'F']
    prev_last = (kind(content[-1], fy), content[-1][2], R) if content else None
    if content and content[-1][1] - Lm > 60 and content[-1][2] > R - 20: prev_last = ('C', 0, R)
    fl = [r for r in body if kind(r, fy) == 'F']
    prev_fn_full = bool(fl) and fl[-1][2] > R - 14

# ---------- 판권지 (PDF 155) ----------
P = newpage(); pi = len(PAGES) - 1
chapters.append(('판권지', pi, 0))
prevy = None
for r in vlines(155):
    t = re.sub(r'[ \t]+', ' ', text_of(r[3], gap=True)).strip()
    if not t: continue
    big = max(r[3], key=lambda s: s['size'])
    if big['size'] > 12: t = '**' + t + '**'
    if r[3][0]['font'].startswith('TimesNewRoman') and prevy is not None and r[0] - prevy < 14 and P['paras']:
        P['paras'][-1] += '\n' + t   # 영어 판권 글 넉 줄은 한 문단
    elif r[1] > 70 and prevy is not None and r[0] - prevy < 14 and not P['paras'][-1].startswith('**'):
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
        for a, b, c in FIX_HY:
            if b is None:
                if a in p: p = p.replace(a, c); log['줄 끝 하이픈 붙임'] += 1
            elif a + b in p: p = p.replace(a + b, c); log['줄 끝 하이픈 붙임'] += 1
        if kinds.get(j) == 'Q': p = '++ **' + p.strip().replace('\n', '**\n**') + '**'
        if kinds.get(j) == 'S': p = '>> ' + p.strip()
        P['paras'][j] = p
    for f in P['fns']:
        P['paras'].append(f'[^{f}]: ' + re.sub(r'[  ]+(\n|$)', r'\1', re.sub(r'(?<=\S)[ ]{2,}(?=\S)', ' ', FN[f])).strip())

toc = []
for t, pi, j in chapters:
    title = re.sub(r'\[\^\d+\]', '', t).strip()
    at = re.sub(r'^## ', '', PAGES[pi]['paras'][j]).split('°°')[0][:20] if j > 0 else None
    toc.append(dict(title=title, page=pi + 1, sub=False, **({'at': at} if at else {})))

body = ''
for P in PAGES:
    body += (f"=== {P['lab']} ===" if P['lab'] else '=== ===') + '\n\n' + '\n\n'.join(P['paras']) + '\n\n'
body = body.rstrip() + '\n'
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [{'image': u, 'caption': ''} for u in images], 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
[print('  쪽 넘어 이음', j) for j in JOINS if j[1]]
print(dict(log), '쪽', len(PAGES), '장', len(chapters), '각주', len(FN), '→', out)
