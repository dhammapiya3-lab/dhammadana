"""『사마타 그리고 위빳사나』(DL-0073, 파욱 또야 사야도 법문 · 무념 스님 옮김, 명상선원 오솔길 교정판 2009) → content/texts/DL-0073.json
  python3 tools/hwp2text_dl0073.py 책.hwp 책.pdf [--verify]
  (다음에 python3 tools/split_chapters.py --write)

글은 한글(HWP) 파일에서, 쪽은 PDF 에서 (운영자 요청, 2026-12-15 — DL-0044·0049 와 같은 방식).
- PDF 는 한글 파일을 Acrobat Distiller 로 내보낸 400쪽(책 크기 431×638pt). PDF 쪽 = 인쇄 쪽(쪽 아래 숫자).
  글자층의 빠알리 로마자 ā ī ū ṭ ṇ ṁ 등이 빠져 있어 글로는 쓰지 않음. 쪽 번호는 7~400쪽에 인쇄 — 법문 표지 쪽(32·69·100·137·206·235·264·309·329)은
  번호가 안 찍혔지만 앞뒤 번호 사이라 번호를 넣음. 1~6쪽(반표제·속표지·판권·예경문)은 이름 없음.
- 쪽 나눔: 한글 파일의 한글 글자(본문 + 표 안 글 / 각주)를 차례대로 PDF 쪽마다(쪽 아래 꼬리말 560pt 아래 뺌, 각주 구분선(너비 142pt) 아래는 각주)
  그 쪽 한글 글자 수만큼 나누고 쪽마다 글자 모음이 같은지 확인(다르면 멈춤). 문단은 시작한 쪽에, 각주 풀이는 풀이가 시작하는 쪽 끝에.
- 각주 288개(책 전체 이어 번호) → [^n] / [^n]: (풀이 첫머리 빈칸은 뺌).
- 한글 파일의 자동 번호 문단(head-shape number — 17개, 글자에 번호가 없음)은 인쇄본처럼 '1. ' 을 붙이고, 글머리표 문단(bullet — 156개)은
  '● ' 를 붙임(인쇄본의 검은 동그라미). 한컴 글꼴 안 글자 U+F081~F084 는 ①~④, U+F0851 은 ’ (쪽 그림으로 확인). 구분 막대 ⼁(U+2F01)는 |.
- 장: 1쪽 반표제는 뺌(3쪽 속표지와 겹침). 속표지·판권지(4쪽)·예경문(6쪽)·출판 안내(6쪽 아래 '이 책은 역자의 허락 없이…')·일반 목차(7쪽)·
  상세한 목차(8~15쪽)·약어(16쪽)·일러두기(17쪽)·역자 서문(18쪽) — 법문 1~9 는 표지 쪽(좌선 그림)부터 '법문 1 : 제목', 질문과 대답 1~7 —
  저자 서문·역자 후기·출간에 부쳐·파욱 명상 센터에 관한 정보·법보시 공덕.
- 소제목(## · 읽기 목차): 굴림 굵은 제목, 산돌명조B(굵은 글꼴) 한 줄 제목, 산돌명조 굵게 한 줄 제목, 역자 서문의 '1. 머리말'~'6. 맺는 말'.
  두 줄로 나뉜 가운데 제목은 한 줄로 이음.
- 차례: 일반 목차는 %% 한 단계(빈 줄은 ~), 상세한 목차는 PDF 의 줄 시작 위치(71·100·109·111pt 이상)로 단계(없음·-·--·---), 굵게는 굵은 글꼴 줄만.
- 경전 인용(산돌명조 M, 왼쪽 여백 있음) → '++ ' 들여 쓴 묶음.
- 표 14개는 칸 합침·칸 안 목록이 많아 PDF 쪽 그림에서 표만 잘라 그림으로 넣고(public/uploads/DL-0073-table-NN.png, 이름 '#표'),
  표 안 글은 텍스트 JSON 의 say(소리로 읽을 글)에 한글 파일 글 그대로 줄마다(행마다 칸을 ' / ' 로).
- 법문 표지 쪽의 좌선 그림(한글 파일 BIN0001)은 public/uploads/DL-0073-meditator.png 로 표지마다. 4쪽에 숨어 있는 파욱 사야도의
  번역 허락 편지 그림(BIN0002)은 인쇄본에 보이지 않아 넣지 않음.
- 굵게 **…**(굵게 표시 또는 굵은 글꼴 산돌명조B·양재 튼튼B). 글자는 한글 파일 그대로 (U+3000·탭은 빈칸, 낱말 사이 2칸 넘는 빈칸은 1칸, 줄 앞뒤 빈칸은 뺌).
--verify: 쪽마다 본문(각주 포함) 글자에서 빈칸·표시를 빼고 PDF 글자층과 견줌(PDF 에 없는 로마자 부호 글자는 양쪽에서 뺌) — 다른 곳을 모두 보임.
"""
import sys, os, re, json, bisect, collections, subprocess, zlib
import xml.etree.ElementTree as ET
import fitz

