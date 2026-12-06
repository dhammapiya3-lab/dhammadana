"""『와서 보라 — 위빠사나 수행 문답집』(DL-0056, 묘원 지음, 행복한 숲 초판 2010)
  → content/texts/DL-0056.json
  python3 tools/hwp2text_dl0056.py 책.hwp 책.pdf
  (다음에 python3 tools/split_chapters.py --write)

글은 한글(HWP) 파일에서, 쪽은 PDF 에서 (운영자 요청, 2026-12-06 — 『12연기 2』(DL-0054) 도구를 옮긴 것).
- PDF 는 한글 파일에서 내보낸 349쪽(419×595pt). PDF 쪽 = 인쇄 쪽 - 2 (PDF 7쪽 = 머리글 9쪽, PDF 349쪽 = 후기 351쪽).
  인쇄본 1~2쪽(반표제 등)과 판권지는 PDF 에 없음. 쪽 이름은 9~351, 속표지(PDF 1쪽 = 3쪽)·차례(PDF 3~6쪽 = 5~8쪽)는
  쪽 번호가 인쇄되지 않았고 인쇄된 차례도 머리글 9쪽부터 세므로 이름 없음.
- 쪽 나눔: 한글 파일의 한글 글자를 차례대로 PDF 쪽마다 그 쪽 한글 글자 수만큼 나누고 쪽마다 글자 모음이 같은지 확인(다르면 멈춤).
  PDF 쪽 아래 꼬리글('머리글ㆍ9'·'20ㆍ와서 보라')은 한글 파일 본문에 없으므로 셈에서 뺌.
- 한글 파일 문단 하나 = 사이트 문단 하나(빈 문단은 문단 사이 간격).
- 장: 속표지 · 차례(%% 한 화면, 'N. …' 줄은 '- ', 빈 문단 자리는 '~') · 머리글 · 제1장 위빠사나란 무엇인가 · 제2장 수행 · 제3장 삶 ·
  부록＿마음을 알아차리는 수행에 대하여 · 후기. 장 표지('제1장' + 18pt 장 이름)는 ':: 제1장' / '^^ 장 이름'(화면에서는 chDups 로 숨음).
  문답 하나하나(16pt 가운데 제목)는 '## 제목' 소제목 + 읽기 목차의 아랫단계(sub). 제목 글은 인쇄된 그대로
  (번호가 붙은 제목·안 붙은 제목이 섞여 있음 — 인쇄본 그대로).
  머리글·부록 안의 '1'·'2' 13pt 가운데 번호는 '## 1'.
- 들여 쓴 묶음 '++ ': 왼쪽 여백만 있는 인용 문단(문단 모양 25 — 4곳)과 매달린 들여쓰기 번호 목록(문단 모양 46)이 든 번호 줄 묶음
  (같은 묶음의 한 줄짜리 항목도 — 인쇄본에서 같은 자리).
- '♣ ♣ ♣'(문과 답 사이) 가운데 줄은 ':: ', '묘원 올림'·'편집부 합장'은 '>> '.
- 굵게: 속표지의 '위빠사나 수행 문답집'·'묘원 지음'(PDF 에서 덧그린 굵은 글자)·'행복한 숲'(굵은 글꼴)만. '문∥'·'답∥' 은 인쇄본이
  회색 글자일 뿐 굵지 않아 표시하지 않음(색 글자는 표시하지 않는 원칙).
- 한컴 글꼴 안 글자 U+F0854·U+F0855 는 『 』 로. U+3000·탭은 빈칸, 줄 앞뒤 빈칸은 빼고 줄 가운데 여러 칸 빈칸은 한 칸.
"""
import sys, os, re, json, bisect, collections
import xml.etree.ElementTree as ET, subprocess
import fitz

HWP, PDF = sys.argv[1], sys.argv[2]
BK, ED = 'DL-0056', '초판'
OFF = 2                      # 인쇄 쪽 = PDF 쪽 + 2
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0056'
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
        q = dict(segs=segs, align=ps.get('align'), t=''.join(s for s, c in segs), psh=p.get('parashape-id'),
                 pic=bool(list(p.iter('GShapeObjectControl'))))
        assert not q['pic']
        cnt = collections.Counter()
        for s, c in segs:
            if c: cnt[csf(c)[0]] += len(s.strip())
        q['size'] = cnt.most_common(1)[0][0] if cnt else 0
        q['maxsize'] = max(cnt) if cnt else 0
        P.append(q)

