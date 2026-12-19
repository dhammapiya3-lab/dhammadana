"""『위나야 I — 빅쿠 227계』(DL-0078, 담마다야다 빅쿠 편저, 초기불교 세나니승원 초판 2023) → content/texts/DL-0078.json
  python3 tools/hwp2text_dl0078.py 책.hwp 책.pdf [--verify]
  (다음에 python3 tools/split_chapters.py --write → python3 tools/join_pagewords.py --scan DL-0078)

글은 한글(HWP) 파일에서, 쪽은 PDF 에서 (DL-0073 과 같은 방식). 두 파일은 같은 판(한글 파일을 Hancom PDF 로 낸 938쪽, A4).
- PDF 쪽 = 인쇄 쪽 + 6 (PDF 7쪽 '- 1 -' ~ 938쪽 '- 932 -', 쪽 아래 가운데). 1~6쪽(속표지·빈 쪽·일러두기·빈 쪽·목차 둘)은 이름 없는 쪽
  — 단, 목차 둘째 쪽(PDF 6)은 인쇄된 '- 6 -' 대로 '6쪽'(운영자 결정 2026-12-20 — 본문 1쪽 앞이라 쪽 이름이 1씩 늘지 않는 것은 알고 둠).
- 쪽 나눔: 한글 파일의 한글 글자(본문 / 각주)를 차례대로 PDF 쪽마다(쪽 아래 쪽 번호(780pt 아래) 뺌, 각주 구분선(너비 142pt) 아래는 각주)
  그 쪽 한글 글자 수만큼 나누고 쪽마다 글자 모음이 같은지 확인(다르면 멈춤). 문단은 시작한 쪽에, 각주 풀이는 풀이가 시작하는 쪽 끝에.
- 줄 잇기: 이 책은 빠알리 경문(깜마와짜·계목 등)을 인쇄 줄마다 '엔터'로 나눠 적었다(한 낱말 가운데에서 나눈 곳도 — 'bhik' / 'khu').
  그래서 한글 파일의 모든 글자를 PDF 글자와 하나씩 맞춰(빈칸 빼고 두 줄기가 똑같음 — 각주 번호는 PDF 에 '18)' 로 찍힘) 문단마다 마지막
  인쇄 줄의 오른쪽 끝을 알고, 다음 문단의 첫 낱말(로마자 — 낱말 단위로 줄이 바뀜) 또는 첫 글자(한글·부호 — 글자 단위로 바뀜)가
  앞 줄 끝 빈자리에 들어가지 못했으면(줄이 꽉 차서 넘어간 것) — 단 한글 줄 ↔ 로마자 줄, 한국어 문장이 끝난 줄 다음, 목록·번호·'대답:' 같은
  머리로 시작하는 줄은 일부러 바꾼 줄(nojoin)
  앞 문단에 이어 붙인다(앞 문단 끝에 빈칸이 있으면 빈칸 하나, 없으면 붙임 — DL-0075 의 '일부러 바꾼 줄' 가르기).
  일부러 바꾼 줄(게송·목록·짧은 줄)이 빈 줄 없이 이어지면 한 문단 안 줄 바꿈 — 빈칸 하나로 들여 쓴 줄(' ' 로 시작)은 새 문단, 두 칸 넘게
  들여 쓴 줄(질문:/대답: 아래 매달린 줄 등)은 앞 줄에 이어짐. 빈칸 하나로 들여 쓴 줄도 앞 줄과 함께
  한 줄짜리이고 앞 줄이 문장 끝(. ? ! ” ’ ))으로 끝나지 않으면(쉼표·쌍점으로 끝나는 목록) 줄 바꿈으로 이어짐. 여러 줄로 흐른 문단이 문장 끝으로 끝나면 다음의 들여쓰기 없는 줄은 새 문단,
  들여쓰기 없이 여러 줄로 흐르는 문단도 새 문단. 줄마다 따로인 묶음이
  다음 쪽으로 넘어가면 그 쪽에서 새 문단.
- 장: 속표지(PDF 1) · 일러두기(PDF 3) · 목차(PDF 5~6, %% 차례) · 15pt 큰 제목(담마와 위나야 … 부록 · 참고 문헌 · 용어 해설) · 판권지(931쪽).
  장 이름은 그 자리에 인쇄된 제목 그대로(목차와 다른 곳: '위나야(계율)에 대한 질문과 대답 허락', '니다눗데소(서언)').
- 소제목(## · 읽기 목차 아랫단계): 13pt 제목(부록 1~12, '가사 천 장' 같은 품 이름 등), 계율마다의 '‘…’ 학습 계율(계목), …sikkhāpadaṃ' 줄과
  빠알리 이름만 인쇄된 계율 제목 줄('Ovādasikkhāpadaṃ' — 훈계 장 등).
- 가운데 맞춤: 이 한글 파일은 정렬을 모두 양쪽 맞춤으로 두고 앞에 빈칸을 많이 넣어 가운데로 보이게 했음 → 앞 빈칸이 8칸 넘고
  (앞 빈칸이 15칸 넘거나 PDF 에서 그 줄의 가운데가 쪽 가운데 30pt 안) 빈 줄 뒤에서 시작하는 묶음만 ':: '. 빈칸을 많이 넣어 들여 쓴 대화 아래 줄('승인자: …' 밑 소리·뜻 줄)은 앞 줄에 이어 줄 바꿈.
- 용어 해설(923쪽~)은 굵은 낱말로 시작하는 줄마다 새 문단(한 줄 항목이 빈 줄 없이 이어진 곳도).
- 굵게 **…**(글자 모양 굵게), 기울임 °°…°°(글자 모양 기울임 — '구워진'·'1) 대상:' 같은 작은 머리 글이 기울임). 글자 색은 표시하지 않음.
- 한컴 기호 글꼴 U+F09E 는 가운뎃점 ·(쪽 그림으로 확인 — '···' 생략, '위나야 I · 빅쿠 227계'), U+F020 은 빈칸.
  한글 파일의 자동 번호 문단(head-shape outline) 1곳(431쪽 '①')은 인쇄본처럼 '① ' 을 붙임.
- 각주 677개(책 전체 이어 번호) → [^n] / [^n]:.
--verify: 쪽마다 본문·각주 글자에서 빈칸·표시를 빼고 PDF 글자층과 견줌(각주 번호 'n)' 은 PDF 쪽에서 뺌) — 다른 곳을 모두 보임.
"""
import sys, os, re, json, bisect, collections, subprocess
import xml.etree.ElementTree as ET
import fitz

