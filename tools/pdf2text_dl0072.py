"""『재가 불자와 관련된 빅쿠 계율』(DL-0072, 담마다야다 빅쿠 엮음, 초기불교 세나니승원 초판 2022) PDF → content/texts/DL-0072.json
  python3 tools/pdf2text_dl0072.py 책.pdf [책.hwp]     (다음에 python3 tools/split_chapters.py --write)

- 한글 2018 에서 Hancom PDF 로 내보낸 166쪽(419×595). PDF 쪽 = 인쇄 쪽(쪽 아래 '- N -') = 쪽 이름. 빈 쪽(2·5·9)도 번호가 인쇄되어 있어 이름을 둠.
- 본문 글자는 PDF 글자층 그대로(운영자 결정 2026-12-15: 한글 파일과 다른 곳은 PDF 를 따름). 한글 파일을 주면 두 판의 글자를 견준 목록을
  tools/out/dl0072_hwp_diff.tsv 로 냄(본문은 바꾸지 않음).
- 줄: Hancom PDF 는 모든 줄이 x=56.5 에서 시작하고 들여쓰기는 앞 빈칸 글자. 빈칸뿐인 줄 = 문단 사이.
  앞 빈칸이 있는 줄·번호 줄·제목 다음 줄은 새 문단, 오른쪽 끝(355pt 넘게)까지 찬 줄 다음은 이어 붙임(줄 끝 빈칸 글자가 있으면 띄움),
  짧게 끝난 줄 다음의 들여 쓰지 않은 줄은 같은 문단 안 줄 바꿈(인쇄본 줄 그대로 — 숙고문·목록·독송 줄).
- 굵게: 맑은 고딕 Bold(계율 조문 인용) + 한컴이 덧그린 굵은 글자(texttrace type 1) → **…**.
  기울임: 한컴 기울임은 글자 상자가 글자 크기보다 0.4pt 넘게 높음 → °°…°° ('의도 없이'·'여성' 등).
- Wingdings 'ž' 는 인쇄본의 가운뎃점 '·' (그림으로 확인 — 'žžž' = '···').
- 위첨자 번호 'N)'(기준선보다 2pt 넘게 위) → 64~100쪽 본문은 쪽 아래 각주 [^*N](구분선 아래 9.0pt 글 = [^*N]: …),
  117~128쪽 독송은 책 끝 미주 번호 [^N] — 131쪽~ 미주는 [^N]: …(미주 안 문단은 줄 바꿈). 각주와 미주 번호가 겹쳐 각주에 * 를 붙임(DL-0032 와 같게).
- 제목: 14pt → '## '(장), 12.9·11.6pt 와 차례에 있는 소제목 줄 → '## ', 117·123쪽 가운데 제목(12.6) '## ' + 아래 빠알리 제목 ':: '.
  117~129쪽 독송: 앞 빈칸 5개 넘는 짧은 줄 → ':: ', 소리 줄 다음 로마자 줄(HCRBatang)은 같은 문단 줄 바꿈.
- 1쪽 속표지(^^ 제목 + :: 발행 단체), 3~4쪽 차례(%% — 앞 빈칸 수로 단계, ' / ' 뒤 쪽 번호), 38쪽 가사 도표 그림(DL-0072-robe.jpg),
  130쪽 판권지(인쇄된 자리 그대로 미주 앞).
"""
import sys, re, json, os, collections
import pymupdf as fitz

pdf = sys.argv[1]
HWP = sys.argv[2] if len(sys.argv) > 2 else None
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, ED = 'DL-0072', '초판'
src = fitz.open(pdf)
NP = src.page_count
FULL = 340
MAP = {'ž': '·'}
log = collections.Counter()


