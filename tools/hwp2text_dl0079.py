"""『위나야 II — 마하왁가, 쭐라왁가』(DL-0079, 담마다야다 빅쿠 편저, 초기불교 세나니승원 2023) → content/texts/DL-0079.json
  python3 tools/hwp2text_dl0079.py 책.hwp 책.pdf [--verify]
  (다음에 python3 tools/split_chapters.py --write → python3 tools/join_pagewords.py --scan DL-0079)

글은 한글(HWP) 파일에서, 쪽·배치는 PDF 에서 (DL-0073 과 같은 방식, 2026-12-20).
- 한글 파일 '위나야 II - PYIN.hwp'(한글 2022, 마지막 저장 2023-06-30)와 PDF(같은 한글 파일을 Hancom PDF 로 내보낸 623쪽, A4 595×841pt,
  2023-06-30)는 같은 판 — 쪽마다 글자(빈칸 빼고 모든 글자)를 견주어 같음을 확인(--verify).
- 쪽: 쪽 아래 '- N -' = PDF 쪽(1~623, 모든 쪽에 인쇄). 글이 없는 쪽(2·4쪽)은 쪽 표시를 두지 않음.
  610쪽부터 쪽 왼쪽 아래에 찍힌 숫자('610' 등 Times New Roman)는 한글 파일에 없는 PDF 조판 찌꺼기라 넣지 않음.
- 쪽 나눔: 한글 파일 문단의 한글 글자를 차례대로 PDF 쪽마다(꼬리말 785pt 아래 뺌, 각주 구분선(너비 142pt) 아래는 각주) 그 쪽 한글 글자 수만큼
  나누고 쪽마다 글자 모음이 같은지 확인(다르면 멈춤). 문단은 시작한 쪽에, 각주 풀이는 풀이가 시작하는 쪽 끝에.
  '계사 요청'(506쪽)처럼 책갈피(FieldBookmark) 안에 든 글도 읽음.
- 각주 883개(책 전체 이어 번호) → [^n] / [^n]: .
- 문단 배치(인쇄본은 거의 모두 '양쪽 맞춤' + 빈칸으로 들여 씀 → PDF 의 줄 자리로 가름):
  · 빈 문단 = 문단 사이. 빈 문단 없이 이어진 문단: 앞 문단 마지막 줄이 오른쪽 끝(본문 오른쪽 여백 −14pt)까지 찼고 다음 문단 첫 줄이
    들여 쓰지 않았으면(왼쪽 여백) 한 문단으로 이음(한글 파일에서 줄마다 엔터를 친 빠알리 깜마와짜·쪽 끝에서 끊긴 문장).
    이을 때 빈칸: 앞이 '-' 로 끝난 로마자면 붙임, 한글끼리는 이 책 안 쓰임 → kiwi 로 정함(JOIN_FIX·SPACE_FIX 로 바로잡음), 그 밖은 한 칸.
  · 이어지지 않는 짧은 줄 문단끼리(한글 파일에서 한 줄)는 한 묶음 안 줄 바꿈(목록·게송·독송·Mv.I— 목록), 여러 줄 문단은 따로 문단.
  · 줄 끝 출전('…허용한다.”          -Cv.V.1.1', 빈칸 4칸 넘게 띄운 '-·—' + 로마자 출전)은 '>> ' 오른쪽 맞춤 문단으로 떼어 둠
    (목록 묶음 안 줄은 한 칸 띄어 그 줄에 둠), 출전만 있는 문단도 '>> '.
  · 낱말 사이를 넓게 벌린 빈칸(양쪽 맞춤 흉내)은 한 칸으로. 칸을 맞춘 격 변화 표(500쪽 등, 세 줄 넘게 칸 사이 빈칸 3칸 넘는 줄)는 표(| … |).
  · 가운데 맞춘 줄(줄 가운데가 쪽 가운데에서 8pt 안, 왼쪽 110pt 넘게): '::'.
- 장(읽기 목차 큰 항목): 속표지(1쪽) · 알림(3쪽, '이 책은 출가 지망자 교육을 위한 자료로…') · 목차(5~12쪽) · 칸다까 · 1.~25. · 전문 용어 · 용어 설명
  (한컴바탕 14pt 굵게 제목) · 판권지(622쪽, 제목·판권·세나니승원 소개).
- 소제목(##): 굵은 제목 한 줄(한컴바탕 12·13pt, 나눔고딕 13pt, 함초롬바탕 12pt 출전 붙은 '깜마 와짜 —Mv…'), 기울임만으로 된 짧은 제목 한 줄
  (°°…°° — '뿌리 약'·'마낫따 요청하기' 등, ':' 로 끝나는 줄은 문단). 굵은 글이라도 마침표로 끝나거나 60자 넘는 줄은 문단.
- 차례(5~12쪽): PDF 줄 시작 자리로 단계(85pt 장, 96~103 '계율'·전문 용어, 109~125 절, 133·5쪽 121 아랫절), ' / 쪽' → ' | 쪽', 굵게는 굵은 줄만.
- 그림: 27쪽 '안쪽에서 본 다섯 조각 가사 양식'(한글 파일 BIN0001.jpg) → public/uploads/DL-0079-p27-robe.jpg.
- 굵게 **…**, 기울임 °°…°°, 밑줄 __…__(밑줄 글자 모양 중 빈칸 아닌 글자만). 색 글자는 표시하지 않음.
--verify: 쪽마다 본문·각주 글자(빈칸·표시 빼고 모든 글자)를 PDF 글자층과 견줌.
"""
import sys, os, re, json, bisect, collections, subprocess, zlib, difflib
import xml.etree.ElementTree as ET
import fitz

