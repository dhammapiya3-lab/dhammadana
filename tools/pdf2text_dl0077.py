"""『집중수행 예경집』(DL-0077, 빅쿠 삿담마사라 엮음, 망갈라위하라 초판 2023-05) PDF → content/texts/DL-0077.json

쓰는 법 (2026-12-20):
  python3 tools/pdf2text_dl0077.py 예경집.pdf [--verify] [--debug]
  python3 tools/split_chapters.py --write
  --verify: 쪽마다 표시·빈칸을 뺀 본문 글자 = PDF 글자(머리글·뺀 쪽 말고)인지(0 이어야 함)
  --debug : tools/out/dl0077/ 에 줄마다 종류·자리, 줄 잇기 기록

PDF: 한글 파일을 PScript5(인쇄 드라이버)로 낸 41쪽, A4. PDF 쪽 = 인쇄 쪽 (6쪽 머리글 '6' 부터, 차례의 '한없는 삶 5'
  = PDF 5쪽). 1쪽 앞표지는 넣지 않음, 41쪽 뒤표지(법구경 183 게송)는 '뒤표지' 장으로 넣음(운영자 요청, 2026-12-20), 2·4쪽은 빈 쪽. 3쪽 차례·39쪽 동참자·40쪽 정보는
  쪽 번호가 없고 앞뒤 번호 사이가 아니라 이름 없는 쪽, 5·13쪽(그림 위 글 쪽)은 번호 사이라 5쪽·13쪽.
- 글자층이 깨져 있음: 번역 줄 글꼴 '함초롬바탕'(Custom 인코딩 쪽)의 한글이 엉뚱한 한자·기호로 나옴. 글자 모양 번호(gid)가
  한글 차례 그대로라 gid 39279 = '가' 부터 차례로 되살림(HG0). 같은 이름의 다른 글꼴(Identity-H)에 든 기호
  ①~㉔·➀~➇·☞·【】·– 는 제 글자. 한컴바탕 기호(gid → 글자, GIDMAP): 정신·물질의 '·', 훌륭합니다! 의 '!', 공덕 회향 소리 줄
  '–', 반 떼：의 전각 쌍점(폭 12pt — 화면에서는 ' : ') — 모두 쪽 그림으로 확인. 40쪽 항목 앞 점 '〮'(U+302E, 폭 0)은 줄 첫머리 '·'.
  34쪽 '팔계' 뒤에 보이지 않는 '`' 가 글자층에 있음 — 인쇄되지 않은 글자라 뺌(DROP).
- 낱말 사이 빈칸이 글자로 없음 → 글자 사이가 글자 크기의 0.18배 넘게 벌어지면 빈칸(낱말 안 0.04배 아래, 빈칸 0.3배 위).
- 굵게: 덧그린 테두리(texttrace type 1) 또는 Bold 글꼴인 글자 → **…**. 굵은 글자 사이의 숫자·문장부호도 굵게에 넣음(한 줄 안).
  옥션고딕M(Medium)의 이름표 '반 떼'·'후배'·'선배'는 굵게로 넣지 않음(지침: Medium 은 뺌). 제목 줄(##)은 굵게 없이.
- 문단 사이: 줄 사이가 넓게 벌어진 곳(산문 30pt·독송 36pt 넘게)은 새 문단.
- 묶음: 로마자 줄(R, Times) / 소리 줄(S, 파란 이순신돋움체) / 번역 줄(T, 함초롬바탕) 이 한 문단, 줄은 인쇄본 줄 그대로.
  번역 줄 다음에 로마자·소리 줄이 오면 새 문단 — 다만 번호 게송('1. jayanto…')·번호 계('➆ nacca…')·말하는 이('반 떼 :'
  '후배 :')로 시작한 묶음에 들여 쓴 로마자 줄이 이어지면 같은 문단(MARK). 오계·팔계 상자는 앞뒤 줄과 같은 문단. 번역 줄이 오른쪽 끝까지 차면(x1 ≥ 518) 다음 번역 줄을 이어 붙임
  (28·29쪽 숙고 풀이, 38쪽). 그림 위 산문(5·13쪽 이순신돋움체 13pt)도 끝까지 찬 줄은 이어 붙임 — 이을 때 빈칸 없이
  붙이는 곳(한글 파일이 낱말 가운데에서 줄을 바꾼 곳)은 NOSPACE 에 하나씩 정함.
- 들여 쓴 묶음(첫 줄이 105pt 넘게 들어감 — 십이연기 게송·삼귀의 독송·'Okāsa, dvārattayena…')은 '++ ',
  가운데 맞춘 묶음(줄마다 왼쪽 자리가 다르고 가운데가 같음 — 6쪽 namo tassa·39쪽)은 ':: '.
- 제목: 옥션고딕 18pt → '## ', 제목 아래 '(…)' 원어 줄 → ':: ', 번호 절 제목('1. 축원(아시사, āsīsa)'·'1. 가사(옷)에 대한
  숙고' 등 옥션고딕 글자가 든 '1.' 줄) → '## '(읽기 목차 아랫단계). 제목 위 꼬리표(13쪽 '빳타나', 15·18쪽 경전 출처) → ':: **…**'.
- 14쪽 24가지 조건은 세 칸 표 — 칸마다 (번호 로마자 / 소리 / 번역) 한 문단씩, 번호 차례대로.
- 30·33·34쪽 오계·팔계 상자(흰 글자 이름표 + ☞)는 왼쪽 칸(오계) 다음 오른쪽 칸(팔계) 차례로 줄을 놓음.
- 39쪽 동참자 상자(이름 줄)·법보시 찬탄 게송은 가운데 맞춤, '담마빠다(354)'는 오른쪽(>>).
- 5·13쪽 글 뒤 부처님 그림(바탕 그림)은 넣지 않음. 장 이름은 인쇄된 차례 그대로, 13쪽은 제목 위 꼬리표와 함께
  '빳타나 : 24가지 조건(…)'(앱이 장 첫머리의 꼬리표+제목을 숨김). 39쪽은 '법보시 동참자 / 법보시 찬탄 게송', 40쪽 '판권지'.
"""
import sys, os, re, json, collections
import fitz

