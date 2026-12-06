"""『마하시 사야도의 12연기』(DL-0055, 마하시 아가 마하 빤디따 지음 · 김한상 옮김 · 황영채 감수, (주)행복한숲 1판 2014, 마하시 시리즈 ③)
  → content/texts/DL-0055.json
  python3 tools/hwpx2text_dl0055.py 교정파일.hwpx 책.pdf
  (다음에 python3 tools/split_chapters.py --write)

글은 운영자가 준 교정 파일(성북점자도서관 데이지 입력본을 고친 한글 파일 .hwpx — 저장소에 올리지 않음)에서, 표기·쪽은 인쇄본 PDF 에서
(운영자 요청, 2026-12-06 — '이 교정 파일을 기준으로, 데이지 형식 기호는 무시').
- 데이지 형식 기호: '@@pN'(N쪽 시작) · '@@[…'(장) · '@@{…'(소제목) · '@@(…'(이야기 제목) · '[각주N] … [각주 끝]'(각주 글, 본문 '[각주N]' 은 번호 자리)
  · '[표-N] … [표 끝]' · '[사진] … [사진 끝]' · '[입력자 주] … [입력자 주 끝]' · '빈 면' — 모두 표시로만 쓰고 글로 넣지 않음.
  앞의 자료 정보(서명·제작기관·입력봉사자 등)·표지·앞날개, 뒤의 뒷날개·뒤표지는 넣지 않음(운영자 결정 '다른 책처럼').
- 입력자가 데이지용으로 더한 것은 인쇄본대로 되돌림(운영자 결정 2026-12-06 '인쇄본처럼 빼기'): 로마자 앞에 새로 넣은 한글 음역과 괄호
  ('보디(bodhi)(覺' → 'bodhi(覺'), 인쇄본에서 한글에 바로 붙은 한자·로마자를 괄호로 감싼 것('연기(緣起)의' → '연기緣起의',
  '마하시 사야도(Mahāsi Sayādaw)로' → '마하시 사야도Mahāsi Sayādaw로'). 쪽마다 교정 파일 글과 PDF 글자를 맞대어(difflib, 빈칸 빼고)
  교정 파일에만 있는 괄호·'한글(' 묶음만 지움 — 그 밖에 교정 파일과 인쇄본이 다른 곳(교정)은 교정 파일 그대로. 되돌린 곳 목록은 WORK/revert.tsv.
  PDF 글자층에는 몇몇 드문 글자(찟·뿝 등)가 빠져 있어 그런 차이는 되돌리지 않음.
- 쪽: PDF 는 펼친 두 쪽이 한 장(PDF 쪽 i ≥ 2 → 인쇄 2i-2·2i-1쪽, 1쪽은 PDF 1). 교정 파일의 '@@pN' 쪽 나눔을 그대로 씀.
  쪽을 넘는 문단(교정 파일은 쪽에서 문단을 끊음)은 PDF 앞 쪽 마지막 줄이 오른쪽 끝까지 찼으면 이어 붙임(줄 끝 빈칸이 있으면 띄움) — 문단은 시작한 쪽에.
- 각주: 인쇄본은 장마다 1부터. 각주 글은 인쇄본에서 그 각주가 찍힌 쪽 끝에 [^N]:.
- 장·소제목 이름은 인쇄된 차례(12~18쪽) 꼴. 부록 표 13개는 쪽마다 PDF 에서 잘라 그림(public/uploads/DL-0055-tNN-PPP.png), 소리 글 say 는 교정 파일 표 글.
- 판권지(2쪽) 다음에 운영자가 준 '전자책 개정판 판권지' 한 면(쪽 이름 없음, 운영자 요청 2026-12-06).
"""
import sys, os, re, json, difflib, collections
from lxml import etree
import fitz

HWPX, PDFF = sys.argv[1], sys.argv[2]
BK, ED = 'DL-0055', '개정판'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0055'; os.makedirs(WORK, exist_ok=True)
HP = '{http://www.hancom.co.kr/hwpml/2011/paragraph}'

# ── 교정 파일 문단 ──
import zipfile
z = zipfile.ZipFile(HWPX)
root = etree.fromstring(z.read('Contents/section0.xml'))
def ptext(p):
    s = ''
    for run in p.findall(HP + 'run'):
        for ch in run:
            tag = ch.tag.replace(HP, '')
            if tag == 't':
                s += ch.text or ''
                for c in ch:
                    ct = c.tag.replace(HP, '')
                    if ct == 'tab': s += '\t'
                    elif ct == 'lineBreak': s += '\n'
                    elif ct in ('nbSpace', 'fwSpace'): s += ' '
                    elif ct == 'hyphen': s += '-'
                    s += c.tail or ''
    return s
DP = [ptext(p).replace('　', ' ').replace('\xa0', ' ') for p in root.findall(HP + 'p')]

# ── PDF 줄 (인쇄 쪽마다) ──
doc = fitz.open(PDFF)
def pdf_lines():
    pages = {}
    for i, p in enumerate(doc):
        W = p.rect.width
        halves = [(1, None)] if i == 0 else [(2 * i, 0), (2 * i + 1, 1)]
        for n, side in halves:
            L = []
            for b in p.get_text('dict')['blocks']:
                for l in b.get('lines', []):
                    x0, y0, x1, y1 = l['bbox']
                    if side is not None and ((side == 0) != (x0 < W / 2)): continue
                    sp = [s for s in l['spans'] if s['text']]
                    if not sp: continue
                    t = ''.join(s['text'] for s in sp)
                    sz = max((s['size'] for s in sp if s['text'].strip()), default=0)
                    off = W / 2 if side == 1 else 0
                    L.append(dict(t=t, x0=x0 - off, x1=x1 - off, y=y0, sz=round(sz, 1), f=sp[0]['font']))
            L.sort(key=lambda r: (round(r['y']), r['x0']))
            pages[n] = L
    return pages
PL = pdf_lines()
def body_lines(n): return [l for l in PL.get(n, []) if l['y'] < 570 and l['sz'] >= 9 and l['t'].strip() not in ('●', '')]
def fn_lines(n): return [l for l in PL.get(n, []) if l['y'] < 570 and l['sz'] < 9 and l['t'].strip()]
def pnorm(s): return re.sub(r'\s+', '', s.replace('ã', 'ā').replace('・', '·'))

# ── 교정 파일 → 쪽마다 단위 ──
FNSTART = re.compile(r'\[각주\s*(\d+|\*)\s*\]\s*')
units = []      # dict(pg, kind, t)
pg = None; mode = None; fn_open = False
for i, t in enumerate(DP):
    s = t.strip()
    m = re.fullmatch(r'@@p(\d+)', s)
    if m: pg = int(m.group(1)); continue
    if pg is None: continue
    if s.startswith('@@[뒷날개') or s.startswith('@@[뒤표지'): break
    if s in ('빈 면', ''): continue
    if s.startswith('[입력자 주]'):
        assert s.endswith('[입력자 주 끝]'), s; continue
    if s == '[사진]': mode = 'photo'; continue
    if s == '[사진 끝]': mode = None; continue
    if mode == 'photo': continue
    if re.match(r'\[표-\d+\]', s) and pg >= 376:
        mode = 'tbl'; units.append(dict(pg=pg, kind='tbl', t=s, i=i)); continue
    if mode == 'tbl':
        if s == '[표 끝]': mode = None; continue
        units.append(dict(pg=pg, kind='tline', t=s, i=i)); continue
    if s.startswith('@@'):
        k = {'[': 'h1', '{': 'h2', '(': 'h3'}[s[2]]
        units.append(dict(pg=pg, kind=k, t=s[3:].strip(), i=i)); continue
    if FNSTART.match(s):
        fn_open = not re.search(r'\[(각주 )?끝\]$', s)
        num = FNSTART.match(s).group(1)
        units.append(dict(pg=pg, kind='fn', num=num, t=re.sub(r'\[(각주 )?끝\]$', '', s), i=i)); continue
    if fn_open:   # 여러 문단 각주의 다음 문단
        fn_open = not re.search(r'\[(각주 )?끝\]$', s)
        units.append(dict(pg=pg, kind='fnc', t=re.sub(r'\[(각주 )?끝\]$', '', s), i=i)); continue
    units.append(dict(pg=pg, kind='p', t=t.strip('\n').strip(' '), i=i))


# ── 인쇄본대로 되돌리기 (빈칸 빼고 맞대기) ──
LAT = re.compile(r'[A-Za-zĀāĪīŪūṄṅÑñṬṭḌḍṆṇḶḷṂṃṀṁ√]')
REV = []; CHG = []
def to_norm(t, kind):
    out = []; mp = []
    j = 0
    if kind == 'fn':
        m = FNSTART.match(t)
        for ch in m.group(1): out.append(ch); mp.append(None)
        j = m.end()
    while j < len(t):
        m = re.compile(r'\[각주\s*(\d+|\*)\s*\]').match(t, j)
        if m:
            for ch in m.group(1) + ')': out.append(ch); mp.append(None)
            j = m.end(); continue
        if not t[j].isspace(): out.append(t[j]); mp.append(j)
        j += 1
    return ''.join(out), mp

def revert(group, pdfs, pgn):
    """group: 단위 목록(같은 쪽의 본문 또는 각주), pdfs: PDF 글자(빈칸 뺀)"""
    a = ''; amap = []
    for ui, u in enumerate(group):
        s, mp = to_norm(u['t'], u['kind'])
        a += s; amap += [(ui, x) for x in mp]
    sm = difflib.SequenceMatcher(None, a, pdfs, autojunk=False)
    dele = collections.defaultdict(set); repl = collections.defaultdict(dict)
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal': continue
        A, B = a[i1:i2], pdfs[j1:j2]
        nxt = a[i2:i2 + 1]
        kill = []
        if op == 'delete':
            if re.fullmatch(r'[()]+', A): kill = range(i1, i2)
            elif re.fullmatch(r'\(?[가-힣ㄱ-ㅎ·\-]+\(?', A) and (LAT.match(nxt) or (nxt == '(' and LAT.match(a[i2 + 1:i2 + 2]))): kill = range(i1, i2)
        elif op == 'replace':
            if re.fullmatch(r'[()]+', A) and not re.search(r'[가-힣A-Za-z0-9\u3400-\u9fff]', B): kill = range(i1, i2)
            elif A.replace('(', '').replace(')', '') == B: kill = [k for k in range(i1, i2) if a[k] in '()']
            elif re.fullmatch(r'\(?[가-힣ㄱ-ㅎ·\-]+\(', A) and LAT.match(nxt) and not re.search('[가-힣]', B):
                kill = range(i1, i2)
            elif A in ('(', ')') and B in ('[', ']') and ((A == '(') == (B == '[')):
                ui, x = amap[i1]
                if x is not None: repl[ui][x] = B; REV.append((pgn, A + '→' + B, a[max(0, i1 - 10):i2 + 10]))
                continue
            elif re.search(r'[()]', A) and not re.search(r'[()]', B) and LAT.match(nxt or ' '):
                kill = [k for k in range(i1, i2) if a[k] in '()']
        kill = [k for k in kill if amap[k][1] is not None]
        if kill:
            for k in kill: dele[amap[k][0]].add(amap[k][1])
            REV.append((pgn, ''.join(a[k] for k in kill), a[max(0, i1 - 10):i1] + '[' + A + '→' + B + ']' + a[i2:i2 + 10]))
    PURE = re.compile(r'[\u3400-\u9fff\uf900-\ufaff]+|[A-Za-zĀāĪīŪūṄṅÑñṬṭḌḍṆṇḶḷṂṃṀṁ][A-Za-zĀāĪīŪūṄṅÑñṬṭḌḍṆṇḶḷṂṃṀṁ0-9\- .’\',:;]*')
    for ui, u in enumerate(group):
        if ui not in dele and ui not in repl: continue
        t = u['t']; D0 = dele[ui]; R = repl[ui]
        Dh = {x for x in D0 if t[x] not in '()'}     # 지울 한글 음역 글자
        # 괄호 짝 (안쪽부터)
        st = []; pairs = []
        for x, ch in enumerate(t):
            if ch == '(': st.append(x)
            elif ch == ')' and st: pairs.append((st.pop(), x))
        pairs.sort(key=lambda p: p[1] - p[0])
        D = set(Dh)
        for i, j in pairs:
            pv = next((y for y in range(i - 1, -1, -1) if not t[y].isspace()), None)
            if pv is not None and pv in Dh:
                D |= {i, j}; continue
            if u['kind'] in ('fn', 'fnc'): continue   # 인쇄본 각주는 괄호를 둠
            if i in D0 or j in D0:
                inner = ''.join(ch for x, ch in enumerate(t[i + 1:j], i + 1) if x not in D).strip()
                inner = re.sub(r'\[각주\s*(\d+|\*)\s*\]', '', inner)
                if PURE.fullmatch(inner): D |= {i, j}
                else: REV.append((pgn, '괄호 그대로', t[max(0, i - 10):j + 2]))
        o = []
        for x, ch in enumerate(t):
            if x in D: continue
            if ch.isspace():
                pv = next((y for y in range(x - 1, -1, -1) if not t[y].isspace()), None)
                nx = next((y for y in range(x + 1, len(t)) if not t[y].isspace()), None)
                if pv is not None and nx is not None and pv in D and nx in D: continue
                if nx is not None and nx in Dh and (pv is None or t[pv] == '('): continue
            o.append(R.get(x, ch))
        nt = re.sub(r' {2,}', ' ', ''.join(o)).strip()
        if nt.count('(') != nt.count(')') and t.count('(') == t.count(')'): REV.append((pgn, '짝안맞음', nt[:80]))
        if nt != t: CHG.append((pgn, t, nt))
        u['t'] = nt