def page_lines(n):
    p = src[n - 1]
    bold = set(); ital = set()
    for sp in p.get_texttrace():
        for c in sp['chars']:
            k = (round(c[2][0]), round(c[2][1]))
            if sp['type'] == 1: bold.add(k)
            h = c[3][3] - c[3][1]
            if sp['type'] == 0 and sp['size'] > 8.5 and 0.4 < h % 1 < 0.8: ital.add(k)   # 한컴 기울임: 글자 상자 높이가 1.05배(12→12.6)
    sep = None
    for dr in p.get_drawings():
        r = dr['rect']
        if r.height < 1 and r.y0 > 300 and r.width < 200: sep = r.y0
    rows = []
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    o = c['origin']
                    rows.append(dict(c=MAP.get(c['c'], c['c']), x=c['bbox'][0], x1=c['bbox'][2], y=o[1], sz=round(s['size'], 1), f=s['font'],
                                     b=(round(o[0]), round(o[1])) in bold or 'Bold' in s['font'], i=(round(o[0]), round(o[1])) in ital))
    # 줄로 묶기: 기준선이 4pt 안 (위첨자는 2.5pt 위)
    rows.sort(key=lambda r: (round(r['y']), r['x']))
    L = []
    for r in sorted(rows, key=lambda r: r['y']):
        for ln in L:
            if abs(ln['y'] - r['y']) < 4: ln['ch'].append(r); break
        else: L.append(dict(y=r['y'], ch=[r]))
    out = []
    for ln in L:
        ch = sorted(ln['ch'], key=lambda r: r['x'])
        big = collections.Counter(r['sz'] for r in ch if r['c'].strip())
        if not big: out.append(dict(y=ln['y'], blank=True, t='', raw='')); continue
        msz = big.most_common(1)[0][0]
        base = max(round(r['y'], 1) for r in ch if r['c'].strip())   # 위첨자는 기준선보다 위
        for r in ch: r['sup'] = base - r['y'] > 2
        ln.update(ch=ch, sz=msz, y=base)
        raw = ''.join(r['c'] for r in ch)
        if re.fullmatch(r'\s*- \d+ -\s*', raw): continue
        ln['raw'] = raw; ln['blank'] = False
        ln['plain'] = ''.join(r['c'] for r in ch if not r['sup'])
        ln['x0'] = min(r['x'] for r in ch if r['c'].strip()); ln['x1'] = max(r['x1'] for r in ch if r['c'].strip())
        ln['lead'] = len(raw) - len(raw.lstrip(' '))
        ln['trail'] = raw.endswith(' ')
        ln['font'] = collections.Counter(r['f'] for r in ch if r['c'].strip()).most_common(1)[0][0]
        ln['fn'] = sep is not None and base > sep
        out.append(ln)
    out.sort(key=lambda l: l['y'])
    return out


def marked(ln, n):
    """줄 글자 → 표시 글(굵게·기울임·위첨자 번호). 앞뒤 빈칸은 뺌."""
    ch = ln['ch']
    s = ''; i = 0
    segs = []  # (글, b, i)
    while i < len(ch):
        r = ch[i]
        if r['sup']:
            j = i; t = ''
            while j < len(ch) and ch[j]['sup']: t += ch[j]['c']; j += 1
            m = re.fullmatch(r'(\d+)\)', t.strip())
            if not m: raise SystemExit(f'{n}쪽 위첨자 모양 모름: {t!r}')
            nm = ('*' if n < 110 else '') + m.group(1)
            segs.append(('[^' + nm + ']', None, None)); log['ref'] += 1; i = j; continue
        segs.append((r['c'], r['b'], r['i'])); i += 1
    # 같은 꼴 이어 붙이기
    run = []
    for c, b, it in segs:
        if b is None: run.append([c, None, None]); continue
        if c == ' ' and run and run[-1][1] is not None: run[-1][0] += c; continue
        if run and run[-1][1] == b and run[-1][2] == it: run[-1][0] += c
        else: run.append([c, b, it])
    o = ''
    for t, b, it in run:
        if b is None: o += t; continue
        a = t[:len(t) - len(t.lstrip())]; z = t[len(t.rstrip()):]; m = t.strip()
        if m:
            if it: m = '°°' + m + '°°'
            if b: m = '**' + m + '**'
        o += a + m + z
    o = o.strip(' ')
    o = re.sub(r'\*\*\*\*', '', o)
    return o


TOCH = None
LAST = {'trail': False}
JM = '\u2063'   # 줄 이음 자리 표시(한글 파일로 띄어쓰기·줄 바꿈을 정한 뒤 지움)
JOINS = []
DIFFS = []
CENTER = {'제가 하는 말을 따라 하십시오.', '사-두 사-두 사-두', '(훌륭합니다! 훌륭합니다! 훌륭합니다!)'}   # 독송 쪽 가운데 줄 (인쇄본 그림으로 확인)


