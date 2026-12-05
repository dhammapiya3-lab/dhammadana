"""『보니, 거기 세상이 있다』(DL-0049, 아신 자띨라 사야도와의 면담, 묘원 편주해, (주)행복한 숲 1판 2005) → content/texts/DL-0049.json
  python3 tools/hwp2text_dl0049.py 책.hwp 책.pdf
  (다음에 python3 tools/split_chapters.py --write)

글은 한글(HWP) 파일에서, 쪽은 PDF 에서 (운영자 요청, 2026-12-05 — DL-0043·0044·0047 과 같은 방식).
- PDF 는 한글 파일에서 Hancom PDF 로 내보낸 344쪽(책 크기 430×637pt) — 글자층에 낱말 사이 빈칸이 빠져 글로는 쓰지 않음.
  PDF 쪽 = 인쇄 쪽(쪽 아래 숫자). 번호가 인쇄되지 않은 쪽도 앞뒤 번호 사이면 번호를 넣음, 앞쪽(1~4)·끝 판권 쪽은 이름 없음.
- 쪽 나눔: 한글 파일의 한글 글자를 차례대로 PDF 쪽마다 그 쪽 한글 글자 수만큼 나누고 쪽마다 글자 모음이 같은지 확인(다르면 멈춤).
- 장: 15pt 가운데 제목(면담 장 30개). 그 위의 꾸밈 줄 '보/니/거/기/세/상/이/있/다'(8.5pt)는 넣지 않음.
  '글을 시작하며'·'글을 마치며'(8.5pt 꼬리표) + 15pt 제목 → 장 '글을 시작하며 : 미얀마를 향해'.
  '부록 N'(8.5pt) + 12pt 제목 → 장 '부록 N : 제목'. 16쪽 면담 머리글('보니, 거기 세상이 있다' + 안내), 291쪽 부록 표지, 판권지도 장.
- 차례(12~13쪽, '제목_쪽')는 한 화면 %% 차례 '제목 | 쪽'(인쇄된 '_' 꼴 그대로), 13쪽 위 '보니, 거기 세상이 있다_차례' 머리글은 뺌.
- 빈 문단 없이 이어진 한 줄짜리 문단끼리(목록 줄)는 한 문단 안 줄 바꿈 — '문_'·'답_'·'주해_' 로 시작하거나 앞 줄이 '다.' 로 끝나면 새 문단.
- 부록 3 의 '1. 무엇을 할 때 알았는가?' 등 4개(앞 목록과 같은 글로 시작하는 절)는 ## 소제목.
- 한컴 글꼴 안 글자 U+F0854·U+F0855 는 『 』 로.
- 굵게 **…**. 글자는 한글 파일 그대로 (U+3000·탭은 빈칸, 줄 끝 빈칸은 뺌).
"""
import sys, os, re, json, bisect, collections
import xml.etree.ElementTree as ET, subprocess
import fitz