HWP, PDF = sys.argv[1], sys.argv[2]
VERIFY = '--verify' in sys.argv
BK, ED = 'DL-0079', '초판'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0079'
os.makedirs(WORK, exist_ok=True)
xmlp = os.path.join(WORK, 'book.xml')
if not os.path.exists(xmlp) or os.path.getmtime(xmlp) < os.path.getmtime(HWP):
    with open(xmlp, 'wb') as f: subprocess.run(['hwp5proc', 'xml', HWP], stdout=f, check=True)
root = ET.parse(xmlp).getroot()
DI = root.find('DocInfo')
CS = list(DI.iter('CharShape')); PSH = list(DI.iter('ParaShape'))
KO = [f.get('name') for f in DI.iter('FaceName')][:int(DI.find('.//IdMappings').get('ko-fonts'))]
def font(i): return KO[int(CS[int(i)].find('FontFace').get('ko'))]
def csf(i):
    c = CS[int(i)]
    return int(c.get('basesize')), c.get('bold') == '1', font(i), c.get('italic') == '1', c.get('underline') not in (None, 'none')

FIXCH = {'\t': ' ', '\u3000': ' ', '\xa0': ' ', '\uf09e': '·', '\uf967': '不'}   # 한컴 Wingdings 0x9E 가운뎃점(PDF 글자층은 'ž'), 호환 한자 不
def fixch(s): return ''.join(FIXCH.get(c, c) for c in s)

def segs_of(p):
    segs, notes = [], []
    def text(e):
        if e.tag == 'Text': segs.append((e.text or '', e.get('charshape-id')))
        elif e.tag == 'ControlChar' and e.get('name') == 'LINE_BREAK': segs.append(('\n', e.get('charshape-id')))
        elif e.tag == 'ControlChar' and e.get('name') in ('TAB', 'FIXWIDTH_SPACE'): segs.append((' ', e.get('charshape-id')))
        elif e.tag == 'FootNote':
            n = e.get('number'); notes.append((n, [q for q in e.iter('Paragraph')]))
            segs.append(('\x00' + n + '\x00', None))
        elif e.tag.startswith('Field'):
            for e2 in e: text(e2)
    for l in p.findall('LineSeg'):
        for e in l: text(e)
    return segs, notes

P = []
for sec in root.find('BodyText'):
    for cs_ in sec.iter('ColumnSet'):
        for p in cs_.findall('Paragraph'):
            segs, notes = segs_of(p)
            ps = PSH[int(p.get('parashape-id'))]
            q = dict(segs=segs, notes=notes, pic=[x.get('bindata-id') for x in p.iter('PictureInfo')])
            q['t'] = ''.join(s for s, c in segs if c is not None)
            q['nl'] = len(p.findall('LineSeg'))
            cnt, fcnt = collections.Counter(), collections.Counter()
            nb = ni = 0
            for s, c in segs:
                if c and s.strip():
                    z, b, f, it, ul = csf(c); k = len(s.strip()); cnt[z] += k; fcnt[f] += k; nb += b * k; ni += it * k
            tot = sum(cnt.values())
            q['size'] = cnt.most_common(1)[0][0] if cnt else 0
            q['font'] = fcnt.most_common(1)[0][0] if fcnt else ''
            q['allb'] = bool(tot) and nb == tot
            q['bfrac'] = nb / tot if tot else 0
            q['alli'] = bool(tot) and ni >= tot * 0.8
            P.append(q)

def ptext(p): return ''.join(t.text or '' for t in p.iter('Text'))

# ---- 쪽 나눔 ----
H = re.compile('[가-힣]')
d = fitz.open(PDF)
NPG = d.page_count
FOOTY = 785
SEP = {}
def sepy(n):
    if n not in SEP:
        ys = [x['rect'].y0 for x in d[n - 1].get_drawings() if 130 < x['rect'].width < 150 and x['rect'].height < 1]
        SEP[n] = min(ys) if ys else None
    return SEP[n]