def build():
    pages = {n: page_lines(n) for n in range(1, NP + 1)}
    # 차례(3~4쪽)
    toc_lines = []
    for n in (3, 4):
        for ln in pages[n]:
            if ln['blank'] or ln['raw'].strip() == '차례': continue
            m = re.match(r'^(\s*)(.*?)\s*/\s*(\d+)\s*$', ln['raw'])
            if not m: raise SystemExit(f'차례 줄 모름: {ln["raw"]!r}')
            toc_lines.append((len(m.group(1)), m.group(2), int(m.group(3))))
    heads = set(re.sub(r'[\s·]', '', t) for _, t, _ in toc_lines)
    return pages, toc_lines, heads


def norm(t): return re.sub(r'[\s·\-–―]', '', re.sub(r'\*\*|°°|\[\^[^\]]+\]', '', t))


def is_head(ln, heads, n):
    t = norm(ln['plain'])
    if ln['sz'] in (14.0, 12.9, 11.6) and n not in (1, 3): return True
    if n in (117, 123) and ln['sz'] == 12.6: return True
    if 10 <= n <= 116 and len(t) < 40 and t in heads: return True
    if 10 <= n <= 116 and any(t.startswith(h + '(') and t.endswith(')') for h in heads if len(h) > 3): return True
    return False