HWP, PDF = sys.argv[1], sys.argv[2]
VERIFY = '--verify' in sys.argv
BK, ED = 'DL-0078', '초판'
OFF = 6
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0078'
os.makedirs(WORK, exist_ok=True)
xmlp = os.path.join(WORK, 'book.xml')
if not os.path.exists(xmlp) or os.path.getmtime(xmlp) < os.path.getmtime(HWP):
    with open(xmlp, 'wb') as f: subprocess.run(['hwp5proc', 'xml', HWP], stdout=f, check=True)
root = ET.parse(xmlp).getroot()
DI = root.find('DocInfo')
CS = list(DI.iter('CharShape')); PSH = list(DI.iter('ParaShape'))
def csf(i):
    c = CS[int(i)]; return int(c.get('basesize')), c.get('bold') == '1', c.get('italic') == '1'

FIXCH = {'\uf09e': '·', '\uf020': ' ', '\t': ' ', '\u3000': ' '}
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

P = []
for sec in root.find('BodyText'):
    for cs_ in sec.iter('ColumnSet'):
        for p in cs_.findall('Paragraph'):
            segs, notes = segs_of(p)
            ps = PSH[int(p.get('parashape-id'))]
            if ps.get('head-shape') == 'outline':   # 자동 번호 문단 1곳 — 인쇄본 '①'
                segs.insert(0, ('① ', next(c for s_, c in segs if c)))
            q = dict(segs=segs, notes=notes, nl=len(p.findall('LineSeg')))
            q['t'] = fixch(''.join(s for s, c in segs if c is not None))
            cnt = collections.Counter(); bl = True
            for s, c in segs:
                if c and s.strip(): z, b, it = csf(c); cnt[z] += len(s.strip()); bl = bl and b
            q['size'] = cnt.most_common(1)[0][0] if cnt else 0
            q['allb'] = bool(cnt) and bl
            P.append(q)