PDF = sys.argv[1]
DEBUG = '--debug' in sys.argv
VERIFY = '--verify' in sys.argv
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ID, ED = 'DL-0077', '초판'
D = fitz.open(PDF)

PAGES = [3] + list(range(5, 42))
NONAME = {3, 39, 40, 41}
def label(pn): return '' if pn in NONAME else f'{pn}쪽'

HG0 = 39279                                  # 함초롬바탕(Custom) 한글 첫 글자 '가'의 gid
GIDMAP = {('한컴바탕', 57250): '–', ('한컴바탕', 57267): '·', ('한컴바탕', 59024): '!', ('한컴바탕', 60310): '⊛',
          ('함초롬바탕', 57179): ':'}
DROP = {(34, '`')}
NOSPACE = {(5, '기억하', '여'), (5, '중야', '(저'), (5, '누진통', '을'), (5, '첫 번', '째'),
           (13, '담마상가', '니'), (13, '『빳타나』', '를'), (13, '일체', '지를'), (13, '내려', '오실'), (13, '사무애', '해와'),
           (29, '위해서', '도')}
CHAPTERS = [(3, '차례'), (5, '한없는 삶(aneka jāti pāḷi)'), (7, '십이연기(paṭicca samuppāda)'),
            (13, '빳타나 : 24가지 조건(catuvīsati paccayā)'), (15, '아침경(pubbaṇha sutta)'), (18, '자애경(mettā sutta)'),
            (22, '사무량심(catubrahma vihāra)'), (26, '축원 및 발원(āsīsa-patthanā)'),
            (28, '네가지 필수품에 대한 숙고(THE FOUR REQUISITES)'), (30, '삼귀의와 팔계[오계]'),
            (35, '공덕 회향(punnānumodanā)'), (37, '공덕나눔과 용서구함'), (39, '법보시 동참자 / 법보시 찬탄 게송'), (40, '판권지'),
            (41, '뒤표지')]
LOG = []
# 교정 (운영자 요청, 2026-12-20) — 인쇄본 오자: (PDF 쪽, 인쇄본, 고친 글)
FIXES = [(13, '토대가 되며, ③', '토대가 되며, ③'), (13, '생기고, 사무애해와', '생기고, ②사무애해와'),
         (37, '저게 나누어', '저에게 나누어'),
         (40, 'https://cafe.naver.mangalavihara', 'https://cafe.naver.com/mangalavihara')]
