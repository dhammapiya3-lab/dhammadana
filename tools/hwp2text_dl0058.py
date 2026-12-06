"""『사념처 수행』(DL-0058, 이종숙 지음, 행복한 숲 1판 2012) → content/texts/DL-0058.json
  python3 tools/hwp2text_dl0058.py 책.hwp 책.pdf
  (다음에 python3 tools/split_chapters.py --write → python3 tools/join_pagewords.py --scan DL-0058)

글은 한글(HWP) 파일에서, 쪽은 PDF 에서 (DL-0047·0050·0057 과 같은 방식, 2026-12-07).
- PDF 는 인쇄용 PDF(Acrobat Distiller, 책 크기 319쪽) — PDF 쪽 = 인쇄 쪽 (쪽 아래 '책을 펴내면서 3' = PDF 3쪽).
  쪽 아래 꼬리글(y 550 아래)과 각주 구역(쪽 아래 짧은 가로줄 아래)은 쪽 맞춤에서 뺌.
- 쪽 나눔: 한글 파일 본문의 한글 글자를 차례대로 PDF 쪽마다 차례 맞춤(difflib). 문단은 시작한 쪽에.
  두 판(한글 파일·PDF)의 글자가 다른 곳은 /tmp/dl0058/diff.tsv 로 뽑음(쪽마다 낱말 단위).
- 1쪽 속표지는 그림뿐(한글 파일 첫 그림) — 그림에 인쇄된 글을 그대로 글로 적음.
- 장: 속표지·책을 펴내면서·차례·귀경게․삼귀의․오계·제1~5장(장 표지 글상자 '제N장' + 제목)·부록(표지 글상자)·판권지.
- 소제목: 15pt 굵은 'N.' 절 → ## (읽기 목차), 한 줄짜리 굵은 글(굵은 한글이 60% 넘음) → ##, 가운데 굵은 글 → ##.
- 각주: 한글 파일 각주(FootNote) → 본문 자리 [^n], 풀이는 표시가 있는 쪽 끝에.
- 그림: 111쪽 12연기 도표(PDF 그림 그대로 public/uploads/DL-0058-12yeongi.jpg) + say.
  316~318쪽 도표 1~3(한글 파일 표, 칸을 많이 합친 표라 PDF 쪽을 그림으로 잘라 넣고 say 에 칸 글을 줄마다).
- 장 표지·부록 표지의 꾸밈 막대·선, 쪽 머리·꼬리글은 넣지 않음.
"""
import sys, os, re, json, bisect, collections, difflib
import xml.etree.ElementTree as ET, subprocess
import fitz

HWP, PDF = sys.argv[1], sys.argv[2]
BK, ED = 'DL-0058', '1판'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0058'
os.makedirs(WORK, exist_ok=True)
xmlp = os.path.join(WORK, 'book.xml')
if not os.path.exists(xmlp) or os.path.getmtime(xmlp) < os.path.getmtime(HWP):
    with open(xmlp, 'wb') as f: subprocess.run(['hwp5proc', 'xml', HWP], stdout=f, check=True)
root = ET.parse(xmlp).getroot()
DI = root.find('DocInfo')
CS = list(DI.iter('CharShape')); PSH = list(DI.iter('ParaShape'))
IM = DI.find('IdMappings'); KOF = [f.get('name') for f in DI.iter('FaceName')][:int(IM.get('ko-fonts'))]
def face(i): return KOF[int(CS[int(i)].find('FontFace').get('ko'))]
def csf(i):
    c = CS[int(i)]; return int(c.get('basesize')), c.get('bold') == '1'
FIXCH = {'\U000f0854': '『', '\U000f0855': '』'}
def fx(s): return ''.join(FIXCH.get(ch, ch) for ch in (s or ''))
FN = '\x01'      # 각주 자리 표시(나중에 [^n])

def cell_text(c):
    return ' '.join(t for t in (re.sub(r'\s+', ' ', fx(''.join(x.text or '' for x in p.iter('Text')))).strip() for p in c.iter('Paragraph')) if t)