HWP, PDF = sys.argv[1], sys.argv[2]
VERIFY = '--verify' in sys.argv
BK, ED = 'DL-0073', '교정판'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0073'
os.makedirs(WORK, exist_ok=True)
xmlp = os.path.join(WORK, 'book.xml')
if not os.path.exists(xmlp) or os.path.getmtime(xmlp) < os.path.getmtime(HWP):
    with open(xmlp, 'wb') as f: subprocess.run(['hwp5proc', 'xml', HWP], stdout=f, check=True)
root = ET.parse(xmlp).getroot()
DI = root.find('DocInfo')
CS = list(DI.iter('CharShape')); PSH = list(DI.iter('ParaShape'))
KO = [f.get('name') for f in DI.iter('FaceName')][:int(DI.find('.//IdMappings').get('ko-fonts'))]
BOLDFONT = ('산돌명조B', '양재 튼튼B')
def font(i): return KO[int(CS[int(i)].find('FontFace').get('ko'))]
def csf(i):
    c = CS[int(i)]; f = font(i)
    return int(c.get('basesize')), c.get('bold') == '1' or f in BOLDFONT, f

FIXCH = {'\U000f0851': '’', '': '①', '': '②', '': '③', '': '④', '⼁': '|', '　': ' ', '\t': ' '}
def fixch(s): return ''.join(FIXCH.get(c, c) for c in s)

def segs_of(p):
    segs, notes = [], []
    for l in p.findall('LineSeg'):
        for e in l:
            if e.tag == 'Text': segs.append((e.text or '', e.get('charshape-id')))
            elif e.tag == 'ControlChar' and e.get('name') == 'LINE_BREAK': segs.append(('\n', e.get('charshape-id')))
            elif e.tag == 'ControlChar' and e.get('name') == 'TAB': segs.append(('\t', e.get('charshape-id')))
            elif e.tag == 'FootNote':
                n = e.get('number'); notes.append((n, [q for q in e.iter('Paragraph')]))
                segs.append(('\x00' + n + '\x00', None))
    return segs, notes

numcount = collections.Counter()
P = []
for sec in root.find('BodyText'):
    for cs_ in sec.iter('ColumnSet'):
        for p in cs_.findall('Paragraph'):
            segs, notes = segs_of(p)
            ps = PSH[int(p.get('parashape-id'))]
            head = ''
            if ps.get('head-shape') == 'bullet': head = '● '
            elif ps.get('head-shape') == 'number':
                k = ps.get('numbering-bullet-id'); numcount[k] += 1; head = f'{numcount[k]}. '
            q = dict(segs=segs, notes=notes, align=ps.get('align'), ml=int(ps.get('doubled-margin-left')) // 2, head=head,
                     tables=list(p.iter('TableControl')), pic=[x.get('bindata-id') for x in p.iter('PictureInfo')])
            q['t'] = ''.join(s for s, c in segs if c is not None or not s.startswith('\x00'))
            q['nl'] = len(p.findall('LineSeg'))
            cnt, fcnt = collections.Counter(), collections.Counter()
            for s, c in segs:
                if c and s.strip(): z, b, f = csf(c); cnt[z] += len(s.strip()); fcnt[f] += len(s.strip())
            q['size'] = cnt.most_common(1)[0][0] if cnt else 0
            q['maxsize'] = max(cnt) if cnt else 0
            q['font'] = fcnt.most_common(1)[0][0] if fcnt else ''
            q['allb'] = bool(cnt) and all(csf(c)[1] for s, c in segs if c and s.strip())
            P.append(q)

