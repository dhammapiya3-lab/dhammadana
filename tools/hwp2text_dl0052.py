"""『대념처경 주석서 3 — 심념처·법념처』(DL-0052, 묘원, (주)도서출판 행복한 숲 1판 2011) → content/texts/DL-0052.json
  python3 tools/hwp2text_dl0052.py 책.hwp 책.pdf
  (2권 도구 hwp2text_dl0051.py 를 옮긴 것 — 3권: PDF 424쪽, 3쪽 속표지·4쪽 예경문·5~8쪽 차례, 쪽 이름 9~422,
   묶음 표지 9·275·283·309·333·347·379·417쪽, 423쪽 명상원 안내·424쪽 판권지)
  (다음에 python3 tools/split_chapters.py --write)

글은 한글(HWP) 파일에서, 쪽은 PDF 에서 (운영자 요청, 2026-12-05 — DL-0043·0044·0047·0049 와 같은 방식).
- PDF 는 한글 파일에서 Hancom PDF 로 내보낸 368쪽(책 크기 483×679pt) — 본문 글자층에 낱말 사이 빈칸이 빠져 글로는 쓰지 않음.
  PDF 쪽 = 인쇄 쪽(쪽 아래 숫자 5~365). 번호가 인쇄되지 않은 묶음 표지·빈 쪽도 5~365 사이면 번호를 넣음, 앞쪽(1~4)·끝(366~368)은 이름 없음.
- 쪽 나눔: 한글 파일의 한글 글자를 차례대로 PDF 쪽마다 그 쪽 한글 글자 수만큼 나누고 쪽마다 글자 모음이 같은지 확인(다르면 멈춤).
- 한글 파일 문단 하나 = 사이트 문단 하나(인쇄본도 문단마다 첫 줄을 들여 씀; 빈 문단은 문단 사이 간격일 뿐).
- 넣지 않음: 1쪽 반표제('대념처경 주석서 / ❷').
- 2권: 3쪽 속표지, 5~8쪽 차례, 묶음 표지(9·95·199·243·257·313쪽 — 20pt '마음을 알아차림[心念處]'·'심념처 수행' + 16pt '－…'),
  410~413쪽 부록 도표 두 개(한글 파일 표 → 그림 tools/dl0051_tables.py, 소리 글 say), 415쪽 명상원 안내, 416쪽 판권지.
  쪽 이름 9~413(9쪽 묶음 표지·413쪽 도표 끝은 번호가 인쇄되지 않음).
- (아래는 1권 도구에서 옮겨 온 설명)
- 장: 3쪽 속표지, 4쪽 예경문, 5쪽 '책을 펴내며'(16pt), 9~12쪽 차례, 13쪽 '대념처경 원문'(인쇄된 차례 이름 — 쪽 위 굵은 '원문' 꼬리표는
  ':: **원문**' 로 남김), 묶음 표지(20pt 가운데 — 대념처경 개요·서언·몸을 알아차림[身念處] + 16pt '－들숨과 날숨을…' 등),
  366~367쪽 상좌불교 한국 명상원 안내, 368쪽 판권지.
  원문 안의 16pt 가운데 제목·12pt 번호 제목('1. 들숨과 날숨을…') → ## 소제목(읽기 목차), 11.5pt '1) 괴로움의…' → ## 만.
  법문 '▣ 제N회 법문'(12pt) → ## 소제목(읽기 목차), 그 뒤 잠언과 본문 사이 '◈◈◈◈◈' 는 ':: '.
- 차례(9~12쪽)는 한 화면 %% 차례: '제목․쪽'·'제목……… 쪽' → '제목 | 쪽', PDF 왼쪽 자리 99pt 줄(법문·2·3권 항목)은 '- ',
  2·3권 머리 '‖대념처경 주석서 ❷' 앞은 '~' 간격. '부록︳도표' 의 '︳' 는 그대로(인쇄된 글자).
- 한컴 글꼴 안 글자 U+F0854·U+F0855 는 『 』 로. 굵게 **…**(속표지·꼬리표 몇 곳뿐). U+3000·탭은 빈칸, 줄 끝 빈칸은 뺌.
"""
import sys, os, re, json, bisect, collections
import xml.etree.ElementTree as ET, subprocess
import fitz

