"""『의도 — 업의 법칙에 관한 안내서』(DL-0090, 우 실라난다 사야도, 박찬경·최광용 옮김) PDF → content/texts/DL-0090.json
  python3 tools/pdf2text_dl0090.py 책.pdf [--verify] [--wrap]
  python3 tools/split_chapters.py --write

한글(Hwp 2020)에서 Hancom PDF 로 내보낸 60쪽(357×518pt). PDF 쪽 = 인쇄 쪽 + 1 (쪽 아래 '- 4 -').
글자층: 낱말 사이 빈칸·줄 끝 빈칸이 글자로 남아 있음 → 줄 이음은 줄 끝 빈칸이 있으면 띄우고 없으면 붙임.
  쪽 경계도 같음: 앞 쪽 마지막 줄 끝에 빈칸이 없으면 낱말이 잘린 것 → 다음 쪽 첫 낱말을 앞 쪽에 붙임(지침).
굵게: 채움+테두리(texttrace type 1)로 한 번 더 찍은 글자. 기울임: 글자 행렬 Tm 셋째 값 0.333 → °°…°°.
각주: 본문 번호 8.3pt '1)' → [^1], 구분선(가로 142pt) 아래 8.8pt. 다음 쪽으로 넘어간 각주(1·4·24·26)는 앞 각주에 이음.
문단: 첫 줄 들여쓰기(+10pt)·벌어진 줄 사이(20pt 넘게) = 새 문단. 10pt 로 작게 찍은 인용 묶음 → '++ '.
  49~51쪽 '1. … 업' 짧은 목록은 한 문단에 줄마다.
PDF 1 앞표지는 넣지 않음(1쪽 속표지와 같은 내용). '질문과 답변'(33쪽 맨 아래)·'업의 법칙에 대한 이해'(39쪽 맨 아래)
  제목은 본문이 시작하는 다음 쪽 첫머리로 — 책의 차례도 34·40쪽(글자는 그대로).
낱자를 띄워 찍은 '의 도'·'차 례'는 붙임. 글자는 PDF 그대로.
"""
import sys, re, json, os, collections
import pymupdf

pdf = [a for a in sys.argv[1:] if not a.startswith('--')][0]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, ED = 'DL-0090', '초판 2쇄'
d = pymupdf.open(pdf)
WL = []
# 줄 끝 빈칸 글자가 빠졌으나 낱말 사이인 곳 (줄 이음 860곳을 kiwi 로 살피고 모두 읽음)
SPACE = {(37, '업의'), (54, '이 ')}


def lines(n):
    p = d[n - 1]
    c = b''.join(d.xref_stream(x) for x in p.get_contents()).decode('latin1')
    seg = [(float(m[2]) * .11996, 518 - (518 - float(m[3]) * .119824), m[1] != '0.000000')
           for m in re.finditer(r'(\S+) \S+ (\S+) (\S+) Tm', c)]
    bold = set()
    for s in p.get_texttrace():
        if s['type'] == 1:
            for x in s['chars']: bold.add((round(x[2][0]), round(x[2][1])))
    ch = []
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for x in s['chars']:
                    ox, oy = x['origin']
                    st = [g for g in seg if abs(g[1] - oy) < .8 and g[0] <= ox + .4]
                    it = max(st)[2] if st else False
                    ch.append((oy, ox, x['bbox'][2], x['c'], s['size'], it, (round(ox), round(oy)) in bold))
    rows = []
    for x in sorted(ch):
        if rows and x[0] - rows[-1][0] < 3: rows[-1][1].append(x)
        else: rows.append((x[0], [x]))
    sep = [r['rect'].y0 for r in p.get_drawings() if 130 < r['rect'].width < 150]
    out = []
    for y, r in rows:
        r.sort(key=lambda x: x[1])
        v = [x for x in r if x[3].strip()]
        if not v: continue
        out.append(dict(y=y, x0=v[0][1], x1=v[-1][2], ch=r, size=collections.Counter(round(x[4], 1) for x in v).most_common(1)[0][0],
                        fn=bool(sep) and y > sep[0]))
    return out


