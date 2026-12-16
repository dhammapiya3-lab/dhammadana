"""『마하사띠빳타나 숫따』(DL-0075, 파욱 사야도지 법문, 담마다야다 빅쿠 번역, 초기불교 세나니승원 초판 2026-02-04) PDF → content/texts/DL-0075.json
  python3 tools/pdf2text_dl0075.py 책.pdf      (다음에 python3 tools/split_chapters.py --write → python3 tools/join_pagewords.py DL-0075 --write)

- 한글 파일을 Founder PDF Library 로 내보낸 632쪽(431×638pt). 글자층은 온전함(빈칸·문장부호가 글자로 있음).
- 쪽: PDF 쪽 = 인쇄 쪽 + 8(쪽 아래 번호). PDF 9쪽 예경문은 번호가 인쇄되지 않았지만 다음 쪽이 2쪽이라 '1쪽',
  PDF 502·503쪽(돌려 놓은 도표, 번호도 돌아가 있음)은 494·495쪽. 1~8쪽(속표지·차례·일러두기)과 628~632쪽(저자·역자 소개·
  법보시 공덕·세나니승원·판권)은 책이 세지 않은 쪽이라 이름 없이. 빈 쪽(PDF 2·3·6·8)은 넣지 않음.
- 줄: 한 줄을 기준선으로 묶고, 앞 빈칸 글자가 있는 줄·목록 표시로 시작하는 줄·띄운 줄 뒤는 새 문단.
  줄이 바뀐 자리는 '다음 줄 첫 낱말(한글로 시작하면 첫 글자)이 앞 줄 끝에 들어갈 자리가 있었는지'로 가름 —
  자리가 있었으면 인쇄본에서 일부러 바꾼 줄(같은 문단 안 줄 바꿈), 없었으면 이어 붙임(앞 줄 끝에 빈칸 글자가 있으면 띄움, 없으면 낱말 가운데라 붙임).
- 위첨자 'N)'(기준선보다 1.5pt 넘게 위, 8pt 아래) → 각주 번호 [^N] (책 전체 1~545 이어지는 번호). 쪽 아래 구분선(너비 약 142pt) 밑은 각주 풀이 [^N]: …,
  번호 없이 시작하는 각주 구역 첫 줄은 앞 쪽 마지막 각주에 이어 붙임(쪽 표시는 그대로).
- 제목: 본문(PDF 10~485쪽) 15.6pt 장 · 14pt 장 안 '1. …장' · 12pt '1) …' → '## '. 부록·용어 설명·뒤쪽은 굵게 찍힌 짧은 줄 → '## '.
  굵게는 본문에는 넣지 않음(인쇄본 본문에 굵은 글자가 없음 — 문장부호 몇 개만 굵게 찍힌 것은 뺌). 차례·예경문·저자·역자 이름·판권 굵은 글은 **.
- 한컴 글꼴 전용 글자: U+F0854/F0855 → 『』, U+F09E → ·, U+F020 → 빈칸, U+F06C → •. U+3000·U+00A0 빈칸 → 보통 빈칸.
- 도표: [도표-1]~[도표-5](PDF 486~489·501)은 표 글을 tools/dl0075_tables.md 에 손으로 옮겨 적은 것으로 넣음(글자는 PDF 와 대조),
  [도표-6]·[도표-7](PDF 502·503, 돌려 찍은 인식과정 도표)은 그림(바로 세움) + say(그림 안 글을 차례로).
"""
import sys, re, json, os, collections
import pymupdf as fitz

pdf = sys.argv[1]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, ED = 'DL-0075', '초판'
src = fitz.open(pdf)
NP = src.page_count
RIGHT = 377.0
MAP = {'\U000f0854': '『', '\U000f0855': '』', '': '·', '': ' ', '': '•', '　': ' ', '\xa0': ' '}
log = collections.Counter()
SKIP = {2, 3, 5, 6, 8}   # 5쪽은 4쪽 차례에 이어 붙임
TABLE_PAGES = {486, 487, 488, 489, 501}
FIG_PAGES = {502, 503}
LISTM = re.compile(r'^(\d+[\.\)]|\(\d+\)|[①-⑳]|[㉠-㉣]|[가-하][\.\)] |[•∙⦁▣■⎈]|- |[ⅠⅡ]\.|예\))')


