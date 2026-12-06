"""『거미줄에 걸리지 않는 바람처럼 가라』(DL-0061, 묘원 지음, 행복한 숲 1판 2015)
  → content/texts/DL-0061.json
  python3 tools/hwp2text_dl0061.py 책.hwp 책.pdf
  (다음에 python3 tools/split_chapters.py --write → python3 tools/join_pagewords.py --scan DL-0061)

글은 한글(HWP) 파일에서, 쪽은 PDF 에서 (운영자 요청, 2026-12-07 — 『물 위에 떠있는 공처럼』(DL-0060) 도구를 옮긴 것).
- 운영자가 준 파일은 인쇄본(469쪽)이 아니라 원고: 한글 파일 '거미줄에 걸리지 않는 바람처럼 가라.hwp' 와
  그것을 Microsoft Print To PDF 로 내보낸 A4 200쪽 PDF(글자층의 문장부호가 줄 뒤로 따로 빠져 글은 한글 파일에서).
- 쪽 이름: 종이책(469쪽) 쪽 번호 기준 (운영자 요청, 2026-12-07 '실제 인쇄된 책 쪽수 기준으로') — 알 수 있는 것은 장마다
  시작하는 쪽뿐이라(PRINT_PG, 운영자가 알려 줌) 장 첫 쪽 12개에만 'N쪽', 나머지 쪽은 이름 없음(===  ===).
  원고 PDF 쪽 아래 '- N -'(원고 쪽 번호)는 쪽 이름으로 쓰지 않음(쪽 나눔에만 씀). 장이 쪽 중간에서 시작하면 도구가 그 쪽을 둘로 나눔(앞은 이름 없음).
  쪽 번호는 장과 그 장 첫째 글까지만 보이게, 둘째 글이 같은 쪽에 있으면 거기서 새 쪽(이름 없음)으로 나눔 (운영자 요청, 2026-12-07).
- 쪽 나눔: 한글 파일의 한글 글자를 차례대로 PDF 쪽마다 그 쪽 한글 글자 수만큼 나누고 쪽마다 글자 모음이 같은지 확인(다르면 멈춤).
  문단은 시작한 쪽에 둠.
- 한글 파일 문단(엔터) 하나 = 사이트 문단 하나(산문). 빈 문단은 건너뜀. 단, 빈 문단 없이 바로 이어진 두 문단 2곳(57. 자각 '…하지 않는다. / 하지만…',
  322. 인간의 무게 '…것이다. / 인간이 가진…')은 PDF 에서 문단 사이가 벌어지지 않아(꽉 찬 줄 다음) 한 문단으로 이음(빈칸 하나). 문단 안 강제 줄 바꿈은 '289. 아침에'의 '깼을 ⏎때의' 한 곳뿐 — 문장 가운데라 빼고 이음.
- 속표지: 원고에 없음 — 운영자 요청으로 표지와 같은 배치(가운데 정렬): '^^ 거미줄에 걸리지 않는⏎바람처럼 가라' · ':: 묘원' · ':: 행복한 숲'.
- 차례: 원고에 없음 — 운영자가 알려 준 장마다 시작하는 종이책 쪽 번호로 '%% N장. 제목 | 쪽' (머리말 다음).
- 머리말: 원고에 없는 글 — 운영자가 준 글(tools/dl0061/preface.txt)을 맨 앞 '머리말' 장(쪽 이름 없는 쪽)으로, 끝 '묘원 합장' 은 '>> '.
- 장 12개: 원고에는 장 제목이 없고, 인쇄본의 장 나눔(1장 1~33편 … 12장 364~399편)을 운영자가 알려 줌(2026-12-07) — CHAPS.
  장 제목 줄은 본문에 넣지 않음(원고에 없는 글) — 읽기 화면 맨 위 장 제목·읽기 목차로만 보임.
  맨 앞 굵은 큰 글 '5분 명상'(원고 첫 줄)은 넣지 않음 — 운영자 요청(2026-12-07 '소제목은 지워줘').
- 글 제목 'N. 제목'(본문과 같은 글자 모양, 짧은 문단, 번호가 차례대로)은 '## ' 소제목 + 읽기 목차 아랫단계.
  글 1~399편 모두 있음. '34 걱정' 은 번호 뒤 마침표가 없음 — 글자 그대로 둠.
- 굵게: 한글 파일에서 굵은 글은 '5분 명상' 한 줄뿐(뺀 줄) → ** 표시 없음.
- U+00A0·전각 빈칸·탭은 빈칸으로, 문단 앞뒤 빈칸은 빼고 가운데 여러 칸 빈칸은 한 칸.
"""
import sys, os, re, json, bisect, collections
import xml.etree.ElementTree as ET, subprocess
import fitz