def ptext(p): return ''.join(t.text or '' for t in p.iter('Text'))

# ---- 쪽 나눔 ----
H = re.compile('[가-힣]')
d = fitz.open(PDF)
NPG = d.page_count
def sepy(n):   # 각주 구분선(왼쪽 71pt, 너비 142pt 가로줄) 높이 — 없으면 None
    ys = [x['rect'].y0 for x in d[n - 1].get_drawings() if 130 < x['rect'].width < 150 and x['rect'].height < 1]
    return min(ys) if ys else None
def pdfchars(n, allc=False):
    body, note = [], []
    sy = sepy(n)
    for b in d[n - 1].get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    y = c['origin'][1]
                    if y < 560 and (allc or H.match(c['c'])): (note if sy is not None and y > sy else body).append(c['c'])
    return body, note
bstream, nstream = [], []
markpos = {}   # (문단, 각주 번호) → 본문 줄기에서 각주 번호 자리 (한글이 없는 각주는 번호가 있는 쪽에)
for i, q in enumerate(P):
    for s, c in q['segs']:
        if c is None and s.startswith('\x00'):
            n = s.strip('\x00'); markpos[(i, n)] = max(0, len(bstream) - 1)
            for nn, paras in q['notes']:
                if nn == n:
                    for ch in ''.join(ptext(x) for x in paras):
                        if H.match(ch): nstream.append(((i, n), ch))
        else:
            for ch in s:
                if H.match(ch): bstream.append((i, ch))
    for tb in q['tables']:
        for ch in ''.join(t.text or '' for t in tb.iter('Text')):
            if H.match(ch): bstream.append((i, ch))
bb, nb, bp, np_ = [0], [0], 0, 0
for n in range(1, NPG + 1):
    pb, pn = pdfchars(n)
    for st, p0, pc, lab in ((bstream, bp, pb, '본문'), (nstream, np_, pn, '각주')):
        seg = st[p0:p0 + len(pc)]
        if collections.Counter(c for _, c in seg) != collections.Counter(pc):
            x, y = collections.Counter(c for _, c in seg), collections.Counter(pc)
            sys.exit(f'PDF {n}쪽 {lab} 글자가 한글 파일과 다름 {dict((x - y).most_common(5))} {dict((y - x).most_common(5))}')
    bp += len(pb); np_ += len(pn); bb.append(bp); nb.append(np_)
assert bp == len(bstream) and np_ == len(nstream), (bp, len(bstream), np_, len(nstream))
first, fnpage = {}, {}
for j, (i, ch) in enumerate(bstream): first.setdefault(i, j)
for j, (k, ch) in enumerate(nstream): fnpage.setdefault(k, min(NPG, bisect.bisect_right(nb, j)))
for k, j in markpos.items(): fnpage.setdefault(k, min(NPG, bisect.bisect_right(bb, j)))
PGOF, cur = [], 1
for i, q in enumerate(P):
    if i in first: cur = min(NPG, bisect.bisect_right(bb, first[i]))
    PGOF.append(cur)
print('쪽마다 한글 글자 모음이 PDF 와 같음:', NPG, '쪽, 본문', len(bstream), '각주', len(nstream))