def pname(n):
    if n == 9: return '1쪽'
    if 10 <= n <= 627: return f'{n - 8}쪽'
    return ''


def page_lines(n):
    p = src[n - 1]
    bold = set()
    for sp in p.get_texttrace():
        if sp['type'] == 1 or 'Bold' in sp['font']:
            for c in sp['chars']: bold.add((round(c[2][0]), round(c[2][1])))
    sep = None
    for dr in p.get_drawings():
        r = dr['rect']
        if r.height < 1.5 and 130 < r.width < 150 and r.x0 < 60: sep = r.y0
    rows = []
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            if l['dir'][0] < 0.9: continue
            for s in l['spans']:
                for c in s['chars']:
                    o = c['origin']
                    rows.append(dict(c=MAP.get(c['c'], c['c']), x=c['bbox'][0], x1=c['bbox'][2], y=o[1], sz=round(s['size'], 1), f=s['font'],
                                     b=(round(o[0]), round(o[1])) in bold))
    rows.sort(key=lambda r: r['y'])
    L = []
    for r in rows:
        if L and abs(L[-1]['y0'] - r['y']) < 4: L[-1]['ch'].append(r)
        else: L.append(dict(y0=r['y'], ch=[r]))
    out = []
    for ln in L:
        ch = sorted(ln['ch'], key=lambda r: r['x'])
        vis = [r for r in ch if r['c'].strip()]
        if not vis: continue
        base = max(r['y'] for r in vis)
        for r in ch: r['sup'] = base - r['y'] > 1.5 and r['sz'] < 8.6
        if n == 626:   # 참고도서 쪽: 『 』 가 '뺷 뺸' 으로 잘못 들어가 있음(쪽 그림으로 확인)
            for r in ch: r['c'] = {'뺷': '『', '뺸': '』'}.get(r['c'], r['c'])
        raw = ''.join(r['c'] for r in ch)
        if base > 600 and re.fullmatch(r'\s*\d+\s*', raw): continue   # 쪽 번호
        ko = collections.Counter(r['sz'] for r in vis if re.match('[가-힣]', r['c']) and not r['sup'])
        sz = ko.most_common(1)[0][0] if ko else max(r['sz'] for r in vis)
        kb = [r['b'] for r in vis if re.match('[가-힣]', r['c'])]
        d = dict(ch=ch, y=base, raw=raw, sz=sz, x0=vis[0]['x'], x1=vis[-1]['x1'],
                 lead=len(raw) - len(raw.lstrip(' ')), trail=raw.endswith(' '),
                 bold=bool(kb) and sum(kb) * 2 >= len(kb),
                 fn=sep is not None and base > sep + 2)
        d['plain'] = ''.join(r['c'] for r in ch if not r['sup']).strip()
        kf = collections.Counter(r['f'] for r in vis if re.match('[가-힣]', r['c']))
        d['dotum'] = bool(kf) and kf.most_common(1)[0][0].startswith('HCRDotum')
        out.append(d)
    out.sort(key=lambda l: l['y'])
    return out


def marked(ln, n, bold=False):
    """줄 글자 → 표시 글(위첨자 번호 [^N], 굵게). 앞뒤 빈칸은 뺌."""
    ch = ln['ch']; o = ''; i = 0
    while i < len(ch):
        r = ch[i]
        if r['sup']:
            j = i; t = ''
            while j < len(ch) and ch[j]['sup']: t += ch[j]['c']; j += 1
            m = re.fullmatch(r'\s*(\d+)\)\s*', t)
            if m: o += '[^' + m.group(1) + ']'; log['ref'] += 1
            else: o += t; log['sup_other'] += 1; SUPO.append((n, t))
            i = j; continue
        o += r['c']; i += 1
    o = o.strip(' ')
    o = re.sub(r' {2,}', ' ', o)
    if bold and o: o = '**' + o + '**'
    return o