def main():
    pages, toc_lines, heads = build()
    body = []
    toc = []
    pg_seq = 0
    endnote = False

    def emit_page(n):
        body.append(f'=== {n}쪽 ===')

    for n in range(1, NP + 1):
        emit_page(n)
        L = pages[n]
        if n == 1:
            t = [l['raw'].strip() for l in L if not l['blank']]
            body.append('^^ ' + t[0] + ' ' + t[1]); body.append('')
            for x in t[2:]: body.append(':: ' + x); body.append('')
            continue
        if n == 3:
            body.append('## 차례'); body.append('')
            tl = []
            for lv, t, p in toc_lines:
                d = 0 if lv == 0 else (1 if lv <= 3 else (2 if lv <= 6 else 3))
                tl.append('-' * d + (' ' if d else '') + t + ' | ' + str(p))
            body.append('%% ' + '\n'.join(tl)); body.append('')
            continue
        if n == 4: continue
        if n == 38:
            pass
        paras = []   # [글, 종류]
        cur = None; prev = None; fn_cur = None; blank_before = True; after_chant = False

        def close():
            nonlocal cur
            if cur is not None: paras.append(cur)
            cur = None

        if n == 130:
            paras = colophon(L)
            L = []
        for ln in L:
            if ln['blank']:
                blank_before = True; continue
            if prev is not None and not prev.get('blank') and ln['y'] - prev['y'] > 26 and not ln['fn']: blank_before = True
            mt = marked(ln, n)
            raw = ln['raw']
            # 쪽 아래 각주
            if ln['fn']:
                m = re.match(r'^(\d+)\)\s*', mt)
                if m:
                    close(); cur = ['[^*' + m.group(1) + ']: ' + mt[m.end():], 'fn', ln]; prev = ln; continue
                if cur and cur[1] == 'fn':
                    j = ' ' if prev['trail'] else ''
                    cur[0] = cur[0].rstrip() + JM + j + mt; cur[2] = ln; prev = ln; continue
                raise SystemExit(f'{n}쪽 각주 줄 모름: {raw!r}')
            # 미주
            if n >= 131:
                if ln['sz'] >= 12 and raw.strip() == '미주':
                    close(); paras.append(['## 미주', 'h', ln]); prev = ln; blank_before = False; continue
                m = re.match(r'^(\d+)\)\s*', mt)
                if m and ln['x0'] < 60:
                    close(); cur = ['[^' + m.group(1) + ']: ' + mt[m.end():], 'en', ln]; prev = ln; blank_before = False; LAST['trail'] = ln['trail']; continue
                if cur is None and paras == [] and n > 131:
                    # 앞 쪽 미주에서 이어짐 → 별도 표시
                    cur = ['', 'encont', ln]; cur.append(LAST['trail'])
                elis = re.match(r'^(\d+[\.\)]|\(\d+\)|[①-⑳]|[가-하][\.\)]|·|∙|\*|예\))', raw.strip()) is not None
                midw = prev is not None and not prev['trail'] and re.search(r'[가-힣A-Za-z]$', prev['plain']) and re.match(r'[가-힣a-z]', raw)
                if midw and ln['lead'] == 0 and cur[0] != '': JOINS.append((n, prev['plain'][-20:], raw[:20]))
                if ln['lead'] >= 2 or (cur[0] != '' and prev is not None and prev['x1'] < FULL and not blank_before and not midw):
                    cur[0] = cur[0].rstrip() + JM + '\n' + mt
                else:
                    j = ' ' if (prev and prev['trail']) else ''
                    cur[0] = (cur[0].rstrip() + JM + j + mt) if cur[0] else mt
                cur[2] = ln; prev = ln; blank_before = False; LAST['trail'] = ln['trail']; continue
            # 제목
            if is_head(ln, heads, n):
                close()
                if n in (117, 123) and ln['sz'] == 12.6: paras.append(['## ' + mt.strip().replace('**', ''), 'h', ln])
                else: paras.append(['## ' + mt.strip().replace('**', ''), 'h', ln])
                prev = ln; blank_before = True; continue
            if n in (117, 123) and ln['sz'] in (10.7, 9.8) and prev is not None and prev['sz'] == 12.6:
                paras.append([':: ' + mt, 'c', ln]); prev = ln; blank_before = True; continue
            chant = 117 <= n <= 129 and not after_chant
            roman = 'HCRBatang' in ln['font'] and re.search(r'[A-Za-zāīūṃṁṅñṭḍṇḷ]', raw) and not re.search(r'[가-힣]', raw)
            if chant and raw.strip() in CENTER and ln['lead'] >= 4:
                close(); paras.append([':: ' + mt, 'c', ln]); prev = ln; blank_before = False
                if n == 129 and raw.strip().startswith('(훌륭'): after_chant = True   # 129쪽 아래 '오후에 …' 두 문단은 산문
                continue
            listy = re.match(r'^(\d+[\.\)]|\(\d+\)|[①-⑳]|[가-하][\.\)]|·|\*|예\))', raw.strip()) is not None
            newp = (cur is None or blank_before or ln['lead'] >= 1 or cur[1] != 'p'
                    )
            if chant and cur is not None and not blank_before and cur[1] == 'p': newp = False
            if chant and roman and cur is not None and not blank_before:
                cur[0] = cur[0].rstrip() + JM + '\n' + mt; cur[2] = ln; prev = ln; continue
            if newp:
                close(); cur = [mt, 'p', ln]
            else:
                if prev['x1'] >= FULL and not chant:
                    j = ' ' if prev['trail'] else ''
                    cur[0] = cur[0].rstrip(' ') + JM + j + mt
                elif not chant and not prev['trail'] and prev['font'] == ln['font'] and re.search(r'[가-힣A-Za-z]$', prev['plain']) and re.match(r'[가-힣a-z]', raw):
                    # 짧게 끝났지만 낱말 가운데에서 줄이 바뀐 곳(빈칸 글자 없음) → 붙임 (91쪽 '닛 / 삭기야' 등)
                    cur[0] = cur[0].rstrip(' ') + JM + mt; JOINS.append((n, prev['plain'][-20:], raw[:20]))
                else:
                    cur[0] = cur[0].rstrip(' ') + JM + '\n' + mt
            cur[2] = ln; prev = ln; blank_before = False
        close()
        if n == 38:
            # 그림은 글 아래
            paras.append(['![#가사 도표](/uploads/DL-0072-robe.jpg)', 'img', None])
        for pa in paras:
            t, k = pa[0], pa[1]
            if k == 'encont':
                body.append('\x00' + ('S' if pa[3] else 'N') + t)  # 앞 미주에 이어 붙일 글
            else:
                body.append(t)
            body.append('')
    # 앞 쪽 미주에 이어지는 글: 쪽 표시는 그대로 두고 글만 앞 미주 끝으로
    out = []
    last_en = None
    for line in body:
        if line.startswith('\x00'):
            sp, t = line[1], line[2:]
            # 앞 쪽 마지막 줄 끝에 빈칸 글자가 있으면 띄우고(낱말 사이), 없으면 붙임(낱말 가운데) — 새 문단(들여 쓴 줄)이면 줄 바꿈
            prevt = out[last_en].rstrip(' ')
            if t.startswith('\n'): out[last_en] = prevt + JM + t
            else: out[last_en] = prevt + JM + (' ' if sp == 'S' else '') + t
            log['encont'] += 1
            continue
        if line.startswith('[^') and re.match(r'^\[\^\d+\]:', line): last_en = len(out)
        out.append(line)
    text = '\n'.join(out)
    text = resolve_hwp(text) if HWP else text.replace(JM, '')
    text = re.sub(r'\*\*\*\*', '', text)
    text = re.sub(r'\*\* \*\*', ' ', text)
    text = text.replace('°°°°', '').replace('°° °°', ' ')
    text = re.sub(r'\n{3,}', '\n\n', text).strip() + '\n'
    return text, toc_lines