FIXES = [f for f in FIXES if f[1] != f[2]]
MARK = re.compile(r'(\d+\.|[➀-➇]|반 떼|수계자|후배|선배)')


def fname(f):
    try: f = f.encode('latin1').decode('cp949')
    except Exception: pass
    return f.replace('-WinCharSetFFFF-H2', '').replace('-WinCharSetFFFF-H', '')


def dec(o, gid, font):
    if font.startswith('함초롬바탕') and HG0 <= gid < HG0 + 11172: return chr(0xAC00 + gid - HG0)
    if (font, gid) in GIDMAP: return GIDMAP[(font, gid)]
    if o == 0xFFFD: raise SystemExit(f'모르는 글자 {font} gid {gid}')
    return chr(o)


def hexcol(c): return ''.join('%02x' % int(round(v * 255)) for v in c)


# ───────────────────────── 1. 글자·줄 ─────────────────────────
def chars(pn):
    fill, stroke = [], set()
    for sp in D[pn - 1].get_texttrace():
        fn = fname(sp['font'])
        for c in sp['chars']:
            ch = dec(c[0], c[1], fn)
            if sp['type'] == 1: stroke.add((ch, round(c[2][0]), round(c[2][1]))); continue
            if (pn, ch) in DROP or not ch.strip(): continue
            fill.append(dict(c=ch, ox=c[2][0], y=c[2][1], x0=c[3][0], x1=c[3][2], size=sp['size'], font=fn,
                             col=hexcol(sp['color'])))
    for c in fill:
        c['bold'] = (c['c'], round(c['ox']), round(c['y'])) in stroke or 'Bold' in c['font']
    return fill


def lines_of(cs, tol=4):
    cs = sorted(cs, key=lambda c: c['y']); L = []
    for c in cs:
        if L and abs(c['y'] - L[-1]['y0']) <= tol: L[-1]['cs'].append(c)
        else: L.append(dict(y0=c['y'], cs=[c]))
    for l in L:
        l['cs'].sort(key=lambda c: c['x0'])
        if l['cs'][0]['c'] == '〮':                          # 40쪽 항목 점은 폭이 0이라 자리가 어긋남 → 줄 첫머리
            pass
        dots = [c for c in l['cs'] if c['c'] == '〮']
        if dots:
            l['cs'] = [c for c in l['cs'] if c['c'] != '〮']
            d = dict(dots[0]); d['c'] = '·'; d['x0'] = l['cs'][0]['x0'] - 14; d['x1'] = d['x0'] + 4
            l['cs'].insert(0, d)
        l['y'] = sum(c['y'] for c in l['cs']) / len(l['cs'])
        l['x0'] = l['cs'][0]['x0']; l['x1'] = l['cs'][-1]['x1']
    return L


def segs(cs, th=0.18):
    """글자 목록 → [(글자, 굵게)] (빈칸은 (' ', None))"""
    out = []; prev = None
    for c in cs:
        wide = c['c'] == ':' and c['x1'] - c['x0'] > 8          # 전각 쌍점(반 떼：) → ' : '
        if prev is not None and (wide or (c['x0'] - prev['x1']) / max(c['size'], prev['size']) > th):
            if not out or out[-1][0] != ' ': out.append((' ', None))
        out.append((c['c'], c['bold']))
        if wide: out.append((' ', None)); prev = dict(c, x1=c['x1'] + 99); continue
        prev = c
    while out and out[-1][0] == ' ': out.pop()
    return out


def txt(sg): return ''.join(ch for ch, _ in sg)


def snd(t): return '@@' + t + '@@' if t.strip() else t     # 소리 줄(파란 글자) → @@…@@, 화면에서 다른 색 (텍스트 JSON pron_color, 운영자 요청 2026-12-20)