SUPO = []
SENT = []


def word_w(ln):
    """다음 줄의 첫 낱말 너비 — 한글로 시작하면 첫 글자(한글은 글자 단위로 줄이 바뀜)"""
    ch = [r for r in ln['ch'] if not r['sup']]
    i = 0
    while i < len(ch) and ch[i]['c'] == ' ': i += 1
    if i >= len(ch): return 0
    if re.match('[가-힣]', ch[i]['c']): return ch[i]['x1'] - ch[i]['x']
    j = i
    while j < len(ch) and ch[j]['c'] != ' ' and not re.match('[가-힣]', ch[j]['c']): j += 1
    return ch[j - 1]['x1'] - ch[i]['x']


def end_x(ln):
    """앞 줄 끝 — 줄 끝 빈칸 글자가 있으면 그 빈칸까지(다음 낱말은 빈칸 뒤에 와야 하므로)"""
    ch = ln['ch']
    if ln['trail']:
        k = len(ch) - 1
        while k > 0 and ch[k - 1]['c'] == ' ': k -= 1
        return ch[k]['x1']
    vis = [r for r in ch if r['c'].strip()]
    return vis[-1]['x1']


def wrapped(prev, ln):
    """앞 줄이 자리가 없어서 바뀐 줄인가(= 이어 붙일 줄)"""
    LAT = 'A-Za-zāīūṃṁṅñṭḍṇḷĀ'
    lat = (re.search('[' + LAT + ']', prev['plain'].split(' ')[-1]) and re.search('[' + LAT + '][.,;:’”?!–-]*$', prev['plain'])
           and re.match('[“‘…]?[' + LAT + ']', ln['plain']))
    # 로마자 줄(빠알리 경문)은 낱말 단위로 줄이 바뀌고 오른쪽이 들쭉날쭉해 끝에 9pt 쯤 남기도 함(13쪽 'bhagavato / paccassosuṃ.' 370pt)
    e = end_x(prev)
    if e + word_w(ln) > (368 if lat else RIGHT + 0.3): return True
    if re.match('[가-힣]', ln['plain']):
        # 첫 글자는 들어가지만 첫 어절은 안 들어가는 자리: 어절 단위로 줄을 바꾸는 문단일 수 있음(용어 설명·일러두기 등)
        # → 앞 줄이 문장·항목 부호로 끝나면 일부러 바꾼 줄, 아니면 이어지는 줄 (2026-12-17 검수, 12곳)
        ch = ln['ch']; i = 0
        while i < len(ch) and ch[i]['c'] == ' ': i += 1
        j = i
        while j < len(ch) and ch[j]['c'] != ' ': j += 1
        if e + (ch[j - 1]['x1'] - ch[i]['x']) > RIGHT + 0.3 and not re.search(r'[.,?!·’”)]$', prev['plain']):
            log['wrap_word'] += 1; return True
    return False


def is_head(ln, n):
    if ln['fn']: return False
    if 10 <= n <= 481: return ln['sz'] in (15.6, 14.0, 12.0)
    return ln['sz'] >= 15 or (ln['bold'] and len(ln['plain']) < 60)