RAW = {}
def plines(n):
    """PDF 쪽의 줄: [(본문?, [글자 dict…], 첫 글자 x, 끝 글자 x, y)] — 빈칸·\\x01 은 뺀 글자만"""
    if n in RAW: return RAW[n]
    sy = sepy(n); out = []
    for b in d[n - 1].get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            ch = [dict(c, c='·') if s['font'].endswith('Wingdings-Regular') and c['c'] == 'ž' else c for s in l['spans'] for c in s['chars'] if c['c'].strip() and c['c'] != '\x01']
            if not ch: continue
            y = ch[0]['origin'][1]
            if y >= FOOTY - 12 and re.fullmatch(r'\d+', ''.join(c['c'] for c in ch)) and y < FOOTY: continue   # 610쪽부터 왼쪽 아래 숫자(조판 찌꺼기)
            if y >= FOOTY: continue
            out.append((not (sy is not None and y > sy), ch, ch[0]['bbox'][0], ch[-1]['bbox'][2], y))
    RAW[n] = out
    return out
def pdfchars(n):
    body, note = [], []
    for isb, ch, x0, x1, y in plines(n):
        for c in ch:
            if H.match(c['c']): (body if isb else note).append(c['c'])
    return body, note

bstream, nstream = [], []
markpos = {}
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
# 각주 풀이가 찍힌 쪽은 PDF 각주 구역의 줄 첫머리 'N)' 로 (한글이 없는 풀이 'Cv.III.5.2' 도 바른 쪽에)
FNPDF = {}
for n in range(1, NPG + 1):
    for isb, ch, x0, x1, y in plines(n):
        if isb: continue
        m = re.match(r'(\d+)\)', ''.join(c['c'] for c in ch))
        if m and x0 < LM + 3 if 'LM' in globals() else m and x0 < 88: FNPDF.setdefault(m.group(1), n)
for k in list(fnpage):
    if k[1] in FNPDF: fnpage[k] = FNPDF[k[1]]
PGOF, cur = [], 1
for i, q in enumerate(P):
    if i in first: cur = min(NPG, bisect.bisect_right(bb, first[i]))
    PGOF.append(cur)
print('쪽마다 한글 글자 모음이 PDF 와 같음:', NPG, '쪽, 본문', len(bstream), '각주', len(nstream))

# ---- 문단 ↔ PDF 줄 (책 전체의 빈칸 뺀 모든 글자를 diff 로 맞춤) ----
def norm_c(c): return {'—': '-', '–': '-', '‐': '-', '−': '-'}.get(c, c)
hs = []   # (문단, 글자)
for i, q in enumerate(P):
    for s_, c in q['segs']:
        if c is None: continue
        for ch in fixch(s_):
            if ch.strip(): hs.append((i, norm_c(ch)))
ps = []   # (쪽, 줄 번호, 글자)
PX = []   # 같은 차례의 (x0, x1)
for n in range(1, NPG + 1):
    for li, (isb, ch, x0, x1, y) in enumerate(plines(n)):
        if isb:
            for c in ch: ps.append((n, li, norm_c(c['c']))); PX.append((c['bbox'][0], c['bbox'][2]))
def run_diff(a, b):
    fa, fb = os.path.join(WORK, 'a.txt'), os.path.join(WORK, 'b.txt')
    open(fa, 'w').write('\n'.join(a) + '\n'); open(fb, 'w').write('\n'.join(b) + '\n')
    out = subprocess.run(['diff', fa, fb], capture_output=True, text=True).stdout
    m, ops = {}, []
    ia = ib = 0
    for l in out.split('\n'):
        mm = re.match(r'(\d+)(?:,(\d+))?([acd])(\d+)(?:,(\d+))?$', l)
        if not mm: continue
        a0, a1 = int(mm.group(1)), int(mm.group(2) or mm.group(1)); b0, b1 = int(mm.group(4)), int(mm.group(5) or mm.group(4))
        if mm.group(3) == 'a': a0 += 1; a1 = a0 - 1
        if mm.group(3) == 'd': b0 += 1; b1 = b0 - 1
        while ia < a0 - 1 and ib < b0 - 1: m[ia] = ib; ia += 1; ib += 1
        ops.append((a0 - 1, a1, b0 - 1, b1)); ia, ib = a1, b1
    while ia < len(a) and ib < len(b): m[ia] = ib; ia += 1; ib += 1
    return m, ops
M, OPS = run_diff([c for _, c in hs], [c for *_, c in ps])
pdiff = []
for a0, a1, b0, b1 in OPS:
    at = ''.join(c for _, c in hs[a0:a1]); bt = ''.join(c for *_, c in ps[b0:b1])
    if not at and re.fullmatch(r'\d+\)', bt): continue        # 본문의 각주 번호 'N)' — 한글 파일에서는 [^N]
    pdiff.append((ps[min(b0, len(ps) - 1)][0], at, bt))
geo = {}
GCH = collections.defaultdict(list)   # 문단 → [(쪽, 줄, x0, x1, 글자)] — 표 칸 나누기에 씀
for k, (i, c) in enumerate(hs):
    if k not in M: continue
    n, li, _ = ps[M[k]]
    GCH[i].append((n, li, PX[M[k]][0], PX[M[k]][1], c))
    L = plines(n)[li]
    key = (n, li)
    g = geo.setdefault(i, dict(first=key, last=key, lx0=L[2], lx1=L[3]))
    if key < g['first']: g.update(first=key, lx0=L[2])
    if key >= g['last']: g.update(last=key, lx1=L[3])