HWP, PDF = sys.argv[1], sys.argv[2]
BK, ED = 'DL-0061', '1판'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0061'
os.makedirs(WORK, exist_ok=True)
xmlp = os.path.join(WORK, 'book.xml')
if not os.path.exists(xmlp) or os.path.getmtime(xmlp) < os.path.getmtime(HWP):
    with open(xmlp, 'wb') as f: subprocess.run(['hwp5proc', 'xml', HWP], stdout=f, check=True)
root = ET.parse(xmlp).getroot()
CS = list(root.find('DocInfo').iter('CharShape'))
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
        assert not list(p.iter('GShapeObjectControl')) and not list(p.iter('TableControl'))
        t = ''.join(s for s, c in segs)
        if '\n' in t:   # '…잠에서 깼을 ⏎때의 마음…'(289. 아침에) 문장 가운데 강제 줄 바꿈 하나 — 앞에 빈칸이 있어 빼고 한 문단으로
            assert t.count('\n') == 1 and '깼을 \n때의' in t, t[:80]
            t = t.replace('\n', '')
        bold = sum(len(s.strip()) for s, c in segs if c and csf(c)[1])
        P.append(dict(t=t, bold=bold > 0))

# ---- 쪽 나눔 ----
H = re.compile('[가-힣]')
d = fitz.open(PDF)
NPG = d.page_count
PGNAME = []
for n in range(1, NPG + 1):
    m = re.findall(r'^- (\d+) -$', d[n - 1].get_text(), re.M)
    assert m == [str(n)], (n, m)
    PGNAME.append(f'{n}쪽')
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
print('쪽마다 한글 글자 모음이 PDF 와 같음:', NPG, '쪽, 한글', len(stream))

def clean(s):
    s = s.replace('\xa0', ' ').replace('　', ' ').replace('\t', ' ')
    return re.sub(r'(?<=\S) {2,}', ' ', s).strip()

pages = collections.OrderedDict()
chapters, subs = [], []
REDIR, NAME = {}, {}   # REDIR: 장이 쪽 중간에서 시작하면 그 뒤 글은 새 쪽(n + 0.5)으로 / NAME: 쪽 이름(종이책 쪽 번호)
def K(n): return REDIR.get(n, n)
def add(n, s, kind=None, title=None):
    n = K(n)
    pages.setdefault(n, []).append(s)
    if kind:
        a = re.sub(r'^## ', '', s).strip()[:20]
        (chapters if kind == 'ch' else subs).append((title or re.sub(r'^## ', '', s).strip(), n, len(pages[n]) - 1, a))

HEAD = '5분 명상'
assert clean(P[0]['t']) == HEAD and P[0]['bold']
# 장 12개 — 원고에는 장 제목이 없어 인쇄본의 장 나눔을 운영자가 알려 줌(2026-12-07): {첫 글 번호: 장 이름}.
# 장 이름은 책 소개 목차(contents)의 꼴 'N장. 제목' (9장은 운영자 글의 '아닌다' 대신 목차의 '아니다', 11장은 목차 끝 마침표 없이 운영자 글대로).
CHAPS = {1: '1장. 누가 보는가?', 34: '2장. 지고의 행복', 67: '3장. 깨끗한 행복', 100: '4장. 혼자서 가는 길',
         133: '5장. 해탈로 가는 배', 166: '6장. 만남과 헤어짐', 199: '7장. 사견과 정견', 232: '8장. 행복과 불행',
         265: '9장. 괴로움은 영원한 것이 아니다', 298: '10장. 인간의 무게', 331: '11장. 아름다움과 추함', 364: '12장. 즐거움이 괴로움이다'}