def join(cur, prev, ln, mt):
    """문단 cur 에 줄 ln 을 이음"""
    if wrapped(prev, ln):
        if (not prev['trail'] and re.search(r'[.?!]["’”)]?$', prev['plain']) and re.match(r'[“‘"(가-힣A-Z]', ln['plain'])
                and not re.search(r'(^|[\s(])[A-Z][\w.]*\.$', prev['plain'].split(' ')[-1])):
            # 문장이 줄 끝에서 끝났는데 줄 끝 빈칸 글자가 없음 — 한 줄에 한 문장씩 인쇄된 경전 번역 등 → 줄 바꿈으로 둠
            log['brk_sent'] += 1; SENT.append((prev['plain'][-15:], ln['plain'][:15]))
            return cur.rstrip(' ') + '\n' + mt
        log['wrap'] += 1
        return cur.rstrip(' ') + (' ' if prev['trail'] else '') + mt
    log['brk'] += 1
    return cur.rstrip(' ') + '\n' + mt


def page_paras(n, L, state):
    """한 쪽 → 문단 목록 [(글, 종류)] 종류: p 본문, h 제목, fn 각주, fncont 앞 쪽 각주 이음"""
    paras = []; cur = None; prev = None; gap = True
    fcur = None; fprev = None

    def close():
        nonlocal cur
        if cur is not None: paras.append(cur)
        cur = None

    for ln in L:
        mt = marked(ln, n)
        if ln['fn']:
            close()
            m = re.match(r'^(\d+)\)\s*', mt)
            if m and ln['x0'] < 60:
                if fcur: paras.append(fcur)
                fcur = ['[^' + m.group(1) + ']: ' + mt[m.end():], 'fn']; fprev = ln; continue
            if fcur is None:
                fcur = [mt, 'fncont', state.get('ftrail', True)]; fprev = ln; continue
            fcur[0] = join(fcur[0], fprev, ln, mt); fprev = ln; continue
        if prev is not None and ln['y'] - prev['y'] > 25: gap = True
        if is_head(ln, n):
            close(); t = mt.replace('**', '').strip()
            paras.append(['## ' + t, 'h']); prev = ln; gap = True; continue
        newp = cur is None or gap or ln['lead'] >= 1 or (LISTM.match(ln['plain']) is not None and not wrapped(prev, ln))
        if (newp and not gap and cur is not None and ln['lead'] >= 1 and prev['lead'] >= 1 and ln['dotum'] and prev['dotum']
                and not wrapped(prev, ln) and not LISTM.match(ln['plain'])):
            # 경전 인용 글꼴(돋움)로 한 줄씩 들여 쓴 게송 줄 → 한 문단 안 줄 바꿈
            log['verse'] += 1; cur[0] = cur[0].rstrip(' ') + '\n' + mt; prev = ln; continue
        if newp:
            close(); cur = [mt, 'p']
        else:
            cur[0] = join(cur[0], prev, ln, mt)
        prev = ln; gap = False
    close()
    if fcur: paras.append(fcur)
    if fprev is not None: state['ftrail'] = fprev['trail']
    return paras


def assemble(pages_out):
    """쪽마다의 문단 → 본문 글. 앞 쪽 각주에 이어지는 글은 앞 각주 끝으로."""
    body = []; last_fn = None
    for n, name, paras in pages_out:
        body.append(f'=== {name} ===' if name else '===  ===')
        for pa in paras:
            t, k = pa[0], pa[1]
            if k == 'fncont':
                if last_fn is None: raise SystemExit(f'{n}쪽 앞 각주가 없는데 이어지는 각주 글: {t[:30]!r}')
                prevt = body[last_fn].rstrip(' ')
                body[last_fn] = prevt + (' ' if pa[2] else '') + t
                log['fncont'] += 1; continue
            if k == 'fn': last_fn = len(body)
            body.append(t)
    return '\n\n'.join(body)