def text(l, nofmt=False):
    """꾸밈을 넣은 줄 글 — 줄 끝 빈칸은 그대로 남김"""
    out = ''; st = (False, False); buf = ''
    pc = None
    items = []
    for x in l['ch']:
        c = x[3]
        if pc and c.strip() and pc[3].strip() and x[1] - pc[2] > 3: items.append((' ', False, False, False)); WL.append(('벌어짐', l['y'], c))
        small = x[4] < 8.6 and not l['fn'] and l['size'] > 9
        items.append((c, x[5], x[6], small)); pc = x
    i = 0; res = []
    while i < len(items):
        if items[i][3]:
            j = i
            while j < len(items) and items[j][3]: j += 1
            num = ''.join(a[0] for a in items[i:j])
            m = re.fullmatch(r'\s*(\d+)\)(\s*)', num); assert m, num
            res.append((f'[^{m[1]}]' + m[2], None, None)); i = j; continue
        res.append(items[i][:3]); i += 1
    # 빈칸·각주 번호는 앞뒤 꾸밈이 같을 때만 꾸밈 안
    def style(k, w):
        if res[k][0].strip() and res[k][1] is not None: return res[k][w]
        a = next((res[j][w] for j in range(k - 1, -1, -1) if res[j][0].strip() and res[j][1] is not None), False)
        b = next((res[j][w] for j in range(k + 1, len(res)) if res[j][0].strip() and res[j][1] is not None), False)
        return a and b
    if nofmt: return ''.join(r[0] for r in res)
    bo = it = False
    for k, r in enumerate(res):
        B, I = style(k, 2), style(k, 1)
        if it and (not I or B != bo): out += '°°'; it = False
        if bo and not B: out += '**'; bo = False
        if B and not bo: out += '**'; bo = True
        if I and not it: out += '°°'; it = True
        out += r[0]
    return out + ('°°' if it else '') + ('**' if bo else '')


def join(a, b, n):
    """줄 끝 빈칸 글자가 있으면 띄움"""
    m = re.search(r'\s*$', a); sp = ' ' if m[0] or (n, b[:2]) in SPACE else ''
    WL.append((n, a[-16:].rstrip() + ('␣' if sp else '|') + b[:14]))
    s = a.rstrip() + sp + b
    s = re.sub(r'\*\*(\s?)\*\*', r'\1', s) if a.rstrip().endswith('**') and b.startswith('**') else s
    if a.rstrip().endswith('°°') and b.startswith('°°'): s = a.rstrip()[:-2] + sp + b[2:]
    return s


ALL = {n: lines(n) for n in range(2, 61)}
PG = {}                       # 인쇄 쪽 → [문단]  문단 = [종류, 글]
FNP = collections.defaultdict(list); FN = {}; last = None
WHEEL = '![#법륜](/uploads/DL-0090-wheel.png)'
WHEEL_S = WHEEL.replace('wheel.png', 'wheel-s.png')     # 글 끝의 작은 법륜(인쇄 18pt)
moved = {}
for n in range(2, 61):
    L = ALL[n]; foot = L.pop(); assert text(foot, True).strip() == f'- {n - 1} -', text(foot, True)
    pg = n - 1; P = PG[pg] = []; prev = None; fprev = None
    img = sorted(r.y0 for i in {i[0] for i in d[n - 1].get_images()} for r in d[n - 1].get_image_rects(i))
    img = [y for y in img if n > 1]
    if pg in moved: P.extend(moved.pop(pg))
    for l in L:
        if l['fn']:
            t = text(l)
            m = re.match(r'(\d+)\)\s*', t) if l['x0'] < 55 else None
            if m: last = m[1]; FN[last] = t[m.end():]; FNP[pg].append(last)
            elif fprev is not None and fprev['x1'] < 280: FN[last] = FN[last].rstrip() + '\n' + t
            else: FN[last] = join(FN[last], t, f'각주{last}')
            fprev = l; continue
        while img and img[0] < l['y']: P.append(['I', WHEEL if pg == 1 else WHEEL_S]); img.pop(0); prev = None
        t = text(l); gap = l['y'] - prev['y'] if prev else 0
        if l['size'] > 13 and pg > 3:
            h = ['H', '## ' + text(l, True).strip()]
            if pg in (33, 39): moved[pg + 1] = [h]; P = moved[pg + 1]; prev = None; continue
            P.append(h); prev = None; continue
        if P and P[-1][0] == 'H':                       # 제목 아래 영어 이름
            P.append(['E', t.strip()]); prev = None; continue
        q = abs(l['size'] - 10) < .2 and 5 < pg < 59
        lim = 26 if not q else 23
        ind = l['x0'] > 56
        if pg in (1, 2, 59): P.append(['C', t, l]); prev = l; continue
        if prev is None: new = not P or P[-1][0] in 'IE' or ind
        else: new = ind or gap > (19 if l['size'] < 10.5 and pg == 3 else 24 if not q else 23)
        if re.match(r'\d\. ', t) and 49 <= pg <= 51 and P and re.match(r'\d\. ', P[-1][1]): P[-1][1] = P[-1][1].rstrip() + '\n' + t
        elif new or P[-1][0] != ('Q' if q else 'B'): P.append(['Q' if q else 'B', t, ind])
        else: P[-1][1] = join(P[-1][1], t, pg)
        prev = l
    for y in img: PG[pg].append(['I', WHEEL_S])