def kind(l, pn):
    cnt = collections.Counter()
    for c in l['cs']: cnt[c['font'].split(',')[0]] += 1
    f = cnt.most_common(1)[0][0]; t = txt(segs(l['cs']))
    fonts = set(c['font'] for c in l['cs'])
    if f.startswith('한컴솔잎') or '⊛' in t: return 'HDR'
    if any(c['col'] == 'ffffff' for c in l['cs']): return 'LAB'
    if f.startswith('옥션고딕') and max(c['size'] for c in l['cs']) >= 17.5: return 'HEAD'
    if re.match(r'\d\.\s*\S', t) and any(x.startswith('옥션고딕') for x in fonts): return 'SEC'
    if f.startswith('굴림'): return 'TAG'
    if f.startswith('경기천년'): return 'NOTE'
    if f.startswith('CalibriLight') or (pn == 3 and f.startswith('이순신')): return 'TOCL'
    if f.startswith('함초롬바탕'): return 'T'
    if f.startswith('이순신'):
        return 'S' if l['cs'][0]['col'].startswith('3') or any(c['col'] == '315f97' for c in l['cs']) else 'P'
    if f.startswith('Times') and t.startswith('(') and t.endswith(')') and l['cs'][0]['size'] >= 12.9: return 'SUBT'
    if f.startswith(('Times', 'Helvetica')): return 'R'
    return '?' + f


# ───────────────────────── 2. 굵게 표시 ─────────────────────────
LETTER = re.compile(r'[가-힣A-Za-zÀ-ɏḀ-ỿ]')


def markup(sg, bold=True):
    if not bold: return txt(sg)
    s = [ch for ch, _ in sg]; b = [bool(x) for _, x in sg]
    idx = [i for i, ch in enumerate(s) if b[i] and ch not in ' \n']
    if not idx: return ''.join(s)
    runs = []; st = en = idx[0]
    for i in idx[1:]:
        between = s[en + 1:i]
        if '\n' not in between and not any(LETTER.match(x) for x in between): en = i
        else: runs.append((st, en)); st = en = i
    runs.append((st, en))
    out = ''; last = 0
    for st, en in runs:
        out += ''.join(s[last:st]) + '**' + ''.join(s[st:en + 1]) + '**'; last = en + 1
    return out + ''.join(s[last:])


# ───────────────────────── 3. 쪽마다 문단 ─────────────────────────
def cols_split(cs, starts):
    cols = [[] for _ in starts]
    for c in cs:
        k = max([i for i, s in enumerate(starts) if c['x0'] >= s - 3] or [0]); cols[k].append(c)
    return cols


def page14(L):
    """24가지 조건 세 칸: 칸마다 (번호 로마자 / 소리 / 번역) 한 문단"""
    out = []; body = [l for l in L if kind(l, 14) in ('R', 'S', 'T')]
    for i in range(0, len(body), 3):
        r, s, t = body[i:i + 3]
        starts = [c['x0'] for c in r['cs'] if '①' <= c['c'] <= '⑳' or '㉑' <= c['c'] <= '㉔']
        for a, b, c in zip(cols_split(r['cs'], starts), cols_split(s['cs'], starts), cols_split(t['cs'], starts)):
            out.append('\n'.join([txt(segs(a)), snd(txt(segs(b))), txt(segs(c))]))
    return out


def box_rows(L, pn):
    """오계·팔계 상자 줄: 이름표 줄과 그 위아래(로마자·소리·번역) 줄을 칸으로 나눠 [칸1 줄들, 칸2 줄들] 로 바꿈"""
    res = []; used = set()
    for i, l in enumerate(L):
        labs = [c for c in l['cs'] if c['col'] == 'ffffff']
        if not labs or i in used: continue
        names = re.findall(r'오계 마침|오계|팔계', txt(segs(labs)))
        if names == ['오계 마침']: continue
        x2 = [c for c in labs if c['c'] == '팔'][0]['x0']
        grp = [j for j in range(max(0, i - 1), min(len(L), i + 4)) if -12 <= L[j]['y'] - l['y'] < 52 and j not in used]
        allc = [c for j in grp for c in L[j]['cs']]
        num = [c for c in allc if '➀' <= c['c'] <= '➇']
        allc = [c for c in allc if c not in num]
        left = [c for c in allc if c['x0'] < x2 - 3]; right = [c for c in allc if c['x0'] >= x2 - 3]
        cells = []
        for part in (left, right):
            ls = []
            for c in sorted(part, key=lambda c: c['y']):
                if ls and c['y'] - ls[-1][0] <= 10: ls[-1][1].append(c)
                else: ls.append([c['y'], [c]])
            cells.append([sorted(x[1], key=lambda c: c['x0']) for x in ls])
        res.append((grp, num, cells)); used.update(grp)
    return res


