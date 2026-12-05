"""『12연기 1』(DL-0053, 묘원 지음, (주)도서출판 행복한 숲 1판 2쇄 2011 — BBS 불교방송 불교강좌 '12연기와 위빠사나' 녹취, 법문 1~73회)
  → content/texts/DL-0053.json
  python3 tools/hwp2text_dl0053.py 책.hwp 책.pdf
  (다음에 python3 tools/split_chapters.py --write)

글은 한글(HWP) 파일에서, 쪽은 PDF 에서 (운영자 요청, 2026-12-05 — DL-0050~0052 『대념처경 주석서』 도구를 바탕으로).
- PDF 는 한글 파일에서 내보낸 448쪽(책 크기 483×679pt) — 글자층에 낱말 사이 빈칸이 빠져 글로는 쓰지 않음.
  PDF 쪽 = 인쇄 쪽(쪽 아래 숫자). 쪽 이름은 5~446(5~7쪽 도표·분류표는 번호가 인쇄되지 않았지만 인쇄된 차례가 5·6쪽으로 셈),
  1~4쪽(반표제·속표지)·447~448쪽(명상원 안내·판권지)은 이름 없음.
- 쪽 나눔: 한글 파일의 한글 글자를 차례대로 PDF 쪽마다 그 쪽 한글 글자 수만큼 나누고 쪽마다 글자 모음이 같은지 확인(다르면 멈춤).
- 한글 파일 문단 하나 = 사이트 문단 하나(빈 문단은 문단 사이 간격).
- 넣지 않음: 1쪽 반표제('12연기 / ❶' — 3쪽 속표지와 겹침).
- 장: 속표지(3쪽), 12연기 도표(5쪽 — PDF 안 그림을 그대로 public/uploads/DL-0053-12yeongi.jpg, 소리 글 say),
  12연기의 부분․연결․요소․시간의 분류표(6~7쪽 — 번호 묶음마다 한 문단, 묶음 안 항목은 줄 바꿈),
  책을 펴내며(8~11쪽), 차례(12~16쪽 한 화면 %% — 인쇄된 1·2권 차례 모두, 'N회 …' 줄은 '- ', 2권 머리 앞 '~'),
  법문 73개(쪽 위 꼬리표 '법문⁃N' + 15pt 가운데 제목 → 장 이름 '법문⁃N : 제목' — 꼬리표와 제목은 본문에 남기고 화면에서는 chDups 로 숨음),
  상좌불교 한국 명상원(447쪽), 판권지(448쪽).
- '♠ ♠ ♠' 가운데 줄은 ':: ', 오른쪽 맞춤('묘원 합장'·'<제2권은 법문 74회부터 계속>')은 '>> '.
- 한컴 글꼴 안 글자 U+F0854·U+F0855 는 『 』 로. 굵게 **…** 는 인쇄본에서 굵게 보이는 곳만 — 법문 꼬리표의 '법문'(굵은 고딕 글꼴)과
  차례의 2권 머리 '•12연기⁃2'(PDF 굵은 글꼴). 한글 파일의 굵게 속성은 인쇄본과 맞지 않는 곳이 많아(꼬리표 번호·분류표 제목·속표지 BBS — 인쇄본은 보통 굵기) 쓰지 않음.
  U+3000·탭은 빈칸, 줄 앞뒤 빈칸은 빼고 줄 가운데 여러 칸 빈칸은 한 칸.
"""
import sys, os, re, json, bisect, collections, shutil
import xml.etree.ElementTree as ET, subprocess
import fitz

HWP, PDF = sys.argv[1], sys.argv[2]
BK, ED = 'DL-0053', '1판 2쇄'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0053'
os.makedirs(WORK, exist_ok=True)
xmlp = os.path.join(WORK, 'book.xml')
if not os.path.exists(xmlp) or os.path.getmtime(xmlp) < os.path.getmtime(HWP):
    with open(xmlp, 'wb') as f: subprocess.run(['hwp5proc', 'xml', HWP], stdout=f, check=True)
root = ET.parse(xmlp).getroot()
DI = root.find('DocInfo')
CS = list(DI.iter('CharShape')); PSH = list(DI.iter('ParaShape'))
def csf(i):
    c = CS[int(i)]; return int(c.get('basesize')), c.get('bold') == '1'