def toc_page():
    """PDF 4~5 차례 → %% 차례 문단 (단계: 앞 빈칸 없는 굵은 줄 = 장, ' 1.' = -, '1)' = --; 쪽 번호는 줄 끝 숫자)"""
    out = []; prev_y = None; first = True
    for n in (4, 5):
        prev_y = None
        for ln in page_lines(n):
            raw = ln['raw']
            if raw.strip().replace(' ', '') == '차례': continue
            m = re.match(r'^(\s*)(.*?)\s*(\d+)\s*$', raw)
            if not m: raise SystemExit(f'차례 줄 모름: {raw!r}')
            t = re.sub(r' {2,}', ' ', m.group(2)).strip()
            if m.group(1): lv = 1
            elif ln['x0'] > 63: lv = 2
            else: lv = 0
            if prev_y is not None and ln['y'] - prev_y > 25 and not first: out.append('~')
            prev_y = ln['y']; first = False
            if lv == 0 and ln['bold']: t = '**' + t + '**'
            out.append('-' * lv + (' ' if lv else '') + t + ' | ' + m.group(3))
    return [['## 차례', 'h'], ['%% ' + '\n'.join(out), 'toc']]


def table_pages():
    """tools/dl0075_tables.md — 쪽마다 손으로 옮겨 적은 도표 글"""
    T = {}; cur = None
    for line in open(os.path.join(REPO, 'tools/dl0075_tables.md')).read().split('\n'):
        m = re.match(r'^@@ (\d+)$', line)
        if m: cur = int(m.group(1)); T[cur] = []; continue
        T[cur].append(line)
    return {k: [[x.strip(), 'h' if x.startswith('## ') else 'p'] for x in '\n'.join(v).split('\n\n') if x.strip()] for k, v in T.items()}


FIGS = {
    502: dict(img='/uploads/DL-0075-fig6.png', alt='#도표-6 의문 인식과정 도표', clip=(165, 45, 357, 600), white=[],
              say='심찰나: 인식과정 전, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 인식과정 후.\n대상: 전생 죽음 근접 대상, 형색 대상, 전생 죽음 근접 대상.\n'
                  '식: 바왕가, 의문 전향, 1, 2, 3, 4, 5, 6, 7, 1, 2, 바왕가.\n과보, 작용만 하는, 업, 과보, 과보, 과보.'),
    503: dict(img='/uploads/DL-0075-fig7.png', alt='#도표-7 오문 인식과정 도표', clip=(85, 45, 388, 600), white=[(95, 45, 178, 362)],
              say='심찰나: 인식과정 전 1, 2, 3.\n대상: 전생 죽음 근접의 대상.\n식: 지나간 바왕가, 바왕가 동요, 바왕가 끊김.\n과보.\n'
                  '심찰나: 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 인식과정후.\n대상: 형색 대상, 재생죽음 근접대상.\n'
                  '식: 오문 전향, 안식, 받아 들임, 조사, 결정, 자와나 1, 2, 3, 4, 5, 6, 7, 등록 1, 2, 바왕가.\n작용만 하는, 과보, 작용만 하는, 업, 과보.'),
}


def save_fig(n):
    from PIL import Image, ImageDraw
    f = FIGS[n]; p = src[n - 1]; z = 3
    x0, y0, x1, y1 = f['clip']
    pix = p.get_pixmap(matrix=fitz.Matrix(z, z), clip=fitz.Rect(x0, y0, x1, y1))
    im = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
    dr = ImageDraw.Draw(im)
    for a, b, c, d in f['white']: dr.rectangle([(a - x0) * z, (b - y0) * z, (c - x0) * z, (d - y0) * z], fill='white')
    im = im.rotate(-90, expand=True)
    im.save(os.path.join(REPO, 'public' + f['img']))


def fig_page(n):
    """돌려 찍은 도표 쪽: 제목·∙ 설명·출전은 글로, 표는 그림으로"""
    T = []
    for b in src[n - 1].get_text('dict')['blocks']:
        for l in b.get('lines', []):
            t = ''.join(MAP.get(c, c) for s in l['spans'] for c in s['text'])
            T.append((l['bbox'][0], -l['bbox'][3], t.strip()))
    T.sort()
    title = [t for x, y, t in T if t.startswith('[도표')][0]
    out = [['## ' + title, 'h']]
    if n == 502:
        notes = [t for x, y, t in T if t.startswith('∙')]
        out.append(['\n'.join(notes), 'p'])
        out.append([f'![{FIGS[n]["alt"]}]({FIGS[n]["img"]})', 'img'])
        out.append([[t for x, y, t in T if t.startswith('DhSA')][0], 'p'])
    else:
        cites = [t for x, y, t in T if 95 < x < 178 and -y < 362]
        out.append([f'![{FIGS[n]["alt"]}]({FIGS[n]["img"]})', 'img'])
        out.append(['\n'.join(cites), 'p'])
    return out