HWP, PDF = sys.argv[1], sys.argv[2]
BK, ED = 'DL-0049', '1판'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0049'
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
                elif e.tag == 'FieldHyperLink':   # 판권지의 누리집 주소
                    for x in e.iter('Text'): segs.append((x.text or '', x.get('charshape-id')))
        ps = PSH[int(p.get('parashape-id'))]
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
print('쪽마다 한글 글자 모음이 PDF 와 같음:', NPG, '쪽, 한글', len(stream))
# 인쇄된 쪽 번호(쪽 맨 아래 숫자 줄)
printed = set()
for n in range(1, NPG + 1):
    for b in d[n - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(s['text'] for s in l['spans']).strip()
            if t == str(n) and l['bbox'][1] > 560: printed.add(n)
PMIN, PMAX = min(printed), max(printed)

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
    out = out.replace('\u3000', ' ').replace('\t', ' ').replace('\U000f0854', '『').replace('\U000f0855', '』')   # 한컴 글꼴 안의 겹낫표
    out = re.sub(r'\*\*(\s+)\*\*', r'\1', out)
    return '\n'.join(re.sub(r'(?<=\S) {2,}', ' ', x).strip() for x in out.split('\n'))
def plain(s): return re.sub(r'\*\*', '', s)

pages = collections.OrderedDict()
chapters, subs = [], []
def add(n, s, kind=None, title=None):
    pages.setdefault(n, []).append(s)
    if kind: (chapters if kind == 'ch' else subs).append((title or plain(re.sub(r'^(## |\^\^ |:: )', '', s)), n, len(pages[n]) - 1, plain(re.sub(r'^(## |\^\^ |:: )', '', s)).strip()[:20]))

skipped, toc_rows = [], []
APP3 = ('1. 무엇을 할 때 알았는가?', '2. 무엇을 대상으로 알았는가?', '3. 무엇을 어떻게 알아차렸는가?', '4. 그래서 무엇을 알았는가?')
app3_seen = set(); app3_list = False
label = None   # 바로 앞의 작은 꼬리표('글을 시작하며'·'부록 1')
last = None
i = 0
while i < len(P):
    q = P[i]; n = PGOF[i]; t = q['t']
    if not t.strip(): last = None; i += 1; continue
    s = marked(q['segs']); pt = plain(s).strip()
    if n == 1: skipped.append((n, pt)); i += 1; continue   # 1쪽 반표제 — 3쪽 속표지와 겹쳐 넣지 않음
    if pt == '보/니/거/기/세/상/이/있/다': skipped.append((n, pt)); i += 1; continue
    if n == 3:
        add(n, ('^^ ' + plain(s)) if q['maxsize'] >= 1500 else (':: ' + s), None if pages.get(3) else 'ch', '속표지')
        i += 1; continue
    if n in (12, 13):   # 차례
        if pt.startswith('차례_'): add(12, '## 차례', 'ch'); i += 1; continue
        if pt.endswith('_차례'): skipped.append((n, pt)); i += 1; continue
        m = re.match(r'(.+)_(\d+)$', pt)
        toc_rows.append((m.group(1).strip(), m.group(2)) if m else (pt, None)); i += 1; continue
    if toc_rows:
        add(12, '%% ' + '\n'.join(f'{a} | {b}' if b else a for a, b in toc_rows)); toc_rows = []
    if q['align'] == 'center' and q['size'] == 850 and len(pt) <= 12 and re.match(r'(글을 시작하며|글을 마치며|부록 \d)$', pt):
        label = (n, pt); i += 1; continue
    if q['align'] == 'center' and q['maxsize'] >= 1200 and len(pt) <= 30:
        ttl = re.sub(r'\s+', ' ', plain(s)).strip()
        if label:
            add(label[0], ':: ' + label[1], 'ch', label[1] + ' : ' + ttl); add(n, '## ' + ttl); label = None
        else:
            add(n, '## ' + ttl, 'ch')
        last = None; i += 1; continue
    if n == 15 and pt == '보니, 거기 세상이 있다':   # 면담 머리 쪽(10.7pt 큰 제목)
        add(n, '^^ ' + pt, 'ch'); last = None; i += 1; continue
    if n in (15, 16) and q['align'] == 'center':
        if last and last[0] == n and last[1] == i - 1: pages[n][-1] += '\n' + s
        else: add(n, ':: ' + s)
        last = (n, i); i += 1; continue
    if n == 291:   # 부록 표지의 목록
        if pages.get(n) and pages[n][-1].startswith(':: '): pages[n][-1] += '\n' + s
        else: add(n, ':: ' + s)
        i += 1; continue
    if n >= 343 and q['align'] == 'center' and not any(c[0] == '판권지' for c in chapters):
        add(n, ':: ' + s, 'ch', '판권지'); last = (n, i); i += 1; continue
    if not app3_list and n >= 318 and pages.get(n) and plain(pages[n][-1]).endswith(APP3[-1]): app3_list = True
    if pt in APP3 and app3_list and pt not in app3_seen:
        # 부록 3: 처음 목록(1~4 한 묶음)이 나온 뒤 같은 글로 시작하는 절 제목
        app3_seen.add(pt); add(n, '## ' + plain(s), 'sub'); last = None; i += 1; continue
    if re.fullmatch(r'[*\s]+', pt):   # 문답과 주해 사이 꾸밈 '* * *' (굵게 표시는 넣지 않음)
        add(n, ':: * * *'); last = None; i += 1; continue
    if q['align'] == 'center':
        if last and last[0] == n and last[1] == i - 1 and pages[n][-1].startswith(':: '): pages[n][-1] += '\n' + s
        else: add(n, ':: ' + s)
        last = (n, i); i += 1; continue
    if q['align'] == 'right':
        add(n, '>> ' + s); last = None; i += 1; continue
    pv = plain(pages[n][-1]).rstrip() if last and pages.get(n) else ''
    if (last and last[0] == n and last[1] == i - 1 and P[i - 1]['nl'] == 1 and q['nl'] == 1
            and not re.match(r'(문|답|주해)_', pt) and not re.match(r'(문|답|주해)_', pv.split('\n')[-1]) and not pv.endswith('다.') and not pages[n][-1].startswith(('## ', ':: ', '>> '))):
        pages[n][-1] += '\n' + s; last = (n, i); i += 1; continue
    add(n, s); last = (n, i); i += 1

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
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [], 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
print('장', len(chapters), '소제목', len(subs), '쪽', len(order), '쪽 번호', PMIN, '~', PMAX, '→', out)
print('넣지 않은 글:', collections.Counter(p for _, p in skipped).most_common(5), len(skipped))