def build_page(pn):
    L = [l for l in lines_of(chars(pn))]
    L = [l for l in L if kind(l, pn) != 'HDR']
    if pn == 14:
        heads = [l for l in L if kind(l, pn) in ('HEAD', 'SUBT')]
        return [('## ' if kind(l, pn) == 'HEAD' else '') + txt(segs(l['cs'])) for l in heads] + page14(L)
    if pn == 3: return page3(L)
    if pn == 39: return page39(L)
    if pn == 40: return page40(L)
    if pn == 41: return page41(L)
    # 상자 줄을 하나의 '줄 묶음' 항목으로 바꿈
    items = []; boxes = box_rows(L, pn) if pn in (30, 33, 34) else []
    skip = set(); boxat = {}
    for grp, num, cells in boxes:
        skip.update(grp); boxat[min(grp)] = (num, cells)
    for i, l in enumerate(L):
        if i in boxat:
            num, cells = boxat[i]
            lines = []; kinds = []
            for k, cell in enumerate(cells):
                for j, cs in enumerate(cell):
                    sg = segs(cs)
                    if k == 0 and j == 0 and num: sg = [(num[0]['c'], False), (' ', None)] + sg
                    lines.append(sg); kinds.append(kind(dict(cs=cs), pn))
            grp = [g for g, _, _ in boxes if min(g) == i][0]
            items.append(dict(k='BOX', lines=lines, kinds=kinds, x0=min(L[g]['x0'] for g in grp), x1=0, ytop=min(L[g]['y'] for g in grp),
                              y=max(L[g]['y'] for g in grp)))
            continue
        if i in skip: continue
        items.append(dict(k=kind(l, pn), sg=segs(l['cs']), x0=l['x0'], x1=l['x1'], y=l['y'], cs=l['cs']))
    paras = []; cur = None
    def flush():
        nonlocal cur
        if cur: paras.append(cur)
        cur = None
    for it in items:
        k = it['k']
        if k in ('HEAD', 'SEC'):
            flush(); paras.append(dict(t='## ' + txt(it['sg']))); continue
        if k == 'SUBT': flush(); paras.append(dict(t=txt(it['sg']))); continue     # 제목 아래 원어 줄 — 제목처럼 왼쪽 (운영자 요청 2026-12-20)
        if k == 'TAG': flush(); paras.append(dict(t=markup(it['sg']))); continue    # 제목 위 꼬리표 — 왼쪽 (운영자 요청 2026-12-20)
        if k == 'NOTE': flush(); paras.append(dict(t=txt(it['sg']))); continue
        if k == 'LAB': flush(); paras.append(dict(t=markup(it['sg']))); continue
        if k == 'P':
            if cur and cur['k'] == 'P' and cur['full'] and it['y'] - cur['y'] < 30:
                a, b = txt(cur['sg']), txt(it['sg'])
                ns = any(pn == p and a.endswith(x) and b.startswith(y) for p, x, y in NOSPACE)
                LOG.append(f'{pn}\t산문 잇기\t{"붙임" if ns else "빈칸"}\t…{a[-10:]} | {b[:10]}…')
                cur['sg'] += ([] if ns else [(' ', None)]) + it['sg']
            else:
                flush(); cur = dict(k='P', sg=list(it['sg']))
            cur['full'] = it['x1'] >= 500; cur['y'] = it['y']
            continue
        if k in ('R', 'S', 'T', 'BOX'):
            new = cur is None or cur['k'] != 'C' or (k in ('R', 'S') and cur['last'] == 'T') or it.get('ytop', it['y']) - cur['y'] > 36
            if new and cur and cur['k'] == 'C' and k == 'R' and cur['last'] == 'T' and it['y'] - cur['y'] <= 36 \
                    and it['x0'] > cur['xs'][0] + 10 and MARK.match(txt(cur['lines'][0])) and not MARK.match(txt(it['sg'])):
                new = False                                    # 번호 게송·말하는 이(반 떼·후배…)의 이어지는 줄
                LOG.append(f'{pn}\t묶음 이어감\t\t{txt(cur["lines"][0])[:20]} … {txt(it["sg"])[:20]}')
            if new:
                flush(); cur = dict(k='C', lines=[], xs=[], last=None, full=False, kinds=[])
            if k == 'BOX':
                cur['lines'] += it['lines']; cur['xs'] += [it['x0']] * len(it['lines'])
                cur['kinds'] += it['kinds']
            elif k == 'T' and cur['last'] == 'T' and cur['full']:
                a, b = txt(cur['lines'][-1]), txt(it['sg'])
                ns = any(pn == p and a.endswith(x) and b.startswith(y) for p, x, y in NOSPACE)
                LOG.append(f'{pn}\t번역 줄 잇기\t{"붙임" if ns else "빈칸"}\t…{a[-10:]} | {b[:10]}…')
                cur['lines'][-1] = cur['lines'][-1] + ([] if ns else [(' ', None)]) + it['sg']
            else:
                cur['lines'].append(it['sg']); cur['xs'].append(it['x0']); cur['kinds'].append(k)
                cur.setdefault('cs', []).append(it.get('cs'))
            cur['last'] = k
            cur['full'] = k == 'T' and it['x1'] >= 518; cur['y'] = it['y']
            continue
        raise SystemExit(f'{pn}쪽 모르는 줄 {k}: {txt(it["sg"])}')
    flush()
    out = []
    for p in paras:
        if 't' in p: out.append(p['t']); continue
        if p['k'] == 'P':
            out.append(markup(p['sg'])); continue
        body = '\n'.join(snd(markup(sg)) if kd == 'S' else markup(sg) for sg, kd in zip(p['lines'], p['kinds']))
        xs = p['xs']; pre = ''
        if len(xs) > 1 and max(xs) - min(xs) > 3 and min(xs) > 120: pre = ':: '
        elif xs[0] >= 105 and not MARK.match(body): pre = '++ '
        elif xs[0] >= 81 and not MARK.match(body): pre = '|| '      # 쪽을 넘어 이어지는 번호 게송·번호 계의 다음 줄들 — 번호 뒤 자리만큼 들여 씀 (운영자 요청 2026-12-20)
        out.append(pre + body)
    return out


