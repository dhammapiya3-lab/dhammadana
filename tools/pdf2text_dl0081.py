"""『염신경 念身經』(DL-0081, 냐아나몰리 스님 영역 · 현음 스님 옮김, 고요한소리 금구의 말씀·하나 2판 2쇄 2021) PDF → content/texts/DL-0081.json
  python3 tools/pdf2text_dl0081.py 책.pdf [--verify] [--wrap]
  python3 tools/split_chapters.py --write
  --verify: 표시·빈칸을 뺀 본문 글자 = PDF 글자(머리글·뺀 쪽 말고)인지 견줌
  --wrap:   줄을 이을 때 빈칸을 넣은 곳·안 넣은 곳 목록(tools/out/dl0081_wrap.tsv)

한글(Hwp)에서 Hancom PDF 1.3 으로 내보낸 48쪽(360×527pt). PDF 쪽 = 인쇄 쪽 (쪽 위 머리글의 숫자, 4~40쪽).
글꼴은 Type3(T1…T22 — 글자 모양을 여러 글꼴에 나눠 담았을 뿐 글꼴 이름에 뜻이 없음) + HCRBatang(로마자·문장부호)
+ LucidaSans(각주 번호). 낱말 사이 빈칸이 글자로 거의 없어(한 낱말 = BT 하나) 글자 사이 자리(2.2pt 넘게 벌어짐)로 빈칸을 되살림.
'·' 앞은 글자 상자가 1~1.9pt 벌어져도 빈칸이 아님(· 뒤 빈칸은 글자로 있음).
기울임 로마자(빠알리어·영어 책 이름)는 글자를 기울여 찍음(글자 행렬 Tm 의 셋째 값 0.333) → °°…°°.
줄 끝 빈칸도 글자로 없고 한글 파일이 낱말 가운데에서도 줄을 바꾸므로, 줄을 이을 때 빈칸은 책 안 꼴·kiwi 로 정함(wrap_sep — DL-0036·0040 과 같은 생각).

- PDF 1 속표지(아래 〈고요한소리〉 글자 그림은 넣지 않음, 낱자 사이를 띄워 찍은 '염 신 경'·'念 身 經'은 붙임), 2 빈 쪽(넣지 않음),
  3 원서 속표지(가운데 맞춤 `:: `, 제목 굵게).
- 4~7 편집자 서(쪽 이름 4~7): 첫 줄 들여쓰기(+9.9)나 벌어진 줄 사이(40pt)로 새 문단, 그 밖은 이어 붙임.
  칸띠빨로 스님 글 인용(5~6쪽, 들여 쓴 다른 글꼴 9.8) → `++ ` 문단마다(줄 사이로 나눔).
  참조 서적 목록(6~7쪽): 《…》 줄마다 새 문단, 더 들여 쓴 지은이 줄('냐나뽀니까 스님 지음')은 같은 문단에 줄 바꿈,
  '그 외의 여러 역자들에 의한…'은 새 문단. 끝 서명 '- 1991년 〈고요한소리〉 편집실 -' → `>> `.
- 8~38 염신경念身經(경 본문 1.~67.): 같은 규칙. 장 제목 줄 → `## 염신경念身經`.
- 39~40 가부좌하고 앉는 요령은 다음과 같다(본문 각주 4 가 가리키는 책 끝 글): '∙' 항목마다 문단, 둘째 줄부터 들여 쓴 줄은 이어 붙임.
- 41~47 〈고요한소리〉 안내·도서 목록은 넣지 않음(DL-0062·0080 과 같게). 48 판권지(줄마다, 연락처 이어지는 줄은 줄 바꿈).
각주: 본문 번호 LucidaSans 7.3 → [^n], 쪽 아래(구분선 아래) 번호 LucidaSans 8.9 → [^n]: …, 다음 쪽으로 넘어간 각주(1)는 이어 붙임.
글자는 PDF 그대로.
"""
import sys, re, json, os, collections
import fitz