def ptext(p): return ''.join(t.text or '' for t in p.iter('Text'))

# ---- 쪽 나눔 ----
H = re.compile('[가-힣]')
d = fitz.open(PDF)
NPG = d.page_count
def sepy(n):   # 각주 구분선 높이 — 없으면 None
    ys = [x['rect'].y0 for x in d[n - 1].get_drawings() if 130 < x['rect'].width < 150 and x['rect'].height < 1]
    return min(ys) if ys else None
SEP = {n: sepy(n) for n in range(1, NPG + 1)}
RAW = {}
def raw(n):
    if n not in RAW: RAW[n] = d[n - 1].get_text('rawdict')['blocks']
    return RAW[n]
bstream, nstream, markpos = [], [], {}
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
    sy = SEP[n]; body, note = [], []
    for b in raw(n):
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    y = c['origin'][1]
                    if y < 780 and H.match(c['c']): (note if sy is not None and y > sy else body).append(c['c'])
    for st, p0, pc, lab in ((bstream, bp, body, '본문'), (nstream, np_, note, '각주')):
        seg = st[p0:p0 + len(pc)]
        if collections.Counter(c for _, c in seg) != collections.Counter(pc):
            x, y = collections.Counter(c for _, c in seg), collections.Counter(pc)
            sys.exit(f'PDF {n}쪽 {lab} 글자가 한글 파일과 다름 {dict((x - y).most_common(5))} {dict((y - x).most_common(5))}')
    bp += len(body); np_ += len(note); bb.append(bp); nb.append(np_)
assert bp == len(bstream) and np_ == len(nstream), (bp, len(bstream), np_, len(nstream))
first, fnpage = {}, {}
for j, (i, ch) in enumerate(bstream): first.setdefault(i, j)
for j, (k, ch) in enumerate(nstream): fnpage.setdefault(k, min(NPG, bisect.bisect_right(nb, j)))
for k, j in markpos.items(): fnpage.setdefault(k, min(NPG, bisect.bisect_right(bb, j)))
PGOF, cur = [], 1
for i, q in enumerate(P):
    if i in first: cur = min(NPG, bisect.bisect_right(bb, first[i]))
    PGOF.append(cur)
import time; print(time.strftime('%X'));print('쪽마다 한글 글자 모음이 PDF 와 같음:', NPG, '쪽, 본문', len(bstream), '각주', len(nstream))

# ---- 모든 글자를 PDF 줄에 맞추기 (줄 잇기용) ----
COMPAT = {'\uf912': '裸', '\uf983': '旅'}
KNOWN = {'그는빅쿠니와': '그\uf000\uf000빅쿠니와'}   # 각주 438 — 한글 파일은 옛 한글 자모 조합 '그ᅟᅳᆫ'(PDF 는 글꼴에 없는 자리 두 개로 그려짐), 쪽 그림대로 '그는'으로 고침(FIX, 운영자 결정 2026-12-20)
FIX = [('그\u115f\u1173\u11ab 빅쿠니와', '그는 빅쿠니와')]   # 본문을 다 만든 뒤 바꿈(글자 맞추기는 한글 파일 그대로)
hs = []   # (문단, 글자)
for i, q in enumerate(P):
    for s, c in q['segs']:
        if c is None: hs.extend((i, ch) for ch in s.strip('\x00') + ')')
        else: hs.extend((i, 'ž' if ch == '\uf09e' else ch) for ch in s if not ch.isspace() and ch != '\uf020')