bypg = collections.defaultdict(list)
for u in units: bypg[u['pg']].append(u)
TOCPG = range(12, 19)
for n in sorted(bypg):
    if n < 6 or n >= 373: continue
    U = bypg[n]
    body = [u for u in U if u['kind'] == 'p' or (n in TOCPG)]
    pb = pnorm(''.join(l['t'] for l in body_lines(n)))
    revert([u for u in body if u['kind'] == 'p'], pb, n)
# 각주: 장마다(쪽이 어긋나도 되게) 교정 파일 각주 ↔ 인쇄본 각주 구역
chap_pages = []   # (시작 쪽, 끝 쪽)
h1pg = [u['pg'] for u in units if u['kind'] == 'h1']
starts = sorted(set([6] + [p for p in h1pg if p >= 6]))
for k, s in enumerate(starts):
    e = (starts[k + 1] - 1) if k + 1 < len(starts) else 372
    fu = [u for u in units if u['kind'] in ('fn', 'fnc') and s <= u['pg'] <= e]
    if not fu: continue
    pf = pnorm(''.join(''.join(l['t'] for l in fn_lines(n)) for n in range(s, e + 1)))
    revert(fu, pf, s)
json.dump(CHG, open(os.path.join(WORK, 'chg.json'), 'w'), ensure_ascii=False)
with open(os.path.join(WORK, 'revert.tsv'), 'w') as f:
    for r in REV: f.write('\t'.join(map(str, r)) + '\n')

# ── 인쇄된 차례(12~18쪽) → 장·소제목 이름 ──
TOC = []   # (이름, 쪽, 단계)
for u in units:
    if 12 <= u['pg'] <= 18 and u['kind'] == 'p':
        t = u['t']
        if t == '차례' or re.match(r'\[표-', t): continue
        m = re.match(r'(.+?)\s+(\d+)$', t); assert m, t
        TOC.append([m.group(1), int(m.group(2))])
# 인쇄된 차례 꼴로 되돌린 것을 다시 한 번(차례 쪽 글은 본문 맞대기에 넣었음)
def key(s): return re.sub(r'[\s()\[\]・·.]', '', s)
TOCK = {}
for t, p in TOC: TOCK.setdefault(key(t), []).append((t, p))
HFIX = {'부처님과정득각자': '부처님과정등각자', '「파랏따본생경」에나오는이야기': '「뿝파랏따본생경」에나오는이야기', '20결론': '20결론', '선인따와삼부따이야기': '선인찟따와삼부따이야기'}
NOTE = []
def toc_name(h, pgn):
    k = key(h); k = HFIX.get(k, k)
    c = TOCK.get(k)
    if not c:   # 차례에 없는 꼴 — 한자 괄호만 인쇄본처럼 뺌
        h2 = re.sub(r'\(([\u3400-\u9fff\uf900-\ufaff]+)\)', r'\1', h)
        NOTE.append(('차례에 없는 제목', pgn, h, h2)); return h2
    if key(h) != k: NOTE.append(('제목을 차례대로', pgn, h, c[0][0]))
    return min(c, key=lambda x: abs(x[1] - pgn))[0]

# ── 쪽 맺기 ──
pages = collections.OrderedDict(); chapters = []; subs = []
def add(n, s): pages.setdefault(n, []).append(s)
def full_last(n):
    L = body_lines(n)
    if not L: return None
    l = L[-1]
    thr = 385 if n % 2 == 0 else 360
    return l['x1'] >= thr, l['t'].endswith(' ')

JOINS = []; JFULL = [None]
def junction_sep(pt, t, a, b):
    """인쇄본에서 앞 문단 끝과 다음 문단 첫머리 사이 — 줄 끝 빈칸이 있으면 ' ', 없으면 ''."""
    tail = pnorm(re.sub(r'\[\^[^\]]+\]', '', pt))[-6:]
    head = pnorm(re.sub(r'\[\^[^\]]+\]', '', t))[:4]
    for n in range(a, b + 1):
        L = body_lines(n)
        for j, l in enumerate(L):
            lt = pnorm(re.sub(r'\d+\)', '', l['t']))
            if lt.endswith(tail):
                thr = 385 if n % 2 == 0 else 360
                JFULL[0] = l['x1'] >= thr
                return ' ' if l['t'].endswith(' ') else ''
            k = lt.find(tail + head)
            if k >= 0:   # 한 줄 안 — 원래 띄어쓰기
                raw = l['t']
                return ' ' if re.search(re.escape(tail[-1]) + r'\s+' + re.escape(head[0]), raw) else ''
    return None

IMAGES = []; SAY = {}
def crop(n, y0, y1, name):
    i = 0 if n == 1 else n // 2
    p = doc[i]; W = p.rect.width
    off = 0 if n % 2 == 0 else W / 2
    r = fitz.Rect(off + 40, y0 - 6, off + W / 2 - 40, y1 + 6)
    pix = p.get_pixmap(dpi=200, clip=r)
    path = f'/uploads/{name}'
    pix.save(os.path.join(REPO, 'public' + path))
    return path

# 1·2·3·5쪽
FRONT = {}
for u in units:
    if u['pg'] in (1, 2, 3): FRONT.setdefault(u['pg'], []).append(u)
# 2쪽 판권지
lines2 = [u['t'] for u in FRONT[2] if u['kind'] == 'p']
add(2, '## 판권지'); chapters.append(('판권지', 2, 0))
for t in lines2: add(2, t)
# 판권지 다음 — 전자책 개정판 판권지 (운영자 요청, 2026-12-06)
NEWCOP = ['마하시 사야도의 12연기',
          '초판 종이책 발행 2014년 2월 25일\n법문/ 마하시 사야도\n옮김/ 김한상\n펴낸곳/ 행복한 숲',
          '개정판 전자책 발행 2026년 12월 6일\n교정/ 담마삐야\n펴낸곳/ 我無말들 출판사 (“내가 없다는 가르침”)\n연락처/ 담마삐야 010-3239-5401, dhammapiya3@gmail.com',
          '* 법보시용 어플을 위한 전자책 개정판입니다.',
          '* 본 저작물은 Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International License(CC BY-NC-SA 4.0. 저작자표시-비영리-동일조건변경허락 4.0 국제)에 따라 이용할 수 있습니다. 법보시를 허락해주신 묘원 법사님께 감사드립니다.']
pages['2b'] = ['## 전자책 개정판 판권지'] + NEWCOP; chapters.append(('전자책 개정판 판권지', '2b', 0))
# 3쪽 속표지 — 인쇄본 꼴
ph3 = None
for b in doc[1].get_text('dict')['blocks']:
    if b.get('type') == 1 and b['bbox'][0] > doc[1].rect.width / 2: ph3 = b['bbox']
img3 = crop(3, ph3[1], ph3[3], 'DL-0055-p003-photo.jpg') if False else None
W1 = doc[1].rect.width
r = fitz.Rect(ph3[0] - 2, ph3[1] - 2, ph3[2] + 2, ph3[3] + 2)
doc[1].get_pixmap(dpi=200, clip=r).save(os.path.join(REPO, 'public/uploads/DL-0055-p003-photo.jpg'))
pages[3] = [':: 마하시 시리즈 ③', '![#마하시 사야도 사진](/uploads/DL-0055-p003-photo.jpg)', '^^ 마하시 사야도의 12연기十二緣起',
            ':: Paṭiccasamuppāda', ':: A Discourse by The Venerable Mahāsi Sayādaw', ':: 마하시 아가 마하 빤디따 지음',
            ':: 김한상 옮김·황영채 감수', ':: 행복한 숲']
chapters.append(('속표지', 3, 0))
IMAGES.append({'image': '/uploads/DL-0055-p003-photo.jpg', 'caption': '마하시 사야도 사진'})
# 5쪽 사진
ph5 = [b['bbox'] for b in doc[2].get_text('dict')['blocks'] if b.get('type') == 1]
assert len(ph5) == 1
doc[2].get_pixmap(dpi=200, clip=fitz.Rect(*ph5[0])).save(os.path.join(REPO, 'public/uploads/DL-0055-p005-photo.jpg'))
pages[5] = ['![#마하시 사야도 좌상 사진](/uploads/DL-0055-p005-photo.jpg)']
chapters.append(('마하시 사야도', 5, 0))
IMAGES.append({'image': '/uploads/DL-0055-p005-photo.jpg', 'caption': '마하시 사야도 좌상 사진'})

# 본문 6~372쪽
fns = collections.defaultdict(list)   # 쪽 → 각주 글
chapno = 0; curfn = None
last = None   # (쪽, pages 안 자리) 앞 문단
toc_rows = []
FNPAGE = {}   # (장 시작 쪽, 번호) → 인쇄 쪽
ch_start = 6
for n in range(6, 373):
    for l in fn_lines(n):
        m = re.match(r'(\d+)\s', l['t'] + ' ')
        if m and l['f'].startswith('Univers'):
            s = max(x for x in starts if x <= n)
            FNPAGE.setdefault((s, m.group(1)), n)
def fn_ref(t):
    return re.sub(r'\[각주\s*(\d+|\*)\s*\]', lambda m: f'[^{m.group(1)}]', t)

prev_pg = None; REFPG = {}; DEFS = set()
def refs(t, page):
    for m in re.finditer(r'\[\^(\d+|\*)\]', t): REFPG[(chapno, m.group(1))] = page