def special(n, st):
    """손으로 정한 쪽"""
    if n == 1:
        return [['^^ 마하사띠빳타나숫따', 'p'], [':: Mahāsatipatthāna Sutta', 'p'], [':: 대념처경', 'p'],
                [':: 파욱 사야도지 법문', 'p'], [':: 담마다야다 빅쿠 번역', 'p']]
    if n == 4: return toc_page()
    if n == 9:
        L = [marked(l, n) for l in page_lines(n)]
        return [[':: **' + L[0] + '**\n**' + L[1] + '**', 'p'], [':: **' + '**\n**'.join(L[2:]) + '**', 'p']]
    if n == 628:
        return [['법 문 **파욱 사야도지**', 'p'],
                ['1934 출생\n1944 4월 2일 사마네라(사미)계 수지\n1954 5월 10일 우 소나 마하테라로부터 빅쿠계 수지\n1956 사사나다자시리빠와라 담마짜리야\n'
                 '1997 ‘마하깜맛타나짜리야(위대한 명상 지도법사)’ 칭호를 받으심\n1999 ‘악가 마하깜맛타짜리야(최고의 위대한 명상 지도법사)’ 칭호를 정부로부터 받으심\n'
                 '2018 ‘아비다자 악가마하 삿담마 조띠까(수승한 상징-최고로 위대한 정법의 빛을 지닌)’ 칭호를 정부로부터 받으심', 'p'],
                ['해외 법문 및 명상 지도: 대만, 독일, 라트비아, 러시아, 말레이시아, 미국, 베트남, 스리랑카, 싱가포르, 영국, 인도, 인도네시아, 일본, 중국, 태국, 한국', 'p'],
                ['영문 법서\n『The only way for the realization of Nibbana, 닙바나 실현을 위한 유일한 길』\n『The workings of kamma, 업의 작용』\n『Knowing and Seeing, 앎과 봄』\n'
                 '『Āṇāpanasati, 들숨날숨 사띠(알아차림)』\n『Light of wisdom, 지혜의 빛』\n『Nibbānagāmini, 닙바나로 인도하는 길』\n『Samatha rūpa meditation, 사마타와 물질 명상』\n'
                 '『Vipassana, 위빳사나』\n『Nibbānagāminī, 닙바나로 가는 길』 전 5권\n『How to Make an End of Suffering, 괴로움을 끝내는 방법』 등 다수', 'p'],
                ['역 자 **담마다야다 빅쿠**', 'p'], ['2005 파욱 사야도지를 계사로 빅쿠계를 받음', 'p']]
    if n == 631:
        return [['>> **마하사띠빳타나숫따**\nMahāsatipatthāna Sutta 대념처경', 'p'],
                ['>> 초 판\n**2026년 2월 4일**\n법 문\n**파욱사야도**\n번 역\n**담마다야다 빅쿠**\n편 집\n**산띠빠다, 장다나**\n인 쇄\n**지성 정판**', 'p'],
                ['>> 펴낸곳 **초기불교 세나니승원**\n경남 하동군 악양면 동매길 44-32\nsenanivihara@daum.net\n055-884-4378 010-2408-3478\n'
                 'http://cafe.daum.net/senani\nhttp://www.senanivihara.org\nhttp://www.senani.org', 'p']]
    if n == 632:
        return [['>> **// 비매품-법보시용 //**', 'p'],
                ['>> ⓒ2026\n이 책은 법보시용이며\n어떤 경로로든 판매할 수 없습니다.\n이 책의 자료는 역자 허락 없이 재출판할 수 있습니다.\n다만 허락 없이 내용을 변경할 수 없습니다.', 'p']]
    return None