pdf = sys.argv[1]
VERIFY = '--verify' in sys.argv
WRAP = '--wrap' in sys.argv
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, ED = 'DL-0081', '2판 2쇄'
d = fitz.open(pdf)
log = collections.Counter()
WRAPLOG = []
KIWI = None
SKIP = {2, 41, 42, 43, 44, 45, 46, 47}
SEP = {}   # 쪽 → 각주 구분선 높이
for n in range(1, d.page_count + 1):
    ys = [round(r['rect'].y0) for r in d[n - 1].get_drawings() if r['rect'].height < 1 and r['rect'].width < 3]
    c = collections.Counter(ys)
    if c and c.most_common(1)[0][1] > 20: SEP[n] = c.most_common(1)[0][0]


def tm_segs(n):
    """쪽의 글자 묶음(BT) 시작 자리와 기울임 여부 — fitz 자리로 (x = 0.12·tx, y = 0.119936·ty)"""
    p = d[n - 1]
    c = b''.join(d.xref_stream(x) for x in p.get_contents()).decode('latin1')
    out = []
    for m in re.finditer(r'([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+) Tm', c):
        a, b, cc, dd, e, f = map(float, m.groups())
        out.append((e * 0.12, f * 0.119936, cc != 0))
    return out


def lines(n):
    """쪽의 줄: [{'y':기준선, 'x0','x1', 'ch':[(글자, 크기, 기울임, 각주번호, x0, x1)]}] — 위첨자 각주 번호는 가까운 줄에 붙임"""
    segs = tm_segs(n)
    chars = []
    for b in d[n - 1].get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    ox, oy = c['origin']
                    st = [g for g in segs if abs(g[1] - oy) < 0.6 and g[0] <= ox + 0.3]
                    it = max(st, key=lambda g: g[0])[2] if st else False
                    ref = s['font'].startswith('LucidaSans')
                    chars.append([c['c'], s['size'], it, ref, c['bbox'][0], c['bbox'][2], oy])
    main = sorted([c for c in chars if not (c[3] and c[1] < 8)], key=lambda c: c[6])
    L = []
    for c in main:
        if L and abs(L[-1]['y'] - c[6]) < 3: L[-1]['ch'].append(c)
        else: L.append({'y': c[6], 'ch': [c]})
    for c in chars:
        if c[3] and c[1] < 8:
            best = min(L, key=lambda l: abs(l['y'] - c[6] - 2))
            best['ch'].append(c)
    L = [l for l in L if any(c[0].strip() for c in l['ch'])]
    for l in L:
        l['ch'].sort(key=lambda c: c[4])
        l['x0'] = min(c[4] for c in l['ch'] if c[0].strip()); l['x1'] = max(c[5] for c in l['ch'])
        l['size'] = collections.Counter(round(c[1], 1) for c in l['ch'] if c[0].strip()).most_common(1)[0][0]
    return L


def text_of(l, fn_area=False):
    """줄 글 — 빈칸 되살리기, 기울임 °°…°°, 각주 번호 [^n] / 각주 구역 첫 번호는 ('label', n)"""
    out = []; prev = None; it_open = False; label = None
    ch = l['ch']
    i = 0
    while i < len(ch):
        c = ch[i]
        j = i
        while c[3] and j < len(ch) and ch[j][3] and ch[j][0].isdigit(): j += 1
        if j > i:
            num = ''.join(x[0] for x in ch[i:j])
            if it_open: out.append('°°'); it_open = False
            if fn_area and c[1] > 8 and not out and label is None:
                label = num
            else:
                out.append(f'[^{num}]')
            prev = ch[j - 1]; i = j; continue
        if prev is not None and c[0] != ' ' and prev[0] != ' ' and c[0] != '·' and c[4] - prev[5] >= 2.2 \
                and not (out and out[-1].startswith('[^') and False):
            if it_open and not c[2]: out.append('°°'); it_open = False
            out.append(' ')
        if c[2] and c[0].strip() and not it_open:
            # 기울임 시작 — 앞 빈칸 밖에서
            out.append('°°'); it_open = True
        elif not c[2] and c[0].strip() and it_open:
            out.append('°°'); it_open = False
        out.append(c[0]); prev = c; i += 1
    if it_open: out.append('°°')
    t = ''.join(out)
    t = re.sub(r'°°( +)', r'\1°°', t)          # 기울임 안 끝 빈칸은 밖으로
    t = re.sub(r'( +)°°(?=\S)', lambda m: m.group(0), t)
    t = re.sub(r'°°°°', '', t)
    t = re.sub(r' +', ' ', t).strip()
    return (label, t) if fn_area else t