# 들여 쓴 묶음(++): 왼쪽 여백만 있는 인용 문단(문단 모양 25 — 경전·스승 말씀 인용 4곳)과
# 매달린 들여쓰기 번호 목록(문단 모양 46)이 든 번호 문단 줄(인쇄본에서 1~3 처럼 한 줄짜리 항목도 같은 자리)
INDENT = set(i for i, q in enumerate(P) if q['psh'] == '25')
NUM = re.compile(r'\d+\. ')
k = 0
while k < len(P):
    if P[k]['t'].strip() and NUM.match(P[k]['t']):
        run = [k]
        while run[-1] + 1 < len(P) and P[run[-1] + 1]['t'].strip() and NUM.match(P[run[-1] + 1]['t']): run.append(run[-1] + 1)
        if any(P[j]['psh'] == '46' for j in run): INDENT.update(run)
        k = run[-1] + 1
    else: k += 1
assert all(P[j]['psh'] in ('25', '46', '16') for j in INDENT)
assert not [j for j, q in enumerate(P) if q['psh'] == '46' and j not in INDENT]

# ---- 쪽 나눔 ----
H = re.compile('[가-힣]')
d = fitz.open(PDF)
NPG = d.page_count
FOOT_Y = 530
def pdfchars(n):
    out = []
    for b in d[n - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            if l['bbox'][1] > FOOT_Y: continue      # 쪽 아래 꼬리글
            out += [c for s in l['spans'] for c in s['text'] if H.match(c)]
    return out
printed = {}
for n in range(1, NPG + 1):   # 꼬리글의 쪽 번호
    for b in d[n - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            if l['bbox'][1] > FOOT_Y:
                t = ''.join(s['text'] for s in l['spans'])
                m = re.match(r'^\s*(\d+)\s*ㆍ', t) or re.search(r'ㆍ\s*(\d+)\s*$', t)
                assert m, (n, t)
                printed[n] = int(m.group(1))
for n, v in printed.items(): assert v == n + OFF, (n, v)
print('쪽 번호가 인쇄된 쪽(인쇄 쪽)', min(printed.values()), '~', max(printed.values()), '— 모두 PDF 쪽 +', OFF)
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

def clean(s):
    s = s.replace('　', ' ').replace('\t', ' ').replace('\U000f0854', '『').replace('\U000f0855', '』')
    return '\n'.join(re.sub(r'(?<=\S) {2,}', ' ', x).strip() for x in s.split('\n'))
def plain(s): return re.sub(r'\*\*', '', s)

pages = collections.OrderedDict()
chapters, subs = [], []
def add(n, s, kind=None, title=None):
    pages.setdefault(n, []).append(s)
    if kind:
        a = plain(re.sub(r'^(## |\^\^ |:: |>> )', '', s)).strip()[:20]
        (chapters if kind == 'ch' else subs).append((title or plain(re.sub(r'^(## |\^\^ |:: )', '', s)).strip(), n, len(pages[n]) - 1, a))

toc_rows = []
heads = []    # (장, 문답 제목) — 인쇄된 차례와 견줌
i = 0
while i < len(P):
    q = P[i]; n = PGOF[i]; t = q['t']
    if not t.strip(): i += 1; continue
    s = clean(t); pt = s.strip()
    if n == 1:   # 속표지
        if pt in ('위빠사나 수행 문답집', '묘원 지음', '행복한 숲'):
            add(n, ':: **' + pt + '**', None if pages.get(1) else 'ch', '속표지')
        elif pt == '와서':
            assert clean(P[i + 1]['t']) == '보라'
            add(n, '^^ 와서\n보라'); i += 2; continue
        else: sys.exit('속표지 ' + pt)
        i += 1; continue
    if 3 <= n <= 6:   # 차례
        if pt == '차례':
            add(3, '## 차례', 'ch', '차례'); i += 1; continue
        m = re.match(r'(.+?)…+ ?(\d+)$', pt)
        assert m, pt
        ttl, pg = m.group(1).strip(), m.group(2)
        if toc_rows and toc_rows[-1] != '~' and not P[i - 1]['t'].strip(): toc_rows.append('~')
        toc_rows.append(('- ' if re.match(r'\d+\. ', ttl) else '') + f'{ttl} | {pg}')
        i += 1; continue
    if toc_rows:
        add(3, '%% ' + '\n'.join(toc_rows)); toc_rows = []
    if q['align'] == 'center' and q['size'] == 1600 and pt in ('머리글', '후기'):
        add(n, '## ' + pt, 'ch', pt); i += 1; continue
    if q['align'] == 'center' and q['size'] == 1500 and pt.startswith('부록'):
        add(n, '## ' + pt, 'ch', pt); i += 1; continue
    m = re.fullmatch(r'제(\d)장', pt)
    if m and q['align'] == 'center':   # 장 표지
        nx = i + 1
        assert P[nx]['align'] == 'center' and P[nx]['size'] in (1600, 1800) and PGOF[nx] == n
        ttl = clean(P[nx]['t']).strip()
        add(n, ':: ' + pt, 'ch', f'{pt} {ttl}'); add(n, '^^ ' + ttl)
        i = nx + 1; continue
    if q['align'] == 'center' and q['size'] == 1300 and re.fullmatch(r'\d', pt):
        add(n, '## ' + pt); i += 1; continue
    if q['align'] == 'center' and q['size'] == 1600:   # 문답 제목
        add(n, '## ' + pt, 'sub'); heads.append((chapters[-1][0], pt)); i += 1; continue
    if q['align'] == 'center':
        assert pt == '♣ ♣ ♣', (n, pt)
        add(n, ':: ' + pt); i += 1; continue
    if q['align'] == 'right':
        assert pt in ('묘원 올림', '편집부 합장'), pt
        add(n, '>> ' + pt); i += 1; continue
    assert q['size'] <= 1100 and (q['maxsize'] <= 1100 or re.match(r'[문답]∥', pt)), (i, n, q['size'], pt[:30])
    add(n, ('++ ' if i in INDENT else '') + s); i += 1

order = [n for n in sorted(pages) if pages[n]]
idx = {k: j for j, k in enumerate(order)}
items = sorted([(n, j, t, a, False) for t, n, j, a in chapters] + [(n, j, t, a, True) for t, n, j, a in subs])
toc = []
for n, j, t, a, sb in items: toc.append(dict(title=t, page=idx[n] + 1, sub=sb, **({'at': a} if j > 0 else {})))
body = ''
for n in order:
    pn = n + OFF
    lab = f'{pn}쪽' if pn >= 9 else ''
    body += f"=== {lab} ===\n\n" + '\n\n'.join(pages[n]) + '\n\n'
body = body.rstrip() + '\n'
FX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dl0056_fixes.json')
for a, b, _ in (json.load(open(FX)) if os.path.exists(FX) else []):
    assert body.count(a) or body.count(b), a
    body = body.replace(a, b)
    ta, tb = re.sub(r'^## ', '', a), re.sub(r'^## ', '', b)
    for t in toc:
        t['title'] = t['title'].replace(ta, tb)
        if 'at' in t: t['at'] = t['at'].replace(ta, tb)
# 읽기 목차·책 소개 목차의 문답 이름은 인쇄된 차례 글 그대로('1. 붓다의 깨달음' — 모두 번호가 붙음). 본문 제목은 인쇄본대로
# (번호가 있는 것·없는 것이 섞여 있음) 두고 목차 이름만 (운영자 요청, 2026-12-06 '모두 번호를 달아줘'). 'at' 은 본문 제목 글이라 그대로.
trows = [re.sub(r' \| \d+$', '', r)[2:] for r in re.search(r'^%% (.*?)\n\n', body, re.S | re.M).group(1).split('\n') if r.startswith('- ')]
sb = [t for t in toc if t['sub']]
assert len(trows) == len(sb), (len(trows), len(sb))
for t, r in zip(sb, trows):
    k = lambda x: re.sub(r'[\s\d.()\[\]]', '', x)
    assert k(t['title']) == k(r) or t['title'] in ('위빠사나의 지혜와 사마타 지혜',), (t['title'], r)
    t['title'] = r
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [], 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
print('장', len(chapters), '문답', len(subs), '쪽', len(order), '→', out)
json.dump(heads, open(os.path.join(WORK, 'heads.json'), 'w'), ensure_ascii=False)