CHAP = re.compile(r'^(차례|일러두기|\d장 .*|부록|용어 설명|참고도서|출전 도서 목록 약어|법보시 공덕|초기불교 세나니승원)$')
NOHEAD = {1: '속표지', 9: '예경문', 628: '저자·역자 소개', 631: '판권지'}


def build():
    tables = table_pages()
    st = {}; out = []
    for n in range(1, NP + 1):
        if n in SKIP: continue
        sp = special(n, st)
        if sp is not None: paras = sp
        elif n in TABLE_PAGES:
            L = page_lines(n)
            paras = list(tables[n])
            if n == 487:   # 쪽 아래 마지막 줄은 앞 쪽(486) 각주 501 의 끝(구분선 없이 이어짐)
                last = L[-1]; assert last['raw'].startswith('p.260'), last['raw']
                paras.append([marked(last, n), 'fncont', True])
            paras += page_paras(n, [l for l in L if l['fn']], st)
        elif n in FIG_PAGES:
            paras = fig_page(n); save_fig(n)
        else:
            paras = page_paras(n, page_lines(n), st)
        if n in (628, 631): pass
        out.append((n, pname(n), paras))
    return out


def finish(text):
    text = text.replace('## 부 록', '## 부록').replace('## 차 례', '## 차례')
    text = re.sub(r'\n{3,}', '\n\n', text).strip() + '\n'
    pages = re.split(r'^(=== .*? ===)$', text, flags=re.M)
    toc = []; pi = 0; names = {}
    pnum = [n for n in range(1, NP + 1) if n not in SKIP]
    for i in range(1, len(pages), 2):
        n = pnum[pi]; pi += 1
        paras = [x.strip() for x in pages[i + 1].split('\n\n') if x.strip()]
        if n in NOHEAD: toc.append(dict(title=NOHEAD[n], page=pi, sub=False))
        for j, para in enumerate(paras):
            if not para.startswith('## '): continue
            t = para[3:].strip()
            title = re.sub(r'\[\^[^\]]+\]', '', t).replace('**', '').strip()
            e = dict(title=title, page=pi, sub=not CHAP.match(title))
            if j > 0: e['at'] = t[:20]
            toc.append(e)
    return text, toc


if __name__ == '__main__' and not os.environ.get('DL75_TEST') and not os.environ.get('DL75_VERIFY'):
    pages = build()
    text = assemble(pages)
    text, toc = finish(text)
    images = [{'image': f['img'], 'caption': ''} for f in FIGS.values()]
    say = {f['img']: f['say'] for f in FIGS.values()}
    outp = os.path.join(REPO, 'content/texts', BK + '.json')
    json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': images, 'say': say, 'body': text},
              open(outp, 'w'), ensure_ascii=False, indent=1)
    os.makedirs('/tmp/dl0075', exist_ok=True)
    open('/tmp/dl0075/body.txt', 'w').write(text)
    print('장', sum(1 for t in toc if not t['sub']), '소제목', sum(1 for t in toc if t['sub']), '글자', len(text))
    print(dict(log))
    print('위첨자(번호 아님):', SUPO[:20])
    print('문장 끝 줄 바꿈:', len(SENT))
    with open('/tmp/dl0075/sent.tsv', 'w') as f:
        for a, b in SENT: f.write(f'{a}\t{b}\n')


if __name__ == '__main__' and os.environ.get('DL75_TEST'):
    st = {}
    for n in map(int, os.environ['DL75_TEST'].split(',')):
        for t in page_paras(n, page_lines(n), st): print(t[1], '|', t[0]); print()