def corpus_add(t): CORPUS.append(t)
CORPUS = []


# 줄 끝 빈칸을 손으로 정한 곳 — 줄 잇기 목록(--wrap)을 모두 읽고 kiwi 가 틀린 곳 (2026-12-20)
JFIX = [('설하신', '경은', ' '),          # 4쪽 '설하신 경은'
        ('불고', '불락', '')]             # 26쪽 '불고불락不苦不樂'


def wrap_sep(a, b):
    """줄을 이을 때 빈칸 — 줄 끝 빈칸이 글자로 없으므로 책 안 꼴·kiwi 로 고름.
    줄 끝의 한자·[풀이]·닫는 따옴표·괄호는 앞 한글 낱말에 붙은 것이므로 떼고 그 한글 낱말로 판단('부정不淨|한', '하늘눈[天眼]|으로')"""
    global KIWI
    a0 = re.sub(r'\[\^\d+\]|°°', '', a); b0 = re.sub(r'°°', '', b)
    if not a0 or not b0: return ''
    for ka, kb, sp in JFIX:
        if a0.endswith(ka) and b0.startswith(kb): WRAPLOG.append(('손', a0[-15:], b0[:15])); return sp
    if re.search(r'[.?!,:;]$', a0) or re.search(r'[.?!,][’”]$', a0): return ' '
    if re.match(r'[‘“〈《]', b0): return ' '
    if re.match(r'\(', b0) and not re.search(r'[가-힣]$', a0): return ' '
    LAT = r'[A-Za-zāīūṃṅñṭḍṇḷṁ]'
    if re.search(LAT + '$', a0) and re.match(LAT, b0): return ' '
    if re.search(LAT + '$', a0) and re.match(r'[가-힣]', b0): return '' if re.match(r'[을를이가은는의에과와도로라란]', b0) else ' '
    if re.search(r'[가-힣]$', a0) and re.match(LAT, b0): return '' if b.startswith('°°') else ' '   # 기울인 빠알리 풀이는 붙여 찍음('알고pajānāti'), 영어는 띄움('영역은 sustained')
    if re.search(r'[가-힣]$', a0) and re.match(r'\d', b0): return ' '
    if re.search(r'[〉》]$', a0) and re.match(r'[가-힣]', b0):
        return '' if re.match(r'[을를이가은는의에과와도로]', b0) else ' '      # '〈염처경〉|등에서는'
    if re.match(r'[·․]', b0): return ''
    if re.search(r'[·․]$', a0): return ' '
    a1 = a0
    while True:
        a2 = re.sub(r'(\[[^\[\]]*\]|\([^()]*\)|[一-鿿\uf900-\ufaff]+|[’”])$', '', a1)
        if a2 == a1: break
        if a2.endswith(' '):                  # 따로 선 괄호 낱말 '(망각을)|제어하고'
            return '' if re.match(r'[을를이가은는의에과와도로]', b0) else ' '
        a1 = a2
    if re.search(r'[가-힣]$', a1) and re.match(r'[가-힣]', b0):
        fa = re.search(r'[가-힣]+$', a1).group(); fb = re.match(r'[가-힣]+', b0).group()
        if a1 == a0:
            cp = '\n'.join(CORPUS)
            jn = len(re.findall(re.escape(fa + fb), cp)); spn = len(re.findall(re.escape(fa + ' ' + fb), cp))
            if jn != spn and max(jn, spn) >= 1:
                WRAPLOG.append(('책', a0[-15:], b0[:15], jn, spn)); return '' if jn > spn else ' '
        if KIWI is None:
            from kiwipiepy import Kiwi
            KIWI = Kiwi()
        sc = lambda s: KIWI.analyze(s)[0][1]
        tail = a1[-20:]; head = b0[:20]
        dd = sc(tail + head) - sc(tail + ' ' + head)
        if abs(dd) <= 1:
            sp = KIWI.space(tail + head, reset_whitespace=False); k = 0; ia = len(tail.replace(' ', ''))
            for i, ch in enumerate(sp):
                if ch != ' ': k += 1
                if k == ia: dd = -1 if (i + 1 < len(sp) and sp[i + 1] == ' ') else 1; break
        WRAPLOG.append(('kiwi', a0[-15:], b0[:15], round(dd, 2)))
        return '' if dd > 0 else ' '
    return ''