def page3(L):
    """차례: %% 차례 문단 (예불·수계 묶음 = 굵게, 항목 = '- ', 넓은 간격 = '~')"""
    out = []; toc = []; prev_y = None
    for l in L:
        k = kind(l, 3); sg = segs(l['cs'])
        if k == 'HEAD': out.append('## ' + txt(sg)); continue
        t = markup(sg)
        m = re.match(r'(.*?)\s*·{3,}\s*(\d+)$', t)
        if prev_y is not None and l['y'] - prev_y > 35: toc.append('~')
        lead = '- ' if l['x0'] > 120 else ''
        toc.append(lead + (f'{m.group(1)} | {m.group(2)}' if m else t))
        prev_y = l['y']
    out.append('%% ' + '\n'.join(toc))
    return out


def page39(L):
    out = []; names = []; grp = []
    def gflush():
        if grp: out.append(':: ' + '\n'.join(grp)); grp.clear()
    for l in L:
        k = kind(l, 39); t = txt(segs(l['cs']))
        if t.startswith('【'): gflush(); out.append('## ' + t); continue
        if t.startswith('(Sayadaw'): out.append(':: ' + t); continue
        if t.startswith('담마빠다'): out.append('>> ' + t); continue
        if l['y'] < 400: names.append(t); continue
        if names: out.append(':: ' + '\n'.join(names)); names = []
        if k == 'R' and grp and kindlast[0] == 'T': gflush()
        grp.append(t); kindlast[0] = k
    gflush()
    return out
kindlast = [None]


def page40(L):
    out = []; cur = None
    for l in L:
        sg = segs(l['cs']); t = txt(sg)
        if t.startswith('♠'):
            if cur: out.append(markup(cur)); cur = None
            out.append(markup(sg)); continue
        if l['x0'] > 200:                                    # 맨 아래 공동체 이름(가운데)
            if cur: out.append(markup(cur)); cur = None
            if out[-1].startswith(':: '): out[-1] += '\n' + markup(sg)
            else: out.append(':: ' + markup(sg))
            continue
        if t.startswith('·'):
            if cur: out.append(markup(cur))
            cur = list(sg); continue
        LOG.append(f'40\t항목 잇기\t빈칸\t…{txt(cur)[-10:]} | {t[:10]}…')
        cur += [(' ', None)] + sg
    if cur: out.append(markup(cur))
    return out