P = []
for cs_ in root.find('BodyText').iter('ColumnSet'):
    for p in cs_.findall('Paragraph'):
        segs = []
        for l in p.findall('LineSeg'):
            for e in l:
                if e.tag == 'Text': segs.append((e.text or '', e.get('charshape-id')))
                elif e.tag == 'ControlChar' and e.get('name') == 'LINE_BREAK': segs.append(('\n', e.get('charshape-id')))
                elif e.tag == 'ControlChar' and e.get('name') == 'TAB': segs.append(('\t', e.get('charshape-id')))
                elif e.tag == 'FieldHyperLink':
                    for x in e.iter('Text'): segs.append((x.text or '', x.get('charshape-id')))
        ps = PSH[int(p.get('parashape-id'))]
        q = dict(segs=segs, align=ps.get('align'), t=''.join(s for s, c in segs),
                 pic=bool(list(p.iter('GShapeObjectControl'))))
        cnt = collections.Counter()
        for s, c in segs:
            if c: cnt[csf(c)[0]] += len(s.strip())
        q['size'] = cnt.most_common(1)[0][0] if cnt else 0
        q['maxsize'] = max(cnt) if cnt else 0
        P.append(q)

# ---- 쪽 나눔 ----
H = re.compile('[가-힣]')
d = fitz.open(PDF)
NPG = d.page_count
def pdfchars(n):
    return [c for c in d[n - 1].get_text() if H.match(c)]
stream = [(i, ch) for i, q in enumerate(P) for ch in q['t'] if H.match(ch)]
bb, bp = [0], 0
for n in range(1, NPG + 1):
    pc = pdfchars(n); seg = stream[bp:bp + len(pc)]
    if collections.Counter(c for _, c in seg) != collections.Counter(pc):
        x, y = collections.Counter(c for _, c in seg), collections.Counter(pc)
        sys.exit(f'PDF {n}쪽 글자가 한글 파일과 다름 {dict((x - y).most_common(5))} {dict((y - x).most_common(5))}')
    bp += len(pc); bb.append(bp)
assert bp == len(stream), (bp, len(stream))
first = {}
for j, (i, ch) in enumerate(stream): first.setdefault(i, j)
PGOF, cur = [], 1
for i, q in enumerate(P):
    if i in first: cur = min(NPG, bisect.bisect_right(bb, first[i]))
    PGOF.append(cur)
sq = lambda x: re.sub(r'\s+', '', x)
for i, q in enumerate(P):   # 한글이 없는 문단은 앞 쪽·다음 쪽 가운데 PDF 글자에 그 글이 있는 쪽으로
    if i not in first and q['t'].strip():
        nx = next((k for k in range(i + 1, len(P)) if k in first), None)
        if nx is None: continue
        want = sq(q['t'])[:20]
        for n in (PGOF[i], PGOF[nx]):
            if want in sq(d[n - 1].get_text()): PGOF[i] = n; break
