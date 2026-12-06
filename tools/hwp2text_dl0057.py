"""『사념처 명상의 세계』(DL-0057, 묘원 지음, (주)도서출판 행복한숲 1판 2015) → content/texts/DL-0057.json
  python3 tools/hwp2text_dl0057.py 책.hwp 책.pdf
  (교정 목록 tools/dl0057_fixes.json 을 끝에 적용. 다음에 python3 tools/split_chapters.py --write → python3 tools/join_pagewords.py --scan DL-0057)

글은 한글(HWP) 파일에서, 쪽은 PDF 에서 (DL-0047·0050 과 같은 방식, 2026-12-07).
- PDF 는 한글 파일을 'Microsoft Print To PDF'로 인쇄한 A4 911쪽 — PDF 쪽 = 인쇄 쪽 + 1 (쪽 아래 '24 • 사념처 명상의 세계' = PDF 25쪽).
  PDF 글자층은 문장부호·숫자가 따로 찍혀 글로는 쓰지 않음. 쪽 아래 꼬리글(y 755 아래)은 뺌.
  쪽 이름은 모두 'PDF 쪽 - 1' (앞쪽 속표지 = 2쪽, 머리말 첫 쪽 '머리글 • 5' = 5쪽). 장 표지 다음 빈 쪽은 쪽 표시 없음.
  (인쇄된 종이책은 662쪽이라 책의 차례 쪽 번호('머리말_5' … '깨달음의 보증_633')는 이 쪽 이름과 다름 — 차례는 인쇄된 글 그대로 둠.)
- 쪽 나눔: 한글 파일의 한글 글자를 차례대로 PDF 쪽마다 차례 맞춤(difflib).
- 장: 가운데 '제N장' + 큰 제목 → '## 제N장 제목'. 앞쪽은 속표지·저자 소개·판권지·머리말·차례.
  제7장은 너무 길어(읽기 화면이 한 장을 한 번에 그림) 장 안의 '2.'~'5.' 절(몸·느낌·마음·법을 알아차리는 수행)을 장(화면)으로 나눔.
- 소제목(## ): 15pt '1.' 절, 12pt '1)', 11pt '(1)'·'1) … : N가지', 그리고 차례에 있는 본문 크기 '①'·'가.' 줄(차례 글과 같은 한 줄 문단).
- 번호 목록(왼쪽 여백 있는 줄들)·'* 팔정도 …' 목록은 한 문단 안 줄 바꿈으로.
- 한글 파일에서 줄 끝을 엔터로 바꾼 곳(들여쓰기 없는 다음 문단)은 이어 붙임 — 로마자가 줄표로 끝나면 책 안 쓰임을 보고 줄표를 뺌.
- 그림: 70쪽 12연기 도표(PDF 71쪽 그림 그대로 public/uploads/DL-0057-12yeongi.jpg) + say(그림에 인쇄된 글).
- 표: 436쪽 '마음의 작용 도표'(한글 파일 표) → 본문 표(| 칸 |), 합친 칸은 첫 줄에만.
- 넣지 않은 것: 1쪽 반표제(속표지와 겹침), 판권의 편집 표시 '(조금 크게)'(빨간 글씨).
- 한컴 글꼴 전용 글자 U+F0854·U+F0855 → 『 』. 속표지 글자 사이 막대 '⎟' → '|'.
"""
import sys, os, re, json, bisect, collections, difflib
import xml.etree.ElementTree as ET, subprocess
import fitz

HWP, PDF = sys.argv[1], sys.argv[2]
BK, ED = 'DL-0057', '1판'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0057'
os.makedirs(WORK, exist_ok=True)
xmlp = os.path.join(WORK, 'book.xml')
if not os.path.exists(xmlp) or os.path.getmtime(xmlp) < os.path.getmtime(HWP):
    with open(xmlp, 'wb') as f: subprocess.run(['hwp5proc', 'xml', HWP], stdout=f, check=True)
root = ET.parse(xmlp).getroot()
DI = root.find('DocInfo')
CS = list(DI.iter('CharShape')); PSH = list(DI.iter('ParaShape'))
def csf(i):
    c = CS[int(i)]; return int(c.get('basesize')), c.get('bold') == '1'