# 쪽 경계에서 잘린 낱말 — 앞 쪽에 붙임
CUT = []
for pg in range(4, 58):
    A = [p for p in PG[pg] if p[0] in 'BQ']; B = PG[pg + 1]
    if not A or not B or B[0][0] not in 'BQ' or B[0][2]: continue
    a, b = A[-1], B[0]
    if re.search(r'\s$', a[1]) or re.search(r'[.?!”’]$', a[1]): CUT.append((pg, '이어짐', a[1][-12:], b[1][:12])); continue
    m = re.match(r'\S+', b[1]); w = m[0]; rest = b[1][m.end():].lstrip()
    CUT.append((pg, '붙임', a[1][-12:], w, rest[:8])); a[1] = a[1] + w
    if rest: b[1] = rest
    else: B.pop(0)

# 손으로 짜는 쪽: 1(속표지)·2(번역·교정·후원)·3(차례·일러두기)·59(참고 도서)
def C(pg): return [p for p in PG[pg]]
o = []
for p in C(1):
    if p[0] == 'I': o.append(p[1]); continue
    t = text(p[2], True).strip()
    if p[2]['size'] > 25: o.append('^^ ' + t.replace(' ', ''))
    elif re.match(r'(편집|번역|출판) :', t): o[-1:] = [o[-1] + '\n' + t] if o[-1].startswith('편집') else [o[-1], t]
    else: o.append(':: ' + p[1].strip())
PG[1] = [['X', x] for x in o]
o = []; prev = None
for p in C(2):
    if p[0] == 'I': o.append(p[1]); prev = None; continue
    l = p[2]
    if prev and l['y'] - prev['y'] < 21: o[-1] += '\n' + p[1].strip()
    else: o.append(':: ' + p[1].strip())
    prev = l
PG[2] = [['X', x] for x in o]
o = []; prev = None
for p in C(59):
    if p[0] == 'I': o.append(p[1]); continue
    l = p[2]
    if not o: o.append('## ' + text(l, True).strip())
    elif text(l, True).startswith('Davids'): o[-1] = join(o[-1] + ' ', p[1].strip(), 59)
    elif prev and len(o) > 1: o[-1] += '\n' + p[1].strip()
    else: o.append(':: ' + p[1].strip())
    prev = l
PG[59] = [['X', x] for x in o]
toc3 = []; rest = []; seen = False
for l in ALL[3 + 1]:
    s = text(l, True).strip()
    if l['y'] < 100: rest.append(['X', '## ' + s.replace(' ', '')])
    elif l['y'] < 210:
        m = re.fullmatch(r'(.+?)\s*[․.\s]+(\d+)', s); w = bool([x for x in l['ch'] if x[6]])
        toc3.append(('**%s** | %s' if w else '%s | %s') % (m[1].strip(' ․.'), m[2]))
rest.append(['X', '%% ' + '\n'.join(toc3)]); rest.append(['I', WHEEL_S])
for p in PG[3]:
    p[1] = p[1].replace('연락바랍니다. (070', '연락바랍니다.\n(070')      # 전화번호는 다음 줄에 따로
