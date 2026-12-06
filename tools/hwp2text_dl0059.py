"""『아는 마음, 모르는 마음』(DL-0059, 어느 법학자의 위빠사나 수행기, 황영채 지음, (주)행복한 숲 1판 2005) → content/texts/DL-0059.json
  python3 tools/hwp2text_dl0059.py 책.hwp 책.pdf
  (다음에 python3 tools/split_chapters.py --write → python3 tools/join_pagewords.py --scan DL-0059)

글은 한글(HWP) 파일에서, 쪽은 PDF 에서 (DL-0049 와 같은 방식 — 운영자 요청 2026-12-07).
- PDF 는 한글 파일을 Hancom PDF 로 내보낸 305쪽(책 크기 431×636pt) — 글자층에 낱말 사이 빈칸이 빠져 글로는 쓰지 않음.
  PDF 쪽 = 인쇄 쪽. 홀수 쪽 아래 '016｜017'(오른쪽 수가 그 쪽), 짝수 쪽 아래는 책 제목·장 이름 꼬리글.
  쪽 이름은 5쪽(머리말)~301쪽, 번호가 인쇄되지 않은 짝수 쪽·빈 쪽도 그 사이면 번호, 1·3쪽과 판권 303쪽은 이름 없음.
- 쪽 나눔: 한글 파일 문단의 한글 글자를 차례대로 PDF 쪽마다 그 쪽 한글 글자 수만큼 나누고(쪽 아래 꼬리글 y>550 은 빼고)
  쪽마다 글자 모음이 같은지 확인(다르면 멈춤). 꼬리글(Footer)은 한글 파일에서도 넣지 않음.
- 장: 속표지(3쪽)·머리말·차례·제1장~제4장(장 표지 '제N장' + 16pt 제목)·판권지.
  14pt 절 제목(4월의 둘째 주·대상에 따라가지 말라 …, 인쇄된 차례에 쪽 번호와 함께 있는 것)은 ## 소제목 + 읽기 목차 소제목.
  제1장 절 안의 굵은 본문 크기 제목(집착이 많으면 여자로 태어난다 … — 인쇄된 차례의 작은 글 줄)도 ## 소제목(읽기 목차에는 넣지 않음).
  제4장의 '(1) 신념처(身念處)는 …' 같은 굵은 항목 줄은 굵게 그대로.
- 장 표지의 꾸밈 줄 '˜˜˜˜˜˜˜ ˙ ˜˜˜˜˜˜˜'(인쇄본에서는 '------- · -------', 5곳)과 1쪽 반표제는 넣지 않음.
  장 표지 글(가운데 맞춤 작은 글)은 한글 파일에서 줄마다 엔터로 나뉘어 있어 한 문단으로 이음(빈칸 하나).
- 차례(9~13쪽, '제목｜쪽')는 한 화면 %% 차례: 장 줄(굵게) / '-' 절 줄 ' | 쪽' / '--' 작은 글 줄(쪽 번호 없이 '｜'로 나뉜 제목들, ' | ' 로).
  한글 파일에서 빈 문단으로 띄운 곳은 '~'.
- 한글 파일 문단 하나 = 본문 문단 하나 (인쇄본에서 빈 줄 없이 붙은 대화·목록 줄도 줄마다 첫 줄 들여쓰기가 있는 따로 문단이라 잇지 않음).
  단 제4장 '4. 좌선에 들어가는 순서'처럼 따옴표 안 말이 다음 줄로 이어지는 곳(“…알아차리십시오. ⏎ 이것이 …입니다.”, 8곳)은 한 문단 안 줄 바꿈.
- 판권지의 누리집 주소 'http://www.vipassanacenter.com' 은 한글 파일 글상자(GShapeObjectControl) 안 글이라 따로 읽어 E-mail 줄 끝에.
- 왼쪽 여백을 둔 인용 묶음(78~79쪽 8정도 설명, 136~140쪽 딸의 편지·답장, 174~175쪽 사과 이야기, 204~205쪽 관상 책 인용 — 한글 파일 문단 왼쪽 여백 > 0)은 '++ '.
- 구분 막대 '｜' 는 ' | ' 로(지침), 한컴 글꼴 안 글자 U+F0854·U+F0855 는 『 』 로.
- 운영자가 정한 고침(2026-12-07, 끝의 FIXES): '․'(U+2024) 26곳 → '·', 12쪽 차례 '미안마에는' → '미얀마에는'.
- 굵게 **…** 는 한글 파일 글자 모양대로. 글자는 한글 파일 그대로 (U+3000·탭은 빈칸, 두 칸 넘는 빈칸은 한 칸, 줄 끝 빈칸은 뺌).
"""
import sys, os, re, json, bisect, collections
import xml.etree.ElementTree as ET, subprocess
import fitz