pl = []   # (쪽, 줄 bbox, 줄 안 글자들)
for n in range(1, NPG + 1):
    sy = SEP[n]
    for b in raw(n):
        for l in b.get('lines', []):
            chs = [c for s in l['spans'] for c in s['chars']]
            if not chs or chs[0]['origin'][1] > 780 or (sy is not None and chs[0]['origin'][1] > sy): continue
            li = len(pl); pl.append((n, l['bbox'], chs))
            for c in chs:
                if not c['c'].isspace(): pass
ps = [(li, c) for li, (n, bx, chs) in enumerate(pl) for c in chs if not c['c'].isspace()]
if len(hs) != len(ps): sys.exit(f'한글 파일 글자 수 {len(hs)} ≠ PDF 글자 수 {len(ps)}')
for k, ((i, ch), (li, c)) in enumerate(zip(hs, ps)):
    if ch != c['c'] and COMPAT.get(ch) != c['c']:
        sys.exit(f'글자가 다름 {k}: {ch!r} ≠ {c["c"]!r} 문단 {i} {P[i]["t"][:40]!r}')
LASTL, FIRSTC = {}, {}
for (i, ch), (li, c) in zip(hs, ps):
    LASTL[i] = li
    FIRSTC.setdefault(i, (li, c))
RIGHT = 534.67
def fits_after(a, b):
    """문단 b 의 첫 낱말이 문단 a 의 마지막 인쇄 줄 끝 빈자리에 들어갔겠는가 — 들어갔으면 일부러 바꾼 줄"""
    if a not in LASTL or b not in FIRSTC: return True
    la = LASTL[a]; n, bx, chs = pl[la]
    room = RIGHT - bx[2]
    lb, c0 = FIRSTC[b]; nb_, bxb, chb = pl[lb]
    k = next(j for j, c in enumerate(chb) if c is c0)
    w = 0; x0 = chb[k]['bbox'][0]; x1 = x0
    if re.match(r'[A-Za-zĀ-ſḀ-ỿ]', chb[k]['c']):   # 로마자는 낱말 단위로 줄이 바뀜 → 첫 낱말 너비
        for c in chb[k:]:
            if c['c'].isspace(): break
            x1 = c['bbox'][2]
    else: x1 = chb[k]['bbox'][2]   # 한글·부호는 글자 단위로 줄이 바뀜(한글 파일) → 첫 글자 너비
    w = x1 - x0
    sw = 3.0   # 빈칸 너비(12pt 글꼴 약 3pt)
    return w + sw <= room - 0.5

def centered(i):
    """문단 i 의 첫 인쇄 줄이 쪽 가운데에 놓였는가(앞 빈칸으로 가운데 맞춘 줄) — 대화 아래 들여 쓴 줄과 가름"""
    if i not in FIRSTC: return False
    n, bx, chs = pl[FIRSTC[i][0]]
    xs = [c['bbox'] for c in chs if not c['c'].isspace()]
    if not xs: return False
    x0, x1 = min(b[0] for b in xs), max(b[2] for b in xs)
    return abs((x0 + x1) / 2 - (59.97 + RIGHT) / 2) < 30 and x0 > 75 and x1 < RIGHT - 15

HANGUL = re.compile('[가-힣ㄱ-ㅣ]')
def nojoin(a, b):
    """꽉 찬 줄 다음이라도 일부러 바꾼 줄로 볼 곳"""
    a, b = a.rstrip(), b.strip()
    if not a or not b: return True
    if re.match(r'[‧·•\-–―①-⑳❶-❿(\[]|\d+[).]|[가-힣]{1,4}\s?:', b): return True   # 목록·번호·'대답:' 같은 머리
    la = next((c for c in reversed(a) if c.isalnum()), ''); fb = next((c for c in b if c.isalnum()), '')
    if bool(HANGUL.match(la)) != bool(HANGUL.match(fb)): return True   # 한글 줄 ↔ 로마자 줄(소리·번역 줄)
    if HANGUL.match(fb) and re.search(r'[.?!”’)]$', a): return True   # 한국어 문장이 끝난 줄 다음
    return False