def joinl(a, b):
    s = wrap_sep(a, b)
    if s == '' and WRAP: pass
    WRAPLOG.append(('결과', a[-15:], b[:15], '띄움' if s else '붙임'))
    return a + s + b


ALL = {n: lines(n) for n in range(1, d.page_count + 1) if n not in SKIP}
# 책 안 꼴 — 줄 가운데 글(빈칸이 자리로 재어져 믿을 만함)
for n, L in ALL.items():
    for l in L:
        if l['y'] > 56: CORPUS.append(re.sub(r'\[\^\d+\]|°°', '', text_of(l)))

PAGE_NAME = {n: str(n) for n in range(4, 41)}
OUT = []          # 쪽마다 [쪽 이름, [문단…], [각주…]]
FN = {}           # 각주 번호 → 글
FN_ORDER = []


def body_page(n):
    L = [l for l in ALL[n] if l['y'] > 56]
    sep = SEP.get(n, 999)
    body = [l for l in L if l['y'] < sep]
    fns = [l for l in L if l['y'] > sep]
    left = min((l['x0'] for l in body if l['size'] > 10 or n in (5, 6)), default=45.4)
    left = 45.4 if n % 2 == 0 else 62.4
    paras = []; prev = None; cur = None; kind = None
    for l in body:
        t = text_of(l); x = l['x0'] - left
        quote = l['size'] < 10.4 and 5 <= n <= 6 and x > 15
        gap = (l['y'] - prev['y']) if prev else 0
        newp = prev is None or gap > 30 or (8 < x < 14 and not quote) or (prev and kind == 'quote') != quote
        k = 'quote' if quote else 'p'
        if n in (6, 7) and REFS[0] <= (n, l['y']):
            k = 'ref'
            if t.startswith('-') and t.endswith('-'): k = 'sign'
            if t.startswith('《') or t.startswith('그 외') or k == 'sign': newp = True
            elif x > 12 and cur is not None and kind == 'ref': cur = cur + '\n' + t; prev = l; continue
        if n >= 39 and not t.startswith('∙') and prev is not None and gap < 30: newp = False
        if n >= 39 and t.startswith('∙'): newp = True
        if n >= 39 and t.startswith('가부좌하고'): k = 'h'; newp = True
        if n == 8 and t.startswith('염신경'): k = 'h'; newp = True
        if n == 4 and t.startswith('편집자'): k = 'h'; newp = True
        if newp:
            if cur is not None: paras.append((kind, cur))
            cur = t; kind = k
        else:
            cur = joinl(cur, t)
        prev = l
    if cur is not None: paras.append((kind, cur))
    # 각주
    fl = []
    for l in fns:
        lab, t = text_of(l, True)
        if lab:
            FN_ORDER.append(lab); FN[lab] = t; fl.append(lab)
        else:
            last = FN_ORDER[-1]; FN[last] = joinl(FN[last], t)
            log['각주 이어 붙임 %s (%d쪽)' % (last, n)] += 1
    return paras, fl


REFS = [(6, 0)]
for l in ALL[6]:
    if '주로 참조한' in text_of(l): REFS[0] = (6, l['y'] + 1)

body = []


def emit_paras(paras):
    for k, t in paras:
        if k == 'h': body.append('## ' + t)
        elif k == 'quote': body.append('++ ' + t)
        elif k == 'sign': body.append('>> ' + t)
        else: body.append(t)


def collapse(t):
    """낱자 사이를 띄워 찍은 제목('염 신 경') → 붙임"""
    return t.replace(' ', '') if re.fullmatch(r'(\S )+\S', t) else t


# PDF 1 속표지
body.append('=== ===')
L1 = [l for l in ALL[1]]
for l in L1:
    t = collapse(text_of(l))
    if l['size'] > 20: body.append('^^ ' + t)
    else: body.append(':: ' + t)
# PDF 3 원서 속표지
body.append('=== ===')
for l in ALL[3]:
    t = text_of(l)
    body.append(':: ' + ('**%s**' % t if l['size'] > 14 else t))