HWP, PDF = sys.argv[1], sys.argv[2]
BK, ED = 'DL-0052', '1판'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0052'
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
        tbs = list(p.iter('TableControl'))
        if tbs:   # 부록 도표 — 칸 글을 칸 차례(위→아래)대로 이어 쪽 나눔에 씀, 화면에는 그림(tools/dl0051_tables.py)
            cells = [(int(c.get('row')), int(c.get('col')), ' '.join(''.join(x.text or '' for x in pp.iter('Text')).strip() for pp in c.iter('Paragraph')).strip()) for c in tbs[0].iter('TableCell')]
            P.append(dict(segs=[], align='both', t=' '.join(x for _, _, x in cells), nl=1, size=0, maxsize=0, table=cells)); continue
        q = dict(segs=segs, align=ps.get('align'), t=''.join(s for s, c in segs), nl=len(p.findall('LineSeg')))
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
# 한글이 없는 문단(예경문 로마자 줄 등)은 앞 쪽·다음 쪽 가운데 PDF 글자에 그 글이 있는 쪽으로
sq = lambda x: re.sub(r'\s+', '', x)
for i, q in enumerate(P):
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
PMIN, PMAX = 9, 422   # 9쪽 묶음 표지(차례에 '……… 9')·413쪽 도표 끝('< 제3권에 계속 >')은 번호가 인쇄되지 않음
assert min(printed) == 10 and max(printed) == 422, (min(printed), max(printed))
# 차례 쪽 줄의 왼쪽 자리(한글만 남긴 글 → x)
TOCX = {}
for n in range(5, 9):
    for b in d[n - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans'])
            TOCX[re.sub(r'[^가-힣0-9]', '', t)] = l['bbox'][0]

def marked(segs):
    chars = []
    for s_, c in segs:
        b = csf(c)[1] if c else False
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
        a = plain(re.sub(r'^(## |\^\^ |:: )', '', s)).strip()[:20]
        (chapters if kind == 'ch' else subs).append((title or plain(re.sub(r'^(## |\^\^ |:: )', '', s)), n, len(pages[n]) - 1, a))

skipped, toc_rows = [], []
IMAGES, SAY = [], {}
i = 0
while i < len(P):
    q = P[i]; n = PGOF[i]; t = q['t']
    if not t.strip(): i += 1; continue
    if q.get('table'):
        k = sum(1 for x in P[:i] if x.get('table')) + 1
        cap = next(plain(marked(P[j]['segs'])).strip() for j in range(i - 1, 0, -1) if P[j]['t'].strip())
        img = f'/uploads/{BK}-table{k}.png'
        IMAGES.append(dict(image=img, caption=''))
        SAY[img] = '\n'.join(re.sub(r'\s+', ' ', x) for _, _, x in q['table'] if x.strip())
        add(n, f'![#{cap.replace("<", "").replace(">", "")}]({img})'); i += 1; continue
    s = marked(q['segs']); pt = plain(s).strip()
    if re.match(r'<도표 \d>', pt):
        add(n, '## ' + pt, 'sub'); i += 1; continue
    if n == 1: skipped.append((n, pt)); i += 1; continue   # 반표제 — 3쪽 속표지와 겹쳐 넣지 않음
    if n == 3:
        add(n, ('^^ ' + plain(s)) if q['maxsize'] >= 3000 else (':: ' + s), None if pages.get(3) else 'ch', '속표지'); i += 1; continue
    if n == 4:
        if pages.get(4): pages[4][-1] += '\n' + s
        else: add(n, ':: ' + s, 'ch', '예경문')
        i += 1; continue
    if 5 <= n <= 8:   # 차례
        if pt.startswith('차례‖'): add(5, '## ' + plain(s), 'ch', '차례'); i += 1; continue
        if pt.startswith('‖'): toc_rows.append(('~', None, 0)); toc_rows.append((pt, None, 0)); i += 1; continue
        m = re.match(r'(.+?)(?:․|……… ?)(\d+)$', pt)
        ttl, pg = (m.group(1).strip(), m.group(2)) if m else (pt, None)
        x = TOCX.get(re.sub(r'[^가-힣0-9]', '', pt))
        if x is None: sys.exit('차례 줄 자리를 못 찾음: ' + pt)
        toc_rows.append((ttl, pg, 1 if x > 90 else 0)); i += 1; continue
    if toc_rows:
        add(5, '%% ' + '\n'.join(a if a == '~' else ('- ' * lv + (f'{a} | {b}' if b else a)) for a, b, lv in toc_rows)); toc_rows = []
    if q['align'] == 'center' and q['size'] >= 1900:   # 원문 제목·묶음 표지
        if False:
            pass
        else:
            nx = next((k for k in range(i + 1, len(P)) if P[k]['t'].strip()), None)
            if nx is not None and P[nx]['align'] == 'center' and P[nx]['size'] == 1600 and PGOF[nx] == n:
                s2 = plain(marked(P[nx]['segs'])).strip()
                add(n, '^^ ' + plain(s), 'ch', plain(s).strip() + ' ' + s2.replace('－', '－ ', 1)); add(n, ':: ' + s2)
                i = nx + 1; continue
            add(n, '^^ ' + plain(s), 'ch')
        i += 1; continue
    if n == 13 and pt == '원문' and not pages.get(13):
        add(n, ':: ' + s, 'ch', '대념처경 원문'); i += 1; continue
    if q['align'] == 'center' and q['size'] in (1300, 1200) and 13 <= n <= 14:   # 원문 부제
        add(n, ':: ' + s); i += 1; continue
    if q['align'] == 'center' and q['size'] == 1600:
        if n == 5: add(n, '## ' + plain(s), 'ch')
        else: add(n, '## ' + plain(s), 'sub')
        i += 1; continue
    if q['size'] == 1200 and q['align'] == 'both' and re.match(r'\d+\. ', pt) and 13 <= n <= 60:
        add(n, '## ' + plain(s), 'sub'); i += 1; continue
    if q['size'] == 1150 and re.match(r'\d+\) ', pt):
        add(n, '## ' + plain(s)); i += 1; continue
    if re.fullmatch(r'▣ 제\d+회 법문', pt):
        add(n, '## ' + pt, 'sub'); i += 1; continue
    if n == 423 and q['align'] == 'center':
        if pages.get(n) and pages[n][-1].startswith(':: ') and P[i - 1]['t'].strip(): pages[n][-1] += '\n' + s
        else: add(n, ':: ' + s, None if any(c[0] == '상좌불교 한국 명상원' for c in chapters) else 'ch', '상좌불교 한국 명상원')
        i += 1; continue
    if n == 424:
        if not any(c[0] == '판권지' for c in chapters): add(n, s, 'ch', '판권지')
        elif P[i - 1]['t'].strip(): pages[n][-1] += '\n' + s
        else: add(n, s)
        i += 1; continue
    if q['align'] == 'center':
        add(n, ':: ' + s); i += 1; continue
    if q['align'] == 'right':
        add(n, '>> ' + s); i += 1; continue
    pv = next((k for k in range(i - 1, -1, -1) if P[k]['t'].strip()), None)
    if pv is not None and P[pv]['t'].rstrip().endswith('-') and re.match(r'[a-zā-ṭ]', pt) and pages.get(n):
        pages[n][-1] += s; i += 1; continue   # 204쪽 'bhavañga-' / 'citta' — 한글 파일만 엔터로 나뉨, 인쇄본은 한 문단
    add(n, s); i += 1

chapters.sort(key=lambda x: (x[1], x[2]))
order = [n for n in sorted(pages) if pages[n]]
idx = {k: j for j, k in enumerate(order)}
toc = []
for t, n, j, a in chapters: toc.append(dict(title=t, page=idx[n] + 1, sub=False, **({'at': a} if j > 0 else {})))
for t, n, j, a in subs: toc.append(dict(title=t, page=idx[n] + 1, sub=True, **({'at': a} if j > 0 else {})))
posd = {(t, idx[n] + 1): j for t, n, j, a in chapters + subs}
toc.sort(key=lambda x: (x['page'], posd.get((x['title'], x['page']), 0), x['sub']))
body = ''
for n in order:
    lab = f'{n}쪽' if PMIN <= n <= PMAX else ''
    body += f"=== {lab} ===\n\n" + '\n\n'.join(pages[n]) + '\n\n'
body = body.rstrip() + '\n'
# 운영자가 정한 교정(2026-12-05) — 도표 글(say)·본문 모두. 고칠 글이 꼭 있어야 함(없으면 멈춤)
FX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dl0052_fixes.json')
for a, b, _ in (json.load(open(FX)) if os.path.exists(FX) else []):
    n = body.count(a) + sum(v.count(a) for v in SAY.values())
    assert n or (body.count(b) + sum(v.count(b) for v in SAY.values())), a
    body = body.replace(a, b); SAY = {k: v.replace(a, b) for k, v in SAY.items()}
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': IMAGES, 'say': SAY, 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
print('장', len(chapters), '소제목', len(subs), '쪽', len(order), '쪽 번호', PMIN, '~', PMAX, '→', out)
print('넣지 않은 글:', skipped)