# ---- 표시 ----
def marked(segs):
    chars = []
    for s_, c in segs:
        if c is None:
            if s_.startswith('\x00'): chars.append(('\x01' + s_.strip('\x00') + '\x02', None, None)); continue
            for ch in s_: chars.append((ch, None, None)); continue
        _, b, it = csf(c)
        for ch in s_: chars.append((ch, b, it))
    n = len(chars)
    def fill(k):
        fl = [None] * n
        for j, x in enumerate(chars):
            if x[k] is not None and x[0].strip() and x[0] != '\n': fl[j] = x[k]
        L, R = [None] * n, [None] * n
        cur = None
        for j in range(n):
            L[j] = cur
            if fl[j] is not None: cur = fl[j]
        cur = None
        for j in range(n - 1, -1, -1):
            R[j] = cur
            if fl[j] is not None: cur = fl[j]
        for j in range(n):
            if fl[j] is None: fl[j] = bool(L[j] and R[j])
        return fl
    fb, fi = fill(1), fill(2)
    out, B, I = '', False, False
    for j, (ch, _, _) in enumerate(chars):
        b = fb[j] and ch != '\n'; it = fi[j] and ch != '\n'
        if I and not it: out += '°°'; I = False
        if B and not b: out += '**'; B = False
        if b and not B: out += '**'; B = True
        if it and not I: out += '°°'; I = True
        out += ch
    if I: out += '°°'
    if B: out += '**'
    out = fixch(out)
    for m in ('°°', r'\*\*'):
        out = re.sub(m + r'(\s+)' + m, r'\1', out)
        out = re.sub(m + r'([^*°\n]*?)(\s+)' + m, m.replace('\\', '') + r'\1' + m.replace('\\', '') + r'\2', out)
        out = re.sub(m + r'(\s+)([^*°\n]*?)' + m, r'\1' + m.replace('\\', '') + r'\2' + m.replace('\\', ''), out)
    out = out.replace('°°°°', '').replace('****', '')
    out = '\n'.join(re.sub(r'(?<=\S) {2,}', ' ', x) for x in out.split('\n'))
    return out.replace('\x01', '[^').replace('\x02', ']')
def plain(s): return re.sub(r'\*\*|°°|\[\^\d+\]', '', s)
def nofn(s): return re.sub(r'\[\^\d+\]', '', s)
def lead(t): return len(t) - len(t.lstrip(' '))

pages = collections.OrderedDict()
chapters, subs = [], []
def add(n, s, kind=None, title=None):
    pages.setdefault(n, []).append(s)
    if kind:
        at = re.sub(r'\*\*|°°', '', re.sub(r'^(## |\^\^ |:: |>> |%% )', '', s)).split('\n')[0].split('[^')[0].strip()[:20]
        (chapters if kind == 'ch' else subs).append((title or plain(re.sub(r'^(## |\^\^ |:: )', '', s)).replace('\n', ' ').strip(), n, len(pages[n]) - 1, at))

fnotes = collections.defaultdict(list)
def notes_of(i):
    for nn, paras in P[i]['notes']:
        txt = '\n'.join(marked(segs_of(x)[0]).strip() for x in paras).strip()
        fnotes[fnpage[(i, nn)]].append(f'[^{nn}]: {txt}')