LM, RM = 85.0, 510.0   # 본문 왼쪽·오른쪽 끝
def full(i): return i in geo and geo[i]['lx1'] >= RM - 14
def noindent(i): return i in geo and geo[i]['lx0'] < LM + 2.5
def centered(i):
    g = geo.get(i)
    if not g or g['first'] != g['last']: return False
    return g['lx0'] > 110 and abs((g['lx0'] + g['lx1']) / 2 - 297.5) < 8

# ---- 표시 ----
def marked(segs):
    chars = []
    for s_, c in segs:
        if c is None:
            if s_.startswith('\x00'): chars.append(('\x01' + s_.strip('\x00') + '\x02', None)); continue
        f = csf(c) if c else (0, False, '', False, False)
        for ch in fixch(s_): chars.append((ch, f))
    out = ''
    for key, idx, mk in ((1, 0, '**'), (3, 1, '°°'), (4, 2, '__')):
        pass
    n = len(chars)
    def flags(k):
        fl = [None] * n
        for j, (ch, f) in enumerate(chars):
            if f is not None and ch.strip(): fl[j] = f[k]
        for j in range(n):
            if fl[j] is None:
                L = next((fl[x] for x in range(j - 1, -1, -1) if fl[x] is not None), None)
                R = next((fl[x] for x in range(j + 1, n) if fl[x] is not None), None)
                fl[j] = bool(L and R) if chars[j][1] is not None else bool(L)
        return fl
    FB, FI, FU = flags(1), flags(3), flags(4)
    U = '\x03\x03'   # 밑줄 표시 — 책 글자의 밑줄 글자('___')와 섞이지 않게 잠시 다른 글자로
    st = {'**': False, '°°': False, U: False}
    for j, (ch, f) in enumerate(chars):
        if f is None: out += ch; continue
        want = {'**': FB[j] and ch != '\n', '°°': FI[j] and ch != '\n', U: FU[j] and ch != '\n'}
        for mk in (U, '°°', '**'):     # 닫기는 안쪽부터
            if st[mk] and not want[mk]: out += mk; st[mk] = False
        for mk in ('**', '°°', U):
            if want[mk] and not st[mk]: out += mk; st[mk] = True
        out += ch
    for mk in (U, '°°', '**'):
        if st[mk]: out += mk
    for mk in ('\\*\\*', '°°', U):
        # (빈칸은 양옆이 같은 꾸밈일 때만 꾸밈 안에 들므로 표시 안쪽 끝에 빈칸이 생기지 않음)
        out = re.sub(f'{mk}(\\s+){mk}', r'\1', out)
        out = re.sub(f'{mk}{mk}', '', out)
    out = out.replace(U, '__')
    out = out.replace('\x01', '[^').replace('\x02', ']')
    for _ in range(3): out = re.sub(r'(\[\^\d+\])(\*\*|°°|__)', r'\2\1', out)   # 각주 번호는 꾸밈 표시 밖으로
    return out
def plain(s): return re.sub(r'__(?=[^_\s])(.*?[^_\s])__', r'\1', re.sub(r'\*\*|°°|\[\^\d+\]', '', s))
def nofn(s): return re.sub(r'\[\^\d+\]', '', s)
CITE = re.compile(r'^(.*?\S)?( {2,})([-—–‐]\s*(?:\[[^\]]*\]\s*)?(?:Mv|Cv|마하왁가|쭐라왁가|Pv|Pc|NP|Sg|Pr|BMC|Vin|DN|MN|SN|AN|Mhv|[A-Z])[^\n]*)$')
NOWIDE = False
WIDE = []   # (앞 낱말, 뒤 낱말, 띄움?) — 확인용
WIDE_SPACE = {('야야스만따낭', '빳따깔랑')}   # 빠알리 두 낱말(āyasmantānaṁ pattakallaṁ)의 소리 — 띄움
def wide(m):
    a, b = m.group(1), m.group(3)
    sp = (a, b) in WIDE_SPACE or NOWIDE or hangul_join(a, b)
    WIDE.append((a, b, sp))
    return a + (' ' if sp else '') + b
def squeeze(s):
    # 줄 끝을 빈칸으로 밀어 다음 줄로 넘긴 곳('사    마-디야-미', '(법       랍)') — 한글끼리면 낱말 가운데인지 가름
    s = re.sub(r'([가-힣]+-?)( {3,})(?=[가-힣])([가-힣]+)', wide, s)
    s = re.sub(r'(_{2,}):(_{2,})', r'\1: \2', s)   # 'at ___:___ am/pm' — 화면이 '__:__' 를 밑줄 표시로 읽지 않게 빈칸 하나
    return re.sub(r'(?<=\S) {2,}(?=\S)', ' ', s).strip()

