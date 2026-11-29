"""『12연기와 위빠사나』(DL-0047, 우 소바나 사야도 법문, 묘원 편주해, 도서출판 행복한 숲 1판 2006) → content/texts/DL-0047.json
  python3 tools/hwp2text_dl0047.py 책.hwp 책.pdf
  (다음에 python3 tools/split_chapters.py --write)

글은 한글(HWP) 파일에서, 쪽은 PDF 에서 (운영자 요청, 2026-11-29 — DL-0043·0044 와 같은 방식).
- PDF 는 한글 파일을 'Microsoft Print To PDF'로 인쇄한 A4 432쪽 — PDF 쪽 = 인쇄 쪽(차례 '제1장 … 18' = PDF 18쪽).
  숫자·문장부호 일부가 그림 조각이라 글로는 쓰지 않음. 쪽 위 머리글('∥제1장'·'∥수행자가 가져야 할…')은 뺌.
- 쪽 나눔: 한글 파일의 한글 글자를 차례대로 PDF 쪽마다 그 쪽 한글 글자 수만큼 나누고 쪽마다 글자 모음이 같은지 확인.
- 장: 20pt '제N장' + 18pt 제목, 그리고 장 안의 18pt 절 제목(좌선을 하는 방법·질문과 답변 …)도 장(화면)으로 —
  주해(각주) 번호가 절마다 1부터 다시 시작하므로 절마다 화면을 나눔(읽기 화면은 장 안에서 각주를 찾음).
- 주해: '주해∥' 뒤 'N) 제목'(굵게) + 풀이 문단들 → [^N]: **제목** 풀이(문단은 줄 바꿈). 본문의 작은 'N)' → [^N].
- 한글 파일 안에서 줄 끝을 엔터로 바꾼 곳(다음 문단이 들여쓰기 없이 이어짐)은 이어 붙임 —
  로마자가 줄표로 끝나면 책 안 쓰임을 보고 줄표를 뺌(JOINLOG 에 적음).
- 편집 표시 '12연기표'·'< 사야도 사진 >'(그림 넣을 자리 — 한글 파일·PDF 에 그림 없음)는 넣지 않음. 1쪽 반표제는 3쪽 속표지와 겹쳐 뺌.
- 주해 색인: 두 단 조판의 빈칸 채움('일    어나고')은 본문에 있는 꼴로(붙임/띄움).
"""
import sys, os, re, json, bisect, collections
import xml.etree.ElementTree as ET, subprocess
import fitz