RULE = re.compile(r'^(‘[^’]+’ 학습 계[율목]|[A-ZĀĪŪṬ][a-zāīūṃṅñṭḍṇḷ·–-]*sikkhāpada[ṃm]?\s*$)')
def is_head(q): return q['size'] in (1300, 1500) or (RULE.match(q['t'].strip()) and len(q['t'].strip()) < 100 and '\n' not in q['t'])
CHNAME = {}
skipped = []
toc_rows = []
blocks = []   # (쪽, 종류, 글, 문단 번호들)
CEN = set()   # 가운데로 둔 문단
GLOSS = 929   # 용어 해설이 시작하는 PDF 쪽(인쇄 923쪽)
JOINS = []   # 이어 붙인 곳(검수용 — DUMP 환경 변수가 있으면 /tmp/dl0078/joins.tsv)
i = 0
while i < len(P):
    q = P[i]; n = PGOF[i]; t = q['t']
    if not t.strip(): i += 1; continue
    notes_of(i)
    s = marked(q['segs'])
    pt = plain(s).strip()
    # ---- 앞쪽 ----
    if n == 1:
        if q['size'] == 4000: add(n, '^^ ' + pt, 'ch', '속표지')
        else: add(n, ':: ' + pt)
        i += 1; continue
    if n == 3:
        if pt == '일러두기': add(n, '## 일러두기', 'ch'); i += 1; continue
        # 빈 줄 없이 이어진 두 줄은 한 문단
        if i > 0 and P[i - 1]['t'].strip() and pages[3][-1] != '## 일러두기': pages[3][-1] += '\n' + s.strip()
        else: add(n, s.strip())
        i += 1; continue
    if n in (5, 6):
        if pt == '목차': add(n, '## 목차', 'ch'); i += 1; continue
        m = re.match(r'^(\s*)(.+?)\s*[…‥·.]{3,}[…‥·.\s]*(\d+)\s*$', pt if not t.startswith('  ') else t.rstrip())
        m2 = re.match(r'^\s+(.+?) / (\d+)\s*$', t)
        if m2: row = f'- {m2.group(1).strip()} | {m2.group(2)}'
        elif m: row = f'{m.group(2).strip()} | {m.group(3)}'
        else: row = pt
        toc_rows.append((n, row)); i += 1
        if i < len(P) and PGOF[i] > 6 and all(not P[j]['t'].strip() for j in range(i, min(len(P), i + 1))):
            pass
        continue
    if toc_rows and n > 6:
        for pg in (5, 6):
            rows = [r_ for p_, r_ in toc_rows if p_ == pg]
            if rows: add(pg, '%% ' + '\n'.join(rows))
        toc_rows = []
    if n >= NPG - 1 and n == 937:   # 판권지
        if not pages.get(n): add(n, ':: **' + pt + '**', 'ch', '판권지'); i += 1; continue
        if q['allb']: pages[n][-1] += '\n**' + pt + '**'; i += 1; continue
        # 판권 줄들: 앞 빈칸 뺀 줄을 한 문단 안 줄 바꿈으로
        prev = pages[n][-1]
        if prev.startswith(':: ') and not P[i - 1]['t'].strip() == '': pages[n][-1] += '\n' + s.strip()
        elif prev.startswith(':: ') and q['size'] == 1000 and pages[n][-1].count('\n') < 2: add(n, s.strip())
        elif not P[i - 1]['t'].strip(): add(n, s.strip())
        else: pages[n][-1] += '\n' + s.strip()
        i += 1; continue
    # ---- 제목 ----
    if q['size'] == 1500:
        hs_ = re.sub(r'\*\*|°°', '', s).strip()   # 각주 번호는 남김
        add(n, '## ' + hs_, 'ch', plain(hs_)); i += 1; continue
    if is_head(q):
        hs_ = re.sub(r'\*\*|°°', '', s).strip()
        add(n, '## ' + hs_, 'sub', plain(hs_)); i += 1; continue
    # ---- 본문 문단 ----
    if lead(t) >= 8 and (lead(t) >= 15 or centered(i)) and (not P[i - 1]['t'].strip() or i - 1 in CEN):   # 가운데(앞 빈칸으로 맞춘 줄) — 빈 줄 뒤에서 시작하는 묶음만
        CEN.add(i)
        if i > 0 and P[i - 1]['t'].strip() and pages.get(PGOF[i - 1]) and pages[PGOF[i - 1]][-1].startswith(':: ') and blocks and blocks[-1] == i - 1:
            pages[PGOF[i - 1]][-1] += '\n' + s.strip()
        else: add(n, ':: ' + s.strip())
        blocks.append(i); i += 1; continue
    prevq = P[i - 1] if i > 0 else None
    cont = (prevq is not None and prevq['t'].strip() and blocks and blocks[-1] == i - 1 and not is_head(prevq)
            and i - 1 not in CEN and (lead(t) == 0 or lead(t) >= 2
            or (lead(t) == 1 and q['nl'] == 1 and prevq['nl'] == 1 and not re.search(r'[.?!”’)]$|\d+번$', prevq['t'].rstrip()))))   # '… - 빠찟띠야 51번' 으로 끝나는 항목도 문장 끝   # 한 줄짜리 목록('…둘러싸인,' / '…근거:' 다음 줄)   # 빈칸 하나 = 새 문단 들여쓰기, 두 칸 넘게 = 매달린 들여쓰기·이어지는 줄
    if cont:
        tgt = PGOF[i - 1]
        while not pages.get(tgt) or not pages[tgt]: tgt -= 1
        last = pages[tgt][-1]
        if last.startswith(('## ', '%% ', ':: ', '^^ ', '[^')): cont = False
    if cont:
        if lead(t) != 1 and not fits_after(i - 1, i) and not nojoin(prevq['t'], t):   # 줄이 꽉 차서 넘어간 것 — 이어 붙임
            sep_ = ' '   # 이 책에서 '엔터'로 나눈 곳은 모두 낱말 사이(낱말 가운데에서 나눈 곳 없음 — 모두 읽어 확인)
            pages[tgt][-1] = pages[tgt][-1].rstrip() + sep_ + s.strip()
            JOINS.append((n - OFF, prevq['t'].strip()[-30:], sep_, t.strip()[:30]))
        elif prevq['nl'] > 1 and lead(t) < 4 and re.search(r'[.?!”’)]\s*$', prevq['t']):   # 앞 문단이 여러 줄로 흐른 산문이고 문장이 끝났으면 새 문단
            add(n, s.strip())
        elif q['nl'] > 1:   # 여러 줄로 흐르는 문단은 앞 줄 묶음에 붙이지 않고 새 문단
            add(n, s.strip())
        elif n >= GLOSS and re.match(r'\*\*', s.strip()):   # 용어 해설: 굵은 낱말로 시작하는 줄은 항목마다 새 문단
            add(n, s.strip())
        elif n != tgt:   # 줄마다 따로인 줄이 다음 쪽으로 넘어가면 그 쪽에서 새 문단(쪽 표시가 제자리에 있게)
            add(n, s.strip())
        else:
            pages[tgt][-1] = pages[tgt][-1].rstrip() + '\n' + s.strip()
        blocks.append(i); i += 1; continue
    add(n, s.strip()); blocks.append(i); i += 1