# ---- 이음 빈칸 (한글끼리) ----
FORCE_JOIN = [   # (앞 줄 끝, 다음 줄 첫머리, 이음 글자) — 줄이 덜 찼지만 인쇄본에서 한 문장이 다음 줄로 넘어간 곳(내용 검수로 확인)
    ('(anusāvana, 선언, 공표,', 'proclamation)', ' '),      # 176쪽
    ('(재가불자 이름[소유', '격])', ''),                     # 599쪽 '[소유격]'
    ('(재가불자', '이름[주격])', ' '),                       # 599쪽
]
JOIN_FIX, SPACE_FIX = set(), set()   # (앞 문단 번호) — 내용 검수에서 바로잡은 곳
try:
    from kiwipiepy import Kiwi
    KIWI = Kiwi()
except Exception:
    KIWI = None
ALLTXT = None
def hangul_join(a, b):
    """a 끝 낱말 + b 첫 낱말 사이에 빈칸이 있어야 하면 True"""
    global ALLTXT
    wa = re.findall(r'[가-힣]+$', plain(a)); wb = re.findall(r'^[가-힣]+', plain(b))
    if not wa or not wb: return True
    wa, wb = wa[0], wb[0]
    if ALLTXT is None: ALLTXT = ' '.join(plain(q['t']) for q in P)
    glued = len(re.findall(r'(?<![가-힣])' + wa + wb, ALLTXT)); sp = len(re.findall(r'(?<![가-힣])' + wa + ' ' + wb + r'(?![가-힣])', ALLTXT))
    if glued != sp: return sp > glued
    if KIWI:
        t1 = KIWI.space(wa + wb, reset_whitespace=True)
        return ' ' in t1
    return True

pages = collections.OrderedDict()
chapters, subs = [], []
def add(n, s, kind=None, title=None):
    pages.setdefault(n, []).append(s)
    if kind:
        at = re.sub(r'\*\*|°°|__', '', re.sub(r'^(## |\^\^ |:: |>> |%% )', '', s)).split('\n')[0].split('[^')[0].strip()[:20]
        (chapters if kind == 'ch' else subs).append((title or plain(re.sub(r'^(## |\^\^ |:: )', '', s)).replace('\n', ' ').strip(), n, len(pages[n]) - 1, at))

UP = os.path.join(REPO, 'public/uploads')
images, say = [], {}
def picture():
    url = f'/uploads/{BK}-p27-robe.jpg'
    fp = os.path.join(REPO, 'public' + url)
    if not os.path.exists(fp):
        import olefile, io
        from PIL import Image
        o = olefile.OleFileIO(HWP)
        name = next(x for x in o.listdir() if x[0] == 'BinData')
        raw = o.openstream(name).read()
        try: raw = zlib.decompress(raw, -15)
        except zlib.error: pass
        from PIL import ImageOps
        im = Image.open(io.BytesIO(raw)).convert('L')
        bb = ImageOps.invert(im).point(lambda v: 255 if v > 30 else 0).getbbox()   # 아래쪽 빈 여백은 잘라냄
        if bb: im = im.crop((max(0, bb[0] - 20), max(0, bb[1] - 20), min(im.width, bb[2] + 20), min(im.height, bb[3] + 20)))
        im.thumbnail((1000, 1000)); im.save(fp, quality=85)
    images.append({'image': url, 'caption': '안쪽에서 본 다섯 조각 가사 양식 (도표)'})
    return f'![#안쪽에서 본 다섯 조각 가사 양식 도표]({url})'

# 차례 단계 — PDF 줄 시작 자리
toc_lv = []
for n in range(5, 13):
    for isb, ch, x0, x1, y in plines(n):
        t = ''.join(c['c'] for c in ch)
        if t == '목차': continue
        lv = 0 if x0 < 90 else 1 if x0 < 105 else 2 if x0 < 118 else (3 if n == 5 else 2) if x0 < 125 else 3
        toc_lv.append((n, ''.join(c for c in t if H.match(c)), lv))

skipped = []
fnotes = collections.defaultdict(list)
CH14 = lambda q, pt: q['size'] == 1400 and q['allb'] and q['font'] == '한컴바탕'
def is_head(i, q, pt):
    big = q['allb'] and (q['size'] >= 1300 or (q['size'] >= 1200 and re.match(r'\d+\. ', pt)))   # 13pt 굵은 절 제목('5. 무효로 하는 조합(…)(= …)'·'상와사(Saṁvāsa):')은 길거나 ':' 로 끝나도 제목
    if not pt or q['nl'] > (2 if big else 1) or len(pt) > (120 if big else 70) or re.search(r'[.]$', pt) or (re.search(r'[:：]$', pt) and not big): return False
    if q['size'] >= 1300 and q['bfrac'] >= 0.3: return True   # 제목 앞부분만 굵은 13pt 절 제목('3. 악가 사모다나 빠리와사(Agghasamodhāna…)')
    if q['allb'] and q['size'] >= 1200 and q['font'] in ('한컴바탕', '나눔고딕', '맑은 고딕'): return not re.search(r'니다\.?$', pt)
    if q['font'] == '함초롬바탕' and q['size'] == 1200 and re.search(r'깜마 와짜', pt): return True
    if q['alli'] and len(pt) <= 60 and not re.search(r'[.:]$|다\.?$', pt): return True
    return False