RAWTXT = ''.join(x.text or '' for x in root.find('BodyText').iter('Text'))
FIXCH = {'\U000f0854': '『', '\U000f0855': '』'}

def cell_text(c):
    out = []
    for p in c.iter('Paragraph'):
        t = ''.join(FIXCH.get(ch, ch) for x in p.iter('Text') for ch in (x.text or ''))
        t = re.sub(r'\s+', ' ', t).strip()
        if not t: continue
        # 칸 안에서 줄을 바꾼 곳: 책 안에서 붙여 쓴 꼴이 더 많으면 붙임('13'+'가지', '일어'+'나는'), 아니면 한 칸
        w1 = re.search(r'[가-힣0-9]*$', out[-1]).group(0) if out else ''
        w2 = re.match(r'[가-힣]*', t).group(0)
        if w1 and w2 and RAWTXT.count(w1 + w2) > RAWTXT.count(w1 + ' ' + w2): out[-1] += t
        else: out.append(t)
    return ' '.join(out)

def table_md(t):
    grid = {}
    for c in t.iter('TableCell'):
        r_, c_ = int(c.get('row')), int(c.get('col'))
        grid[(r_, c_)] = cell_text(c)
    nr = max(r for r, _ in grid) + 1
    rows = []
    for r_ in range(nr):
        rows.append('| ' + ' | '.join(grid.get((r_, k), '') for k in range(4)) + ' |')
    rows.insert(1, '|---|---|---|---|')
    return '\n'.join(rows)