HWP, PDF = sys.argv[1], sys.argv[2]
BK, ED = 'DL-0047', '1판'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0047'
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
                elif e.tag == 'ControlChar' and e.get('name') in ('LINE_BREAK',): segs.append(('\n', e.get('charshape-id')))
                elif e.tag == 'ControlChar' and e.get('name') in ('TAB', 'FIXWIDTH_SPACE', 'NONBREAK_SPACE'): segs.append((' ', e.get('charshape-id')))
        ps = PSH[int(p.get('parashape-id'))]
        q = dict(segs=segs, align=ps.get('align'), ml=int(ps.get('doubled-margin-left')) // 2, ind=int(ps.get('indent')))
        q['t'] = ''.join(s for s, _ in segs)
        q['nl'] = len(p.findall('LineSeg'))
        cnt = collections.Counter()
        for s, c in segs:
            if c and s.strip(): cnt[csf(c)[0]] += len(s.strip())
        q['size'] = cnt.most_common(1)[0][0] if cnt else 0
        q['maxsize'] = max(cnt) if cnt else 0
        q['allb'] = bool(cnt) and all(csf(c)[1] for s, c in segs if c and s.strip())
        P.append(q)

SKIPT = {'12연기표', '< 사야도 사진 >'}
SKIPI = {i for i, q in enumerate(P) if q['t'].strip() in SKIPT or (i < 2 and q['t'].strip() == '12연기와 위빠사나')}

# ---- 쪽 나눔 ----
H = re.compile('[가-힣]')
d = fitz.open(PDF)
NPG = d.page_count
def pdfchars(n):
    L = []
    for b in d[n - 1].get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            cs = [c['c'] for s in l['spans'] for c in s['chars']]
            L.append((l['bbox'][1], cs))
    hy = [y for y, cs in L if '∥' in cs]
    out = []
    for y, cs in L:
        if any(abs(y - h) < 2 for h in hy): continue
        out += [c for c in cs if H.match(c)]
    return out
stream = [(i, ch) for i, q in enumerate(P) if not (i in SKIPI and q['t'].strip() in SKIPT) for ch in q['t'] if H.match(ch)]
# 글자 그림 조각으로 찍혀 PDF 글자층에 없는 한글이 있어(3쪽 속표지 '법문·편주해' 등) 쪽마다 차례 맞춤(difflib)으로 경계를 찾음
import difflib
SS = ''.join(c for _, c in stream)
bounds, pos, weak = [0], 0, []
for n in range(1, NPG + 1):
    pc = ''.join(pdfchars(n))
    if not pc: bounds.append(pos); continue
    win = SS[pos:pos + int(len(pc) * 1.3) + 60]
    sm = difflib.SequenceMatcher(None, win, pc, autojunk=False)
    bl = [b for b in sm.get_matching_blocks() if b.size]
    got = sum(b.size for b in bl)
    if got < len(pc) * 0.97: weak.append((n, got, len(pc)))
    first_a = bl[0].a
    end = bl[-1].a + bl[-1].size
    pos += end; bounds.append(pos)
print('맞춤이 약한 쪽:', weak[:20], len(weak))
print('남은 한글:', len(SS) - pos, SS[pos:pos+40])
first = {}
for j, (i, ch) in enumerate(stream): first.setdefault(i, j)
PGOF, cur = [], 1
for i, q in enumerate(P):
    if i in first: cur = min(NPG, bisect.bisect_right(bounds, first[i]))
    PGOF.append(cur)
# 큰 제목(장·절 제목·'주해∥')은 그림 글자로 찍혀 PDF 글자층에 없는 일이 많아 — 뒤 글의 쪽으로
for i in range(len(P) - 1, -1, -1):
    q = P[i]
    if q['t'].strip() and (q['align'] == 'center' and q['maxsize'] >= 1300 or q['t'].strip() == '주해∥') and i > 32:
        j = next((j for j in range(i + 1, len(P)) if P[j]['t'].strip()), None)
        if j is not None: PGOF[i] = PGOF[j]
for i, q in enumerate(P):   # 3쪽 속표지의 '법문·편주해·행복한 숲'은 그림 글자라 PDF 글자층에 없음
    if 25 < i < 32: PGOF[i] = 3
print('쪽마다 차례 맞춤:', NPG, '쪽, 한글', len(stream))

# ---- 글 모양 ----
NOTE_REF = re.compile(r'\s*(\d+)\)\s*')
def marked(q, refs=True, bold=True):
    """굵게 **…**, 본문보다 작은 'N)' → [^N]"""
    raw = []   # (글자, 굵게, 크기)
    for s_, c in q['segs']:
        sz, b_ = csf(c) if c else (0, False)
        for ch in s_: raw.append((ch, b_ and bold, sz))
    T = ''.join(r[0] for r in raw)
    chars, k0 = [], 0
    if refs and q['size'] >= 1000:
        for m in re.finditer(r'(?<![(\d])(\d{1,2})\)', T):
            st, en = m.start(), m.end()
            if not all(raw[x][2] and raw[x][2] < q['size'] for x in range(st, en)): continue
            if st >= 2 and T[st - 1] == ' ' and raw[st - 1][2] < q['size'] and re.match(r'[\u4e00-\u9fff]', T[st - 2]): st -= 1   # '回向 1)'
            elif st == 0 or T[st - 1] in ' \n': continue
            chars += [(r[0], r[1]) for r in raw[k0:st]]
            chars.append(('\x00' + m.group(1) + '\x01', False)); k0 = en
            while k0 < len(T) and T[k0] == ' ' and k0 + 1 < len(T) and T[k0 + 1] in '.,': k0 += 1
    chars += [(r[0], r[1]) for r in raw[k0:]]
    n = len(chars); fl = [None] * n
    for j, (ch, b) in enumerate(chars):
        if ch.strip() and not ch.startswith('\x00'): fl[j] = b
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
    out = re.sub(r'\x00(\d+)\x01', r'[^\1]', out)
    out = out.replace('　', ' ').replace('\t', ' ').replace('\xa0', ' ')
    out = out.replace('** **', ' ')
    return '\n'.join(x.rstrip() for x in out.split('\n'))
def plain(s): return re.sub(r'\[\^\d+\]', '', s.replace('**', ''))

ALLTXT = '\n'.join(q['t'] for q in P)
JOINLOG = []
def join_cont(a, b, n, sp=False):
    """한글 파일에서 엔터로 줄을 바꾼 곳 잇기"""
    if re.search(r'[A-Za-zāīūṃṁṅñṭḍṇḷ]-$', a):
        w1 = re.search(r'([A-Za-zāīūṃṁṅñṭḍṇḷ-]+)-$', a).group(1); w2 = re.match(r'[A-Za-zāīūṃṁṅñṭḍṇḷ-]*', b).group(0)
        joined, hy = w1 + w2, w1 + '-' + w2
        cj, ch = ALLTXT.count(joined), ALLTXT.count(hy)
        keep = ch > 0 and ch >= cj or ('-' in w1 + w2 and cj == 0)
        JOINLOG.append((n, hy, '줄표 둠' if keep else '줄표 뺌', cj, ch))
        return a + b if keep else a[:-1] + b
    if sp or a.endswith(' ') or b.startswith(' '): return a.rstrip() + ' ' + b.lstrip()
    return a + b

# ---- 문단 넣기 ----
pages = collections.OrderedDict()
chapters, subs = [], []
LASTP = [None]
def add(n, s, kind=None, title=None):
    pages.setdefault(n, []).append(s); LASTP[0] = n
    if kind: (chapters if kind == 'ch' else subs).append((title or plain(re.sub(r'^(## |\^\^ |:: )', '', s)), n, len(pages[n]) - 1))
def app(n, s, sep='\n'):
    pages[LASTP[0]][-1] += sep + s

CHART = '/uploads/DL-0046-12yeongi.jpg'
SAY46 = json.load(open(os.path.join(REPO, 'content/texts/DL-0046.json'))).get('say', {})
toc_rows, skipped = [], []
APPX = [False]
mode = 'body'        # body | note | index | toc | table
note = None          # 지금 주해 (쪽, 번호)
last = None          # 바로 앞 문단 번호 (이어 붙일 수 있게)
i = 0
def isempty(q): return not q['t'].strip()
while i < len(P):
    q = P[i]; n = PGOF[i]
    if i in SKIPI:
        if q['t'].strip() == '12연기표':   # 그림 자리 — 『어디서 와서 어디로 가는가』(DL-0046)의 모곡 사야도 12연기 도표를 같이 씀 (운영자 요청, 2026-11-29)
            add(4, '## 12연기표', 'ch'); add(4, '![#12연기표](' + CHART + ')')
        elif q['t'].strip() in SKIPT: skipped.append((n, q['t'].strip()))
        i += 1; last = None; continue
    if isempty(q):
        last = None; i += 1; continue
    s = marked(q); pt = plain(s).strip()
    # 앞쪽
    if n == 2:
        if pt.startswith('편주해자'):
            add(n, '## 편주해자 소개', 'ch'); add(n, pt); i += 1; continue
        if pt.startswith('현재 한국'): app(n, pt); i += 1; continue
        if pt == '12연기와 위빠사나':
            add(n, '## 판권지', 'ch'); add(n, '**' + pt + '**'); last = None; i += 1; continue
        if last is not None and P[i - 1]['t'].strip() and not q['t'].startswith('▶') and P[i-1]['ml'] == q['ml'] and q['ml'] == 2000:
            pages[LASTP[0]][-1] = join_cont(pages[LASTP[0]][-1], s.strip(), n, P[i-1]['t'].endswith(' ')); last = i; i += 1; continue
        if last is not None: app(n, s.strip())
        else: add(n, s.strip())
        last = i; i += 1; continue
    if n == 3:
        if q['maxsize'] >= 1800: add(n, '^^ ' + pt, 'ch', '속표지')
        else: add(n, ':: ' + s.strip())
        i += 1; continue
    # 장 머리 '제N장' + 제목
    if q['align'] == 'center' and q['maxsize'] >= 2000 and re.fullmatch(r'제\d+장', pt):
        titles = []
        j = i + 1
        while j < len(P) and P[j]['align'] == 'center' and (P[j]['maxsize'] >= 1300) and P[j]['t'].strip():
            titles.append(plain(marked(P[j])).strip()); j += 1
        t = pt + ' ' + (' : '.join(titles) if len(titles) > 1 and P[i + 1]['maxsize'] == 1300 else ' '.join(titles))   # 제10장 '회향 법문'(13pt) + 제목 → 차례대로 ' : '
        add(n, '## ' + t, 'ch'); mode = 'body'; note = None; last = None; i = j; continue
    if q['align'] == 'center' and q['maxsize'] >= 1600:
        titles = [plain(marked(q)).strip()]; tsrc = [s.strip()]
        j = i + 1
        while j < len(P) and P[j]['align'] == 'center' and P[j]['maxsize'] >= 1300 and P[j]['t'].strip():
            titles.append(plain(marked(P[j])).strip()); tsrc.append(marked(P[j]).strip()); j += 1
        if len(titles) > 1 and P[i + 1]['maxsize'] == 1300: t = titles[0] + ' : ' + titles[1]; ts = tsrc[0] + ' : ' + tsrc[1]
        else: t = ' '.join(titles); ts = ' '.join(tsrc)
        if t == '차례' or t == '차 례':
            add(n, '## 차례', 'ch', '차례'); mode = 'toc'; i = j; continue
        if mode == 'toc' and toc_rows: pass
        add(n, '## ' + ts.replace('**', ''), 'ch', re.sub(r'\[\^\d+\]', '', t)); mode = 'body'; note = None; last = None; i = j; continue
    if q['align'] == 'center' and pt == '차 례':
        add(n, '## 차례', 'ch', '차례'); mode = 'toc'; i += 1; continue
    if q['align'] == 'center' and pt == '∥부록∥':
        t = plain(marked(P[i + 1])).strip()
        add(n, '## 부록 ' + t, 'ch', '부록 ' + t); APPX[0] = True; mode = 'body'; note = None; last = None; i += 2; continue
    if q['align'] == 'center' and pt == '주해 색인':
        add(n, '## 주해 색인', 'ch'); mode = 'index'; last = None; i += 1; continue
    if q['align'] == 'center' and q['maxsize'] >= 1300 and pt.startswith('12연기의 부분'):
        add(n, '## ' + pt, 'ch'); mode = 'table'; last = None; i += 1; continue
    if mode == 'toc':
        m = re.match(r'(.+?)…(\d+)$', pt)
        if m:
            lv = '' if q['ml'] <= 2500 else '- '
            ttl = m.group(1).replace('∥', ' ')
            toc_rows.append(f'{lv}{ttl} | {m.group(2)}')
            if P[i + 1]['t'].strip() == '' and i + 2 < len(P) and re.search(r'…\d+', P[i + 2]['t']): toc_rows.append('~')
            if not re.search(r'…\d+', P[i + 1]['t'] + P[i + 2]['t'] if i + 2 < len(P) else ''):
                add(n, '%% ' + '\n'.join(toc_rows)); toc_rows = []; mode = 'body'
            i += 1; continue
    if mode == 'index':
        if q['align'] == 'center':
            add(n, '## ' + pt.strip('<>')); last = None; i += 1; continue
        e = pt
        def fixgap(m):
            a, b = m.group(1), m.group(2)
            left, right = e[:m.start()].split(' ')[-1], ''
            return a + b
        parts = re.split(r'( {2,})', e)
        out = parts[0]
        for k in range(1, len(parts), 2):
            nxt = parts[k + 1]
            w1 = out.split(' ')[-1]; w2 = nxt.split(' ')[0]
            cj, cs = ALLTXT.count(w1 + w2), ALLTXT.count(w1 + ' ' + w2)
            out += ('' if cj >= cs and cj > 0 else ' ') + nxt
            JOINLOG.append((n, f'색인 {w1}|{w2}', '붙임' if cj >= cs and cj > 0 else '띄움', cj, cs))
        out = out.strip()
        if last is not None: app(n, out)
        else: add(n, out)
        last = i; i += 1; continue
    if mode == 'table':
        if last is not None: app(n, s.strip())
        else: add(n, s.strip())
        last = i; i += 1; continue
    if pt == '주해∥':
        add(n, '## 주해'); mode = 'note'; note = None; last = None; i += 1; continue
    if mode == 'note':
        m = re.match(r'(\d+)\) ', pt)
        if m and q['allb'] is False and q['segs'] and csf(q['segs'][1][1] if len(q['segs']) > 1 else q['segs'][0][1])[1] and q['ml'] <= 2500 or (m and P[i]['t'].startswith(m.group(0)) and any(csf(c)[1] for x, c in q['segs'] if c and x.strip())):
            head = re.sub(r'^(\*\*)?\s*\d+\)\s*', r'\1', s.strip()).replace('****', '')
            j = i + 1
            while j < len(P) and P[j]['t'].strip() and P[j]['ml'] > 2500 and P[j]['allb']:   # 두 줄로 된 주해 제목
                head = head.rstrip() + ' ' + marked(P[j]).strip(); j += 1
            head = re.sub(r'\*\* \*\*|\*\*\*\*', ' ', head).replace('** **', ' ')
            if not head.startswith('**'): head = '**' + head.replace('**', '') + '**'
            add(n, f'[^{m.group(1)}]: ' + head.strip()); note = n; last = None; i = j; continue
        if note is None:
            add(n, s.strip()); i += 1; continue
        x = s.strip()
        if last is not None and P[last]['nl'] == 1 and q['ml'] == P[last]['ml'] and not x.startswith(('(', '첫', '둘', '셋', '넷', '다섯')) and P[last]['t'].rstrip('<>').endswith('-'):
            pages[note][-1] = join_cont(pages[note][-1], x, n, P[last]['t'].endswith(' '))
        else:
            pages[note][-1] += '\n' + x
        last = i; i += 1; continue
    # 본문
    x = s.strip()
    if q['align'] == 'right':
        add(n, '>> ' + x); last = None; i += 1; continue
    if q['align'] == 'center':
        add(n, ':: ' + x); last = None; i += 1; continue
    if last is not None and q['ml'] == 0 and q['ind'] == 0 and P[last]['ind'] != 0 or (last is not None and q['ml'] == 0 and q['ind'] == 0 and P[last]['ml'] == 0 and P[last]['ind'] == 0 and q['size'] >= 1000 and not re.match(r'(질문|답변) ', pt)):
        # 엔터로 바꾼 줄 — 앞 문단에 이음
        k = LASTP[0]
        pages[k][-1] = join_cont(pages[k][-1], x, n, P[last]['t'].endswith(' ')); last = i; i += 1; continue
    if re.match(r'(질문|답변) ', pt):
        x = re.sub(r'^\*\*(질문|답변)\*\* ?', r'**\1** ', x)
    if last is not None and P[last]['nl'] == 1 and not P[last]['allb'] and not q['allb']:
        # 빈 문단 없이 이어진 한 줄짜리 줄 → 한 문단 안 줄 바꿈
        app(n, x); last = i; i += 1; continue
    add(n, x)
    if APPX[0] and q['allb'] and q['maxsize'] >= 1100 and len(pt) <= 40 and re.match(r'\d+\. ', pt):
        subs.append((pt, n, len(pages[n]) - 1))
    last = i; i += 1

# ---- 읽기 목차 ----
chapters.sort(key=lambda x: (x[1], x[2]))
order = [k for k in sorted(pages) if pages[k]]
idx = {k: j for j, k in enumerate(order)}
toc = []
for t, n, j in chapters:
    toc.append(dict(title=t, page=idx[n] + 1, sub=False, **({'at': re.sub(r'\*\*', '', pages[n][j]).lstrip('#^ ')[:20]} if j > 0 else {})))
for t, n, j in subs:
    toc.append(dict(title=t, page=idx[n] + 1, sub=True, **({'at': t[:20]} if j > 0 else {})))
posd = {(t, idx[n] + 1): j for t, n, j in chapters + subs}
toc.sort(key=lambda x: (x['page'], posd.get((x['title'], x['page']), 0), x['sub']))

body = ''
for n in order:
    body += f"=== {n}쪽 ===\n\n" + '\n\n'.join(pages[n]) + '\n\n'
body = body.rstrip() + '\n'
body = body.replace('5255｜팩스', '5255 | 팩스')   # 구분 막대는 |
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [{'image': CHART, 'caption': '12연기표'}], 'say': {CHART: SAY46[CHART]}, 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
with open(os.path.join(WORK, 'joinlog.tsv'), 'w') as f:
    for r in JOINLOG: f.write('\t'.join(map(str, r)) + '\n')
print('장', len(chapters), '소제목', len(subs), '쪽', len(order), '→', out)
print('넣지 않은 편집 표시:', skipped)
print('이은 곳', len(JOINLOG), '→', os.path.join(WORK, 'joinlog.tsv'))