TABLE_PAGES = None
def latin(i):
    t = plain(P[i]['t'])
    lat = len(re.findall(r'[A-Za-zĀ-ž\u1e00-\u1eff]', t)); han = len(re.findall(r'[가-힣]', t))
    return lat >= 8 and han <= lat * 0.15
def tableish(i):
    t = P[i]['t'].strip()
    return P[i]['nl'] == 1 and len(re.findall(r'\S {2,}\S', t)) >= 1 and not CITE.match(P[i]['t'].rstrip()) and len(t) < 70

def cite_split(s):
    """'본문     -Cv.V.1.1' → (본문, 출전) — 출전이 없으면 (s, None)"""
    lines = s.split('\n')
    m = CITE.match(lines[-1].rstrip())
    if not m: return s, None
    body = '\n'.join(lines[:-1] + [m.group(1) or '']).rstrip()
    return body, m.group(3).strip()

JOINS = []
LJOINS = []
blocks = []   # (쪽, 종류, 글, 문단 번호들)
i = 0
grp = None
def flush():
    global grp
    if grp: blocks.append(grp); grp = None
while i < len(P):
    q = P[i]; n = PGOF[i]; t = q['t']
    if q['pic'] and not t.strip():
        flush(); blocks.append([n, 'pic', picture(), [i]]); i += 1; continue
    if not t.strip(): flush(); i += 1; continue
    for nn, paras in q['notes']:
        txt = '\n'.join(squeeze(marked(segs_of(x)[0])) for x in paras).strip()
        txt = re.sub(r'^\s+', '', txt)
        fnotes[fnpage[(i, nn)]].append(f'[^{nn}]: {txt}')
    s = marked(q['segs']); pt = squeeze(plain(s))
    if pt == '안쪽에서 본 다섯 조각 가사 양식':   # 그림(한글 파일에서는 앞 문단 '만듭니다.'에 붙어 있음)은 인쇄본처럼 그림 설명 줄 바로 위에
        flush(); blocks.append([n, 'pic', picture(), [i]])
    # 앞쪽·판권
    if n == 1:
        if q['size'] == 4000: flush(); blocks.append([n, 'ch', '^^ ' + pt, [i], '속표지'])
        elif grp and grp[3][-1] == i - 1 and grp[1] == 'c' and P[i - 1]['size'] == q['size']: grp[2] += '\n' + squeeze(s.replace('**', '')); grp[3].append(i)
        else: flush(); grp = [n, 'c', ':: ' + squeeze(s.replace('**', '')), [i]]
        i += 1; continue
    if n == 3:
        if grp and grp[1] == 'c3': grp[2] += '\n' + squeeze(s)
        else: flush(); grp = [n, 'c3', ':: ' + squeeze(s), [i], '알림']
        i += 1; continue
    if 5 <= n <= 12:
        flush()
        if pt.replace(' ', '') == '목차': blocks.append([n, 'ch', '## ' + '목차', [i], '목차']); i += 1; continue
        hz = ''.join(c for c in pt if H.match(c))
        k = next((k for k, (pg, h, lv) in enumerate(toc_lv) if h and pg == n and (h == hz or hz.startswith(h) or h.startswith(hz))), None)
        if k is None: sys.exit(f'차례 줄을 PDF 에서 못 찾음: {n} {pt!r}')
        pg, h, lv = toc_lv[k]; toc_lv[k] = (pg, '', lv)
        m = re.match(r'(.+?)\s*/\s*(\d+)$', pt)
        name = squeeze(m.group(1))
        row = '-' * lv + ('**' + name + '**' if q['allb'] else name) + ' | ' + m.group(2)
        blocks.append([n, 'toc', row, [i]]); i += 1; continue
    NOWIDE = n == 622   # 판권 '편  역   담마다야다' 같은 칸 띄움은 낱말 가름이 아님
    if n == 622:   # 판권 — 빈 문단 없이 이어진 줄끼리 한 묶음(가운데 줄은 가운데 묶음)
        if not any(b[1] == 'ch' and b[0] == 622 for b in blocks): flush(); blocks.append([n, 'ch', ':: **' + pt + '**', [i], '판권지']); i += 1; continue
        kind = 'c' if (centered(i) or q['size'] == 1500 or q['font'] in ('함초롬돋움', '맑은 고딕') or pt.startswith('[비매품]')) else 'p'
        if grp and grp[3][-1] == i - 1 and grp[1] == kind and P[i - 1]['size'] == q['size']: grp[2] += '\n' + squeeze(s); grp[3].append(i)
        else: flush(); grp = [n, kind, (':: ' if kind == 'c' else '') + squeeze(s), [i]]
        i += 1; continue
    if CH14(q, pt):
        flush(); blocks.append([n, 'ch', '## ' + squeeze(s.replace('**', '')), [i], pt]); i += 1; continue
    if is_head(i, q, pt):
        flush()
        hs_ = squeeze(s.replace('**', ''))
        if q['font'] == '함초롬바탕' or CITE.match(q['t'].rstrip()):
            hs_ = squeeze(re.sub(r'\s{4,}', ' ', s.replace('**', '').strip()))
        hs_ = re.sub(r'^°°(.*)°°$', r'°°\1°°', hs_)
        blocks.append([n, 'sub', '## ' + hs_, [i]]); i += 1; continue
    # 이어지는 문단?
    prev = i - 1
    fj = next((sp for a_, b_, sp in FORCE_JOIN if grp and grp[3][-1] == prev and plain(P[prev]['t']).rstrip().endswith(a_) and pt.startswith(b_)), None)
    if fj is not None:
        grp[2] = grp[2] + fj + squeeze(s); grp[3].append(i); i += 1; continue
    ended = re.search(r'[.?!]["”’)\]]?$|[.?!]["”’]?\s*(\[\^\d+\])?$', plain(P[prev]['t']).rstrip()) if prev >= 0 else True
    if grp and grp[3][-1] == prev and grp[1] in ('p', 'g') and full(prev) and noindent(i) and not CITE.match(P[prev]['t'].rstrip()) \
            and (not ended or PGOF[prev] != PGOF[i]):
        a = grp[2]; b = squeeze(s)
        if prev in JOIN_FIX: sp = ''
        elif prev in SPACE_FIX: sp = ' '
        elif re.search(r'[A-Za-zĀ-ž\u1e00-\u1eff]-$', plain(a)) and re.match(r'[A-Za-zĀ-ž\u1e00-\u1eff]', plain(b)): sp = ''
        elif re.search(r'[가-힣]$', plain(a)) and re.match(r'[가-힣]', plain(b)): sp = ' ' if hangul_join(a, b) else ''
        else: sp = ' '
        JOINS.append((prev, PGOF[prev], PGOF[i], plain(a)[-25:], plain(b)[:25], sp))
        grp[2] = a + sp + b; grp[3].append(i)
        grp[1] = 'p' if grp[1] == 'p' else 'g'
        i += 1; continue
    # 한글 파일에서 줄마다 엔터를 친 로마자(빠알리·영어) 글: 앞 줄이 문장 끝(. ? ! : ×N)으로 끝나지 않았으면 이음
    if grp and grp[3][-1] == prev and grp[1] in ('p', 'g') and latin(prev) and latin(i) and not CITE.match(P[prev]['t'].rstrip()) \
            and not re.search(r'[.?!:;…_]["”’)]?$|×\s*\d$|”$', plain(P[prev]['t']).rstrip()) and not centered(i) \
            and not re.match(r'(?=[^:]{0,12}[가-힣])[0-9가-힣 ]{1,12}:', pt):   # 다음 줄이 '12일: …'·'음란한 말: …' 같은 목록 줄이면 잇지 않음
        a = grp[2]; b = squeeze(s)
        sp = '' if re.search(r'[A-Za-zĀ-ž\u1e00-\u1eff]-$', plain(a)) and re.match(r'[A-Za-zĀ-ž\u1e00-\u1eff]', plain(b)) else ' '
        LJOINS.append((PGOF[i], plain(a)[-30:], plain(b)[:30], sp))
        grp[2] = a + sp + b; grp[3].append(i)
        i += 1; continue
    # 빠알리 소리 줄(‘반떼-’처럼 긴소리 표시)이 문장 가운데에서 다음 줄로 넘어간 곳 — 503쪽 '…빱밧자시일랑 / 담망 야-짜-미.'
    pron = lambda x: len(re.findall(r'[가-힣]-', plain(x))) >= 2
    if grp and grp[3][-1] == prev and grp[1] in ('p', 'g') and pron(P[prev]['t']) and pron(q['t']) and re.search(r'[가-힣]$', plain(P[prev]['t']).rstrip()) \
            and re.match(r'[가-힣]', pt) and not re.match(r'.{0,8}[:：]', pt):
        grp[2] = grp[2] + ' ' + squeeze(s); grp[3].append(i)
        i += 1; continue
    # 표처럼 칸을 맞춘 줄 묶음
    if tableish(i):
        j = i
        while j < len(P) and P[j]['t'].strip() and tableish(j): j += 1
        if j - i >= 3:
            flush()
            def cells(k):   # PDF 에서 글자 사이가 8pt 넘게 벌어진 곳이 칸 경계 (빈칸 하나 = 3pt 남짓)
                ch = GCH[k]; out_, cur_ = [], ''
                src = plain(P[k]['t']).strip(); pos = 0
                for z, (pg_, li_, x0_, x1_, c_) in enumerate(ch):
                    if z and (x0_ - ch[z - 1][3] > 8 or li_ != ch[z - 1][1]): out_.append(cur_); cur_ = ''
                    cur_ += c_
                out_.append(cur_)
                # 빈칸 없이 모은 칸 글을 한글 파일 글(빈칸 포함)에서 다시 찾아 빈칸을 되살림
                res = []
                for cell in out_:
                    pat = r'\s*'.join(re.escape(x) for x in cell)
                    m_ = re.compile(pat).search(src, pos)
                    if not m_: return [squeeze(c) for c in re.split(r' {2,}', src)]
                    res.append(squeeze(m_.group(0))); pos = m_.end()
                return res
            groups_, cur = [], []
            for k in range(i, j):
                r = cells(k)
                if cur and r[0].startswith('-') and not cur[0][0].startswith('-'): groups_.append(cur); cur = []   # '-ant' 처럼 어간 줄이면 새 표
                cur.append(r)
            groups_.append(cur)
            flush()
            for rows in groups_:
                w = max(len(r) for r in rows)
                for r in rows:   # '목적격: -iṁ' 처럼 격 이름 뒤가 좁게 붙은 칸은 나눔
                    if len(r) < w and re.match(r'\S+: \S', r[0]): r[0:1] = r[0].split(' ', 1)
                rows = [r + [''] * (w - len(r)) for r in rows]
                md = ['| ' + ' | '.join(rows[0]) + ' |', '|' + '---|' * w] + ['| ' + ' | '.join(r) + ' |' for r in rows[1:]]
                blocks.append([n, 'tab', '\n'.join(md), list(range(i, j))])
            i = j; continue
    short = q['nl'] == 1
    gloss = lambda x: re.match(r'\*\*[^*\n]+\*\*\s*[:：]', x)   # 용어 설명 항목('**Abbhantara(압반따라)**: …')은 항목마다 문단
    if gloss(squeeze(s)) or (grp and gloss(grp[2])): short = False
    if grp and grp[3][-1] == prev and short and P[prev]['nl'] == 1 and grp[1] in ('p', 'g') and not grp[2].startswith(('## ', '>> ')) and len(grp[3]) >= 1 and grp.__len__() and P[grp[3][0]]['nl'] == 1 and not centered(i):
        grp[2] += '\n' + squeeze(re.sub(r' {4,}', ' ', s) if CITE.match(q['t'].rstrip()) else s); grp[3].append(i); grp[1] = 'g'
        i += 1; continue
    flush()
    if centered(i): grp = [n, 'c', ':: ' + squeeze(s), [i]]
    else:
        body, cite = cite_split(s.rstrip())
        if cite is not None:
            if body.strip(): blocks.append([n, 'p', squeeze(body), [i]])
            blocks.append([n, 'r', '>> ' + cite, [i]])
        else: grp = [n, 'p', squeeze(s), [i]]
    i += 1