for u in units:
    n = u['pg']
    if n < 6 or n >= 373: continue
    k = u['kind']
    if 12 <= n <= 18:
        if k == 'h1':
            add(12, '## 차례'); chapters.append(('차례', 12, 0)); continue
        t = u['t']
        if t == '차례': continue
        if re.match(r'\[표-', t):
            toc_rows.append('-- ' + re.sub(r'^\[표-(\d+)\]', r'<표-\1>', t)); continue
        m = re.match(r'(.+?)\s+(\d+)$', t)
        ttl, p = m.group(1), m.group(2)
        lvl = '' if re.match(r'(\d+\. |마하시 사야도의 생애|후기|부록)', ttl) else ('-- ' if ttl in ('연기의 분류표', '도표') else '- ')
        if ttl in ('연기의 분류표', '도표'): lvl = '- '
        toc_rows.append(f'{lvl}{ttl} | {p}'); continue
    if toc_rows:
        # 인쇄본 차례에 빠진 <표-12> 업의 개요 (본문 390쪽) — 넣고 마지막 표를 <표-13>으로 (운영자 요청 2026-12-06)
        if '-- <표-12> 4가지 색계선과 5가지 색계선' in toc_rows:
            i = toc_rows.index('-- <표-12> 4가지 색계선과 5가지 색계선')
            toc_rows[i:i + 1] = ['-- <표-12> 업의 개요', '-- <표-13> 4가지 색계선과 5가지 색계선']
        add(12, '%% ' + '\n'.join(toc_rows)); toc_rows = []
    if k == 'h1':
        chapno += 1
        name = toc_name(u['t'], n)
        add(n, '## ' + name); chapters.append((name, n, len(pages[n]) - 1)); last = None; continue
    if k in ('h2', 'h3'):
        name = toc_name(u['t'], n)
        add(n, '## ' + name); subs.append((name, n)); last = None; continue
    if k in ('fn', 'fnc'):
        t = u['t']
        if k == 'fn':
            num = u['num']; fpg = REFPG.get((chapno, num))
            if fpg is None: NOTE.append(('본문 번호가 없는 각주', n, num)); fpg = n
            DEFS.add((chapno, num))
            body = FNSTART.sub('', t, 1)
            fns[fpg].append(f'[^{num}]: ' + fn_ref(body)); curfn = fpg
        else:
            fns[curfn][-1] += '\n' + fn_ref(t)
        continue
    if k == 'p':
        t = fn_ref(u['t'])
        if last:
            pt = re.sub(r'(\[\^[^\]]+\])+$', '', pages[last[0]][last[1]]).rstrip()
            open_end = not re.search(r'[.?!”’"」』)\]…:;]$', pt)
            fl = full_last(last[0]) if (last[0] != n and prev_pg == last[0] and n == last[0] + 1) else None
            JFULL[0] = None
            sep = junction_sep(pt, t, last[0], n) if (open_end or (fl and fl[0])) else None
            if last[0] == n and not JFULL[0]: open_end = False; fl = None   # 같은 쪽: 인쇄본 줄이 끝까지 찼을 때만
            if open_end or (fl and fl[0]):
                if sep is None: sep = ' ' if (fl and fl[1]) else ''
                JOINS.append((last[0], n, pt[-12:], sep, t[:12]))
                pages[last[0]][last[1]] += sep + t; refs(t, last[0])
                prev_pg = n; continue
        add(n, t); refs(t, n); last = (n, len(pages[n]) - 1); prev_pg = n; continue
    if k in ('tbl', 'tline'): continue
    raise SystemExit(f'모르는 단위 {u}')
for x in set(REFPG) - DEFS:
    if x[1] != '*': NOTE.append(('풀이가 없는 각주 번호', x))
for p, L in fns.items():
    for s in L: add(p, s)

# 부록 373~391쪽
add(373, '## 부록'); chapters.append(('부록', 373, 0))
grp = None
for u in units:
    n = u['pg']
    if not (373 <= n <= 375): continue
    if u['kind'] == 'h1': continue
    if u['kind'] == 'h2': add(n, '## ' + toc_name(u['t'], n)); subs.append((toc_name(u['t'], n), n)); continue
    t = u['t']
    if re.match(r'\(\d+\)', t): add(n, t); grp = n; continue
    pages[grp][-1] += '\n' + t
# 도표 — 표마다 쪽 그림
TBL = [  # (쪽, 표 번호, 제목, 이어짐)
    (376, 1, '89가지 마음/121가지 마음', 0), (377, 1, '89가지 마음/121가지 마음', 1),
    (378, 2, '52가지 마음의 작용', 0), (379, 2, '52가지 마음의 작용', 1),
    (380, 3, '욕계의 선한 마음', 0), (380, 4, '불선한 마음', 0),
    (381, 5, '89가지 마음과 선·불선·무기', 0), (381, 6, '89가지 마음의 세계', 0),
    (382, 7, '물질의 개요', 0), (383, 7, '물질의 개요', 1),
    (384, 8, '오문전향의 인식 과정의 등급', 0), (385, 8, '오문전향의 인식 과정의 등급', 1),
    (386, 9, '눈의 문[眼門]에서의 인식 과정', 0), (387, 10, '의문 인식 과정의 제한된 속행 과정', 0),
    (388, 11, '24가지 조건', 0), (389, 11, '24가지 조건', 1),
    (390, 12, '업의 개요', 0), (391, 13, '4가지 색계선과 5가지 색계선', 0)]
# 교정 파일 표 글 → 쪽·표마다 (교정 파일 표 번호는 12 = 인쇄본 13)
tsay = collections.defaultdict(list); cur = None
for u in units:
    if u['kind'] == 'tbl':
        m = re.match(r'\[표-(\d+)\]\s*(.*)', u['t']); no = int(m.group(1)); no = 13 if no == 12 else no
        cur = no; tsay[(u['pg'], cur)].append(f'표 {no}, ' + re.sub(r'\[각주\*\]', '', m.group(2)).strip()); continue
    if u['kind'] == 'tline':
        tsay[(u['pg'], cur)].append(re.sub(r'^\[각주\*\]\s*', '각주, ', u['t']))
for n, no, ttl, cont in TBL:
    L = [l for l in PL[n] if l['y'] < 570]
    tl = [l for l in L if re.match(r'\s*<표-(\d+)>', l['t'])]
    if cont: y0 = min(l['y'] for l in L)
    else: y0 = [l['y'] for l in tl if re.match(rf'\s*<표-{no}>', l['t'])][0]
    nxt = [l['y'] for l in tl if l['y'] > y0 + 5]
    y1 = (min(nxt) - 12) if nxt else max(l['y'] + 12 for l in L)
    if not cont and no == 1: y0 -= 0
    name = f'DL-0055-t{no:02d}-{n}.png'
    path = crop(n, y0, y1, name)
    cap = f'<표-{no}> {ttl}' + (' (이어짐)' if cont else '')
    if no == 1 and not cont:
        add(376, '## ' + toc_name('도표', 376)); subs.append(('도표', 376))
    add(n, f'![#{cap}]({path})')
    IMAGES.append({'image': path, 'caption': cap})
    sy = tsay.get((n, no))
    if no == 12:   # 교정 파일에 없는 표 — 인쇄본 글 그대로
        sy = ['표 12, 업의 개요', '1. 기능에 따라', '(1) 생산업(janaka-kamma)', '(2) 돕는 업(upatthambhaka-kamma)', '(3) 방해업(upapīḷka-kamma)', '(4) 파괴업(upaghātaka-kamma)',
              '2. 성숙하는 순서에 따라', '(1) 무거운 업(garuka-kamma)', '(2) 임종 시에 지은 업(āsanna-kamma)', '(3) 습관적인 업(āciṇṇa-kamma)', '(4) 이미 지은 업(kaṭattā-kamma)',
              '3. 성숙하는 시간에 따라', '(1) 금생에 받는 업(diṭṭhadhammavedanīya-kamma)', '(2) 다음 생에 받는 업(upapajjavedanīya-kamma)', '(3) [세 번째 생부터] 끊임없이 받는 업(aparāpariyavedanīya-kamma)', '(4) 효력이 없는 업(ahosikamma-kamma)',
              '4. 성숙하는 장소에 따라', '(1) 불선업(akusala-kamma)', '(2) 욕계 선업(kāmāvacara-kusala-kamma)', '(3) 색계 선업(rūpāvacara-kusala-kamma)', '(4) 무색계 선업(arūpāvacara-kusala-kamma)']
    if sy: SAY[path] = '\n'.join(sy)
    else: NOTE.append(('표 소리 글 없음', n, no))

# ── 인쇄본 쪽에 맞추기 (운영자 요청 2026-12-06: 내용은 그대로, 쪽 표시와 각주 자리만) ──
# 쪽을 넘는 문단은 인쇄본 쪽 경계에서 나눔(낱말 가운데면 그 조각은 앞 쪽에), 각주 풀이는 본문 번호가 인쇄된 쪽 끝에.
FNMOVE = []
def repaginate():
    import difflib
    # 인쇄본 본문 글 흐름 (6~372쪽)
    stream = []; pgof = []
    for n in range(6, 373):
        for l in body_lines(n):
            for ch in pnorm(re.sub(r'(?<=[^\s(])\d+\)', '', l['t'])):
                stream.append(ch); pgof.append(n)
    S = ''.join(stream)
    def keyed(par):   # 비교 글자와 원래 자리
        out = []; i = 0
        if re.match(r'(>>|::|\+\+|\^\^) ', par): i = 3
        if par.startswith('## '): i = 3
        while i < len(par):
            m = re.match(r'\[\^[^\]]+\]|\*\*|°°', par[i:])
            if m: i += m.end(); continue
            c = par[i]
            if not c.isspace(): out.append((c.replace('ã', 'ā').replace('・', '·'), i))
            i += 1
        return out
    seq = []; fnd = []; ch = 0
    chapnames = {c[0] for c in chapters}
    for n in sorted(pages, key=pkey):
        for x in pages[n]:
            if x.startswith('## ') and x[3:] in chapnames: ch += 1
            if re.match(r'\[\^[^\]]+\]: ', x): fnd.append((ch, x)); continue
            seq.append([n, x, ch])
    cur = 0; newseq = []; moved = 0; split = 0
    for n, x, ch in seq:
        if not (isinstance(n, int) and 6 <= n <= 372) or x.startswith(('%%', '![', '-- ')):
            newseq.append([n, x, ch]); continue
        K = keyed(x); kt = ''.join(c for c, _ in K)
        if len(kt) < 2: newseq.append([n, x, ch]); continue
        pos = -1
        for a in (0, 8, 20):
            q = kt[a:a + 10]
            if len(q) < 4: break
            j = S.find(q, cur, cur + 4000)
            if j >= 0: pos = j - a; break
        if pos < 0: newseq.append([n, x, ch]); NOTE.append(('쪽 맞춤 못 찾음', n, x[:30])); continue
        W = S[pos:pos + len(kt) + 300]
        sm = difflib.SequenceMatcher(None, kt, W, autojunk=False)
        mp = {}
        for a, b, size in sm.get_matching_blocks():
            for k in range(size): mp[a + k] = pos + b + k
        ks = sorted(mp)
        if not ks: newseq.append([n, x, ch]); continue
        cur = mp[ks[-1]] + 1
        p0 = pgof[mp[ks[0]]]
        cuts = []   # (원래 글 자리, 새 쪽)
        last = p0
        for k in ks:
            pg = pgof[mp[k]]
            if pg != last:
                cuts.append((K[k][1], pg)); last = pg
        if p0 != n: moved += 1
        if not cuts: newseq.append([p0, x, ch]); continue
        pieces = []; start = 0; pg = p0
        for ri, npg in cuts:
            # 낱말 가운데면 다음 빈칸까지 앞 쪽에
            j = ri
            if j > 0 and not x[j - 1].isspace():
                m = re.search(r'\s', x[j:])
                j = j + m.start() if m else len(x)
            pieces.append((pg, x[start:j])); start = j; pg = npg
        pieces.append((pg, x[start:]))
        pre = re.match(r'(>>|::|\+\+) ', x)
        for k2, (pg, t) in enumerate(pieces):
            t = t.strip()
            if not t: continue
            if k2 > 0 and pre and not t.startswith(pre.group(0)): t = pre.group(0) + t
            newseq.append([pg, t, ch])
        split += len(cuts)
    # 쪽 차례가 거꾸로 가지 않게
    for i in range(1, len(newseq)):
        a, b = newseq[i - 1][0], newseq[i][0]
        if isinstance(a, int) and isinstance(b, int) and b < a: newseq[i][0] = a
    FNTXT = {k: pnorm(''.join(l['t'] for l in fn_lines(k))) for k in range(6, 373)}
    pages.clear()
    refpg = {}
    for n, x, ch in newseq:
        pages.setdefault(n, []).append(x)
        for m in re.finditer(r'\[\^([^\]]+)\](?!:)', x):
            refpg.setdefault((ch, m.group(1)), n)
    for ch, x in fnd:
        num = re.match(r'\[\^([^\]]+)\]', x).group(1)
        n = refpg.get((ch, num))
        if n is None: NOTE.append(('각주 자리 못 찾음', ch, num)); n = max(k for k in pages if isinstance(k, int))
        # 인쇄본에서 각주 글이 실제로 찍힌 쪽 (번호가 쪽 끝이면 각주는 다음 쪽에 찍히기도 함)
        kt = pnorm(re.sub(r'\[\^[^\]]+\]:?|\*\*|°°', '', x))
        got = None
        for a in (0, 6, 14, 24, 40):
            q = kt[a:a + 8]
            if len(q) < 6: break
            for c in [n, n + 1, n + 2, n - 1]:
                if isinstance(c, int) and q in FNTXT.get(c, ''): got = c; break
            if got: break
        if got and got != n: FNMOVE.append((num, n, got)); n = got
        elif not got:   # 글이 바뀐 각주: 인쇄본 각주 번호 줄로
            has = lambda c: any(l['t'].strip() == num for l in fn_lines(c))
            if not has(n) and has(n + 1): FNMOVE.append((num, n, n + 1)); n = n + 1
            elif not has(n): NOTE.append(('인쇄본 각주 쪽 못 찾음', ch, num, n))
        pages.setdefault(n, []).append(x)
    # 각주는 그 쪽 끝으로 (본문 뒤)
    for n in pages:
        L = pages[n]; pages[n] = [x for x in L if not re.match(r'\[\^[^\]]+\]: ', x)] + [x for x in L if re.match(r'\[\^[^\]]+\]: ', x)]
    # 장·소제목 쪽 다시
    def findpg(t, n0):   # 같은 이름 제목(요약·간단한 요약)이 여럿이면 원래 쪽에 가장 가까운 것
        c = [n for n in pages if '## ' + t in pages[n]]
        return min(c, key=lambda n: abs(pkey(n) - pkey(n0))) if c else None
    chapters[:] = [(nm, findpg(nm, n0) or n0, 0) for nm, n0, _ in chapters]
    subs[:] = [(nm, findpg(nm, n0) or n0) for nm, n0 in subs]
    REV.append(('쪽 맞춤', f'옮김 {moved} 나눔 {split}', ''))
    print('쪽 맞춤: 문단 쪽 옮김', moved, '· 쪽 경계에서 나눔', split, '· 각주를 다음 쪽으로', len(FNMOVE))