# 머리말 — 원고(한글 파일)에 없는 글, 운영자가 준 글(tools/dl0061/preface.txt, 2026-12-07 '머리말이라는 제목으로 이 글을 앞에 넣어줘').
# 쪽 이름 없는 쪽 하나(쪽 키 0)에 두고, 빈 줄로 문단을 나눔, 끝 '묘원 합장' 은 오른쪽 맞춤(>> 서명).
pre = [clean(x) for x in re.split(r'\n\s*\n', open(os.path.join(REPO, 'tools/dl0061/preface.txt'), encoding='utf-8').read()) if x.strip()]
assert pre[-1] == '묘원 합장' and len(pre) == 11, pre[-1]
# 속표지 — 원고에 없음, 운영자 요청(2026-12-07 '맨 앞에는 표지와 같은 배치로 … 가운데 정렬로 속표지를'): 쪽 이름 없는 쪽(키 -1).
chapters.append(('속표지', -2, 0, None))
add(-2, '^^ 거미줄에 걸리지 않는\n바람처럼 가라'); add(-2, ':: 묘원'); add(-2, ':: 행복한 숲')
chapters.append(('머리말', -1, 0, None))
for x in pre[:-1]: add(-1, x)
add(-1, '>> ' + pre[-1])
# 차례 — 운영자가 알려 준 장마다 시작하는 종이책(469쪽) 쪽 번호(2026-12-07, 운영자 결정 '차례 쪽 만들기').
# 같은 번호를 장 첫 쪽의 쪽 이름으로도 씀. 장 이름은 위 CHAPS 그대로.
PRINT_PG = {1: 18, 34: 56, 67: 94, 100: 132, 133: 168, 166: 206, 199: 244, 232: 282, 265: 320, 298: 358, 331: 396, 364: 434}
chapters.append(('차례', 0, 0, None))
add(0, '## 차례')
add(0, '%% ' + '\n'.join(f'{CHAPS[k]} | {PRINT_PG[k]}' for k in sorted(CHAPS)))
n0 = PGOF[0]
chapters.append((CHAPS[1], n0, 0, None)); NAME[n0] = f'{PRINT_PG[1]}쪽'
# 원고 맨 앞 굵은 큰 글 '5분 명상'은 넣지 않음 (운영자 요청, 2026-12-07 '소제목은 지워줘')
heads, want, JOIN = [], 1, {}
TRE = re.compile(r'^(\d+)\.? \S')
for i in range(1, len(P)):
    q = P[i]; n = PGOF[i]; pt = clean(q['t'])
    if not pt: continue
    assert not q['bold'], (i, pt)
    m = TRE.match(pt)
    if m and len(pt) < 45:
        k = int(m.group(1))
        assert k == want, (i, pt, want)
        want = k + 1
        if k in CHAPS and k > 1:    # 장 시작: 쪽 중간이면 새 쪽으로 나누고, 그 쪽에 종이책 쪽 번호
            if pages.get(n): REDIR[n] = n + 0.5
            chapters.append((CHAPS[k], K(n), 0, None)); NAME[K(n)] = f'{PRINT_PG[k]}쪽'
        if k - 1 in CHAPS and K(n) in NAME:   # 장 둘째 글이 쪽 이름 있는 쪽에 있으면 새 쪽(이름 없음)으로 — 쪽 번호는 장과 첫째 글까지만 (운영자 요청, 2026-12-07)
            REDIR[n] = K(n) + 0.25
        add(n, '## ' + pt, 'sub'); heads.append(pt); continue
    if JOIN and i - 1 in JOIN:          # 빈 문단 없이 바로 이어진 두 문단 — 인쇄본(PDF)에서 문단 사이가 벌어지지 않아 한 문단으로
        k = pages[K(JOIN[i - 1])]; k[-1] += ' ' + pt; continue
    if i + 1 < len(P) and clean(P[i + 1]['t']) and not (TRE.match(clean(P[i + 1]['t'])) and len(clean(P[i + 1]['t'])) < 45):
        JOIN[i] = n
    add(n, pt)
assert want == 400, want
assert len(JOIN) == 2, JOIN   # 57. 자각 '…하지 않는다. / 하지만 수행자는…', 322. 인간의 무게 '…벗어나는 것이다. / 인간이 가진…'

order = [n for n in sorted(pages) if pages[n]]
idx = {k: j for j, k in enumerate(order)}
items = sorted([(n, j, t, a, False) for t, n, j, a in chapters] + [(n, j, t, a, True) for t, n, j, a in subs], key=lambda x: (x[0], x[1], x[4]))
toc = []
for n, j, t, a, sb in items:
    e = dict(title=t, page=idx[n] + 1, sub=sb)
    if j > 0 and a: e['at'] = a
    toc.append(e)
body = ''
for n in order:
    body += (f"=== {NAME[n]} ===\n\n" if n in NAME else "===  ===\n\n") + '\n\n'.join(pages[n]) + '\n\n'
body = body.rstrip() + '\n'
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
old = json.load(open(out)) if os.path.exists(out) else {}
res = {'book': BK, 'edition': ED, 'toc': toc, 'images': [], 'body': body}
for k in ('say', 'ph', 'fn_site', 'p_site'):
    if k in old: res[k] = old[k]
json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
print('장', len(chapters), '글 제목', len(subs), '쪽', len(order), '→', out)
json.dump(dict(heads=heads), open(os.path.join(WORK, 'heads.json'), 'w'), ensure_ascii=False)