flush()

# 차례는 쪽마다 %% 하나
out_blocks = []
for b in blocks:
    if b[1] == 'toc' and out_blocks and out_blocks[-1][1] == 'toc' and out_blocks[-1][0] == b[0]:
        out_blocks[-1][2] += '\n' + b[2]
    else: out_blocks.append(list(b))
for b in out_blocks:
    n, kind, txt = b[0], b[1], b[2]
    if kind == 'toc': txt = '%% ' + txt
    if kind == 'ch': add(n, txt, 'ch', b[4])
    elif kind == 'c3': add(n, txt, 'ch', '알림')
    elif kind == 'sub': add(n, txt, 'sub', plain(txt[3:]).strip())
    else: add(n, txt)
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
    body += f"=== {n}쪽 ===\n\n" + '\n\n'.join(pages[n]) + '\n\n'
body = body.rstrip() + '\n'
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': images, 'say': say, 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
print('장', len(chapters), '소제목', len(subs), '쪽', len(order), '각주', sum(len(v) for v in fnotes.values()), '→', out)

open(os.path.join(WORK, 'joins.tsv'), 'w').write('\n'.join(f'{a}\t{b}\t{c}\t{d}\t[{e!r}]\t{f}' for a, b, c, d, f, e in JOINS) + '\n')
open(os.path.join(WORK, 'ljoins.tsv'), 'w').write('\n'.join(f'{a}\t{b}\t[{d!r}]\t{c}' for a, b, c, d in LJOINS) + '\n')
print('가득 찬 줄 이음:', len(JOINS), '→', os.path.join(WORK, 'joins.tsv'))
print('넓은 빈칸 이음:', [(a, b) for a, b, sp in WIDE if not sp])
if VERIFY:
    print('PDF 본문 글자와 다른 곳(각주 번호 빼고):', len(pdiff))
    for x in pdiff[:60]: print('  ', x)
    fa = ''.join(norm_c(c) for n in sorted(fnotes) for x in fnotes[n] for c in plain(re.sub(r'^\[\^(\d+)\]: ', r'\1)', x)) if c.strip())
    fb = ''.join(norm_c(c['c']) for n in range(1, NPG + 1) for isb, ch, *_ in plines(n) if not isb for c in ch)
    m2, ops2 = run_diff(list(fa), list(fb))
    print('각주 글자와 다른 곳:', len(ops2))
    for a0, a1, b0, b1 in ops2[:20]: print('  ', fa[a0:a1], '|', fb[b0:b1])