def pkey(k): return (2.5 if k == '2b' else k)
repaginate()
# 후기 370쪽 — 위 본문 루프에서 h1 로 들어감. 쪽 차례로 늘어놓기
def pkey(k): return (2.5 if k == '2b' else k)
order = sorted(pages, key=pkey)
idx = {k: j for j, k in enumerate(order)}
toc = []
for name, n, at in sorted(chapters, key=lambda c: (pkey(c[1]), c[2])):
    toc.append(dict(title=name, page=idx[n] + 1, sub=False))
for name, n in subs:
    toc.append(dict(title=name, page=idx[n] + 1, sub=True, at=name))
for n, no, ttl, cont in TBL:   # 부록 표 — 책 소개·읽기 목차에도 (운영자 요청 2026-12-06)
    if not cont: toc.append(dict(title=f'<표-{no}> {ttl}', page=idx[n] + 1, sub=True, at=f'![#<표-{no}>', fig=True, tbl=no))
toc.sort(key=lambda t: (t['page'], 0 if not t['sub'] else 1, t.get('tbl', 0)))
for t in toc: t.pop('tbl', None)
# 교정 파일이 새로 쓴 글에 남은 '한글 음역(로마자)' 겹괄호 — 인쇄본 꼴로
RM = 'A-Za-zĀāĪīŪūṄṅÑñṬṭḌḍṆṇḶḷṂṃṀṁ'
NEST = re.compile(r'\(((?:[^()]*?, )?)[가-힣·\- ]+\(([' + RM + r'][' + RM + r'\- .]*)\)\)')
def nest(par):
    fn = par.startswith('[^')
    def r(m):
        pre = m.group(1)
        if pre or fn: return f'({pre}{m.group(2)})'
        return m.group(2)
    nt = NEST.sub(r, par)
    if nt != par: REV.append(('후처리', '겹괄호', nt[:80]))
    return nt
FIX = [('「빠띠까 숫따(Pāṭika sutta))」', '「빠띠까 숫따(Pāṭika sutta)」'),
       ('운명론(niyata-vāda이란', '운명론(niyata-vāda)이란'),
       ('경(아빤나까 숫따Apaṇṇaka sutta, 無戱論經)」', '경(Apaṇṇaka sutta, 無戱論經)」'),
       ('「분별론(分別論, Vibhaṅga))」', '「분별론(分別論, Vibhaṅga)」'),
       ('생기는 법paccaya-upanna-dhamma’', '생기는 법(paccaya-upanna-dhamma)’'),
       ('① 여여하게tathā 오셨다āgata', '① 여여하게(tathā) 오셨다(āgata)'),
       ('③ 육입(살라야따나(六入, saḷāyatana)', '③ 육입(六入, saḷāyatana)'),
       ('(산따나누사야santānānusaya)', '(santānānusaya)')]
def verses(L):   # 인쇄본에서 줄마다 끊은 짧은 게송 “…” — 한 문단 안 줄 바꿈으로
    out = []; i = 0
    while i < len(L):
        x = L[i]
        if x.startswith('“') and '”' not in x and len(x) < 45:
            j = i
            while j + 1 < len(L) and len(L[j + 1]) < 45 and not L[j].endswith('”'): j += 1
            if L[j].endswith('”') and j > i:
                out.append('\n'.join(L[i:j + 1])); i = j + 1; continue
        out.append(x); i += 1
    return out
for n in order:
    pages[n] = verses([nest(x) for x in pages[n]])
    pages[n] = ['>> ' + x if x.startswith('― 1982년') else x for x in pages[n]]
    for a, b2 in FIX:
        pages[n] = [x.replace(a, b2) for x in pages[n]]
body = ''
for n in order:
    lab = f'{n}쪽' if isinstance(n, int) and n >= 6 else ''
    body += f'=== {lab} ===\n\n' + '\n\n'.join(pages[n]) + '\n\n'