# 4~40
pages_fn = {}
for n in range(4, 41):
    paras, fl = body_page(n)
    body.append('=== %s쪽 ===' % PAGE_NAME[n])
    emit_paras(paras)
    pages_fn[n] = fl
    for lab in fl: body.append(('FN', lab))
# 48 판권지 — 영어 넉 줄·연락처 이어지는 줄(값 칸 자리에서 시작)은 줄 바꿈
body.append('=== ===')
cur = None; prevy = None
for l in ALL[48]:
    t = text_of(l)
    if l['size'] > 12: t = re.sub(r'(?<=[一-鿿\uf900-\ufaff])\s+(?=[一-鿿\uf900-\ufaff])', '', t)     # 낱자 사이를 띄워 찍은 '念 身 經'
    if cur is not None and l['y'] - prevy < 14 and (l['x0'] > 90 or l['y'] < 130):
        cur = cur + '\n' + t
    else:
        if cur is not None: body.append(cur)
        cur = t
    prevy = l['y']
body.append(cur)

# 각주 풀이를 글로
out = []
for b in body:
    if isinstance(b, tuple): out.append('[^%s]: %s' % (b[1], FN[b[1]]))
    else: out.append(b)
text = '\n\n'.join(out) + '\n'
text = text.replace('°°°°', '')
text = re.sub(r'°°( +)°°', r'\1', text)
text = re.sub(r'°°([^°\n]*?)°°', lambda m: (' ' if m.group(1)[:1] == ' ' else '') + '°°' + m.group(1).strip() + '°°' + (' ' if m.group(1)[-1:] == ' ' else ''), text)
text = re.sub(r' {2,}', ' ', text)

TOC = [('속표지', '=== ===', 0), ('원서 속표지', '=== ===', 1), ('편집자 서', '=== 4쪽 ===', 0),
       ('염신경\uf9a3身經', '=== 8쪽 ===', 0),   # 글자층의 念 은 호환 한자 U+F9A3 — 본문 제목 줄과 같게(장 제목과 같은 소제목은 숨김)
       ('가부좌하고 앉는 요령은 다음과 같다', '=== 39쪽 ===', 0)]
pages = re.findall(r'^=== .*?===$', text, re.M)
toc = []
for title, mark, k in TOC:
    idx = [i for i, p in enumerate(pages) if p == mark][k]
    toc.append({'title': title, 'page': idx + 1, 'sub': False})
toc.append({'title': '판권지', 'page': len(pages), 'sub': False})

if VERIFY:
    def norm(s): return re.sub(r'\s', '', s)
    mine = re.sub(r'^=== .*?===$', '', text, flags=re.M)
    mine = re.sub(r'\[\^(\d+)\]:', r'\1', mine)
    mine = re.sub(r'\[\^(\d+)\]', r'\1', mine)
    mine = re.sub(r'^(\^\^|::|\+\+|>>|##) ', '', mine, flags=re.M)
    mine = mine.replace('°°', '').replace('**', '')
    src_t = []
    for n in sorted(ALL):
        for l in ALL[n]:
            if n not in (1, 3, 48) and l['y'] <= 56: continue
            src_t.append(''.join(c[0] for c in l['ch']))
    a = norm(mine); b = norm(''.join(src_t))
    ca = collections.Counter(a); cb = collections.Counter(b)
    print('글자 수', len(a), len(b), '다른 글자', dict((ca - cb)), dict((cb - ca)))
    print('순서까지 같음' if sorted(a) == sorted(b) else '')

if WRAP:
    os.makedirs(os.path.join(REPO, 'tools/out'), exist_ok=True)
    with open(os.path.join(REPO, 'tools/out/dl0081_wrap.tsv'), 'w') as f:
        for w in WRAPLOG: f.write('\t'.join(map(str, w)) + '\n')

data = {'book': BK, 'edition': ED, 'toc': toc, 'images': [], 'body': text}
with open(os.path.join(REPO, 'content/texts', BK + '.json'), 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2); f.write('\n')
for k, v in sorted(log.items()): print(k, v)
print('쪽', len(pages), '장', len(toc), '각주', len(FN))