def table_say(t):
    grid = collections.defaultdict(dict)
    for c in t.iter('TableCell'):
        grid[int(c.get('row'))][int(c.get('col'))] = cell_text(c)
    rows = []
    for r_ in sorted(grid):
        xs = [grid[r_][k] for k in sorted(grid[r_]) if grid[r_][k]]
        if xs: rows.append(', '.join(xs) + '.')
    return rows

P = []
FNTXT = {}
for cs_ in root.find('BodyText').iter('ColumnSet'):
    for p in cs_.findall('Paragraph'):
        segs, kind, fns = [], None, []
        for l in p.findall('LineSeg'):
            for x in l:
                if x.tag == 'FieldHyperLink':
                    for e in x.iter('Text'): segs.append((fx(e.text), e.get('charshape-id')))
                elif x.tag == 'Text': segs.append((fx(x.text), x.get('charshape-id')))
                elif x.tag == 'ControlChar' and x.get('name') in ('TAB', 'FIXWIDTH_SPACE', 'NONBREAK_SPACE'): segs.append((' ', x.get('charshape-id')))
                elif x.tag == 'FootNote':
                    nn = int(x.get('number')); fns.append(nn)
                    FNTXT[nn] = re.sub(r'\s+', ' ', fx(''.join(y.text or '' for y in x.iter('Text')))).strip()
                    segs.append((FN, None))
        tc = p.find('.//TableControl')
        if tc is not None: kind = 'table'; segs = []
        shapes = [' '.join(fx(''.join(y.text or '' for y in pp.iter('Text'))).split()) for g in p.findall('.//GShapeObjectControl') for pp in [g]]
        if p.find('.//ShapePicture') is not None: kind = 'pic'
        elif shapes: kind = 'shape'
        ps = PSH[int(p.get('parashape-id'))]
        q = dict(segs=segs, align=ps.get('align'), ml=int(ps.get('doubled-margin-left')) // 2, ind=int(ps.get('indent')), kind=kind, fns=fns, shapes=[s for s in shapes if s])
        q['t'] = ''.join(s for s, _ in segs)
        if kind == 'table': q['say'] = table_say(tc)
        q['nl'] = len(p.findall('LineSeg'))
        cnt = collections.Counter(); hb = collections.Counter(); fc = collections.Counter()
        for s, c in segs:
            if c and s.strip():
                cnt[csf(c)[0]] += len(s.strip()); fc[face(c)] += len(re.findall('[가-힣]', s))
                hb[csf(c)[1]] += len(re.findall('[가-힣]', s))
        q['size'] = cnt.most_common(1)[0][0] if cnt else 0
        q['maxsize'] = max(cnt) if cnt else 0
        q['face'] = fc.most_common(1)[0][0] if fc else ''
        q['boldfrac'] = hb[True] / max(1, hb[True] + hb[False])
        P.append(q)
assert P[0]['kind'] == 'pic' and P[20]['t'].strip() == '책을 펴내면서', (P[0]['kind'], P[20]['t'])

# ---- 쪽 나눔 ----
H = re.compile('[가-힣]')
d = fitz.open(PDF)
NPG = d.page_count
COVER = {1, 17, 45, 77, 127, 201, 267}           # 그림 속표지·장 표지(글상자 글)
TABLEPG = {316, 317, 318}
def fnline(pg):
    ys = [dr['rect'].y0 for dr in pg.get_drawings() if dr['rect'].height < 1 and 100 < dr['rect'].width < 160 and dr['rect'].y0 > 200]
    return min(ys) if ys else 9999
def pdflines(n, fn=False):
    pg = d[n - 1]; cut = fnline(pg); out = []
    for b in pg.get_text('dict')['blocks']:
        for l in b.get('lines', []):
            y = l['bbox'][1]
            if y >= 550: continue
            if (y > cut) != fn: continue
            out.append(''.join(s['text'] for s in l['spans']))
    return out
def pdfchars(n):
    if n in COVER or n in TABLEPG or n >= 315: return ''
    s = ''.join(pdflines(n))
    if n == 269: s = s.replace('부록', '', 1)    # '부록․1' 글상자
    return ''.join(H.findall(s))
stream = [(i, ch) for i, q in enumerate(P) if q['kind'] is None and i < 3440 for ch in q['t'] if H.match(ch)]
SS = ''.join(c for _, c in stream)
bounds, pos, weak = [0], 0, []
for n in range(1, NPG + 1):
    pc = pdfchars(n)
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
def pg_of(j): return min(NPG, bisect.bisect_right(bounds, j))
PGOF, cur = [], 1
for i, q in enumerate(P):
    if i in first: cur = pg_of(first[i])
    PGOF.append(cur)
# 각주 표시가 있는 쪽: 표시 바로 앞 한글 글자의 쪽
FNPG = {}
for i, q in enumerate(P):
    if not q['fns']: continue
    k = first.get(i, 0) - 1; m = 0
    for ch in q['t']:
        if H.match(ch): k += 1
        elif ch == FN: FNPG[q['fns'][m]] = pg_of(max(k, first.get(i, 0))); m += 1

# 그림·표·표지 쪽은 손으로
FIXPG = {0: 1, 1210: 111, 3451: 316, 3453: 317, 3455: 318}
for i, q in enumerate(P):
    if q['kind'] == 'shape' and q['shapes']:
        txt = ' '.join(q['shapes'])
        for pgn, key in ((17, '제1장'), (45, '제2장'), (77, '제3장'), (127, '제4장'), (201, '제5장'), (269, '부록․1'), (309, '부록․2'), (315, '부록․3')):
            if key in txt: FIXPG[i] = pgn
        if '부록' in q['shapes']: FIXPG[i] = 267
for i in range(3440, len(P)):
    if i not in FIXPG:
        FIXPG[i] = 315 if i < 3450 else (316 if i < 3452 else (317 if i < 3454 else (318 if i < 3456 else 319)))
for i, n in FIXPG.items(): PGOF[i] = n

# ---- 두 판 글자 견주기: 쪽마다 한글 파일 글 ↔ PDF 글 (빈칸·문장부호 포함, 낱말 단위) ----
def norm_cmp(s):
    s = s.replace('․', '·').replace('‧', '·').replace('·', '·').replace('ㆍ', '·')
    return s
DIFFS = []
pgtext = collections.defaultdict(str)
for i, q in enumerate(P):
    if q['kind'] is None and q['t'].strip() and i < 3440 and i in first:
        pgtext[PGOF[i]] += ' ' + q['t'].replace(FN, '')
# 글자(빈칸 뺀 것)는 낱말 차례 맞춤으로, 빈칸은 글자 자리마다 견줌 — PDF 줄 끝은 빈칸으로 치지 않음
def stripped(s, lb=False):
    chars, sp = [], set()
    for ch in s:
        if ch in ' \t\xa0\u3000': sp.add(len(chars))
        elif ch == '\n':
            if lb: sp.add(-len(chars) - 1)       # 줄 끝 표시
        else: chars.append(ch)
    return ''.join(chars), sp
allH = '\n'.join(q['t'].replace(FN, '') for i, q in enumerate(P) if q['kind'] is None and i < 3440)
allP = '\n'.join('\n'.join(pdflines(n)) for n in range(1, NPG + 1) if pdfchars(n))
allH = re.sub(r'\n', ' ', allH)
cH, sH = stripped(norm_cmp(allH)); cP, sP = stripped(norm_cmp(allP), lb=True)
sm = difflib.SequenceMatcher(None, cH, cP, autojunk=False)
amap = {}
for op, a1, a2, b1, b2 in sm.get_opcodes():
    if op == 'equal':
        for k in range(a2 - a1): amap[a1 + k] = b1 + k
    else:
        A, B = cH[a1:a2], cP[b1:b2]
        if re.fullmatch(r'\d*\)?', B) and not A: continue      # PDF 각주 번호
        kind = '부호만' if re.sub(r'[^\w]', '', A) == re.sub(r'[^\w]', '', B) else '글자'
        DIFFS.append((kind, A, B, cH[max(0, a1 - 20):a1] + '|' + cH[a2:a2 + 10]))
for k in sorted(amap):
    if k == 0 or k - 1 not in amap or amap[k] - amap[k - 1] != 1: continue
    j = amap[k]
    hs, ps, pl = k in sH, j in sP, (-j - 1) in sP
    if hs and not ps and not pl: DIFFS.append(('빈칸만', '빈칸 있음', 'PDF 빈칸 없음', cH[max(0, k - 15):k] + '|' + cH[k:k + 15]))
    if ps and not hs: DIFFS.append(('빈칸만', '빈칸 없음', 'PDF 빈칸 있음', cH[max(0, k - 15):k] + '|' + cH[k:k + 15]))
with open(os.path.join(WORK, 'diff.tsv'), 'w') as f:
    for r in DIFFS: f.write('\t'.join(r) + '\n')
print('두 판이 다른 곳:', collections.Counter(r[0] for r in DIFFS))

# ---- 글 모양 ----
ALLTXT = '\n'.join(q['t'] for q in P)
GAPLOG = []
def fillgap(m):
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
        if ch.strip() and ch != FN: fl[j] = b
    for j in range(n):
        if fl[j] is None:
            L = next((fl[k] for k in range(j - 1, -1, -1) if fl[k] is not None), None)
            R = next((fl[k] for k in range(j + 1, n) if fl[k] is not None), None)
            fl[j] = bool(L and R) and raw[j][0] != FN
    runs = []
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
    out = re.sub(r'(?<=\S) {3,}(?=\S)', fillgap, out)
    out = re.sub(r'(?<=\S)  (?=\S)', ' ', out)
    fl_ = iter(q['fns'])
    out = re.sub(FN, lambda m: f'[^{next(fl_)}]', out)
    return out.strip()
def plain(s): return re.sub(r'\[\^\d+\]', '', s.replace('**', ''))

# ---- 문단 넣기 ----
pages = collections.OrderedDict()
chapters, subs = [], []
LASTP = [None]
def add(n, s, kind=None, title=None):
    pages.setdefault(n, []).append(s); LASTP[0] = n
    if kind: (chapters if kind == 'ch' else subs).append((title or plain(re.sub(r'^(## |\^\^ |:: )', '', s)), n, len(pages[n]) - 1))
def app(s, sep='\n'):
    pages[LASTP[0]][-1] += sep + s

CHART = '/uploads/DL-0058-12yeongi.jpg'
SAY12 = ('12연기.\n'
         '무명인 상태로 죽으면 다시 무명인 채로 태어남.\n'
         '가운데: 무명, 갈애.\n'
         '1. 과거: 3가지 번뇌의 굴레, 2가지 업의 굴레. 5가지 과거원인의 연속 — 무명, 행, 갈애, 집착, 업의 생성. 과거, 집제, 과거원인의 연속. 무명, 행.\n'
         '2. 현재, 우리가 사는 지금: 5가지 현재결과의 연속 — 느낌, 접촉, 6입, 정신과 물질, 식. 현재, 고제, 현재결과의 연속. 느낌·갈애의 소멸은 연기의 출구.\n'
         '3. 현재의 원인, 다음생의 원인이 됨: 5가지 현재원인의 연속 — 행, 무명, 업의생성, 집착, 갈애. 현재의 원인, 집제, 현재원인의 연속. 갈애, 집착, 업, 생성. 느낌을 원인으로 갈애가 일어나는 연기의 길.\n'
         '4. 미래: 8가지 과보의 굴레. 5가지 미래결과의 연속 — 식, 정신과 물질, 6입, 접촉, 느낌. 미래, 고제, 미래결과의 연속. 생, 노사 — 태에 들어가 생을 받는 과정.\n'
         '네 부분 사이: 연결.\n'
         '윤회에서 벗어나는길, 사성제.\n'
         '사단법인 상좌불교 한국 명상원.')
TBL = {3451: ('/uploads/DL-0058-dopyo1.png', '도표 1 : 89/121가지 마음', 316),
       3453: ('/uploads/DL-0058-dopyo2.png', '도표 2 : 52가지 마음의 작용', 317),
       3455: ('/uploads/DL-0058-dopyo3.png', '도표 3 : 31가지 존재의 세계', 318)}
IMAGES = [{'image': CHART, 'caption': '12연기 도표'}] + [{'image': v[0], 'caption': v[1]} for v in TBL.values()]
SAY = {CHART: SAY12}
# 도표 3 은 세로로 합친 칸(범/천/계 …)이 많아 칸 차례로 읽으면 뜻이 안 됨 — 줄(세계)마다 손으로 (글은 표에 인쇄된 것 그대로)
SAY3 = ('도표 3 : 31가지 존재의 세계.\n'
        '형성 조건, 생성방식, 명칭, 수명, 분류.\n'
        '무형상(無形象), 화생. (31) 비상비비상처천(非想非非想處天), 84,000 대겁. (30) 무소유처천(無所有處天), 60,000 대겁. (29) 식무변처천(識無邊處天), 40,000 대겁. (28) 공무변처천(空無邊處天), 20,000 대겁.\n'
        '사선(四禪). 정거천(淨居天): (27) 색구경천(色究境天), 16,000 대겁. (26) 선견천(善見天), 8,000 대겁. (25) 선현천(善現天), 4,000 대겁. (24) 무열천(無熱天), 2,000 대겁. (23) 무번천(無煩天), 1,000 대겁. 화생: (22) 무상유정천(無想有情天), 500 대겁. (21) 광과천(廣果天), 500 대겁.\n'
        '삼선(三禪), 화생. (20) 변정천(遍淨天), 64 대겁. (19) 무량정천(無量淨天), 32 대겁. (18) 소정천(小淨天), 16 대겁.\n'
        '이선(二禪), 화생. (17) 광음천(光音天), 8 대겁. (16) 무량광천(無量光天), 8 대겁. (15) 소광천(小光天), 2 대겁.\n'
        '초선(初禪), 화생. (14) 대범천(大梵天), 1 무량겁. (13) 범보천(梵輔天), 1/2 무량겁. (12) 범중천(梵衆天), 1/3 무량겁.\n'
        '믿음 보시 지계, 화생. (11) 타화자재천(他化自在天), 16,000 천상년. (10) 화락천(化樂天), 8,000 천상년. (9) 도솔천(兜率天), 4,000 천상년. (8) 야마천(耶麻天), 2,000 천상년. (7) 삼십삼천(三十三天), 1,000 천상년. (6) 사천왕천(四天王天), 500 천상년.\n'
        '오계, 태생. (5) 인간(人間), 정해지지 않음.\n'
        '성냄, 화생. (4) 아수라(阿修羅), 정해지지 않음.\n'
        '우치·탐욕, 태생·난생. (3) 축생(畜生), 정해지지 않음.\n'
        '인색·집착, 화생. (2) 아귀(餓鬼), 정해지지 않음.\n'
        '잔인·살생, 화생. (1) 지옥(地獄), 정해지지 않음.\n'
        '분류. (31)~(28) 무색계, (27)~(12) 색계 — 범천계. (11)~(6) 천상의 욕계. (11)~(1) 욕계. (31)~(6) 천상계, (5) 인간, (4) 아수라, (3) 축생, (2) 아귀, (1) 지옥. (31)~(5) 선업보계, (4)~(1) 악업보계.')
for i, (img, cap, pg) in TBL.items():
    SAY[img] = SAY3 if i == 3455 else cap + '.\n' + '\n'.join(P[i]['say'])
    # 표 그림 자르기 — 쪽의 표 선이 차지하는 곳
    page = d[pg - 1]
    rs = [dr['rect'] for dr in page.get_drawings() if dr['rect'].y0 < 540]
    box = fitz.Rect(min(r.x0 for r in rs) - 3, min(r.y0 for r in rs) - 3, max(r.x1 for r in rs) + 3, max(r.y1 for r in rs) + 3)
    page.get_pixmap(dpi=220, clip=box).save(os.path.join(REPO, 'public', img.lstrip('/')))
pg111 = d[110]; bb = fitz.Rect(pg111.get_image_info()[0]['bbox'])
pix = pg111.get_pixmap(dpi=200, clip=bb)
pix.pil_save(os.path.join(REPO, 'public', CHART.lstrip('/')), quality=88) if hasattr(pix, 'pil_save') else pix.save(os.path.join(REPO, 'public', CHART.lstrip('/')))

def block(lines, prefix=''):
    return prefix + '\n'.join(lines)

skipped, heads, JOIN, GOTH, GROUPLOG, ITEMLOG = [], [], [], [], [], []
def blocks(i0, i1):
    """i0..i1-1 문단을 빈 문단으로 나눈 묶음들 [(첫 문단, [문단…])]"""
    out, curb = [], []
    for k in range(i0, i1):
        if P[k]['t'].strip() and P[k]['kind'] is None and P[k]['align'] == 'center' and P[k]['boldfrac'] > 0.5:
            if curb: out.append(curb)
            out.append([k]); curb = []
        elif P[k]['t'].strip() and P[k]['kind'] is None: curb.append(k)
        elif curb: out.append(curb); curb = []
    if curb: out.append(curb)
    return out

i = 0
# 속표지 — 그림 글
add(1, ':: 위빠사나 명상의 길잡이', 'ch', '속표지')
add(1, '^^ 사념처 수행'); add(1, ':: Cattāro Satipattānā Bhāvanā'); add(1, ':: 이종숙 지음'); add(1, ':: 행복한 숲')
# 책을 펴내면서 (20~49)
add(PGOF[20], '## 책을 펴내면서', 'ch', '책을 펴내면서')
for b in blocks(21, 50):
    q = P[b[0]]
    if q['align'] == 'right':
        for k in b: add(PGOF[k], '>> ' + marked(P[k]))
    else:
        add(PGOF[b[0]], ' '.join(marked(P[k]) for k in b))
# 차례 (51~117)
add(PGOF[51], '## 차례', 'ch', '차례')
rows = collections.OrderedDict()
for k in range(52, 118):
    x = P[k]['t']; pg = PGOF[k]; R_ = rows.setdefault(pg, [])
    if not x.strip():
        if R_ and R_[-1] != '~': R_.append('~')
        continue
    lead = len(x) - len(x.lstrip(' '))
    lv = 0 if P[k]['boldfrac'] > 0.5 or k in (57, 58) else (2 if lead >= 4 else 1)     # 책을 펴내면서·귀경게 줄은 인쇄본에서 장 줄과 같은 자리
    y = re.sub(r'\s+', ' ', marked(P[k])).strip()
    R_.append('-' * lv + (' ' if lv else '') + y)
for pg, R_ in rows.items():
    while R_ and R_[-1] == '~': R_.pop()
    while R_ and R_[0] == '~': R_.pop(0)
    if R_: add(pg, '%% ' + '\n'.join(R_))
# 귀경게 · 삼귀의 · 오계 (118~217)
first_g = True
for b in blocks(118, 218):
    q = P[b[0]]; n = PGOF[b[0]]
    if q['align'] == 'center' and q['boldfrac'] > 0.5:
        add(n, '## ' + plain(marked(q))); continue
    lines = []
    for k in b:
        x = marked(P[k])
        if k == 216: x = re.sub(r'(?<=미\.)\s+', '\n', P[k]['t'].strip())     # 한 문단에 빈칸으로 줄을 맞춘 로마자 줄
        lines.append(x)
    if 197 in b:      # '5. … 계를' / '지키겠습니다.' — 엔터로 나눈 한 항목
        lines = [l for l in lines]
        j = b.index(198); lines[j - 1] = lines[j - 1] + ' ' + lines[j]; del lines[j]
    if q['align'] == 'center': s = ':: ' + '\n'.join(lines)
    elif any(P[k]['ml'] > 0 for k in b) or b[0] >= 160: s = '++ ' + '\n'.join(lines)
    else: s = '\n'.join(lines)
    if first_g: add(n, s, 'ch', '귀경게․삼귀의․오계'); first_g = False
    else: add(n, s)

# ---- 본문 ----
i = 218
last = None
INBODY = True
while i < len(P):
    q = P[i]; n = PGOF[i]; t = q['t'].strip()
    if q['kind'] == 'shape':
        txt = ' '.join(q['shapes'])
        m = re.search(r'제(\d)장', txt)
        if m:
            ttl = ' '.join(s for s in q['shapes'] if s and not re.fullmatch(r'제\d장', s))
            if not ttl:      # 1장: 제목이 다음 글상자에
                j = i + 1
                while not P[j]['shapes'] or not ''.join(P[j]['shapes']).strip(): j += 1
                ttl = ' '.join(P[j]['shapes']); i = j
            add(n, f'## 제{m.group(1)}장 {ttl}', 'ch')
        elif '부록' in q['shapes']:
            add(n, '## 부록 ' + ' '.join(s for s in q['shapes'] if s != '부록'), 'ch')
        elif re.match(r'부록․\d', txt):
            add(n, ':: ' + txt)
        last = None; i += 1; continue
    if q['kind'] == 'pic':
        add(n, '![#12연기 도표](' + CHART + ')'); last = None; i += 1; continue
    if q['kind'] == 'table':
        img, cap, _ = TBL[i]
        add(n, f'![#{cap}]({img})'); last = None; i += 1; continue
    if not t:
        last = None; i += 1; continue
    if i >= 3473:     # 판권지
        if i == 3473: add(n, '**' + t + '**', 'ch', '판권지')
        else: app(re.sub(r' {2,}', ' ', marked(q)))
        i += 1; continue
    x = marked(q)
    # 소제목
    if q['align'] == 'center':
        if q['boldfrac'] > 0.5 or q['maxsize'] >= 2000:
            hx = plain(x).strip()
            if hx in ('대념처경大念處經', '초전법륜경初轉法輪經', '도표'):
                add(n, '## ' + hx, 'sub')
            else: add(n, '## ' + hx)
            heads.append(hx)
        else: add(n, ':: ' + x)
        last = None; i += 1; continue
    if q['nl'] == 1 and q['maxsize'] >= 1500 and q['boldfrac'] > 0.5 and re.match(r'\d+\. ', t):
        add(n, '## ' + x.replace('**', '').strip(), 'sub'); heads.append(t); last = None; i += 1; continue
    if q['nl'] == 1 and q['boldfrac'] >= 0.6 and len(t) < 60 and q['ml'] < 5000:
        add(n, '## ' + x.replace('**', '').strip()); heads.append(t); last = None; i += 1; continue
    if q['nl'] == 1 and (q['face'] in ('산돌고딕 L', '굴림')) and len(t) < 60 and q['align'] != 'center':      # 고딕 글꼴 한 줄 항목 머리(인쇄본에서 본문과 다른 글꼴)
        add(n, '## ' + x.replace('**', '').strip()); heads.append(t); GOTH.append((n, t)); last = None; i += 1; continue
    if 3446 <= i <= 3448:      # 부록 3 표지의 도표 목록
        if i == 3446: add(n, '++ ' + x)
        else: app(x)
        last = i; i += 1; continue
    if q['align'] == 'right': add(n, '>> ' + x); last = None; i += 1; continue
    if t == '․':      # 부록 표지 꾸밈 점(인쇄본 267쪽 그림 쪽) — 넣지 않음
        skipped.append((f'{n}쪽', t)); i += 1; continue
    # 게송 줄(264~265쪽 부처님 유훈): 빈 문단 없이 이어진 짧은 한 줄들 → 한 문단 안 줄 바꿈
    if last is not None and n in (264, 265) and q['nl'] == 1 and P[last]['nl'] == 1 and len(t) < 40 and len(P[last]['t'].strip()) < 40:
        app(x); GROUPLOG.append((n, P[last]['t'].strip(), t)); last = i; i += 1; continue
    # 한 줄짜리 항목 줄(문장부호로 끝나지 않음)이 빈 문단 없이 이어지면 한 문단 안 줄 바꿈 — 인쇄본처럼 붙여서 (247쪽 7청정·16단계 지혜 목록 등)
    item = lambda k: (P[k]['nl'] == 1 or re.match('[Ⅰ-Ⅹ]', P[k]['t'].strip())) and P[k]['kind'] is None and not re.search(r'[.?!”’:]\s*$', P[k]['t'].replace(FN, '')) and len(P[k]['t'].strip()) < 70
    mk = lambda k: bool(re.match(r'[①-⑳Ⅰ-Ⅹ]|\(\d+\) ', P[k]['t'].strip())) and P[k]['kind'] is None
    if last is not None and ((item(i) and item(last)) or (mk(i) and mk(last))) and pages[LASTP[0]][-1] and not pages[LASTP[0]][-1].startswith(('## ', ':: ', '>> ')):
        app(x); ITEMLOG.append((n, P[last]['t'].strip()[:30], t[:30])); last = i; i += 1; continue
    # 빈 문단 없이 이어지는 문단 — 따로 문단(인쇄본도 줄을 바꿈)
    if last is not None:
        JOIN.append((n, P[last]['t'].strip()[-25:], t[:25]))
    add(n, x); last = i; i += 1

# ---- 각주 풀이: 표시가 있는 쪽 끝에 ----
for nn in sorted(FNTXT):
    pages.setdefault(FNPG[nn], []).append(f'[^{nn}]: {FNTXT[nn]}')

# ---- 읽기 목차 ----
chapters.sort(key=lambda x: (x[1], x[2]))
order = [k for k in sorted(pages) if pages[k]]
idx = {k: j for j, k in enumerate(order)}
toc = []
for t, n, j in chapters:
    toc.append(dict(title=t, page=idx[n] + 1, sub=False, **({'at': re.sub(r'\*\*', '', pages[n][j]).lstrip('#^:>% ')[:20]} if j > 0 else {})))
for t, n, j in subs:
    toc.append(dict(title=t, page=idx[n] + 1, sub=True, **({'at': t[:20]} if j > 0 else {})))
posd = {(t, idx[n] + 1): j for t, n, j in chapters + subs}
toc.sort(key=lambda x: (x['page'], posd.get((x['title'], x['page']), 0), x['sub']))

body = ''
for n in order:
    body += f"=== {n}쪽 ===\n\n" + '\n\n'.join(pages[n]) + '\n\n'
body = body.rstrip() + '\n'
# 교정 (운영자 요청 2026-12-07 — 원문 오자, 사이트 본문만; 한글 파일은 그대로)
FIXES = [('업의 생성이입니다', '업의 생성입니다'),      # 112쪽
         ('[觸,, phassa]', '[觸, phassa]'),           # 152쪽
         ('여기서 소멸한다. 식은 세상에서', '여기서 소멸한다. 비식은 세상에서'),   # 300쪽 위 11째 줄 — 안식·이식·비식·설식… 목록 (296쪽 같은 목록은 '비식은')
         ('촉觸,, 법法이', '촉觸, 법法이'),   # 221쪽 (운영자 결정 — 152쪽과 같은 쉼표 두 개)
         ('- 6. 좌선, 경행, 와선, 일상의 알아차림\u2024 59', '- 6. 좌선\u2024경행\u2024와선\u2024일상의 알아차림\u2024 59')]   # 7쪽 차례 — 인쇄본(PDF)대로 가운뎃점 (운영자 결정)
for a, b_ in FIXES:
    assert body.count(a) == 1, a
    body = body.replace(a, b_)
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': IMAGES, 'say': SAY, 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
print('장', len(chapters), '소제목(목차)', len(subs), '## 전체', len(heads), '쪽', len(order), '각주', len(FNTXT), '→', out)
print('긴 빈칸:', GAPLOG)
print('넣지 않은 것:', skipped)
print('게송 줄 묶음:', GROUPLOG)
print('항목 줄 묶음', len(ITEMLOG)); open(os.path.join(WORK, 'items.tsv'), 'w').write('\n'.join('\t'.join(map(str, r)) for r in ITEMLOG))
print('고딕 항목 머리', len(GOTH)); open(os.path.join(WORK, 'goth.tsv'), 'w').write('\n'.join('\t'.join(map(str, r)) for r in GOTH))
print('빈 문단 없이 이어진 문단', len(JOIN), '→', os.path.join(WORK, 'consec.tsv'))
open(os.path.join(WORK, 'consec.tsv'), 'w').write('\n'.join('\t'.join(map(str, r)) for r in JOIN))