def verify():
    """빈칸·표시를 빼고 본문 글자가 PDF 글자와 같은지 견줌(각주 번호 'N)' ↔ [^N]).
    쪽마다 PDF 줄 차례(본문 줄 → 쪽 아래 각주 줄)와 본문 글을 맞대고, 앞 쪽 각주로 옮긴 글처럼 한 쪽에서 빠지고 다른 쪽에 같은 글이 들어간 것은 서로 지움."""
    import difflib
    text = json.load(open(os.path.join(REPO, 'content/texts', BK + '.json')))['body']
    def strip(t):
        t = re.sub(r'\[\^(\d+)\]:?', r'\1)', t)
        t = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', t)
        t = re.sub(r'^(## |\^\^ |:: |>> |%% |~$|\|[-|\s]*\|$)', '', t, flags=re.M)
        t = t.replace('**', '').replace('__', '').replace(' | ', '').replace('|', '')
        return re.sub(r'\s', '', t)
    parts = re.split(r'^=== .*? ===$', text, flags=re.M)[1:]
    pnum = [n for n in range(1, NP + 1) if n not in SKIP]
    ops = []
    for n, part in zip(pnum, parts):
        if n in FIG_PAGES:
            s = ''.join(MAP.get(c, c) for b in src[n - 1].get_text('dict')['blocks'] for l in b.get('lines', []) for sp in l['spans'] for c in sp['text'])
            s = re.sub(r'\d+$', '', s.strip()) if False else s
        else:
            L = page_lines(n)
            s = ''.join(l['raw'] for l in L if not l['fn']) + ''.join(l['raw'] for l in L if l['fn'])
        a = re.sub(r'\s', '', s); bb = strip(part)
        if n == 4:
            a += re.sub(r'\s', '', ''.join(l['raw'] for l in page_lines(5)))
            bb = bb.replace('-', '')
        if n in FIG_PAGES or n in TABLE_PAGES or n in (1, 4, 5):
            ca, cb = collections.Counter(a), collections.Counter(bb)
            if ca != cb: ops.append([n, 'multiset', ''.join(sorted((ca - cb).elements())), ''.join(sorted((cb - ca).elements()))])
            continue
        sm = difflib.SequenceMatcher(None, a, bb, autojunk=False)
        for op, i1, i2, j1, j2 in sm.get_opcodes():
            if op != 'equal': ops.append([n, op, a[i1:i2], bb[j1:j2]])
    # 보통 쪽은 책 전체를 이어서 한 번 더 견줌(쪽 경계에서 각주를 앞 쪽으로 옮긴 것은 '옮김'으로 나옴)
    if os.environ.get('DL75_GLOBAL'):
        A = []; B = []
        for n, part in zip(pnum, parts):
            if n in FIG_PAGES or n in TABLE_PAGES or n in (1, 4, 5): continue
            L = page_lines(n)
            A.append(re.sub(r'\s', '', ''.join(l['raw'] for l in L if not l['fn']) + ''.join(l['raw'] for l in L if l['fn'])))
            B.append(strip(part))
        A = ''.join(A); B = ''.join(B)
        print('글자 수', len(A), len(B), collections.Counter(A) == collections.Counter(B))
        ca, cb = collections.Counter(A), collections.Counter(B)
        print('PDF 에만', dict(ca - cb), '본문에만', dict(cb - ca))
        return
    # 옮긴 글 서로 지우기
    dels = collections.defaultdict(list)
    for i, o in enumerate(ops):
        if o[1] == 'delete': dels[o[2]].append(i)
    gone = set()
    for i, o in enumerate(ops):
        if o[1] == 'insert' and dels.get(o[3]):
            j = dels[o[3]].pop(); gone |= {i, j}
    left = [o for i, o in enumerate(ops) if i not in gone]
    for n, op, x, y in left: print(n, pname(n), op, x[:90], y[:90], sep='\t')
    print('옮긴 글', len(gone) // 2, '다른 곳', len(left))


if __name__ == '__main__' and os.environ.get('DL75_VERIFY'):
    verify()