def colophon(L):
    """130쪽 판권지: 제목 · 판권 줄(인쇄본 줄 그대로) · [비매품] · 승원 소개 · 승원 이름"""
    T = [(l, marked(l, 130)) for l in L if not l['blank']]
    o = [[T[0][1], 'p', None]]
    i = 1; blk = []
    while not T[i][1].startswith('[비매품]'): blk.append(T[i][1]); i += 1
    o.append(['\n'.join(blk), 'p', None])
    o.append([':: ' + T[i][1], 'p', None]); i += 1
    rest = T[i:]
    assert len(rest) == 3
    o.append([rest[0][1] + (' ' if rest[0][0]['trail'] else '') + rest[1][1], 'p', None])
    o.append([rest[-1][1], 'p', None])
    return o


def save_image():
    p = src[37]
    info = p.get_image_info(xrefs=True)[0]
    pix = fitz.Pixmap(src, info['xref'])
    if pix.n > 3: pix = fitz.Pixmap(fitz.csRGB, pix)
    dst = os.path.join(REPO, 'public/uploads/DL-0072-robe.jpg')
    from PIL import Image
    im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    im.thumbnail((1400, 1400)); im.save(dst, quality=88)


MARK = re.compile(r'=== [^\n]*? ===|\[\^\*?\d+\]:? ?|\*\*|°°|^(?:## |\^\^ |:: |%% |-+ )|!\[[^\]]*\]\([^)]*\)', re.M)


def hwp_streams():
    """한글 파일 → 본문 글(각주·미주 뺌)과 각주·미주 글. 글자마다 앞의 빈칸 종류('' ' ' '\\n')"""
    import subprocess
    from lxml import etree
    xml = subprocess.run(['hwp5proc', 'xml', HWP], capture_output=True).stdout
    root = etree.fromstring(xml)
    notes = {}
    for k, pre in (('FootNote', '*'), ('EndNote', '')):
        for i, el in enumerate(list(root.iter(k))):
            ps = [''.join(t.text or '' for t in p.iter('Text')) for p in el.iter('Paragraph')]
            notes[pre + str(i + 1)] = re.sub(r'^\s*\d+\)\s*', '', '\n'.join(ps))
            el.getparent().remove(el)
    body = '\n'.join(''.join(t.text or '' for t in p.iter('Text')) for p in root.iter('Paragraph'))
    return body, notes


def chars(t, skip=None):
    """글 → [(글자, 앞 빈칸 종류, 글 안 자리)] (표시 글자는 건너뜀)"""
    out = []; sep = '\n'; i = 0
    while i < len(t):
        m = skip.match(t, i) if skip else None
        if m and m.end() > i: i = m.end(); continue
        c = t[i]
        if c == JM: i += 1; continue
        if c.isspace():
            if c == '\n': sep = '\n'
            elif sep != '\n': sep = ' '
            i += 1; continue
        out.append((c.replace('\uf09e', '·'), sep, i)); sep = ''; i += 1
    return out