for n, xs in fnotes.items(): pages.setdefault(n, []).extend(xs)
for n in pages:   # FIX — 쪽 그림대로 고친 곳(각주 438 '그는')
    for a_, b_ in FIX: pages[n] = [x.replace(a_, b_) for x in pages[n]]
for n in pages:   # 이어 붙여 생긴 굵게·기울임 표시 맞닿음 정리
    pages[n] = [re.sub(r'\*\*(\s*)\*\*', r'\1', re.sub(r'°°(\s*)°°', r'\1', x)) for x in pages[n]]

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
    lab = f'{n - OFF}쪽' if n > OFF else ('6쪽' if n == 6 else '')   # PDF 6 목차 둘째 쪽 '- 6 -'(운영자 결정 2026-12-20)
    body += f"=== {lab} ===\n\n" + '\n\n'.join(pages[n]) + '\n\n'
body = body.rstrip() + '\n'
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [], 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
print('장', len(chapters), '소제목', len(subs), '쪽', len(order), '각주', sum(len(v) for v in fnotes.values()), '→', out)
print('넣지 않은 글:', skipped, '이어 붙인 곳', len(JOINS))
if os.environ.get('DUMP'):
    with open(os.path.join(WORK, 'joins.tsv'), 'w') as f:
        for x in JOINS: f.write('\t'.join(map(str, x)) + '\n')