def marked(segs):
    chars = []
    for s_, c in segs:
        if c is None:
            if s_.startswith('\x00'): chars.append(('\x01' + s_.strip('\x00') + '\x02', None)); continue
        b = csf(c)[1] if c else False
        for ch in s_: chars.append((ch, b))
    n = len(chars); fl = [None] * n
    for j, (ch, b) in enumerate(chars):
        if b is not None and ch.strip(): fl[j] = b
    for j in range(n):
        if fl[j] is None:
            L = next((fl[k] for k in range(j - 1, -1, -1) if fl[k] is not None), None)
            R = next((fl[k] for k in range(j + 1, n) if fl[k] is not None), None)
            fl[j] = bool(L and R) if chars[j][1] is not None else bool(L)
    out, B = '', False
    for j, (ch, _) in enumerate(chars):
        b = fl[j] if ch != '\n' else False
        if chars[j][1] is None:   # 각주 번호는 굵게 표시 안쪽이든 바깥이든 그대로
            out += ch; continue
        if B and not b: out += '**'; B = False
        if b and not B: out += '**'; B = True
        out += ch
    if B: out += '**'
    out = fixch(out)
    out = re.sub(r'\*\*(\s+)\*\*', r'\1', out)
    out = re.sub(r'\*\*([^*\n]*?)(\s+)\*\*', r'**\1**\2', out); out = re.sub(r'\*\*(\s+)([^*\n]*?)\*\*', r'\1**\2**', out)   # 굵게 표시 안쪽 끝 빈칸은 밖으로
    out = re.sub(r'\*\*\*\*', '', out)
    out = '\n'.join(re.sub(r'(?<=\S) {2,}', ' ', x).strip() for x in out.split('\n'))
    return out.replace('\x01', '[^').replace('\x02', ']')
def plain(s): return re.sub(r'\*\*|\[\^\d+\]', '', s)
def nofn(s): return re.sub(r'\[\^\d+\]', '', s)

pages = collections.OrderedDict()
chapters, subs = [], []
def add(n, s, kind=None, title=None):
    pages.setdefault(n, []).append(s)
    if kind:
        at = re.sub(r'\*\*', '', re.sub(r'^(## |\^\^ |:: |>> |%% )', '', s)).split('\n')[0].split('[^')[0].strip()[:20]   # 각주 번호 앞까지
        (chapters if kind == 'ch' else subs).append((title or plain(re.sub(r'^(## |\^\^ |:: )', '', s)).replace('\n', ' ').strip(), n, len(pages[n]) - 1, at))

# ---- 표·그림 ----
UP = os.path.join(REPO, 'public/uploads')
images, say = [], {}
def meditator():
    url = f'/uploads/{BK}-meditator.png'
    fp = os.path.join(REPO, 'public' + url)
    if not os.path.exists(fp):
        import olefile
        from PIL import Image
        o = olefile.OleFileIO(HWP)
        raw = o.openstream(['BinData', 'BIN0001.bmp']).read()
        try: raw = zlib.decompress(raw, -15)
        except zlib.error: pass
        bmp = os.path.join(WORK, 'BIN0001.bmp'); open(bmp, 'wb').write(raw)
        im = Image.open(bmp).convert('L'); im.thumbnail((600, 600)); im.save(fp, optimize=True)
    if not any(x['image'] == url for x in images): images.append({'image': url, 'caption': '좌선하는 모습 (법문 표지 그림)'})
    return url
tabn = 0
tabrects = collections.defaultdict(list)   # 쪽 → 그 쪽 표들의 자리(위→아래)
def page_tables(n):
    if n in tabrects: return tabrects[n]
    rs = [x['rect'] for x in d[n - 1].get_drawings() if x['rect'].height > 0.5 or x['rect'].width > 0.5]
    sy = sepy(n)
    rs = [r for r in rs if not (sy is not None and abs(r.y0 - sy) < 1 and 130 < r.width < 150)]
    rs.sort(key=lambda r: r.y0)
    groups = []
    for r in rs:
        if groups and r.y0 <= groups[-1].y1 + 3: groups[-1] |= r
        else: groups.append(fitz.Rect(r))
    tabrects[n] = [g for g in groups if g.height > 20]
    return tabrects[n]
def table_img(n, k, tb):
    global tabn
    tabn += 1
    r = page_tables(n)[k]
    clip = fitz.Rect(r.x0 - 3, r.y0 - 1.5, r.x1 + 3, r.y1 + 1.5)
    url = f'/uploads/{BK}-table-{tabn:02d}.png'
    d[n - 1].get_pixmap(dpi=200, clip=clip).save(os.path.join(REPO, 'public' + url))
    rows = []
    for row in tb.iter('TableRow'):
        cells = []
        for cell in row.findall('TableCell'):
            parts = [plain(marked(segs_of(x)[0])).replace('\n', ' ').strip() for x in cell.iter('Paragraph')]
            txt = ', '.join(x for x in parts if x)
            if txt: cells.append(txt)
        if cells: rows.append(' / '.join(cells))
    say[url] = '\n'.join(rows)
    images.append({'image': url, 'caption': '표'})
    return f'![#표]({url})'