def page41(L):
    """뒤표지(흰 글자): 빠알리 게송 4줄 / 우리말 4줄 / 공동체 이름 — 가운데 맞춤, 모두 굵은 글자"""
    out = []; grp = []; prev = None
    for l in L:
        f = 'R' if l['cs'][0]['font'].startswith('Times') else 'K'
        if prev and (f != prev[0] or l['y'] - prev[1] > 60): out.append(':: ' + '\n'.join(grp)); grp = []
        grp.append(markup(segs(l['cs']))); prev = (f, l['y'])
    if grp: out.append(':: ' + '\n'.join(grp))
    return out


# ───────────────────────── 4. 목차·저장 ─────────────────────────
def build():
    pages = [(pn, label(pn), build_page(pn)) for pn in PAGES]
    for fp, old, new in FIXES:
        for pn, _, ps in pages:
            if pn != fp: continue
            hit = [k for k, x in enumerate(ps) if old in x]
            if len(hit) != 1 or ps[hit[0]].count(old) != 1: raise SystemExit(f'교정 자리 못 찾음: {fp}쪽 {old}')
            ps[hit[0]] = ps[hit[0]].replace(old, new)
    # '(3 번)'·'(절 1 번)' → '(3번)'·'(절 1번)' — 숫자와 '번' 사이 빈칸만 뺌 (운영자 요청, 2026-12-20; 6곳)
    pages = [(pn, lab, [re.sub(r'(\d) 번\)', r'\1번)', x) for x in ps]) for pn, lab, ps in pages]
    idx = {pn: i + 1 for i, (pn, _, _) in enumerate(pages)}
    toc = []
    chap = dict(CHAPTERS)
    for pn, lab, ps in pages:
        if pn in chap: toc.append({'title': chap[pn], 'page': idx[pn], 'sub': False, 'toc_title': '', 'at': ''})
        for p in ps:
            if p.startswith('## ') and (re.match(r'## \d\. ', p) or '찬탄 게송' in p):
                t = p[3:]
                toc.append({'title': t, 'page': idx[pn], 'sub': True, 'toc_title': '', 'at': t[:24]})
    body = '\n\n'.join(f'=== {lab} ===\n' + '\n\n'.join(ps) for _, lab, ps in pages)
    return pages, toc, body


def plain(s):
    s = re.sub(r'(?m)^=== .* ===$', '', s)
    s = re.sub(r'(?m)^(## |:: |\+\+ |>> |\|\| |%% |- |-- )', '', s)
    s = re.sub(r'(?m)^~$', '', s).replace('**', '').replace('@@', '').replace(' | ', '')
    return re.sub(r'\s', '', s)


def verify(pages):
    bad = 0
    for pn, lab, ps in pages:
        t = '\n'.join(ps)
        for fp, old, new in FIXES:
            if fp == pn: t = t.replace(new, old)     # 교정한 곳은 인쇄본 글로 되돌려 대조
        got = plain(t)
        want = ''.join(c['c'] for c in chars(pn) if not (c['font'].startswith('한컴솔잎') or c['c'] == '⊛'))
        want = re.sub(r'\s', '', want.replace('〮', '·'))
        if pn == 3: want = re.sub(r'·{3,}', '', want); got = re.sub(r'·{3,}', '', got)
        if sorted(got) != sorted(want):
            bad += 1
            g, w = collections.Counter(got), collections.Counter(want)
            print(f'  ✗ PDF {pn}쪽: 본문에만 {dict(g - w)} · PDF 에만 {dict(w - g)}')
    print('글자 대조:', '모두 같음' if not bad else f'{bad}쪽 다름', '(쪽마다 글자 모음 비교)')
    return bad


if __name__ == '__main__':
    pages, toc, body = build()
    out = {'book': ID, 'edition': ED, 'toc': toc, 'images': [], 'body': body, 'pron_color': True, 'hang': True}
    p = os.path.join(REPO, 'content/texts', ID + '.json')
    json.dump(out, open(p, 'w'), ensure_ascii=False, indent=1)
    print('쪽', len(pages), '목차', len(toc), '장', sum(not t['sub'] for t in toc), '글자', len(body))
    if DEBUG:
        od = os.path.join(REPO, 'tools/out/dl0077'); os.makedirs(od, exist_ok=True)
        open(os.path.join(od, 'joins.tsv'), 'w').write('\n'.join(LOG) + '\n')
        open(os.path.join(od, 'body.txt'), 'w').write(body)
    if VERIFY: sys.exit(1 if verify(pages) else 0)