print('쪽마다 한글 글자 모음이 PDF 와 같음:', NPG, '쪽, 한글', len(stream))
printed = set()
for n in range(1, NPG + 1):
    for b in d[n - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans']).strip()
            if t == str(n) and l['bbox'][1] > 580: printed.add(n)
PMIN, PMAX = 5, 446
assert max(printed) == 446 and min(printed) >= 8, (min(printed), max(printed))
print('쪽 번호가 인쇄된 쪽', min(printed), '~', max(printed), '인쇄되지 않은 쪽(5~446 사이):',
      [n for n in range(PMIN, PMAX + 1) if n not in printed])

def marked(segs, bold=False):
    chars = []
    for s_, c in segs:
        b = (csf(c)[1] if c else False) and bold
        for ch in s_: chars.append((ch, b))
    n = len(chars); fl = [None] * n
    for j, (ch, b) in enumerate(chars):
        if ch.strip(): fl[j] = b
    for j in range(n):
        if fl[j] is None:
            L = next((fl[k] for k in range(j - 1, -1, -1) if fl[k] is not None), None)
            R = next((fl[k] for k in range(j + 1, n) if fl[k] is not None), None)
            fl[j] = bool(L and R)
    out, B = '', False
    for j, (ch, _) in enumerate(chars):
        b = fl[j] if ch != '\n' else False
        if B and not b: out += '**'; B = False
        if b and not B: out += '**'; B = True
        out += ch
    if B: out += '**'
    out = out.replace('　', ' ').replace('\t', ' ').replace('\U000f0854', '『').replace('\U000f0855', '』')
    out = re.sub(r'\*\*(\s+)\*\*', r'\1', out)
    return '\n'.join(re.sub(r'(?<=\S) {2,}', ' ', x).strip() for x in out.split('\n'))
def plain(s): return re.sub(r'\*\*', '', s)

pages = collections.OrderedDict()
chapters, subs = [], []
def add(n, s, kind=None, title=None):
    pages.setdefault(n, []).append(s)
    if kind:
        a = plain(re.sub(r'^(## |\^\^ |:: |>> )', '', s)).strip()[:20]
        (chapters if kind == 'ch' else subs).append((title or plain(re.sub(r'^(## |\^\^ |:: )', '', s)).strip(), n, len(pages[n]) - 1, a))

skipped, toc_rows = [], []
IMG = f'/uploads/{BK}-12yeongi.jpg'
IMAGES = [dict(image=IMG, caption='12연기 도표')]
SAY = {IMG: '\n'.join([
    '12연기 도표.',
    '무명인 상태로 죽으면 다시 무명인 채로 태어남.',
    '가운데: 무명, 갈애.',
    '1. 과거: 과거, 집제, 과거원인의 연속 — 무명, 행. 5가지 과거원인의 연속: 무명, 행, 갈애, 집착, 업의 생성. 3가지 번뇌의 굴레, 2가지 업의 굴레.',
    '2. 현재 — 우리가 사는 지금: 현재, 고제, 현재결과의 연속 — 식, 정신과 물질, 6입, 접촉, 느낌. 5가지 현재결과의 연속: 식, 정신과 물질, 6입, 접촉, 느낌. 느낌·갈애의 소멸은 연기의 출구.',
    '3. 현재의 원인 — 다음 생의 원인이 됨: 현재의 원인, 집제, 현재원인의 연속 — 갈애, 집착, 업의 생성. 5가지 현재원인의 연속: 갈애, 집착, 업의 생성, 무명, 행. 느낌을 원인으로 갈애가 일어나는 연기의 길.',
    '4. 미래: 미래, 고제, 미래결과의 연속 — 생, 노사(태에 들어가 생을 받는 과정). 5가지 미래결과의 연속: 식, 정신과 물질, 6입, 접촉, 느낌. 8가지 과보의 굴레.',
    '연결: 과거와 현재 사이, 현재의 결과와 현재의 원인 사이, 현재의 원인과 미래 사이.',
    '윤회에서 벗어나는 길: 사성제.',
    '사단법인 상좌불교 한국 명상원.'])}

i = 0
lect = 0
while i < len(P):
    q = P[i]; n = PGOF[i]; t = q['t']
    if q['pic'] and not t.strip():   # 5쪽 12연기 도표 — 한글 파일 그림 개체(PDF 5쪽 그림)
        assert not pages.get(5)
        add(5, f'![#12연기 도표]({IMG})', 'ch', '12연기 도표'); i += 1; continue
    if not t.strip(): i += 1; continue
    s = marked(q['segs']); pt = plain(s).strip()
    if n == 1: skipped.append((n, pt)); i += 1; continue   # 반표제
    if n == 3:   # 속표지
        if q['maxsize'] >= 2400: line = '^^ ' + plain(s)
        elif q['align'] == 'center': line = ':: ' + s
        else: line = s
        add(n, line, None if pages.get(3) else 'ch', '속표지'); i += 1; continue
    if n in (6, 7):   # 분류표
        if pt.startswith('《'):
            add(6, ':: ' + s, 'ch', '12연기의 부분․연결․요소․시간의 분류표'); i += 1; continue
        pv = P[i - 1]['t'].strip()
        gp = max(k for k in pages if pages[k])   # 묶음이 시작한 쪽
        if re.match(r'\d+\. ', pt) or not pv or pages[gp][-1].startswith(':: '):
            add(n, s)
        else:
            pages[gp][-1] += '\n' + s
        i += 1; continue
    if 8 <= n <= 11:
        if pt == '책을 펴내며': add(n, '## ' + pt, 'ch'); i += 1; continue
        if q['align'] == 'right': add(n, '>> ' + s); i += 1; continue
        add(n, s); i += 1; continue
    if 12 <= n <= 16:   # 차례
        if pt.startswith('차례'):
            add(12, '## ' + s, 'ch', '차례'); i += 1; continue
        if pt.startswith('•'):
            toc_rows.append('~'); toc_rows.append(marked(q['segs'], True)); i += 1; continue
        m = re.match(r'(.+?)…+ ?(\d+)$', pt)
        assert m, pt
        ttl, pg = m.group(1).strip(), m.group(2)
        if toc_rows and toc_rows[-1] != '~' and not P[i - 1]['t'].strip(): toc_rows.append('~')
        toc_rows.append(('- ' if re.match(r'\d+회 ', ttl) else '') + f'{ttl} | {pg}')
        i += 1; continue
    if toc_rows:
        add(12, '%% ' + '\n'.join(toc_rows)); toc_rows = []
    m = re.fullmatch(r'법문⁃(\d+)', pt)
    if m:   # 법문 꼬리표 + 15pt 가운데 제목
        lect += 1; assert int(m.group(1)) == lect, pt
        nx = i + 1
        assert P[nx]['align'] == 'center' and P[nx]['size'] == 1500 and PGOF[nx] == n, (pt, P[nx]['t'])
        ttl = plain(marked(P[nx]['segs'])).strip()
        assert s == f'법문⁃{lect}', s
        add(n, f'**법문**⁃{lect}', 'ch', f'법문⁃{lect} : {ttl}'); add(n, '## ' + ttl)
        i = nx + 1; continue
    if n == 447:
        if not any(c[0] == '상좌불교 한국 명상원' for c in chapters): add(n, ':: ' + s, 'ch', '상좌불교 한국 명상원')
        elif P[i - 1]['t'].strip(): pages[n][-1] += '\n' + s
        else: add(n, ':: ' + s)
        i += 1; continue
    if n == 448:
        if not any(c[0] == '판권지' for c in chapters): add(n, s, 'ch', '판권지')
        elif P[i - 1]['t'].strip(): pages[n][-1] += '\n' + s
        else: add(n, s)
        i += 1; continue
    assert q['size'] in (1050, 900, 1000, 1100) or q['align'] != 'both', (i, n, q['size'], pt[:30])
    if q['align'] == 'center': add(n, ':: ' + s); i += 1; continue
    if q['align'] == 'right': add(n, '>> ' + s); i += 1; continue
    add(n, s); i += 1
assert lect == 73, lect

order = [n for n in sorted(pages) if pages[n]]
idx = {k: j for j, k in enumerate(order)}
chapters.sort(key=lambda x: (x[1], x[2]))
toc = []
for t, n, j, a in chapters: toc.append(dict(title=t, page=idx[n] + 1, sub=False, **({'at': a} if j > 0 else {})))
body = ''
for n in order:
    lab = f'{n}쪽' if PMIN <= n <= PMAX else ''
    body += f"=== {lab} ===\n\n" + '\n\n'.join(pages[n]) + '\n\n'
body = body.rstrip() + '\n'
FX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dl0053_fixes.json')
for a, b, _ in (json.load(open(FX)) if os.path.exists(FX) else []):
    assert body.count(a) or body.count(b), a
    body = body.replace(a, b)
    ta, tb = re.sub(r'^## ', '', a), re.sub(r'^## ', '', b)
    for t in toc:   # 장 이름(읽기 목차)도 같게
        t['title'] = t['title'].replace(ta, tb)
        if 'at' in t: t['at'] = t['at'].replace(ta, tb)
# 12연기 도표 그림 — PDF 5쪽에 든 그림 그대로
imgs = d[4].get_images()
assert len(imgs) == 1
x = d.extract_image(imgs[0][0]); assert x['ext'] == 'jpeg'
open(os.path.join(REPO, 'public' + IMG), 'wb').write(x['image'])
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': IMAGES, 'say': SAY, 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
print('장', len(chapters), '쪽', len(order), '쪽 번호', PMIN, '~', PMAX, '→', out)
print('넣지 않은 글:', skipped)