HWP, PDF = sys.argv[1], sys.argv[2]
BK, ED = 'DL-0059', '1판'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0059'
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
                elif e.tag == 'GShapeObjectControl':   # 판권지 E-mail 줄 끝 글상자의 누리집 주소
                    for x in e.iter('Text'): segs.append((x.text or '', x.get('charshape-id')))
        ps = PSH[int(p.get('parashape-id'))]
        q = dict(segs=segs, align=ps.get('align'), mleft=int(ps.get('doubled-margin-left') or 0), t=''.join(s for s, c in segs), nl=len(p.findall('LineSeg')))
        cnt = collections.Counter(); bc = 0; nc = 0
        for s, c in segs:
            if c:
                k = len(s.strip()); cnt[csf(c)[0]] += k; nc += k
                if csf(c)[1]: bc += k
        q['size'] = cnt.most_common(1)[0][0] if cnt else 0
        q['maxsize'] = max(cnt) if cnt else 0
        q['allbold'] = nc > 0 and bc == nc
        P.append(q)

# ---- 쪽 나눔 ----
H = re.compile('[가-힣]')
d = fitz.open(PDF)
NPG = d.page_count
def pdfchars(n):
    out = []
    for b in d[n - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            if l['bbox'][1] > 550: continue   # 쪽 아래 꼬리글
            out += [c for s in l['spans'] for c in s['text'] if H.match(c)]
    return out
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
PMIN, PMAX = 5, 301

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
    out = re.sub(r'\s*｜\s*', ' | ', out)
    out = re.sub(r'\*\*(\s+)\*\*', r'\1', out)
    return '\n'.join(re.sub(r'(?<=\S) {2,}', ' ', x).strip() for x in out.split('\n'))
def plain(s): return re.sub(r'\*\*', '', s)

pages = collections.OrderedDict()
chapters, subs = [], []
def add(n, s, kind=None, title=None):
    pages.setdefault(n, []).append(s)
    if kind:
        tt = title or plain(re.sub(r'^(## |\^\^ |:: )', '', s))
        (chapters if kind == 'ch' else subs).append((tt, n, len(pages[n]) - 1, plain(re.sub(r'^(## |\^\^ |:: |>> )', '', s)).strip()[:20]))

skipped, toc_rows = [], []
DECO = re.compile(r'[˜˙\s]+')
chap_no = None        # 장 표지의 '제N장'
cover = None          # 장 표지 글 (n, 문단 자리)
last = None
gap = False
i = 0
while i < len(P):
    q = P[i]; n = PGOF[i]; t = q['t']
    if not t.strip():
        last = None
        if toc_rows and toc_rows[-1] != '~': toc_rows.append('~')
        i += 1; continue
    s = marked(q['segs']); pt = plain(s).strip()
    if n == 1: skipped.append((n, pt)); i += 1; continue          # 반표제 — 3쪽 속표지와 겹침
    if DECO.fullmatch(pt): skipped.append((n, pt)); i += 1; continue   # 장 표지 꾸밈 줄
    if n == 3:
        add(n, ('^^ ' + plain(s)) if q['maxsize'] >= 1400 else (':: ' + s), None if pages.get(3) else 'ch', '속표지')
        i += 1; continue
    if pt == '머리말' and n == 5: add(n, '## 머리말', 'ch'); i += 1; continue
    if pt == '차례' and n == 9: add(n, '## 차례', 'ch'); toc_rows = []; i += 1; continue
    if 9 <= n <= 13:
        m = re.match(r'(.+?) \| (\d+)$', s)
        if q['size'] >= 1100: row = (f'**{plain(m.group(1))}** | {m.group(2)}' if m else s)
        elif q['size'] >= 1000: row = (f'- {m.group(1)} | {m.group(2)}' if m else '- ' + s)
        else: row = '-- ' + s
        toc_rows.append(row); i += 1; continue
    if toc_rows:
        while toc_rows and toc_rows[-1] == '~': toc_rows.pop()
        while toc_rows and toc_rows[0] == '~': toc_rows.pop(0)
        rows = [r for k, r in enumerate(toc_rows) if not (r == '~' and toc_rows[k - 1] == '~')]
        add(9, '%% ' + '\n'.join(rows)); toc_rows = []
    if re.fullmatch(r'제\d장', pt) and q['align'] == 'center':
        chap_no = (n, pt); i += 1; continue
    if chap_no and q['maxsize'] >= 1600:
        ttl = re.sub(r'\s+', ' ', plain(s)).strip()
        add(chap_no[0], ':: ' + chap_no[1], 'ch', chap_no[1] + ' ' + ttl); add(n, '^^ ' + ttl)
        chap_no = None; cover = 'open'; last = None; i += 1; continue
    if cover and q['align'] == 'center' and q['size'] <= 900:
        if cover != 'open' and cover[0] == n: pages[n][-1] += ' ' + s
        else: add(n, ':: ' + s); cover = (n, i)
        i += 1; continue
    cover = None
    if q['size'] >= 1400 and len(pt) <= 40:
        add(n, '## ' + plain(s).strip(), 'sub'); last = None; i += 1; continue
    if q['size'] >= 800 and n >= 303 and not any(c[0] == '판권지' for c in chapters):
        add(n, s, 'ch', '판권지'); last = (n, i); i += 1; continue
    if n < 113 and q['size'] == 1100 and q['allbold'] and len(pt) <= 40:   # 제1장 절 안의 작은 제목
        add(n, '## ' + plain(s).strip()); last = None; i += 1; continue
    if n >= 303:   # 판권지: 줄마다
        if last and last[0] == n and last[1] == i - 1: pages[n][-1] += '\n' + s
        else: add(n, s)
        last = (n, i); i += 1; continue
    if q['align'] == 'right' and len(pt) <= 10:
        add(n, '>> ' + s); last = None; i += 1; continue
    pv = P[i - 1]['t'] if i else ''
    if (last and last[1] == i - 1 and pv.count('“') > pv.count('”') and P[i - 1]['nl'] == 1
            and pt.endswith('”') and not pt.startswith('“')):   # 제4장 좌선 안내: 따옴표 안 둘째 줄(인쇄본도 들여쓰기 없이 이어진 줄)
        pages[last[0]][-1] += '\n' + s; last = (last[0], i); i += 1; continue   # 쪽을 넘어도 앞 쪽 문단에
    if q['mleft'] > 0 and n >= 15: s = '++ ' + s   # 왼쪽 여백을 둔 인용 묶음(편지·책 인용, 22문단)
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
# 운영자가 정한 고침 (2026-12-07): 가운뎃점으로 쓴 '․'(U+2024, 26곳 — 사이트 글꼴에서 마침표처럼 보임) → '·', 인쇄된 차례의 오자
FIXES = [('\u2024', '·', 26), ('- 미안마에는 49제가 없다 | 229', '- 미얀마에는 49제가 없다 | 229', 1)]
for a, b_, k in FIXES:
    assert body.count(a) == k, (a, body.count(a)); body = body.replace(a, b_)
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [], 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
print('장', len(chapters), '소제목', len(subs), '쪽', len(order), '→', out)
print('넣지 않은 글:', collections.Counter(p for _, p in skipped).most_common(5), len(skipped))