skipped, toc7, toc8 = [], [], []
# 상세한 목차(8~15쪽) 줄마다 PDF 의 줄 시작 위치 → 단계
toc_lv = []
for n in range(8, 16):
    for b in d[n - 1].get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            ch = [c for s in l['spans'] for c in s['chars']]
            t = ''.join(c['c'] for c in ch).strip()
            if not t or t.isdigit() or not (60 < l['bbox'][1] < 560): continue
            x0 = next(c['bbox'][0] for c in ch if c['c'].strip())
            toc_lv.append((''.join(c for c in t if H.match(c)), 0 if x0 < 90 else 1 if x0 < 105 else 2 if x0 < 110.5 else 3))
QSUB = re.compile(r'^\d\. (머리말|사마타에 관한 용어 정리|사마타와 위빳사나의 차이|사마타-위빳사나에 대한 논란과 파욱 사야도의 견해|파욱에서 지도하는 수행체계|맺는 말)$')
fnotes = collections.defaultdict(list)
cover_label = None
last = None
i = 0
while i < len(P):
    q = P[i]; n = PGOF[i]; t = q['t']
    if not t.strip() and not q['tables'] and not q['pic']: last = None; i += 1; continue
    for nn, paras in q['notes']:
        txt = '\n'.join(marked(segs_of(x)[0]) for x in paras).strip()
        fnotes[fnpage[(i, nn)]].append(f'[^{nn}]: {txt}')
    s = marked(q['segs']); pt = plain(s).strip()
    if q['pic'] and not t.strip():
        if q['pic'] == ['1']: add(n, f'![#그림]({meditator()})')
        else: skipped.append((n, '그림 BIN000' + q['pic'][0] + ' (사야도 번역 허락 편지, 인쇄본에 보이지 않음)'))
        last = None; i += 1; continue
    if q['tables']:
        # 이 쪽에서 몇째 표인지, 문단 글과 표의 위아래 차례는 PDF 의 높이로 (글이 표 위·아래 어느 쪽에 찍혔는지 문단마다 다름)
        before = sum(len(P[j]['tables']) for j in range(i) if PGOF[j] == n)
        items = [(page_tables(n)[before + k].y0, 'T', k) for k in range(len(q['tables']))]
        if pt:
            key = ''.join(c for c in pt if H.match(c))[:8]; ty = None
            for b_ in d[n - 1].get_text('rawdict')['blocks']:
                for l in b_.get('lines', []):
                    hz = ''.join(c['c'] for s_ in l['spans'] for c in s_['chars'] if H.match(c['c']))
                    if ty is None and hz and key.startswith(hz[:8]): ty = l['bbox'][1]
            items.append((ty if ty is not None else -1, 'P', 0))
        for y, kind, k in sorted(items):
            add(n, q['head'] + s if kind == 'P' else table_img(n, before + k, q['tables'][k]))
        last = None; i += 1; continue
    if n == 1: skipped.append((n, pt)); i += 1; continue   # 반표제
    if n == 3:
        if q['size'] >= 2000: add(n, '^^ ' + plain(s), None if pages.get(3) else 'ch', '속표지')
        elif q['align'] == 'right': add(n, '>> ' + s)
        else: add(n, ':: ' + s, None if pages.get(3) else 'ch', '속표지')
        i += 1; continue
    if n == 4:
        if not pages.get(4): add(n, s, 'ch', '판권지')   # 판권 제목 줄(왼쪽, 굵게)
        elif len(pages[4]) == 1: add(n, s)
        else: pages[4][-1] += '\n' + s
        i += 1; continue
    if n == 6:
        if q['size'] == 900:
            if pages[6][-1].startswith(':: 이 책은'): pages[6][-1] += '\n' + s
            else: add(n, ':: ' + s, 'ch', '출판 안내')
        else: add(n, ':: ' + s, None if pages.get(6) else 'ch', '예경문')
        i += 1; continue
    if n == 7:
        if pt == '일반 목차': add(n, '## 일반 목차', 'ch'); i += 1; continue
        m = re.match(r'(.+?)\s+(\d+)$', pt)
        if toc7 and P[i - 1]['t'].strip() == '': toc7.append('~')
        toc7.append(f'{m.group(1).strip()} | {m.group(2)}'); i += 1
        if i < len(P) and PGOF[i] != 7: add(7, '%% ' + '\n'.join(toc7))
        continue
    if 8 <= n <= 15:
        if pt == '상세한 목차': add(n, '## 상세한 목차', 'ch'); i += 1; continue
        hz = ''.join(c for c in pt if H.match(c))
        kk = next((k for k, (h, v) in enumerate(toc_lv) if h and (h == hz or hz.startswith(h) or h.startswith(hz))), None)
        if kk is None: sys.exit(f'상세한 목차 줄을 PDF 에서 못 찾음: {pt!r} {[h for h, v in toc_lv if h][:3]}')
        kk = next(k for k, (h, v) in enumerate(toc_lv) if h and (h == hz or hz.startswith(h) or h.startswith(hz)))
        lv = toc_lv[kk][1]; toc_lv[kk] = ('', lv)
        m = re.match(r'(.+?)\s+(\d+)$', s.replace('**', '').strip())
        name = m.group(1).strip(); b = q['allb']
        if toc8 and lv == 0 and (P[i - 1]['t'].strip() == '' or re.match(r'(법문|질문과 대답|저자 서문)', name)) and toc8[-1] != '~': toc8.append('~')   # 묶음 사이 빈 간격(인쇄본)
        toc8.append((n, '-' * lv + ('**' + name + '**' if b else name) + ' | ' + m.group(2))); i += 1
        if i < len(P) and PGOF[i] > 15:   # 쪽마다 따로 %% (쪽 표시가 그대로 있게)
            for pg in sorted(set(x[0] for x in toc8 if x != '~')):
                rows = []
                for k, x in enumerate(toc8):
                    if x == '~':
                        if rows: rows.append('~')
                    elif x[0] == pg: rows.append(x[1])
                    elif rows and x[0] > pg: break
                while rows and rows[-1] == '~': rows.pop()
                add(pg, '%% ' + '\n'.join(rows))
        continue
    if n == 16 and pt == '약어': add(n, '## 약어', 'ch'); i += 1; continue
    if n in (16, 17) and pt == '일러두기': add(n, '## 일러두기', 'ch'); last = None; i += 1; continue
    if n == 18 and pt.replace(' ', '') == '역자서문': add(n, '## ' + pt, 'ch', '역자 서문'); last = None; i += 1; continue
    if n == 18 and re.match(r'\d\. ', pt) and not any(x.startswith('6. ') for x in pages.get(18, [])[1:2]) and pages[18][-1].startswith(('## 역자', '1. ')) and len(pages[18]) <= 2:
        # 역자 서문 첫머리의 차례 목록 '1. 머리말 … 6. 맺는 말' — 한 문단 안 줄 바꿈(아래 소제목과 헷갈리지 않게)
        if pages[18][-1].startswith('## '): add(n, s)
        else: pages[18][-1] += '\n' + s
        i += 1; continue
    if n in (16, 17) and not any(c[0] == '일러두기' for c in chapters) and pages.get(n) and last and last[1] == i - 1 and q['nl'] == 1 and P[i - 1]['nl'] == 1:
        pages[n][-1] += '\n' + s; last = (n, i); i += 1; continue   # 약어 줄
    if n == 400 and q['align'] == 'center':   # 법보시 공덕 — 빠알리 줄(굵게)과 소리·뜻 줄을 묶음마다 한 문단
        if last and last[1] == i - 1 and pages[n][-1].startswith(':: '): pages[n][-1] += '\n' + s
        else: add(n, ':: ' + s)
        last = (n, i); i += 1; continue
    if n == 17 and pt.startswith('Vs.viii') and pages[17][-1].startswith('예)'):   # 약어 아래 보기 두 줄
        pages[17][-1] += '\n' + s; i += 1; continue
    # 법문 표지(20pt '법문 N')
    if q['size'] == 2000 and re.fullmatch(r'법문 \d', pt):
        cover_label = (n, pt); add(n, '^^ ' + pt); i += 1; continue
    # 법문 첫 쪽: 작은 '법문 N' + 큰 제목 한두 줄
    if cover_label and q['align'] == 'center' and pt == cover_label[1]:
        j = i + 1; tl = []
        while j < len(P) and (not P[j]['t'].strip() or (P[j]['align'] == 'center' and P[j]['size'] in (1000, 1200) and len(P[j]['t'].strip()) < 40)):
            if P[j]['t'].strip(): tl.append(j)
            j += 1
        for nn, paras in [x for jj in tl for x in P[jj]['notes']]:
            txt = '\n'.join(marked(segs_of(x)[0]) for x in paras).strip()
            fnotes[fnpage[(next(jj for jj in tl if any(y[0] == nn for y in P[jj]['notes'])), nn)]].append(f'[^{nn}]: {txt}')
        title = '\n'.join(marked(P[jj]['segs']).replace('**', '') for jj in tl)
        ttl = cover_label[1] + ' : ' + plain(title).replace('\n', ' ').strip()
        chapters.append((ttl, cover_label[0], 0, ''))
        add(n, ':: **' + pt + '**'); add(n, '^^ ' + title)
        cover_label = None; last = None; i = j; continue
    if q['font'] == '굴림' and q['allb'] and re.fullmatch(r'질문과 대답 \d', pt):
        add(n, '## ' + pt, 'ch'); last = None; i += 1; continue
    if n >= 355 and q['align'] == 'center' and pt in ('저자 서문', '역자 후기', '파욱 명상 센터에 관한 정보'):
        add(n, '## ' + s.replace('**', ''), 'ch', pt); last = None; i += 1; continue
    if n >= 355 and pt in ('출간에 부쳐', '법보시 공덕') and q['allb']:
        add(n, '## ' + pt, 'ch'); last = None; i += 1; continue
    # 소제목
    hd = (q['allb'] and len(pt) <= 50 and q['nl'] == 1 and not q['head']
          and (q['font'] in ('굴림',) + BOLDFONT or q['size'] >= 1100) and q['font'] != '굴림' or (q['font'] == '굴림' and q['allb']))
    if n == 18 and QSUB.match(pt) and pages.get(18) and any('\n6. 맺는 말' in x for x in pages[18]) or (18 < n < 32 and QSUB.match(pt)):
        hd = True
    if hd and n >= 18:
        j = i + 1
        while j < len(P) and not P[j]['t'].strip(): j += 1
        if q['align'] == 'center' and P[j]['align'] == 'center' and P[j]['font'] == q['font'] and P[j]['allb'] and j == i + 1:   # 두 줄로 나뉜 가운데 제목
            s2 = marked(P[j]['segs']).replace('**', '')
            add(n, '## ' + s.replace('**', '') + ' ' + s2, 'sub'); last = None; i = j + 1; continue
        add(n, '## ' + s.replace('**', ''), 'sub'); last = None; i += 1; continue
    if q['align'] == 'center':
        if last and last[0] == n and last[1] == i - 1 and pages[n][-1].startswith(':: '): pages[n][-1] += '\n' + s
        else: add(n, ':: ' + s)
        last = (n, i); i += 1; continue
    if q['align'] == 'right':
        if last and last[0] == n and last[1] == i - 1 and pages[n][-1].startswith('>> '): pages[n][-1] += '\n' + s
        else: add(n, '>> ' + s)
        last = (n, i); i += 1; continue
    if q['font'] == '산돌명조 M' and q['ml'] >= 500:   # 경전 인용 — 빈 문단 없이 이어진 줄은 한 묶음(인쇄본처럼 줄 사이를 붙여)
        if last and last[0] == n and last[1] == i - 1 and pages[n][-1].startswith('++ '): pages[n][-1] += '\n' + q['head'] + s
        else: add(n, '++ ' + q['head'] + s)
        last = (n, i); i += 1; continue
    # 목록: 빈 문단 없이 이어진 글머리표(●) 항목끼리, 또는 짧은(80자 아래) 번호·기호 항목끼리는 한 문단 안 줄 바꿈(인쇄본처럼 줄 사이를 붙여)
    LI = re.compile(r'(\d+\.|[①-⑳㉑-㉞⑴-⑽]|∙|•|[가-하]\.)\s')
    if last and last[0] == n and last[1] == i - 1 and pages.get(n) and not pages[n][-1].startswith(('## ', ':: ', '>> ', '++ ', '^^ ', '%% ', '![', '[^')):
        pq = P[i - 1]
        if (q['head'] == '● ' and pq['head'] == '● ') or (len(pt) <= 80 and len(plain(pq['t']).strip()) <= 80 and not q['head'] and not pq['head']
                and LI.match(plain(pages[n][-1])) and (LI.match(pt) or (pt.startswith('(') and pt.rstrip().endswith(')')))):   # 항목 아래 괄호 줄('(34가지 정신현상)')도
            pages[n][-1] += '\n' + q['head'] + s; last = (n, i); i += 1; continue
    add(n, q['head'] + s); last = (n, i); i += 1