body = body.rstrip() + '\n'
# 운영자가 정한 교정 (2026-12-06) — 교정 파일·인쇄본의 오자
OPFIX = [('짝꾸빨라', '짝쿠빨라'), ('Ashin sīāandā', 'Ashin Sīlānanda'), ('Buddha-sāana', 'Buddha-sāsana'),
         ('⑮ 음식의 조건(食緣]', '⑮ 음식의 조건[食緣]'), ('정등각하셨다 ⑤) 사실대로', '정등각하셨다 ⑤ 사실대로'),
         # 2026-12-06 교정 1회차 (운영자 결정) — 로마자 오자
         ('mano-viññaṇa', 'mano-viññāṇa'), ('vinñāṇa', 'viññāṇa'), ('paññātti', 'paññatti'), ('Tittira Jākata', 'Tittira Jātaka'),
         ('paṭismbhidā', 'paṭisambhidā'), ('yamaka-paṭihāriya', 'yamaka-pāṭihāriya'), ('suddhāvasā', 'suddhāvāsā'),
         ('ekayāno maggo', 'ekāyano maggo'), ('Mahā-nagā', 'Mahā-nāga'), ('panca-sīla', 'pañca-sīla'), ('Mahā-ṭikā', 'Mahā-ṭīkā'),
         ('Agga-Mahā-pandita', 'Agga-Mahā-paṇḍita'), ('majjhima-patipadā', 'majjhima-paṭipadā'), ('Ti-Pitaka', 'Ti-Piṭaka'),
         ('citta-niyama', 'citta-niyāma'), ('(arammaṇānusaya', '(ārammaṇānusaya'), ('kaṭatta-kamma', 'kaṭattā-kamma'),
         ('Puṇṇā', 'Puṇṇa'), ('Pasenadī', 'Pasenadi'), ('Ledī', 'Ledi'), ('kāmā-āsava', 'kāma-āsava'),
         ('Anāgatavaṁsa', 'Anāgatavaṃsa'), ('U sobhaṇa', 'U Sobhana'), ('마하 까삿빠Maha Kasappa', '마하 깟사빠Mahā Kassapa'),
         # 오자·띄어쓰기·같은 꼴로
         ('삼심삼천', '삼십삼천'), ('위빠사나수행', '위빳사나 수행'), ('인식 과정', '인식과정'), ('정신 활동', '정신활동'),
         ('두세번', '두세 번'), ('다섯가지', '다섯 가지'), ('살아있는', '살아 있는'), ('따로 따로', '따로따로'),
         # 조사·글
         ('사사나(sāsana)은', '사사나(sāsana)는'), ('집착을 뜻하는(upādāna)가', '집착을 뜻하는 우빠다나(upādāna)가'),
         # 문장부호
         ('미세합니다.대신에', '미세합니다. 대신에'), ('알 수 있습니다.정신', '알 수 있습니다. 정신'),
         ('“유일한 길ekāyano maggo[^2]입니다', '“유일한 길ekāyano maggo”[^2]입니다'),
         ('(vikāra) :', '(vikāra):'), ('(lakkhaṇa) :', '(lakkhaṇa):'), ('(nibbāna) :', '(nibbāna):'), ('(paññatti) :', '(paññatti):'),
         # 한글 음역 (규칙과 다른 꼴)
         ('띠락까나', '띨락카나'), ('숩바붓다', '숩빠붓다'), ('위빠시', '위빳시'), ('아소카', '아소까'), ('빱빳자', '빱밧자'),
         ('마하까사빠', '마하깟사빠'), ('삼마빠다나', '삼맙빠다나'), ('맛찌마니까야', '맛지마니까야'), ('푸루사', '뿌루사'),
         ('아나따삔디까', '아나타삔디까'), ('따다라마나', '따다람마나'), ('코나가마나', '꼬나가마나'), ('③ 사부 붓다', '③ 웻사부 붓다'),
         ('사냥꾸마라', '사낭꾸마라'), ('까무빠다(', '까무빠다나('), ('싸사나 에익타', '사사나 에익타'), ('싼띠라나', '산띠라나'),
         ('로마함싸', '로마함사'), ('삭까야뿟띠야', '사꺄뿟띠야'),
         ('Sayādaw', 'Sayadaw'), ('Manual of Vipassana Meditation', 'Manual of Vipassanā Meditation'),
         ('kusala-cittā)', 'kusala-citta)'),
         # 2026-12-06 교정 2회차 (운영자 결정)
         ('patipadā', 'paṭipadā'), ('왕이다. 마야(Mahā-māyā) 부인', '왕이다. 마하마야(Mahā-māyā) 부인'),
         ('(Sakkya-puttiya)는 ‘사끼야의', '(Sakyaputtiya)는 ‘사꺄의'), ('③자극', '③ 자극'), ('위빠사나', '위빳사나'),
         # 2026-12-06 교정 2회차 쪽마다 읽기 '가' 114곳 (운영자 결정)
         ('서쪽으로 7마일 가량 떨어진', '서쪽으로 7마일가량 떨어진'),
         ('6차 결집Chaṭṭha Sanghāyāna', '6차 결집Chaṭṭha Saṅgāyana'),
         ('자기 수행을 게을리 하지 않았기', '자기 수행을 게을리하지 않았기'),
         ('89가지 마음과 선・불선・무기', '89가지 마음과 선·불선·무기'),
         ('⑥ 인욕 (忍辱, khanti)', '⑥ 인욕(忍辱, khanti)'),
         ('참으로 암울하고 소름끼치는 일입니다', '참으로 암울하고 소름 끼치는 일입니다'),
         ('모든 현상에 대한 무상. 고. 무아를', '모든 현상에 대한 무상·고·무아를'),
         ('① 감각적 욕망(kāmāchanda)', '① 감각적 욕망(kāmacchanda)'),
         ('마얀마에서는 범부를', '미얀마에서는 범부를'),
         ('시골 사람들은 행복해 할 뿐만 아니라', '시골 사람들은 행복해할 뿐만 아니라'),
         ('방편설(方便說) 또는 대기설법(大機說法)이라 한다', '방편설(方便說) 또는 대기설법(對機說法)이라 한다'),
         ('계발되면서 한 순간[心刹那]에 성자의', '계발되면서 한순간[心刹那]에 성자의'),
         ('불이 붙는 것은 한 순간인 것과', '불이 붙는 것은 한순간인 것과'),
         ('근본도根本道에 초점을 맞춰야합니다', '근본도根本道에 초점을 맞춰야 합니다'),
         ('그 목표를 이를 수 있는 삶을', '그 목표를 이룰 수 있는 삶을'),
         ('꼴리따(Kolita)라고 불렀는데', '꼴리따(Kolita)라고 불렸는데'),
         ('몸을 다시 추스린 목갈라나', '몸을 다시 추스른 목갈라나'),
         ('『앗타살리니Aṭṭhasālini』', '『앗타살리니Aṭṭhasālinī』'),
         ('신의 목적을 달성하기 위해', '자신의 목적을 달성하기 위해'),
         ('부처님을 찾아 뵙고', '부처님을 찾아뵙고'),
         ('깊은 잠속이나', '깊은 잠 속이나'),
         ('악처에 태어나 고통 받는 것을', '악처에 태어나 고통받는 것을'),
         ('낡은 전구를 새 것으로', '낡은 전구를 새것으로'),
         ('한 순간에도 수없이', '한순간에도 수없이'),
         ('그것의 주요 원인은재생연결식과 마찬가지로', '그것의 주요 원인은 재생연결식과 마찬가지로'),
         ('항상 무리지어 생멸하는데', '항상 무리 지어 생멸하는데'),
         ('⑤빠사카(pasākhā)는', '⑤ 빠사카(pasākhā)는'),
         ('간답바(Gandabba)', '간답바(Gandhabba)'),
         ('자궁에 수태될수도 없고', '자궁에 수태될 수도 없고'),
         ('④혀의 감성, 맛인 대상', '④ 혀의 감성, 맛인 대상'),
         ('종류에 따라서는 ①불선심(akusala-citta)', '종류에 따라서는 ① 불선심(akusala-citta)'),
         ('망고가 익었다고 결론내리는 것은', '망고가 익었다고 결론 내리는 것은'),
         ('Mahāpadana sutta', 'Mahāpadāna Sutta'),
         ('(paccaya-upanna-dhamma)', '(paccayuppanna-dhamma)'),
         ('⑪ 뒤에 생긴 조건[後]', '⑪ 뒤에 생긴 조건[後生緣]'),
         ('㉓ 떠나 가버린 조건[離去緣]', '㉓ 떠나가 버린 조건[離去緣]'),
         ('위빳시(Vipassi)는 과거 7불', '위빳시(Vipassī)는 과거 7불'),
         ('부모자식과 헤어지고', '부모 자식과 헤어지고'),
         ('빠딸리뿌뜨라로 불려져', '빠딸리뿌뜨라로 불려'),
         ('집 밖으로 내다놓았습니다', '집 밖으로 내다 놓았습니다'),
         ('다른 ‘마음의 작용’이 함께 할 경우에만', '다른 ‘마음의 작용’이 함께할 경우에만'),
         ('의문(意門, manodvāra)라고 부릅니다', '의문(意門, manodvāra)이라고 부릅니다'),
         ('접촉, 의도이라는 세 가지', '접촉, 의도라는 세 가지'),
         ('가는 것을 꺼려하신다면', '가는 것을 꺼리신다면'),
         ('다시 한 번 부처님을 초청했고', '다시 한번 부처님을 초청했고'),
         ('위빠나사의 지혜가 완전히', '위빳사나의 지혜가 완전히'),
         ('운둔자인 선인仙人으로서', '은둔자인 선인仙人으로서'),
         ('이렇게 부연설명하고 있습니다', '이렇게 부연 설명하고 있습니다'),
         ('여덟 번째, 많은 의심을', '여덟째, 많은 의심을'),
         ('아직 싹은 트지는 않았지만', '아직 싹은 트지 않았지만'),
         ('마음[心]으로 번역되짓는 찟따', '마음[心]으로 번역되는 찟따'),
         ('‘만지는 것‘이며', '‘만지는 것’이며'),
         ('함유하고 있는데 그 중에서 땅의', '함유하고 있는데 그중에서 땅의'),
         ('바다 속의 물고기와 거북이', '바닷속의 물고기와 거북이'),
         ('사물의 냄새, 맛 형상에서는', '사물의 냄새, 맛, 형상에서는'),
         ('화상을입는 경우가', '화상을 입는 경우가'),
         ('분명하게 알게될 것입니다', '분명하게 알게 될 것입니다'),
         ('중간 중간에 이 잠재의식이', '중간중간에 이 잠재의식이'),
         ('「빳타나(Paṭṭhāna,發趣論)」', '「빳타나(Paṭṭhāna, 發趣論)」'),
         ('③「계론(界論, Dhātukathā)」', '③ 「계론(界論, Dhātukathā)」'),
         ('소식을 듣고 비통해 했는데', '소식을 듣고 비통해했는데'),
         ('불선행[慾有, 업의 생성]', '불선행[業有, 업의 생성]'),
         ('업의 생성은특정한 조건하에서', '업의 생성은 특정한 조건하에서'),
         ('주지 그님은 앵무새에게', '주지 스님은 앵무새에게'),
         ('인적 없는 숲 속에서', '인적 없는 숲속에서'),
         ('영상이 언제가 그를', '영상이 언젠가 그를'),
         ('이 업의굴레는 식', '이 업의 굴레는 식'),
         ('등 일곱가지가 두드러진다', '등 일곱 가지가 두드러진다'),
         ('사냥꾼은 암 공작을 미끼로', '사냥꾼은 암공작을 미끼로'),
         ('남성과 여성은 상호간에 외모뿐만', '남성과 여성은 상호 간에 외모뿐만'),
         ('노래와 음악으로 나타냅니다.', '노래와 음악으로 나타납니다.'),
         ('또 다른 종류으로 집착은', '또 다른 종류의 집착은'),
         ('불과 100년전까지만', '불과 100년 전까지만'),
         ('다른 동물들의 습관을 따라하는', '다른 동물들의 습관을 따라 하는'),
         ('꼬라캇띠야korakhattiya라는', '꼬라캇띠야Korakhattiya라는'),
         ('니간타(Nigantha)와 같은', '니간타(Nigaṇṭha)와 같은'),
         ('(감각적 욕망에 대한 집착과 사견 대한 집착)', '(감각적 욕망에 대한 집착과 사견에 대한 집착)'),
         ('벽지불이탁발을 나왔습니다', '벽지불이 탁발을 나왔습니다'),
         ('밧디야Baddiya 시에서', '밧디야Bhaddiya 시에서'),
         ('스스로 단속을 게을리 하면', '스스로 단속을 게을리하면'),
         ('주석서 등 에서는 주로', '주석서 등에서는 주로'),
         ('부처님의 헌신적인 제자인 마다가국 빔비사라 왕', '부처님의 헌신적인 제자인 마가다국 빔비사라 왕'),
         ('부처님보다 다섯살이 위였다고', '부처님보다 다섯 살이 위였다고'),
         ('아지따삿뚜의 왕비가 아들을 낳았습니다', '아자따삿뚜의 왕비가 아들을 낳았습니다'),
         ('그래서 아지따삿뚜는 의사 지와까', '그래서 아자따삿뚜는 의사 지와까'),
         ('아지따삿뚜는 부처님에게 성스러운 생활을', '아자따삿뚜는 부처님에게 성스러운 생활을'),
         ('우다야밧다Udayabaddha가', '우다야밧다Udayabhadda가'),
         ('밟으려 할까봐 두려웠을', '밟으려 할까 봐 두려웠을'),
         ('주석서에 나와있듯이', '주석서에 나와 있듯이'),
         ('①부처님을 계속해서 생각함', '① 부처님을 계속해서 생각함'),
         ('천안天眼은 얻었으나 천이天眼를 얻지', '천안天眼은 얻었으나 천이天耳를 얻지'),
         ('번뇌를 멀리 하고', '번뇌를 멀리하고'),
         ('천녀들의 갑작스런 죽음', '천녀들의 갑작스러운 죽음'),
         ('「따삼부따 본생경Cittasambhūta Jātaka」', '「찟따삼부따 본생경Cittasambhūta Jātaka」'),
         ('입을 데인 삼부따가', '입을 덴 삼부따가'),
         ('바이사(vaiśa)', '바이사(vaiśya)'),
         ('좀 더 낳은 영적 진보', '좀 더 나은 영적 진보'),
         ('좋지 않는 징조', '좋지 않은 징조'),
         ('그 덕성이 무언인지를 묻자', '그 덕성이 무엇인지를 묻자'),
         ('부처님의 법문을 들고 사성제에', '부처님의 법문을 듣고 사성제에'),
         ('‘메세지, 전갈’', '‘메시지, 전갈’'),
         ('『빳타나(拔取論)』', '『빳타나(發趣論)』'),
         ('그 중에서 무명, 갈애, 집착을', '그중에서 무명, 갈애, 집착을'),
         ('불선했는가에 달려있습니다', '불선했는가에 달려 있습니다'),
         ('빠리자나띠(parijānāti)’는', '빠리자나띠(parijānāti)는'),
         ('남음(upādi)이 있느냐 없느냐 따라 두 가지로', '남음(upādi)이 있느냐 없느냐에 따라 두 가지로'),
         ('얻기 위한 세가지 단계를', '얻기 위한 세 가지 단계를'),
         ('윤회의 바퀴살을 부셔버리셨습니다', '윤회의 바큇살을 부숴버리셨습니다'),
         ('아라한이 되어식무변처천識無邊處天이나', '아라한이 되어 식무변처천識無邊處天이나'),
         ('(Mahāsihanāda Sutta)', '(Mahāsīhanāda Sutta)'),
         ('각기 다른 도덕적・정신적 수준', '각기 다른 도덕적·정신적 수준'),
         ('궁극적 실재pramattha는', '궁극적 실재paramattha는'),
         ('형성되지 않고 조건지워지지 않은 성품', '형성되지 않고 조건 지어지지 않은 성품'),
         ('(設一切有部)', '(說一切有部)'),
         # 2026-12-06 교정 2회차 쪽마다 읽기 '나' 정한 곳 (운영자 결정)
         ('위찟따사라비왐사Vicittasārābhivamsa 스님', '위찟따사라비왐사Vicittasārābhivaṃsa 스님'),  # 나-2
         ('위찟따사라비왐사(Vicittasārābhivamsa)는', '위찟따사라비왐사(Vicittasārābhivaṃsa)는'),  # 나-3
         ('누구도 피해갈 수 없습니다', '누구도 피해 갈 수 없습니다'),  # 나-5
         ('그리고 식의 상호 관계에 대해서만', '그리고 식의 상호관계에 대해서만'),  # 나-6
         ('알아차림, 마음 챙김, 주시 등으로', '알아차림, 마음챙김, 주시 등으로'),  # 나-9
         ('비구(比丘, Bhikkhu)는', '비구(比丘, bhikkhu)는'),  # 나-10
         ('소멸[涅槃]을 실현하기(sacchikiriya)', '소멸[涅槃]을 실현하기(sacchikiriyā)'),  # 나-14
         ('자신이 속한 집단의 의례의식만 옳다고', '자신이 속한 집단의 의례 의식만 옳다고'),  # 나-16
         ('다르마무드라(dharma-mudra)', '다르마무드라(dharma-mudrā)'),  # 나-17
         ('② 지혜의 있고, 없음 ③ 자극의 있고 없음', '② 지혜의 있고 없음 ③ 자극의 있고 없음'),  # 나-18
         ('여신도 위사카Visākha[^16]는', '여신도 위사카Visākhā[^16]는'),  # 나-22
         ('꿰뚫어보는 직관적 통찰지', '꿰뚫어 보는 직관적 통찰지'),  # 나-28
         ('허무론(虛無論, natthikadiṭṭhi)', '허무론(虛無論, natthika-diṭṭhi)'),  # 나-29
         ('경장으로 확정짓는 데', '경장으로 확정 짓는 데'),  # 나-30
         ('단지 작용만 하는 마음(kiriyacitta)', '단지 작용만 하는 마음(kiriya-citta)'),  # 나-36
         ('분노하고 적개하고 밀쳐내는', '분노하고 적대하고 밀쳐내는'),  # 나-37
         ('의처(意處. 의식)는', '의처(意處, 의식)는'),  # 나-41
         ('안근(眼根. 눈 감성물질)과', '안근(眼根, 눈 감성물질)과'),  # 나-42
         ('(Evaṃ vādi mahā samaṇo)', '(Evaṃvādī mahāsamaṇo)'),  # 나-43
         ('소리와 귀의 부딪침에서', '소리와 귀의 부딪힘에서'),  # 나-52
         ('선하거나 불선한 의도는 비옥한 들판에 비유하고', '선하거나 불선한 의도를 비옥한 들판에 비유하고'),  # 나-53
         ('몸과 마음에 한정짓고', '몸과 마음에 한정 짓고'),  # 나-54
         ('자아나 아뜨만atman 등이', '자아나 아뜨만ātman 등이'),  # 나-56
         ('‘생멸의 지혜’의 초기 단계서부터', '‘생멸의 지혜’의 초기 단계에서부터'),  # 나-57
         ('냄새 맡고, 맛보고 감촉하는 순간', '냄새 맡고, 맛보고, 감촉하는 순간'),  # 나-59
         ('사람이 못할 이유가', '사람이 못 할 이유가'),  # 나-60
         ('③ 육입(六入, saḷāyatana)', '③ 육입[六入, saḷāyatana]'),  # 나-61
         ('나오는 굿띨라(Guttila)와 「굿띨라 본생경(Guttila Jātaka)」에 나오는 굿띨라와는 다른 사람', '나오는 굿띨라(Guttila)와 「굿띨라 본생경(Guttila Jātaka)」에 나오는 굿띨라는 다른 사람'),  # 나-63
         ('악처에서 고통 받는 것을', '악처에서 고통받는 것을'),  # 나-66
         ('아지따 께사깜발라(Ajita kesakambala)', '아지따 께사깜발라(Ajita Kesakambala)'),  # 나-67
         ('항상 보시행을 함께 했습니다.', '항상 보시행을 함께했습니다.'),  # 나-68
         ('교육을 시키며, 적년기가 되면', '교육을 시키며, 성년기가 되면'),  # 나-69
         ('자연스럽게 종교 생활에 기울이게 되고', '자연스럽게 종교 생활에 기울게 되고'),  # 나-71
         ('대답하기를 꺼려하셨지만', '대답하기를 꺼리셨지만'),  # 나-72
         ('따자웅다인Tazaungdine 축제기간에', '따자웅다인Tazaungdine 축제 기간에'),  # 나-73
         ('부처님의 제자임을 공식으로 선언했습니다', '부처님의 제자임을 공식적으로 선언했습니다'),  # 나-76
         ('외딴 곳의 숲이나', '외딴곳의 숲이나'),  # 나-81
         ('삼맙빠다나(sammā-ppadhāna)', '삼맙빠다나(sammappadhāna)'),  # 나-82
         ('수랏타Surattha국', '수랏타Suraṭṭha국'),  # 나-84
         ('농공·업에 종사하는', '농·공·상업에 종사하는'),  # 나-86
         ('제따(Jetā) 왕자', '제따(Jeta) 왕자'),  # 나-90
         ('자기 한 목숨을 구하기', '자기 한목숨을 구하기'),  # 나-91
         ('아뜨만(atman)', '아뜨만(ātman)'),  # 나-92
         ('뿌루사(purusa)로 보고, 물질적 원리인 프라크리티(prakriti)', '뿌루사(puruṣa)로 보고, 물질적 원리인 쁘라끄리띠(prakṛti)'),  # 나-93
         ('구부설(九部設)', '구부설(九部說)'),  # 나-97
         ('다시 한 번 보시가', '다시 한번 보시가'),  # 나-98
         ('“마음의 흡족한 공양을 올리는 자는', '“마음에 흡족한 공양을 올리는 자는'),  # 나-99
         ('「발취론」에 의하면', '『발취론』에 의하면'),  # 나-100
         ('아침에 향내음을 풍기면서', '아침에 향내를 풍기면서'),  # 나-104
         ('우리는 단견에서 피할 수 있습니다', '우리는 단견을 피할 수 있습니다'),  # 나-108
         ('바퀴살은 행', '바큇살은 행'),  # 나-111
         ('바퀴살을 제거하면', '바큇살을 제거하면'),  # 나-112
         ('「앗타살리니」에 의하면', '『앗타살리니』에 의하면'),  # 나-114
         ('아상카따담마(asaṅkhatadhamma)', '아상카따담마(asaṅkhata-dhamma)'),  # 나-116
         ('책장 위에 꽂혀진 장식에', '책장 위에 꽂힌 장식에'),  # 나-119
         ('마하시 키야웅Mahā-Sī Kyaung', '마하시 짜웅Mahā-Sī Kyaung'),  # 나-1
         ('삼빠띠차나는', '삼빠띳차나는'),  # 나-26
         ('사야 텟 지와 우바킹을 거쳐', '사야 텟 지와 우 바 킹을 거쳐'),  # 나-27
         ('녹야원, 붓다가야, 쿠시나가라를', '녹야원, 붓다가야, 꾸시나라를'),  # 나-39
         ('아따나니야 호주', '아따나띠야 호주'),  # 나-87
         ('예를 들어 승가僧家를', '예를 들어 승가僧伽를'),  # 나-107
         ('후반부의 24여 년간을', '후반부의 24년간을'),  # 나-89
         ('② 현재 결과: 식, 정신과 물질의 무더기', '② 현재의 결과: 식, 정신과 물질의 무더기'),  # 나-121
         ('③ 현재 원인: 갈애, 집착', '③ 현재의 원인: 갈애, 집착'),  # 나-122
         ('식, 마음과 몸의 무더기, 육입', '식, 정신과 물질의 무더기, 육입'),  # 나-123
         ('따익 캬웅', '따익 짜웅'),  # 나-1
         ('공양 받아', '공양받아'),  # 나-4
         ('먹고 살기 위해', '먹고살기 위해'),  # 나-77
         ('대나무 춤을 추면서 먹고 살았습니다', '대나무 춤을 추면서 먹고살았습니다'),  # 나-77
         ('바다 속', '바닷속'),  # 나-78
         ('고통 받', '고통받'),  # 나-80
         ('다시 한 번', '다시 한번'),  # 나-98·113
         ('SaccavibhaṅgaSutta', 'Saccavibhaṅga-sutta'),  # 나-20
         ('무색계선정', '무색계 선정'),  # 나-11
         ('색계선정', '색계 선정'),  # 나-11re
         # 2026-12-06 '나' 2번 문장 다듬기 (운영자 결정)
         ('경전에서는 들뜸을 다섯 가지 장애 중 네 번째로 후회(kukkucca)와 같이 쓰인다.', '경전에서는 들뜸이 다섯 가지 장애 중 네 번째로 후회(kukkucca)와 같이 쓰인다.'),  # 나-19
         ('꼬살라는 부처님의 당시 인도의', '꼬살라는 부처님 당시 인도의'),  # 나-24
         ('보고, 듣고, 냄새 맡고, 감촉하고, 생각할 때 여섯 가지', '보고, 듣고, 냄새 맡고, 맛보고, 감촉하고, 생각할 때 여섯 가지'),  # 나-25
         ('자신이 저지른 무기', '자신이 사용한 무기'),  # 나-32
         ('전법사를 파견하여 불교를 세계 종교로서의 기틀을 마련했다', '전법사를 파견하여 불교가 세계 종교로 자리 잡는 기틀을 마련했다'),  # 나-40
         ('『대승경전』은 이 게송이', '대승 경전은 이 게송이'),  # 나-44
         ('전생에서의 무명은 행위와 말과 생각이 원인이고', '전생에서의 무명과 행위·말·생각(행)이 원인이고'),  # 나-45
         ('빠두뭇따라 붓다)께서는 그를 축원해주었고', '빠두뭇따라 붓다)께서는 그를 축원해주셨고'),  # 나-46
         ('수다원과를 얻은 후 다시 아나함과를 얻은 후', '수다원과를 얻었고, 다시 아나함과를 얻은 후'),  # 나-47
         ('이 가르침을 지혜와 경험의 양면에서 통찰지혜를 얻는 것입니다', '이 가르침에 대해 지혜와 경험의 양면에서 통찰지혜를 얻는 것입니다'),  # 나-48
         ('눈, 형상, 안식 등 세 가지 감각기관이', '눈, 형상, 안식 등 세 가지 요소가'),  # 나-49
         ('본다는 원인이 없으면 일어나지 않는다는 것', '본다는 것은 원인이 없으면 일어나지 않는다는 것'),  # 나-50
         ('벨벳은 거친 것과 비교할 때는 다른 것에 비해 부드러운 대상', '벨벳은 거친 것과 비교할 때는 부드러운 대상'),  # 나-55
         ('연기법은 각각의 원인을 조건 지어진 결과의 사슬을', '연기법은 각각의 원인에 조건 지어진 결과의 사슬을'),  # 나-64
         ('삿된 스승에 의지하면 악업을 지었거나 전생에 악업을 많이 지었으면', '삿된 스승에 의지하거나 전생에 악업을 많이 지었으면'),  # 나-74
         ('그러자 왕은 이발사를 시켜 빔비사라 왕이', '그러자 아자따삿뚜는 이발사를 시켜 빔비사라 왕이'),  # 나-75
         (' 사람은 왕명을 완수하고', ' 그 사람은 왕명을 완수하고'),  # 나-88
         ('대상들이 떠나는 데도 모르고', '대상들이 떠나는 줄도 모르고'),  # 나-94
         ('친정으로 돌아가거나, 그녀가 선택한 남자와', '친정으로 돌아가거나, 자신이 선택한 남자와'),  # 나-96
         ('형인 마하빤타까(Mahā-panthaka)와 함께 길에서 낳았다 해서', '형인 마하빤타까(Mahā-panthaka)와 함께 길에서 태어났다 해서'),  # 나-103
         ('알아차리는 수행자에게는 조건 지어진 정신과 물질 현상이 내 마음대로 안 된다는 것을 분명히 압니다.', '알아차리는 수행자는 조건 지어진 정신과 물질 현상이 내 마음대로 안 된다는 것을 분명히 압니다.'),  # 나-109
         ('외부로 표출되는 뜻으로 발전되었다', '외부로 표출된다는 뜻으로 발전되었다'),  # 나-115
         ('두루 통달하신 『마하시 사야도의 12연기』 법문집을', '두루 통달하신 마하시 사야도의 법문집 『마하시 사야도의 12연기』를'),  # 나-120
         # 2026-12-06 '나' 1번 뜻이 바뀌는 곳·Mahā- 이름 표기 (운영자 결정)
         ('열두 가지 연결고리인 요소[12覺支]', '열두 가지 연결고리인 요소[十二支]'),  # 나-117
         ('팔정도의 세 번째 도인 통찰지혜[慧, paññā]를', '삼학(계·정·혜)의 세 번째인 통찰지혜[慧, paññā]를'),  # 나-110
         ('(2) 현재의 원인과 현재의 결과 사이의 연결고리로서 원인은 느낌이고 결과는 갈애입니다.', '(2) 현재의 결과와 현재의 원인 사이의 연결고리로서 결과는 느낌이고 원인은 갈애입니다.'),  # 나-106
         ('무명, 갈애, 집착, 업, 업의 생성을 원인으로 해서', '무명, 갈애, 집착, 행, 업의 생성을 원인으로 해서'),  # 나-105
         ('이런 괴로움은 무색계 범천들에게도 마찬가지입니다', '이런 괴로움은 색계·무색계 범천들에게도 마찬가지입니다'),  # 나-83
         ('죽음과 기타 늙음, 질병이라는 두 가지 삶의 괴로움은', '늙음, 질병, 죽음은'),  # 나-79 (원서 대조 뒤 2026-12-06: Aging, disease, and death)
         ('감각적 욕망과 의심의 잠재성향은 사다함의 지혜로', '감각적 욕망과 악의의 잠재성향은 사다함의 지혜로'),  # 나-62
         ('음파의 속도가 초당 34미터라고', '음파의 속도가 초당 340미터라고'),  # 나-51
         ('식(안식·이식·비식·설식 중의 하나)', '식(안식·이식·비식·설식·신식 중의 하나)'),  # 나-35
         ('식, 정신과 물질[名色], 접촉[觸], 느낌[受]은 현생에', '식, 정신과 물질[名色], 여섯 감각장소[六入], 접촉[觸], 느낌[受]은 현생에'),  # 나-33
         ('쉐보에서 돌아온 직후', '쉐보로 돌아온 직후'),  # 나-31
         ('남편인 미가라는 니간타 신자였지만', '시아버지인 미가라는 니간타 신자였지만'),  # 나-23
         ('몸의 어느 부분이라고 생각하지 않고 ‘내가 가려움을 느낀다’고 해서 가려움의 주체를 자신이라고 생각합니다.', '몸의 어느 부분이라고 생각하지 않고 ‘내가 가려움을 느낀다’고 하면서 가려움의 주체를 자신이라고 생각하지도 않습니다.'),  # 나-15
         ('버려야 할 것[滅聖諦]을 버렸노라.', '버려야 할 것을 버렸노라[集聖諦].'),  # 나-13
         ('정신(名, nāma)은 수온(受蘊), 상온(想蘊), 행온(行蘊) 등 사온(四蘊)을 의미하고', '정신(名, nāma)은 수온(受蘊), 상온(想蘊), 행온(行蘊), 식온(識蘊)이라는 사온(四蘊)을 의미하고'),  # 나-7
         ('마하 깟사빠Mahā Kassapa', '마하깟사빠(Mahā-kassapa)'),  # 나-Mahā
         ('마하깟사빠(Mahākassapa)', '마하깟사빠(Mahā-kassapa)'),  # 나-Mahā
         ('마하시와(Mahāsiva)', '마하시와(Mahā-siva)'),  # 나-Mahā
         ('마하나마(Mahānāma)', '마하나마(Mahā-nāma)'),  # 나-Mahā
         # 2026-12-06 Mahā- 이름은 '마하깟사빠(Mahākassapa)' 꼴로 통일 (운영자 결정)
         ('마하깟사빠(Mahā-kassapa)', '마하깟사빠(Mahākassapa)'),
         ('마하담미까Mahā-dhammika', '마하담미까(Mahādhammika)'),
         ('마하시와(Mahā-siva)', '마하시와(Mahāsiva)'),
         ('마하깟짜야나(Mahā-kaccāyana)', '마하깟짜야나(Mahākaccāyana)'),
         ('마하마야(Mahā-māyā)', '마하마야(Mahāmāyā)'),
         ('마하나가Mahā-nāga', '마하나가(Mahānāga)'),
         ('마하띳사Mahā-tissa', '마하띳사(Mahātissa)'),
         ('마하나마(Mahā-nāma)', '마하나마(Mahānāma)'),
         ('마하빤타까(Mahā-panthaka)', '마하빤타까(Mahāpanthaka)'),
         ('마하브라흐마(Mahā-brahmā)', '마하브라흐마(Mahābrahmā)'),
         ('『마하띠까(Mahā-ṭīkā)』', '『마하띠까(Mahāṭīkā)』'),
         ('대복주석서Mahā-ṭīkā', '대복주석서Mahāṭīkā'),
         # 2026-12-06 한글 음역 바로 뒤 로마자는 괄호 없이 붙여 씀 (운영자 결정) — 번역어(원어)는 괄호 그대로
         ('마하깟사빠(Mahākassapa)', '마하깟사빠Mahākassapa'),
         ('위찟따사라비왐사(Vicittasārābhivaṃsa)', '위찟따사라비왐사Vicittasārābhivaṃsa'),
         ('마하띠까(Mahāṭīkā)', '마하띠까Mahāṭīkā'),
         ('보디삿따(Bodhisatta)', '보디삿따Bodhisatta'),
         ('데와(deva)', '데와deva'),
         ('깝빠(kappa)', '깝빠kappa'),
         ('삼사라(saṃsāra)', '삼사라saṃsāra'),
         ('바와(bhava)', '바와bhava'),
         ('루빠(rūpa)', '루빠rūpa'),
         ('아야따나(āyatana)', '아야따나āyatana'),
         ('루빠(nāma-rūpa)', '루빠nāma-rūpa'),
         ('빠라미(pāramī)', '빠라미pāramī'),
         ('니와라나(nīvaraṇa)', '니와라나nīvaraṇa'),
         ('사띠(sati)', '사띠sati'),
         ('뿌툿자나(puthujjana)', '뿌툿자나puthujjana'),
         ('자나(jhāna)', '자나jhāna'),
         ('낄레사(kilesa)', '낄레사kilesa'),
         ('아비담마(abhidhamma)', '아비담마abhidhamma'),
         ('바와나(bhāvanā)', '바와나bhāvanā'),
         ('실랍바따빠라마사(sīlabbata-parāmāsa)', '실랍바따빠라마사sīlabbata-parāmāsa'),
         ('띨락카나(ti-lakkhaṇa)', '띨락카나ti-lakkhaṇa'),
         ('다르마무드라(dharma-mudrā)', '다르마무드라dharma-mudrā'),
         ('앗타살리니(Aṭṭhasālinī)', '앗타살리니Aṭṭhasālinī'),
         ('깜마(kamma)', '깜마kamma'),
         ('상카라(saṅkhārā)', '상카라saṅkhārā'),
         ('우뻭카(upekkhā)', '우뻭카upekkhā'),
         ('짜리따(carita)', '짜리따carita'),
         ('상카라(saṅkhāra)', '상카라saṅkhāra'),
         ('에깍가따(ekaggatā)', '에깍가따ekaggatā'),
         ('아빠야(apāya)', '아빠야apāya'),
         ('깔라깐지까(Kālakañjika)', '깔라깐지까Kālakañjika'),
         ('웃닷짜(uddhacca)', '웃닷짜uddhacca'),
         ('목갈라나(Moggalāna)', '목갈라나Moggalāna'),
         ('라자가하(Rājagaha)', '라자가하Rājagaha'),
         ('꼴리따(Kolita)', '꼴리따Kolita'),
         ('앗사지(Assaji)', '앗사지Assaji'),
         ('아노마닷시(Anomadassī)', '아노마닷시Anomadassī'),
         ('상가(saṅgha)', '상가saṅgha'),
         ('낫(Nat)', '낫Nat'),
         ('위사카(Visākha)', '위사카Visākha'),
         ('바가완(Bhagavan)', '바가완Bhagavan'),
         ('바가(bhaga)', '바가bhaga'),
         ('사왓티(Sāvatthi)', '사왓티Sāvatthi'),
         ('빠세나디(Pasenadi)', '빠세나디Pasenadi'),
         ('위두다바(Viḍūḍabha)', '위두다바Viḍūḍabha'),
         ('아자따삿뚜(Ajātasattu)', '아자따삿뚜Ajātasattu'),
         ('데와닷따(Devadatta)', '데와닷따Devadatta'),
         ('두시(Dūsī)', '두시Dūsī'),
         ('아위찌니라야(Avīci-niraya)', '아위찌니라야Avīci-niraya'),
         ('바왕가찟따(bhavaṅga-citta)', '바왕가찟따bhavaṅga-citta'),
         ('쭈띠찟따(cuti-citta)', '쭈띠찟따cuti-citta'),
         ('삿사따딧티(sassata-diṭṭhi)', '삿사따딧티sassata-diṭṭhi'),
         ('찬나(Channa)', '찬나Channa'),
         ('마하담미까(Mahādhammika)', '마하담미까Mahādhammika'),
         ('빳쩨까붓다(pacceka-buddha)', '빳쩨까붓다pacceka-buddha'),
         ('빳쩨까(pacceka)', '빳쩨까pacceka'),
         ('마하시와(Mahāsiva)', '마하시와Mahāsiva'),
         ('산띠라나(santīraṇa)', '산띠라나santīraṇa'),
         ('따다람마나(tadārammaṇa)', '따다람마나tadārammaṇa'),
         ('마나시까라(manasikāra)', '마나시까라manasikāra'),
         ('깔라빠(kalāpa)', '깔라빠kalāpa'),
         ('빠사다(pasāda)', '빠사다pasāda'),
         ('소레야(Soreyya)', '소레야Soreyya'),
         ('마하깟짜야나(Mahākaccāyana)', '마하깟짜야나Mahākaccāyana'),
         ('깔랄라(kalala)', '깔랄라kalala'),
         ('압부다(abbuda)', '압부다abbuda'),
         ('뻬시(pesi)', '뻬시pesi'),
         ('가나(ghana)', '가나ghana'),
         ('빠사카(pasākhā)', '빠사카pasākhā'),
         ('간답바(Gandhabba)', '간답바Gandhabba'),
         ('꿈반다(Kumbhaṇḍa)', '꿈반다Kumbhaṇḍa'),
         ('아산냐삿따(asañña-satta)', '아산냐삿따asañña-satta'),
         ('위티찟따(vīthi-citta)', '위티찟따vīthi-citta'),
         ('옷타빠나(voṭṭhapana)', '옷타빠나voṭṭhapana'),
         ('사띠빳타나(satipaṭṭhāna)', '사띠빳타나satipaṭṭhāna'),
         ('마노(mano)', '마노mano'),
         ('빠라맛타담마(paramattha-dhamma)', '빠라맛타담마paramattha-dhamma'),
         ('위빳시(Vipassī)', '위빳시Vipassī'),
         ('짝쿠빨라(Cakkhu-pāla)', '짝쿠빨라Cakkhu-pāla'),
         ('아소까(Asoka)', '아소까Asoka'),
         ('안냐띳티야(aññatitthiya)', '안냐띳티야aññatitthiya'),
         ('빠딸리뿟따(Pāṭaliputta)', '빠딸리뿟따Pāṭaliputta'),
         ('빠띠목카(pātimokkha)', '빠띠목카pātimokkha'),
         ('라훌라(Rāhula)', '라훌라Rāhula'),
         ('따타가따(Tathāgata)', '따타가따Tathāgata'),
         ('삿다(saddhā)', '삿다saddhā'),
         ('아디목카(adhimokkha)', '아디목카adhimokkha'),
         ('빤짜실라(pañca-sīla)', '빤짜실라pañca-sīla'),
         ('앗타실라(aṭṭha-sīla)', '앗타실라aṭṭha-sīla'),
         ('아하라(āhāra)', '아하라āhāra'),
         ('나마(nāma)', '나마nāma'),
         ('마하마야(Mahāmāyā)', '마하마야Mahāmāyā'),
         ('빠자빠띠(Pajāpatī)', '빠자빠띠Pajāpatī'),
         ('칸다(khanda)', '칸다khanda'),
         ('제따와나(Jetavana)', '제따와나Jetavana'),
         ('아나타삔디까(Anāthapiṇḍika)', '아나타삔디까Anāthapiṇḍika'),
         ('사두(Sādhu)', '사두Sādhu'),
         ('마하나가(Mahānāga)', '마하나가Mahānāga'),
         ('찟따(citta)', '찟따citta'),
         ('윈냐나(viññāṇa)', '윈냐나viññāṇa'),
         ('로까(loka)', '로까loka'),
         ('폿탑바(phoṭṭhabba)', '폿탑바phoṭṭhabba'),
         ('팟사(phassa)', '팟사phassa'),
         ('빤냣띠(paññatti)', '빤냣띠paññatti'),
         ('딴하(taṇhā)', '딴하taṇhā'),
         ('마하띳사(Mahātissa)', '마하띳사Mahātissa'),
         ('아누사야(anusaya)', '아누사야anusaya'),
         ('굿띨라(Guttila)', '굿띨라Guttila'),
         ('께사깜발라(Ajita Kesakambala)', '께사깜발라Ajita Kesakambala'),
         ('우뽀사타(uposatha)', '우뽀사타uposatha'),
         ('릿차위(Licchavī)', '릿차위Licchavī'),
         ('웨살리(Vesāli)', '웨살리Vesāli'),
         ('수낙캇따(Sunakkhatta)', '수낙캇따Sunakkhatta'),
         ('사꺄뿟띠야(Sakyaputtiya)', '사꺄뿟띠야Sakyaputtiya'),
         ('실랍바따(sīlabbata)', '실랍바따sīlabbata'),
         ('빠립바자까(paribbājaka)', '빠립바자까paribbājaka'),
         ('니간타(Nigaṇṭha)', '니간타Nigaṇṭha'),
         ('빱밧자(pabbajjā)', '빱밧자pabbajjā'),
         ('마가다(Magadha)', '마가다Magadha'),
         ('마우리야(Maurya)', '마우리야Maurya'),
         ('삿담마(saddhamma)', '삿담마saddhamma'),
         ('빔비사라(Bimbisāra)', '빔비사라Bimbisāra'),
         ('웰루와나(Veḷuvana)', '웰루와나Veḷuvana'),
         ('자나와사바(Janavasabha)', '자나와사바Janavasabha'),
         ('수밧다(Subhadda)', '수밧다Subhadda'),
         ('상기띠(saṅgīti)', '상기띠saṅgīti'),
         ('우빨리(Upāli)', '우빨리Upāli'),
         ('꼬마라밧짜(Jīvaka Komārabhacca)', '꼬마라밧짜Jīvaka Komārabhacca'),
         ('아바야(Abhaya)', '아바야Abhaya'),
         ('딱까실라(Takkasilā)', '딱까실라Takkasilā'),
         ('사리뿟따(Sāriputta)', '사리뿟따Sāriputta'),
         ('우빠띳사(Upatissa)', '우빠띳사Upatissa'),
         ('사라다(Sarada)', '사라다Sarada'),
         ('시리왓다나(Sirivaḍḍhana)', '시리왓다나Sirivaḍḍhana'),
         ('봇장가(bojjhaṅga)', '봇장가bojjhaṅga'),
         ('위니빠띠까(vinipātika)', '위니빠띠까vinipātika'),
         ('삡빨리(Pippali)', '삡빨리Pippali'),
         ('까삘라니(Bhaddā Kāpilānī)', '까삘라니Bhaddā Kāpilānī'),
         ('고따미(Pajāpati Gotamī)', '고따미Pajāpati Gotamī'),
         ('삼맙빠다나(sammappadhāna)', '삼맙빠다나sammappadhāna'),
         ('브라흐마짜리야(brahmacariya)', '브라흐마짜리야brahmacariya'),
         ('난다까(Nandaka)', '난다까Nandaka'),
         ('웃따라(Uttarā)', '웃따라Uttarā'),
         ('브라흐마나(brāhmaṇa)', '브라흐마나brāhmaṇa'),
         ('짠달라(caṇḍāla)', '짠달라caṇḍāla'),
         ('빠릿따(paritta)', '빠릿따paritta'),
         ('말리까(Mallikā)', '말리까Mallikā'),
         ('마하나마(Mahānāma)', '마하나마Mahānāma'),
         ('브라흐마닷따(Brahmadatta)', '브라흐마닷따Brahmadatta'),
         ('수마나(Sumanā)', '수마나Sumanā'),
         ('제따(Jeta)', '제따Jeta'),
         ('아나가따왐사(Anāgatavaṃsa)', '아나가따왐사Anāgatavaṃsa'),
         ('나유따(nayuta)', '나유따nayuta'),
         ('요자나(yojana)', '요자나yojana'),
         ('아뜨만(ātman)', '아뜨만ātman'),
         ('아누룻다(Anuruddha)', '아누룻다Anuruddha'),
         ('욱가(Ugga)', '욱가Ugga'),
         ('사사나(sāsana)', '사사나sāsana'),
         ('까무빠다나(kāmupādāna)', '까무빠다나kāmupādāna'),
         ('까마(kāma)', '까마kāma'),
         ('우빠다나(upādāna)', '우빠다나upādāna'),
         ('찬다(chanda)', '찬다chanda'),
         ('삼모하위노다니(Sammohavinodanī)', '삼모하위노다니Sammohavinodanī'),
         ('쭐라바야(Cūḷa-bhaya)', '쭐라바야Cūḷa-bhaya'),
         ('아비자나띠(abhijānāti)', '아비자나띠abhijānāti'),
         ('빠리자나띠(parijānāti)', '빠리자나띠parijānāti'),
         ('빤냐(paññā)', '빤냐paññā'),
         ('쭐라빤타까(Cūḷa-panthaka)', '쭐라빤타까Cūḷa-panthaka'),
         ('마하빤타까(Mahāpanthaka)', '마하빤타까Mahāpanthaka'),
         ('빤타까(Panthaka)', '빤타까Panthaka'),
         ('고살라(Makkhali Gosāla)', '고살라Makkhali Gosāla'),
         ('아라한(arahan)', '아라한arahan'),
         ('마하브라흐마(Mahābrahmā)', '마하브라흐마Mahābrahmā'),
         ('뚜두(Tudu)', '뚜두Tudu'),
         ('나라다(Nārada)', '나라다Nārada'),
         ('가띠까라(Ghaṭikāra)', '가띠까라Ghaṭikāra'),
         ('바까(Baka)', '바까Baka'),
         ('사낭꾸마라(Sanaṅkumāra)', '사낭꾸마라Sanaṅkumāra'),
         ('사함빠띠(Sahampati)', '사함빠띠Sahampati'),
         ('아사와(āsava)', '아사와āsava'),
         ('숫다와사(suddhāvāsā)', '숫다와사suddhāvāsā'),
         ('상카따담마(saṅkhata-dhamma)', '상카따담마saṅkhata-dhamma'),
         ('아상카따담마(asaṅkhata-dhamma)', '아상카따담마asaṅkhata-dhamma'),
         ('밍군 사야도(Mingun Sayadaw)', '밍군 사야도Mingun Sayadaw'),
         ('맛지마 빠띠빠다(majjhima-paṭipadā)', '맛지마 빠띠빠다majjhima-paṭipadā'),
         ('야마까 빠띠하리야(yamaka-pāṭihāriya)', '야마까 빠띠하리야yamaka-pāṭihāriya'),
         ('틸라신(Thilashin)', '틸라신Thilashin'),
         ('[^16]: 위사카Visākha는', '[^16]: 위사카Visākhā는'),  # 나-22 각주도 (3회차)
         ('그렇다고 이야기나 유머가 섞인 법문을 경전 법문이라고 비하하는 것은 잘못입니다.', '이야기나 유머가 섞이지 않았다고 해서 경전을 비하하는 것은 잘못입니다.'),  # 운영자 다시 고침 2026-12-06 · 원서 대조 뒤 결정 (2026-12-06)
         ('그 과보가 다음 생으로 넘어갑니다. 오랫동안 쌓았던 그간의 명성이 단번에 영원히 무너진 것입니다.', '그 과보가 다음 생으로 넘어갑니다.'),  # 원서 대조 뒤 결정 (2026-12-06)
         ('냄새는 맛의 향이나 분말, 향수의 냄새와 같이', '냄새는 꽃향기나 분말, 향수의 냄새와 같이'),  # 원서 대조 뒤 결정 (2026-12-06)
         ('## 선인 찟따와 삼부따 이야기\n\n업을 일으키는 행위의 또 다른', '업을 일으키는 행위의 또 다른'),  # 원서 대조 뒤 결정 (2026-12-06)
         ('악행을 할 수 있습니다. 이런 사실은 「찟따삼부따 본생경', '악행을 할 수 있습니다.\n\n## 선인 찟따와 삼부따 이야기\n\n이런 사실은 「찟따삼부따 본생경'),  # 원서 대조 뒤 결정 (2026-12-06)
         ('느낌이 소멸하면 갈애도 존재하기를 멈춘다는 가르침은 없습니다.', '“느낌이 소멸하면 갈애도 존재하기를 멈춘다”라는 가르침은 없습니다.'),  # 원서 대조 뒤 결정 (2026-12-06)
         ('‘최상의 지혜로 안다’는 의미의 아비자나띠abhijānāti는 무상·고·무아라고 ‘아는 것의 통달지(ñāta-pariññā)’를 통해 그렇게 아는 것을 말하고, ‘철저하게 안다’는 의미의 빠리자나띠parijānāti는 조사(調査)의 통달지(tīraṇa-pariññā)를 통해 그렇게 아는 것을 말한다. ‘꿰뚫어 안다’는 의미의 빤냐paññā는 빠리자나띠에서 파생된 것으로 통찰지혜라고 한다.', "‘수승한 지혜로 안다’는 의미의 아비자나띠abhijānāti는 ‘안 것의 통달지(ñāta-pariññā)’를 통해 법들의 고유한 성품을 있는 그대로 아는 지혜를 말한다. ‘철저하게 안다’는 의미의 빠리자나띠parijānāti는 '조사(調査)의 통달지(tīraṇa-pariññā)'를 통해 무상·고·무아를 꿰뚫어 아는 지혜를 말한다. ‘꿰뚫어 안다’는 의미의 빤냐paññā는 빠자나띠(pajānāti)에서 파생된 것으로 통찰지혜라고 한다."),  # 328쪽 각주 1 운영자 문안 그대로 (2026-12-06)
         ('・', '·')]
for a, b2 in OPFIX:
    if a not in body: NOTE.append(('교정할 글 없음', a))
    body = body.replace(a, b2)
    for t in toc:
        t['title'] = t['title'].replace(a, b2)
        if t.get('at'): t['at'] = t['at'].replace(a, b2)
# 경 이름 로마자는 'Saccavibhaṅga-sutta' 꼴로 통일 (운영자 결정 2026-12-06)
SUTTA = re.compile(r'([A-Za-zāīūṭḍṇṅñṃṁḷ]+) [Ss]utta\b')
body = SUTTA.sub(r'\1-sutta', body)
for t in toc:
    t['title'] = SUTTA.sub(r'\1-sutta', t['title'])
    if t.get('at'): t['at'] = SUTTA.sub(r'\1-sutta', t['at'])
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': IMAGES, 'say': SAY, 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
json.dump(JOINS, open(os.path.join(WORK, 'joins.json'), 'w'), ensure_ascii=False)
print('장', len(chapters), '소제목', len(subs), '쪽', len(order), '되돌림', len(REV), '→', out)
for x in NOTE: print('  알림:', x)