def resolve_hwp(text):
    """줄 이음 자리(JM)의 빈칸·줄 바꿈을 한글 파일대로 — PDF 는 줄 끝 빈칸이 빠지기도 해서 알 수 없음.
    한글 파일에서 문단이 나뉜 곳은 줄 바꿈, 빈칸이면 빈칸, 붙어 있으면 붙임. 글자가 짝지어지지 않은 곳은 PDF 로 정한 그대로."""
    import difflib
    body, notes = hwp_streams()
    # 우리 글을 본문 조각과 각주·미주 조각으로 나눔
    segs = []   # (시작, 끝, 열쇠)
    for m in re.finditer(r'^\[\^(\*?\d+)\]: ', text, re.M):
        end = text.find('\n\n', m.end()); end = len(text) if end < 0 else end
        # 미주가 다음 쪽 표시 뒤로 이어지지 않음(이미 앞 미주에 붙였음)
        segs.append((m.end(), end, m.group(1)))
    decide = {}   # JM 자리 → 정한 빈칸
    def align(ours_rng, hw):
        a0, a1 = ours_rng
        A = []
        for st, en in a0:
            A += [x for x in chars(text[st:en], MARK) for x in [(x[0], x[1], x[2] + st)]]
        B = chars(hw)
        sa = ''.join(c for c, _, _ in A); sb = ''.join(c for c, _, _ in B)
        sm = difflib.SequenceMatcher(None, sa, sb, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op != 'equal': continue
            for k in range(i1 + 1, i2):
                pos = A[k][2]
                # 바로 앞에 JM 이 있는지(사이 글은 빈칸·표시뿐)
                q = text.rfind(JM, A[k - 1][2], pos)
                if q >= 0: decide[q] = B[j1 + (k - i1)][1]
    # 본문 = 각주·미주 조각을 뺀 나머지
    rest = []; last = 0
    for st, en, k in sorted(segs):
        rest.append((last, st)); last = en
    rest.append((last, len(text)))
    align((rest, None), body)
    for st, en, k in segs:
        if k in notes: align(([(st, en)], None), notes[k])
    # 바꾸기
    out = []; i = 0; changed = collections.Counter()
    while i < len(text):
        c = text[i]
        if c != JM: out.append(c); i += 1; continue
        j = i + 1
        while j < len(text) and text[j] in ' \n': j += 1
        old = text[i + 1:j]
        new = decide.get(i, old)
        if new != old: changed[(repr(old), repr(new))] += 1; DIFFS.append((text[max(0, i - 15):i], old, new, text[j:j + 15]))
        out.append(new); i = j
    print('한글 파일로 정한 줄 이음:', dict(changed), '정한 곳', len(decide))
    return ''.join(out)


CHAP = re.compile(r'^(차례|참고 용어|[1-5]\. |삼귀의와 오계|삼귀의와 팔계|미주)')


def finish(text):
    # 문단 안 겹 빈칸은 하나로(차례·판권지 줄 맞춤 빈칸은 그대로)
    out = []
    for para in text.split('\n\n'):
        if not para.startswith('%% ') and '2022년 5월 3일' not in para:
            para = '\n'.join(re.sub(r'(?<=\S) {2,}(?=\S)', ' ', l).rstrip() for l in para.split('\n'))
        out.append(para)
    text = '\n\n'.join(out)
    pages = re.split(r'^(=== .*? ===)$', text, flags=re.M)
    toc = []; pi = 0
    for i in range(1, len(pages), 2):
        pi += 1
        paras = [x.strip() for x in pages[i + 1].split('\n\n') if x.strip()]
        if pages[i] == '=== 1쪽 ===': toc.append(dict(title='속표지', page=pi, sub=False))
        if pages[i] == '=== 130쪽 ===': toc.append(dict(title='판권지', page=pi, sub=False))
        for j, para in enumerate(paras):
            if not para.startswith('## '): continue
            t = para[3:].strip()
            title = re.sub(r'\[\^[^\]]+\]', '', t).replace('**', '').replace('°°', '').strip()
            sub = not CHAP.match(title)
            e = dict(title=title, page=pi, sub=sub)
            if j > 0: e['at'] = t.replace('**', '')[:20]
            toc.append(e)
    return text, toc


if __name__ == '__main__':
    text, toc_lines = main()
    text, toc = finish(text)
    save_image()
    out = os.path.join(REPO, 'content/texts', BK + '.json')
    json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [{'image': '/uploads/DL-0072-robe.jpg', 'caption': ''}], 'body': text},
              open(out, 'w'), ensure_ascii=False, indent=1)
    open('/tmp/dl05/body.txt', 'w').write(text)
    print('장', sum(1 for t in toc if not t['sub']), '소제목', sum(1 for t in toc if t['sub']), '글자', len(text))
    print(log)
    os.makedirs(os.path.join(REPO, 'tools/out'), exist_ok=True)
    with open(os.path.join(REPO, 'tools/out/dl0072_joins.tsv'), 'w') as f:
        for a, o, nw, b in DIFFS: f.write(f'{a!r}\t{o!r}\t{nw!r}\t{b!r}\n')