for n, xs in fnotes.items(): pages.setdefault(n, []).extend(xs)

chapters.sort(key=lambda x: (x[1], x[2]))
order = [n for n in sorted(pages) if pages[n]]
idx = {n: k for k, n in enumerate(order)}
toc = []
for t, n, j, a in chapters: toc.append(dict(title=nofn(t), page=idx[n] + 1, sub=False, **({'at': a} if j > 0 else {})))
for t, n, j, a in subs: toc.append(dict(title=nofn(t), page=idx[n] + 1, sub=True, **({'at': a} if j > 0 else {})))
posd = {(nofn(t), idx[n] + 1): j for t, n, j, a in chapters + subs}
toc.sort(key=lambda x: (x['page'], posd.get((x['title'], x['page']), 0), x['sub']))
body = ''
for n in order:
    lab = f'{n}쪽' if n >= 7 else ''
    body += f"=== {lab} ===\n\n" + '\n\n'.join(pages[n]) + '\n\n'
body = body.rstrip() + '\n'
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': images, 'say': say, 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
print('장', len(chapters), '소제목', len(subs), '쪽', len(order), '각주', sum(len(v) for v in fnotes.values()), '표', tabn, '→', out)
print('넣지 않은 글:', skipped)

if VERIFY:
    # 본문(+ 표 소리 글)과 각주를 따로 이어 PDF 글자층(구분선 위·아래)과 견줌 — 빈칸·표시·PDF 에 없는 로마자 부호 글자는 양쪽에서 뺌
    import difflib
    KEEP = re.compile(r'[0-9A-Za-z가-힣]')
    def norm(x): return ''.join(c for c in x if KEEP.match(c))
    A, N = '', ''
    for n in order:
        for s in pages[n]:
            m = re.match(r'!\[[^\]]*\]\(([^)]+)\)', s)
            if m: A += say.get(m.group(1), ''); continue
            if s.startswith('[^'): N += re.sub(r'^\[\^(\d+)\]: ', r'\1) ', s); continue
            A += re.sub(r'\[\^(\d+)\]', r'\1)', re.sub(r'^(## |\^\^ |:: |>> |\+\+ |%% )', '', s)).replace('**', '')
    PB, PN = '', ''
    for n in range(1, NPG + 1):
        pb, pn = pdfchars(n, True); PB += ''.join(pb); PN += ''.join(pn)
    bad = 0
    for lab, a, b in (('본문', norm(A), norm(PB)), ('각주', norm(N), norm(PN))):
        sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
        for op, a0, a1, b0, b1 in sm.get_opcodes():
            if op != 'equal':
                bad += 1; print(f'  {lab} {op} [{a[max(0,a0-12):a0]}|{a[a0:a1]}|{a[a1:a1+12]}] PDF [{b[b0:b1]}]')
    print('PDF 와 다른 곳', bad)