low = [p for p in PG[3] if p[0] in 'BQ' and not re.match(r'\**(차|서문|업의|질문|\d)', p[1])]
PG[3] = rest + low

TOC = [('속표지', 1), ('번역·교정·후원', 2), ('차례', 3), ('일러두기', 3), ('서문', 4), ('업의 법칙', 8), ('질문과 답변', 34),
       ('업의 법칙에 대한 이해', 40), ('업의 분류', 49), ('용어 해설을 위해 참고한 도서', 59)]
toc = [dict(title=t, page=p, sub=False) for t, p in TOC]
toc[3]['at'] = '스님께서 사용하신 용어에'
clean = lambda t: '\n'.join(re.sub(r' {2,}', ' ', x).strip() for x in t.split('\n'))
body = ''
for pg in range(1, 60):
    body += f'=== {pg}쪽 ===\n\n'
    for p in PG[pg]: body += ('++ ' if p[0] == 'Q' and pg > 3 else '') + clean(p[1]) + '\n\n'
    for f in FNP[pg]: body += f'[^{f}]: {clean(FN[f])}\n\n'
body = body.rstrip() + '\n'
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [{'image': f'/uploads/DL-0090-wheel{x}.png', 'caption': ''} for x in ('', '-s')], 'body': body},
          open(os.path.join(REPO, 'content/texts', BK + '.json'), 'w'), ensure_ascii=False, indent=1)
print('쪽 59 각주', len(FN), '인용', body.count('\n++ '), '법륜', body.count('![#법륜]'))

if '--verify' in sys.argv:
    b = re.sub(r'^=== .*===$', '', body, flags=re.M).replace(WHEEL, '').replace(WHEEL_S, '')
    b = re.sub(r'^\[\^(\d+)\]:', r'\1)', b, flags=re.M); b = re.sub(r'\[\^(\d+)\]', r'\1)', b)
    b = re.sub(r'^(\^\^|::|##|\+\+|%%) ', '', b, flags=re.M).replace('**', '').replace('°°', '').replace(' | ', '')
    raw = ''
    for p in list(d)[1:]:
        t = ''.join(chr(c[0]) for s in p.get_texttrace() if s['type'] == 0 for c in s['chars'])
        raw += re.sub(r'^\s*- ?\d+ ?-', '', t)
    f = lambda s: re.sub(r'\s', '', s)
    A, B = collections.Counter(f(b)), collections.Counter(f(raw))
    print('글자', sum(A.values()), sum(B.values()), '본문에만', dict(A - B), 'PDF에만', dict(B - A))
    # 차례(순서)까지: 쪽마다 보이는 줄을 위→아래로 이어 붙인 글이 본문 안에 그 차례로 있는지
    import difflib
    raw2 = ''; fnr = ''
    for n in range(2, 61):
        for l in ALL[n]:
            t = f(text(l, True)); t = re.sub(r'\[\^(\d+)\]', r'\1)', t)
            if l['fn']: fnr += t
            else: raw2 += t
    bb = re.sub(r'^=== .*===$', '', body, flags=re.M).replace(WHEEL, '').replace(WHEEL_S, '')
    fb = ''.join(re.findall(r'^\[\^\d+\]: (?:.+\n)+', bb + '\n', flags=re.M)); bb = re.sub(r'^\[\^\d+\]: (?:.+\n)+', '', bb + '\n', flags=re.M)
    cl = lambda x: f(re.sub(r'^(\^\^|::|##|\+\+|%%) ', '', re.sub(r'\[\^(\d+)\]:?', r'\1)', x), flags=re.M).replace('**', '').replace('°°', '').replace(' | ', ''))
    for nm, x, y in (('본문', cl(bb), raw2), ('각주', cl(fb), fnr)):
        x2, y2 = re.sub('[․.]', '', x), re.sub('[․.]', '', y)
        ops = [(o[0], x2[o[1]:o[2]], y2[o[3]:o[4]]) for o in difflib.SequenceMatcher(None, x2, y2, autojunk=False).get_opcodes() if o[0] != 'equal'] if x2 != y2 else []
        print('순서', nm, len(x2), len(y2), '같음' if not ops else ops)
if '--wrap' in sys.argv:
    for w in WL + CUT: print(*w, sep='\t')