P = []
for cs_ in root.find('BodyText').iter('ColumnSet'):
    for p in cs_.findall('Paragraph'):
        segs, kind = [], None
        for l in p.findall('LineSeg'):
            for e in [y for x in l for y in (x.iter('Text') if x.tag == 'FieldHyperLink' else [x])]:   # 쪽 머리·꼬리(Footer) 안 글은 빼고, 하이퍼링크 안 글은 넣음
                if e.tag == 'Text':
                    segs.append((''.join(FIXCH.get(ch, ch) for ch in (e.text or '')), e.get('charshape-id')))
                elif e.tag == 'ControlChar' and e.get('name') in ('TAB', 'FIXWIDTH_SPACE', 'NONBREAK_SPACE'): segs.append((' ', e.get('charshape-id')))
        tc = p.find('.//TableControl')
        if tc is not None: kind = 'table'; segs = []
        if p.find('.//GShapeObjectControl') is not None: kind = 'pic'
        hl = [''.join(x.text or '' for x in f.iter('Text')) for f in p.iter('FieldHyperLink')]
        ps = PSH[int(p.get('parashape-id'))]
        q = dict(segs=segs, align=ps.get('align'), ml=int(ps.get('doubled-margin-left')) // 2, ind=int(ps.get('indent')), kind=kind, hl=hl)
        q['t'] = ''.join(s for s, _ in segs)
        if kind == 'table': q['md'] = table_md(tc); q['t'] = ''.join(cell_text(c) for c in tc.iter('TableCell'))
        q['nl'] = len(p.findall('LineSeg'))
        cnt = collections.Counter()
        for s, c in segs:
            if c and s.strip(): cnt[csf(c)[0]] += len(s.strip())
        q['size'] = cnt.most_common(1)[0][0] if cnt else 0
        q['maxsize'] = max(cnt) if cnt else 0
        q['allb'] = bool(cnt) and all(csf(c)[1] for s, c in segs if c and s.strip())
        P.append(q)
assert P[0]['t'].strip() == '사념처 명상의 세계'
SKIPI = {0}

# ---- 쪽 나눔 ----
H = re.compile('[가-힣]')
d = fitz.open(PDF)
NPG = d.page_count
def pdfchars(n):
    out = []
    for b in d[n - 1].get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            if l['bbox'][1] >= 755: continue      # 쪽 아래 꼬리글
            out += [c['c'] for s in l['spans'] for c in s['chars'] if H.match(c['c'])]
    return out
stream = [(i, ch) for i, q in enumerate(P) if i not in SKIPI for ch in q['t'] if H.match(ch)]
SS = ''.join(c for _, c in stream)
bounds, pos, weak = [0], 0, []
for n in range(1, NPG + 1):
    pc = ''.join(pdfchars(n))
    if n == 1: pc = ''          # 반표제
    if not pc: bounds.append(pos); continue
    win = SS[pos:pos + int(len(pc) * 1.3) + 60]
    sm = difflib.SequenceMatcher(None, win, pc, autojunk=False)
    bl = [b for b in sm.get_matching_blocks() if b.size]
    got = sum(b.size for b in bl)
    if got < len(pc) * 0.97: weak.append((n, got, len(pc)))
    pos += bl[-1].a + bl[-1].size; bounds.append(pos)
print('맞춤이 약한 쪽:', weak[:20], len(weak))
print('남은 한글:', len(SS) - pos, SS[pos:pos + 60])
first = {}
for j, (i, ch) in enumerate(stream): first.setdefault(i, j)
PGOF, cur = [], 1
for i, q in enumerate(P):
    if i in first: cur = min(NPG, bisect.bisect_right(bounds, first[i]))
    PGOF.append(cur)
PIC_PDF = 71
for i, q in enumerate(P):
    if q['kind'] == 'pic': PGOF[i] = PIC_PDF
    if q['t'].startswith('* 팔정도'): BUL = i
for i in range(BUL, BUL + 6): PGOF[i] = 438     # 표 아래 '*' 목록 — PDF 438쪽에서는 글자층에 없어(차례 맞춤이 다음 쪽으로 보냄) 인쇄된 쪽으로
def pname(n): return n - 1     # PDF 쪽 → 인쇄 쪽

# ---- 글 모양 ----
ALLTXT = '\n'.join(q['t'] for q in P)
GAPLOG = []
def fillgap(m):
    """한글 파일에서 줄을 맞추려고 넣은 긴 빈칸('이        해한다') — 책 안에 붙여 쓴 꼴이 있으면 붙이고 아니면 한 칸"""
    st, en = m.start(), m.end(); S = m.string
    w1 = re.search(r'[^\s/]*$', S[:st]).group(0); w2 = re.match(r'[^\s/]*', S[en:]).group(0)
    w2c = re.match(r'[가-힣A-Za-z]*', w2).group(0)
    cj = ALLTXT.count(w1 + w2c) if w1 and w2c else 0
    cs = ALLTXT.count(w1 + ' ' + w2c) if w1 and w2c else 1
    j = cj > 0 and cj > cs - 1 and not (w1 == '' or w2 == '')
    GAPLOG.append((w1, w2, '붙임' if j else '한 칸', cj, cs))
    return '' if j else ' '
def marked(q, bold=True):
    raw = []
    for s_, c in q['segs']:
        b_ = csf(c)[1] if c else False
        for ch in s_: raw.append((ch, b_ and bold))
    n = len(raw); fl = [None] * n
    for j, (ch, b) in enumerate(raw):
        if ch.strip(): fl[j] = b
    for j in range(n):
        if fl[j] is None:
            L = next((fl[k] for k in range(j - 1, -1, -1) if fl[k] is not None), None)
            R = next((fl[k] for k in range(j + 1, n) if fl[k] is not None), None)
            fl[j] = bool(L and R)
    runs = []      # [굵게?, 글] — 굵은 묶음 앞뒤 빈칸은 묶음 밖으로
    for j, (ch, _) in enumerate(raw):
        if runs and runs[-1][0] == fl[j]: runs[-1][1] += ch
        else: runs.append([fl[j], ch])
    out = ''
    for b, x in runs:
        if not b: out += x; continue
        core = x.strip()
        if not core: out += x; continue
        lead, tail = x[:len(x) - len(x.lstrip())], x[len(x.rstrip()):]
        out += lead + '**' + core + '**' + tail
    out = out.replace('　', ' ').replace('\t', ' ').replace('\xa0', ' ')
    out = re.sub(r' {3,}', fillgap, out)
    out = re.sub(r'(?<=\S)  (?=\S)', ' ', out)     # 낱말 사이 두 칸 → 한 칸
    return out.strip()
def plain(s): return s.replace('**', '')


JOINLOG = []
def join_cont(a, b, n):
    if re.search(r'[A-Za-zāīūṃṁṅñṭḍṇḷ]-$', a):
        w1 = re.search(r'([A-Za-zāīūṃṁṅñṭḍṇḷ-]+)-$', a).group(1); w2 = re.match(r'[A-Za-zāīūṃṁṅñṭḍṇḷ-]*', b).group(0)
        joined, hy = w1 + w2, w1 + '-' + w2
        cj, ch = ALLTXT.count(joined), ALLTXT.count(hy)
        keep = ch > 1 and ch >= cj
        JOINLOG.append((n, hy, '줄표 둠' if keep else '줄표 뺌', cj, ch))
        return a + b if keep else a[:-1] + b
    JOINLOG.append((n, a[-15:] + '|' + b[:15], '이음', '', ''))
    return a.rstrip() + ' ' + b.lstrip()

# ---- 차례 글 (소제목 찾기에도 씀) ----
def nk(s): return re.sub(r'[\s\W_]', '', plain(s))
TOCI = [i for i in range(69, 305)]
toc_titles = set()
for i in TOCI:
    m = re.match(r'\s*(.+?)_\s*(\d+)\s*$', P[i]['t'])
    if m: toc_titles.add(nk(m.group(1)))

# ---- 문단 넣기 ----
pages = collections.OrderedDict()
chapters, subs = [], []
LASTP = [None]
def add(n, s, kind=None, title=None):
    pages.setdefault(n, []).append(s); LASTP[0] = n
    if kind: (chapters if kind == 'ch' else subs).append((title or plain(re.sub(r'^(## |\^\^ |:: )', '', s)), n, len(pages[n]) - 1))
def app(s, sep='\n'):
    pages[LASTP[0]][-1] += sep + s

CHART = '/uploads/DL-0057-12yeongi.jpg'
SAY = ('12연기 도표.\n'
       '무명인 상태로 죽으면 다시 무명인 채로 태어남.\n'
       '가운데: 무명, 갈애.\n'
       '1. 과거: 3가지 번뇌의 굴레, 2가지 업의 굴레. 5가지 과거원인의 연속 — 무명, 행, 갈애, 집착, 업의 생성. 과거, 집제, 과거원인의 연속. 무명, 행.\n'
       '2. 현재, 우리가 사는 지금: 5가지 현재결과의 연속 — 느낌, 접촉, 6입, 정신과 물질, 식. 현재, 고제, 현재결과의 연속. 느낌·갈애의 소멸은 연기의 출구.\n'
       '3. 현재의 원인, 다음생의 원인이 됨: 5가지 현재원인의 연속 — 행, 무명, 업의생성, 집착, 갈애. 현재의 원인, 집제, 현재원인의 연속. 갈애, 집착, 업, 생성. 느낌을 원인으로 갈애가 일어나는 연기의 길.\n'
       '4. 미래: 8가지 과보의 굴레. 5가지 미래결과의 연속 — 식, 정신과 물질, 6입, 접촉, 느낌. 미래, 고제, 미래결과의 연속. 생, 노사 — 태에 들어가 생을 받는 과정.\n'
       '네 부분 사이: 연결.\n'
       '윤회에서 벗어나는길, 사성제.\n'
       '사단법인 상좌불교 한국 명상원.')
CH7SPLIT = {'2. 몸을 알아차리는 수행[身念處]', '3. 느낌을 알아차리는 수행[受念處]', '4. 마음을 알아차리는 수행[心念處]', '5. 법을 알아차리는 수행[法念處]'}
skipped, heads, CIRC, GROUPLOG = [], [], [], []
chno = [0]
last = None     # 바로 앞 문단 번호(이어 붙일 수 있게) — 목록 줄 묶기
LISTP = [False]
i = 0
while i < len(P):
    q = P[i]; n = pname(PGOF[i]); t = q['t'].strip()
    if i in SKIPI or (not t and q['kind'] is None):
        if i in SKIPI: skipped.append(('1쪽', t))
        last = None; i += 1; continue
    # ---- 앞쪽 ----
    if i <= 10:
        if i == 3: add(n, ':: ' + t.replace('⎟', '|'), 'ch', '속표지')
        elif i == 7: add(n, '^^ ' + t)
        else: add(n, ':: ' + marked(q))
        i += 1; continue
    if i <= 13:
        if i == 11: add(n, t, 'ch', '저자 소개')
        else: app(t)
        i += 1; continue
    if i <= 35:
        if i == 14: add(n, '**' + t + '**', 'ch', '판권지'); last = None; i += 1; continue
        s = re.sub(r' {2,}', ' ', t)
        if q['hl']:
            assert t.endswith('(조금 크게)'), t
            s = q['hl'][0]; skipped.append((f'{n}쪽', '(조금 크게)'))
        if last is not None: app(s)
        else: add(n, s)
        last = i; i += 1; continue
    if i == 36: add(n, '## 머리말', 'ch', '머리말'); i += 1; continue
    if i == 68: add(n, '## 차례', 'ch', '차례'); i += 1; continue
    if 69 <= i <= 304:
        rows = collections.OrderedDict()     # 쪽마다 차례 문단 하나 (쪽 표시가 차례 쪽마다 있게)
        for k in range(69, 305):
            x = P[k]['t']; pg = pname(PGOF[k]); R_ = rows.setdefault(pg, [])
            if not x.strip():
                if R_ and R_[-1] != '~': R_.append('~')
                continue
            lead = len(x) - len(x.lstrip(' '))
            ml = P[k]['ml']
            if P[k]['allb'] and P[k]['size'] >= 1050: lv = 0
            elif ml >= 5000: lv = 5
            elif ml >= 4000: lv = 4
            elif ml >= 2500: lv = 3
            elif ml >= 1400 or lead >= 2: lv = 2
            else: lv = 1
            y = marked(P[k]).strip()
            R_.append('-' * lv + (' ' if lv else '') + y)
        for pg, R_ in rows.items():
            while R_ and R_[-1] == '~': R_.pop()
            while R_ and R_[0] == '~': R_.pop(0)
            if R_: add(pg, '%% ' + '\n'.join(R_))
        i = 305; last = None; continue
    # ---- 장 머리 ----
    if q['align'] == 'center' and re.fullmatch(r'제\d장', t):
        j = i + 1
        while not P[j]['t'].strip(): j += 1
        ttl = P[j]['t'].strip()
        add(n, '## ' + t + ' ' + ttl, 'ch'); chno[0] = int(t[1]); last = None; i = j + 1; continue
    if q['kind'] == 'pic':
        add(n, '![#12연기 도표](' + CHART + ')'); last = None; i += 1; continue
    if q['kind'] == 'table':
        add(n, q['md']); last = None; i += 1; continue
    if q['align'] == 'center' and t == '마음의 작용 도표':
        add(n, '## ' + t); last = None; i += 1; continue
    # ---- 소제목 ----
    isH = False
    if q['ind'] <= 3000 and q['nl'] <= 2 and q['ml'] == 0:
        blank_around = not P[i - 1]['t'].strip() and i + 1 < len(P) and not P[i + 1]['t'].strip()
        if q['maxsize'] >= 1500 and re.match(r'\d+\. ', t) and q['nl'] == 1: isH = 'sec'
        elif q['maxsize'] >= 1100 and re.match(r'(\d+\)|\(\d+\)) ', t): isH = 'h'
        elif nk(t) in toc_titles and len(t) < 60 and q['nl'] == 1: isH = 'h'
        elif re.match('[①-⑳] ', t) and q['nl'] == 1 and len(t) < 45 and not t.endswith('.') and blank_around: isH = 'h'; CIRC.append((i, t))
    if isH:
        x = plain(marked(q)).strip()
        if isH == 'sec' and chno[0] == 7 and x in CH7SPLIT: add(n, '## ' + x, 'ch')
        elif isH == 'sec': add(n, '## ' + x, 'sub')
        else: add(n, '## ' + x)
        heads.append(nk(x)); last = None; i += 1; continue
    x = marked(q)
    x = re.sub(r'^\*\*\* ', '* **', x)      # '* 팔정도' 목록: 줄 앞 별표는 굵게 밖으로
    if q['align'] == 'right': add(n, '>> ' + x); last = None; i += 1; continue
    if q['align'] == 'center': add(n, ':: ' + x); last = None; i += 1; continue
    # 로마자 낱말이 줄표로 끝나고 다음 문단이 로마자 소문자로 시작 — 엔터로 나눈 낱말 (910쪽 'sam-' / 'pādetha')
    if last is not None and re.search(r'[A-Za-zāīūṃṁṅñṭḍṇḷ]-$', P[last]['t'].rstrip()) and re.match(r'[a-zāīūṃṁṅñṭḍṇḷ]', t):
        pages[LASTP[0]][-1] = join_cont(pages[LASTP[0]][-1], x, n); last = i; i += 1; continue
    # 엔터로 바꾼 줄 — 앞 문단에 이음
    if last is not None and q['ml'] == 0 and q['ind'] in (0, 5000) and not t.startswith('* ') and P[last]['ind'] in (3000, 0, -5000) and q['size'] >= 1000 and not re.search(r'[.?!”’]\s*$', P[last]['t']):
        pages[LASTP[0]][-1] = join_cont(pages[LASTP[0]][-1], x, n); last = i; i += 1; continue
    # 목록 줄: 왼쪽 여백(ml)이 있는 줄, '* ' 줄, '부분 N' 묶음 — 빈 문단 없이 이어지면 한 문단 안 줄 바꿈
    # 한 줄짜리 항목 줄('첫째, … 견해', '① 과거(past)')이 빈 문단 없이 이어지면 한 문단 안 줄 바꿈 (인쇄본처럼 붙여서)
    item = lambda k: P[k]['nl'] == 1 and P[k]['ml'] == 0 and not re.search(r'[.?!”’:]\s*$', P[k]['t']) and P[k]['size'] <= 1050
    if last is not None and item(i) and item(last) and P[last]['t'].strip():
        GROUPLOG.append((n, P[last]['t'].strip()[:30], t[:30])); app(x); last = i; i += 1; continue
    islist = q['ml'] > 0 or t.startswith('* ')
    if islist and last is not None and (P[last]['ml'] > 0 or P[last]['t'].strip().startswith('* ')):
        app(x); last = i; i += 1; continue
    add(n, x); last = i; i += 1

# 차례 줄 가운데 본문 소제목으로 못 찾은 것
miss = [k for k in toc_titles if k not in heads]
print('차례에 없는 ① 소제목:', CIRC)
print('차례에 있으나 본문 소제목으로 못 찾은 것:', miss)

# ---- 읽기 목차 ----
chapters.sort(key=lambda x: (x[1], x[2]))
order = [k for k in sorted(pages) if pages[k]]
idx = {k: j for j, k in enumerate(order)}
toc = []
for t, n, j in chapters:
    toc.append(dict(title=t, page=idx[n] + 1, sub=False, **({'at': re.sub(r'\*\*', '', pages[n][j]).lstrip('#^: ')[:20]} if j > 0 else {})))
for t, n, j in subs:
    toc.append(dict(title=t, page=idx[n] + 1, sub=True, **({'at': t[:20]} if j > 0 else {})))
posd = {(t, idx[n] + 1): j for t, n, j in chapters + subs}
toc.sort(key=lambda x: (x['page'], posd.get((x['title'], x['page']), 0), x['sub']))

body = ''
for n in order:
    body += f"=== {n}쪽 ===\n\n" + '\n\n'.join(pages[n]) + '\n\n'
body = body.rstrip() + '\n'
# 운영자가 정한 교정 (tools/dl0057_fixes.json — [찾을 글(정규식), 바꿀 글, 메모], 늘 한 곳씩, 두 번 돌려도 같게)
for pat, rep, note in json.load(open(os.path.join(REPO, 'tools/dl0057_fixes.json'))):
    if rep in body and not re.search(pat, body): continue
    assert len(re.findall(pat, body)) == 1, (pat, len(re.findall(pat, body)))
    body = re.sub(pat, rep, body)
    for t_ in toc: t_['title'] = re.sub(pat, rep, t_['title'])
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [{'image': CHART, 'caption': '12연기 도표'}], 'say': {CHART: SAY}, 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
with open(os.path.join(WORK, 'joinlog.tsv'), 'w') as f:
    for r in JOINLOG: f.write('\t'.join(map(str, r)) + '\n')
print('장', len(chapters), '소제목(목차)', len(subs), '쪽', len(order), '→', out)
print('넣지 않은 것:', skipped)
print('항목 줄 묶음:', len(GROUPLOG)); open(os.path.join(WORK, 'group.tsv'), 'w').write('\n'.join('\t'.join(map(str, r)) for r in GROUPLOG))
print('긴 빈칸:', GAPLOG)
print('이은 곳', len(JOINLOG), '→', os.path.join(WORK, 'joinlog.tsv'))