if VERIFY:
    # 본문 줄기(각주 번호는 PDF 처럼 'n)')와 각주 줄기를 PDF 글자층(구분선 위·아래, 쪽 번호 뺌)과 한 글자씩 견줌 — 빈칸·표시는 뺌,
    # 목차 쪽(PDF 5·6)은 점선(…‥)을 양쪽에서 뺌
    import difflib
    A, N = [], []
    for n in order:
        for blk in pages[n]:
            tgt = N if re.match(r'\[\^\d+\]:', blk) else A
            x = re.sub(r'^\[\^\d+\]: ', '', blk) if tgt is N else blk
            x = re.sub(r'^(%% |## |:: |\^\^ |>> )', '', x)
            if blk.startswith('%% '): x = '\n'.join(re.sub(r'^-+ ', '', r_).replace(' | ', '') for r_ in x.split('\n'))
            x = re.sub(r'\[\^(\d+)\]', r'\1)', x).replace('**', '').replace('°°', '')
            tgt.extend((n, c) for c in x if not c.isspace())
    B, M = [], []
    for n in range(1, NPG + 1):
        sy = SEP[n]
        for b in raw(n):
            for l in b.get('lines', []):
                for s_ in l['spans']:
                    for c in s_['chars']:
                        y = c['origin'][1]
                        if y > 780 or c['c'].isspace(): continue
                        if n in (5, 6) and c['c'] in '…‥/': continue
                        ch = c['c'].replace('ž', '·')
                        if sy is not None and y > sy: M.append((n, ch))
                        else: B.append((n, ch))
    # 각주 줄기: PDF 의 각주 번호 'n)' 는 풀이 첫머리에 찍힘 → 우리 쪽에도 같은 자리에 넣어 견줌
    fnnum = []
    for n in order:
        for blk in pages[n]:
            m = re.match(r'\[\^(\d+)\]: ', blk)
            if m: fnnum.append(m.group(1))
    N2 = []; k = 0
    for n in order:
        for blk in pages[n]:
            m = re.match(r'\[\^(\d+)\]: ', blk)
            if not m: continue
            x = re.sub(r'\[\^(\d+)\]', r'\1)', blk[m.end():]).replace('**', '').replace('°°', '')
            N2.extend((n, c) for c in m.group(1) + ')' + x if not c.isspace())
    def cmp(X, Y, lab):
        xs = ''.join(COMPAT.get(c, c) for _, c in X)
        for k_, v_ in KNOWN.items(): xs = xs.replace(k_, v_)
        ys = ''.join(c for _, c in Y)
        if xs == ys: print(lab, '— 빈칸·표시 빼고 PDF 와 한 글자도 다르지 않음', len(xs)); return 0
        a = c_ = 0; k = 0
        while a < len(xs) and c_ < len(ys) and k < 40:
            if xs[a] == ys[c_]: a += 1; c_ += 1; continue
            k += 1
            sm = difflib.SequenceMatcher(None, xs[a:a + 400], ys[c_:c_ + 400], autojunk=False)
            mb = [m for m in sm.get_matching_blocks() if m.size >= 8]
            print(lab, 'PDF', Y[min(c_, len(Y) - 1)][0], repr(xs[max(0, a - 12):a + 20]), '↔', repr(ys[max(0, c_ - 12):c_ + 20]))
            if not mb: break
            a += mb[0].a; c_ += mb[0].b
        print(lab, '다른 곳', k, '(끝까지 봄)' if a >= len(xs) and c_ >= len(ys) else ''); return k
    cmp(A, B, '본문'); cmp(N2, M, '각주')
