"""『위나야』(DL-0074, 빅쿠 알로까담미까 엮음, 메따승원 초판 2017-02-01 · 일부 수정) PDF → content/texts/DL-0074.json

쓰는 법 (2026-12-17):
  python3 tools/pdf2text_dl0074.py 위나야.pdf [--verify] [--debug]   # 본문 JSON + 그림 public/uploads/DL-0074-*.jpg
  python3 tools/split_chapters.py --write                            # 속표지·예경문·보시 공덕 발원(2쪽)·일러두기(1쪽) 장 나눔
  python3 tools/join_pagewords.py DL-0074 --write                    # 쪽 경계 낱말 5곳(tools/pageword_fixes.json)
  --verify: 쪽마다 표시·빈칸을 뺀 본문 글자 = PDF 글자인지(0 이어야 함), --debug: tools/out/dl0074/ 에 본문·줄 잇기 기록

PDF: 한글 2014 → GPL Ghostscript, 933쪽, 419×595pt. PDF 쪽 = 인쇄 쪽 + 8 (9쪽 = '- 1 -', 930쪽 = '- 922 -').
- 1쪽 앞표지는 넣지 않음. 2~8쪽(속표지·차례)은 쪽 번호가 없어 이름 없는 쪽, 장 표지 20쪽(21·60·292…)은 앞뒤 번호
  사이라 번호를 넣음(21쪽 = 13쪽). 931~933쪽(뒤 그림·법보시 하신 분·정보)은 이름 없는 쪽.
- 글자층: 본문 글꼴(Type3)은 낱말 사이 빈칸이 글자로 없음 → 글자 사이가 글자 크기의 0.16배(약 1.8pt) 넘게 벌어지면
  빈칸(벌어짐은 0.0~1.1pt / 2.4pt 넘게로 뚜렷이 나뉨). 여러 빈칸은 하나로.
- 기호 글꼴 Wingdings(한컴 기호) → ①~⑩ ❶~❿ ❖ ▪, 옛 빠알리 글꼴 Sangayana(VRI) → ā ī ū ṃ ṅ ṇ ṭ ḍ ḷ ñ ṁ “ ” Ā
  (같은 글꼴을 HaansoftBatang 으로 그린 929·930쪽 빠알리 줄도), HaansoftBatang 의 U+F000(글꼴에 없는 자리)은
  쪽 그림을 보고 정한 글자(FIX_F000 — ㉑~㊳·⓫~⓴·『』·”). 모두 쪽 그림의 글자 모양으로 확인.
- 굵게: 굵은 글꼴 GungsuhChe(인쇄본에서 굵은 글자)·제목 글꼴 YetR-HM → **…** (## 제목 줄에서는 빼고, 굵은 글 사이의
  문장부호·동그라미 숫자는 굵게에 넣음). 밑줄(검은 0.48pt 가는 줄, 글자 바로 아래) → __…__(굵게 안쪽).
  2쪽 손글씨 글꼴(MonotypeCorsiva) → °°…°°.
- 제목(## ): YetR-HM 으로 시작하는 줄, '(164) 세키야 …' 처럼 번호 뒤가 YetR 인 줄, 남색 Gulim 줄('질문 N.' — 여러 줄이면
  이어서, '… 품'), 색 있는 굵은 '빠찟띠야 N.' 줄. 제목이 아닌 것: 상자 안 줄(장 첫머리 차례 상자), '교수사 : …' 말하는 이,
  '(… 참조)' 알림, 제목 글꼴로 시작해 본문이 이어지는 줄('상가디세사 8. 악의․성냄 1 악의와 …' — 굵은 문단).
  절 제목(16pt) 아래 가운데 원어 줄 → :: .
- 줄 잇기: 앞 줄이 오른쪽 끝까지 찼거나(왼쪽 맞춤 문단은 다음 줄 첫 낱말이 앞 줄 남은 자리에 들어가지 않으면 찬 것)
  → 같은 문단. 한국어가 낱말 가운데에서도 갈리고 줄 끝 빈칸이 글자로 없어서, 빈칸은 ① 책 안 쓰임(붙인 꼴·띄운 꼴 수)
  ② 형태소(kiwi — 뒷말이 조사·어미·접미사면 붙임, '-어 지다/하다' 붙임, 앞말이 조사·어미로 끝나면 띄움)
  ③ 뒷말 첫 두 글자가 책에서 낱말 첫머리에 오는 비율 ④ 앞 조각이 한 글자면 붙임 — 차례로 정함(JLOG). 애매한 508곳은
  읽어 보고 JOIN_FIX·SPACE_FIX 에 정함. 번호·기호로 시작하는 줄·줄 사이가 벌어진 곳은 새 문단, 덜 찬 줄 다음은 같은
  문단 안 줄 바꿈(독송 로마자 줄·한글 소리 줄·번역 줄은 인쇄본 줄대로 — 로마자만 있는 줄 ↔ 한글 줄, 한글 소리 줄(GulimChe)
  ↔ 다른 글꼴 줄은 잇지 않음). 한 문단 안에 늘어놓은 목록(…자, ⑪…)이 줄 첫머리 번호로 이어지면 같은 문단.
- 두 칸·세 칸 목록과 묻고 답하는 줄(COLS)은 칸마다·묶음마다 위에서 아래로.
- 사진(PDF 안 그림 조각을 합친 자리)은 그 자리를 그려 public/uploads/DL-0074-pNNN-K.jpg(쪽 번호는 인쇄 쪽). 사진 위에
  인쇄된 글(장면 설명)은 그림 설명으로, 장 표지 사진 위 목록은 그림에만(설명 #사진). 장 표지의 작은 붓 그림은 꾸밈이라 뺌.
  선으로 그린 도표 2곳(365·645쪽)은 그림으로(645쪽 종파 도표는 say 로 소리 글), 표 2곳(3·546쪽)은 | 표로.
- 인쇄된 차례(3~8쪽)의 쪽 번호는 인쇄된 그대로 — 제6장부터는 실제 쪽보다 1 작음(읽기 목차 toc 는 실제 쪽).
"""
import sys, os, re, json, collections
import fitz

PDF = sys.argv[1]
DEBUG = '--debug' in sys.argv
OUT = 'content/texts/DL-0074.json'
UP = 'public/uploads'
ID = 'DL-0074'
OFF = 8
D = fitz.open(PDF)

WING = {'\x04': '①', '‚': '②', 'ƒ': '③', '„': '④', '…': '⑤', '†': '⑥', '‡': '⑦', 'ˆ': '⑧', '‰': '⑨', 'Š': '⑩',
        'Œ': '❶', '\r': '❷', 'Ž': '❸', '\x10': '❹', '\x11': '❺', '‘': '❻', '’': '❼', '“': '❽', '”': '❾', '•': '❿',
        'v': '❖', '§': '▪', ' ': ' ', '\x14': '❺'}
SANG = {'à': 'ā', 'ã': 'ī', 'å': 'ū', 'ü': 'ṃ', 'ï': 'ṅ', 'õ': 'ṇ', 'ñ': 'ṭ', 'ó': 'ḍ', 'ë': 'ḷ', '¤': 'ñ', '§': 'ṁ',
        'ß': '“', 'û': '”', 'â': 'Ā'}
SANGSET = set('àãåüïõóë¤§ßûâ')
# U+F000 (HaansoftBatang 글꼴에 없는 자리) — 쪽마다 쪽 그림을 보고 정한 글자, 쪽 안 차례대로
def _circ(a, b): return ''.join(chr(0x32B1 + i - 36) if i >= 36 else chr(0x3251 + i - 21) if i >= 21 else chr(0x2460 + i - 1)
                               for i in range(a, b + 1))
NEG = ''.join(chr(0x24EB + i) for i in range(10))          # ⓫~⓴
FIX_F000 = {63: '㉑', 70: '”', 558: '”', 810: '”', 312: _circ(21, 32), 454: _circ(21, 32), 589: _circ(21, 32),
            340: '㉑' + NEG + '㉑', 596: NEG + '㉑', 453: _circ(21, 25), 501: _circ(21, 26), 529: _circ(21, 26),
            603: '⓫', 610: _circ(16, 20), 669: '『』' * 6, 670: '『』' * 4, 671: '』', 900: _circ(16, 26), 901: _circ(27, 38)}


FIG_X0 = {631: 213}
# 인쇄본에서 줄마다 따로인 목록인데 줄이 오른쪽 끝 가까이까지 찬 곳 — 그 줄 앞에서 줄 바꿈 (쪽 그림을 보고 정함, 2026-12-20)
BREAKS = {9: ('The Buddhist Monastic', 'The Manual of', 'A Bhikkhu’s', '전 재 성', '대림스님', '각묵스님')}


def fk(f):
    if f.startswith('Type3'): return 'T3'
    return f.split('-')[0].split(',')[0].replace(' ', '')


# ───────────────────────── 1. 글자·그림·줄 ─────────────────────────
class Page:
    pass


def load(pn):
    p = D[pn - 1]; pg = Page(); pg.pn = pn; pg.w = p.rect.width; pg.h = p.rect.height
    chars = []; nf = 0
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                f = fk(s['font']); t = ''.join(c['c'] for c in s['chars'])
                sang = f == 'SangayanaRegular' or (f == 'HaansoftBatang' and (any(c in SANGSET for c in t) or 'ñh' in t))   # 'niññhito' (ṭṭh) — DL-0076 에서 옮김(2026-12-20)
                for c in s['chars']:
                    ch = c['c']
                    if f.startswith('Wingdings'): ch = WING.get(ch, '�')
                    elif sang: ch = SANG.get(ch, ch)
                    if ch == '':
                        fx = FIX_F000.get(pn)
                        ch = fx[nf] if fx and nf < len(fx) else ''; nf += 1
                    x0, y0, x1, y1 = c['bbox']
                    chars.append(dict(c=ch, x0=x0, y0=y0, x1=x1, y1=y1, base=c['origin'][1], f=f, sz=round(s['size'], 1),
                                      col=s['color'], u=False))
    pg.chars = chars
    # 그림
    rs = [fitz.Rect(i['bbox']) for i in p.get_image_info()]
    rs = [r for r in rs if r.width * r.height > 300]
    figs = []
    for r in rs:
        r = fitz.Rect(r); merged = True
        while merged:
            merged = False
            for o in figs:
                if not (r.x0 > o.x1 + 4 or r.x1 < o.x0 - 4 or r.y0 > o.y1 + 4 or r.y1 < o.y0 - 4):
                    figs.remove(o); r = r | o; merged = True; break
        figs.append(r)
    pg.icons = [r for r in figs if 45 <= r.width <= 62 and 45 <= r.height <= 62]
    pg.bg = [r for r in figs if r.width * r.height > 0.8 * pg.w * pg.h]
    pg.figs = sorted([r for r in figs if r not in pg.icons and r not in pg.bg and r.width > 70], key=lambda r: r.y0)
    if pn in FIG_X0:                       # 그림 자리 왼쪽이 투명해 본문 글이 그 자리에 있음 — 보이는 사진만
        pg.figs = [fitz.Rect(max(r.x0, FIG_X0[pn]), r.y0, r.x1, r.y1) for r in pg.figs]
    # 선: 밑줄(가는 검은 줄), 상자(굵은 색 줄)
    hl = []; vl = []
    for g in p.get_drawings():
        for it in g['items']:
            if it[0] != 'l': continue
            a, b = it[1], it[2]; w = g.get('width') or 0
            if abs(a.y - b.y) < 0.6 and abs(a.x - b.x) > 3: hl.append((min(a.x, b.x), max(a.x, b.x), a.y, w, g.get('color')))
            elif abs(a.x - b.x) < 0.6 and abs(a.y - b.y) > 3: vl.append((a.x, min(a.y, b.y), max(a.y, b.y), w, g.get('color')))
    pg.hl = hl; pg.vl = vl
    for x0, x1, y, w, col in hl:
        if w and w < 0.7 and col and max(col) < 0.2 and x1 - x0 < 330:
            for c in chars:
                if c['c'].strip() and y - 3.8 <= c['base'] <= y + 0.3 and x0 - 1 <= (c['x0'] + c['x1']) / 2 <= x1 + 1:
                    c['u'] = True
    # 상자: 굵은 가로줄 둘 + 세로줄
    th = sorted({(round(x0), round(x1), round(y, 1)) for x0, x1, y, w, col in hl if w and w > 1})
    boxes = []
    bykey = collections.defaultdict(list)
    for x0, x1, y in th: bykey[(x0, x1)].append(y)
    for (x0, x1), ys in bykey.items():
        ys = sorted(set(ys))
        for i in range(0, len(ys) - 1, 2): boxes.append(fitz.Rect(x0, ys[i], x1, ys[i + 1]))
    pg.boxes = boxes
    return pg


def inr(c, r, m=0):
    cx = (c['x0'] + c['x1']) / 2; cy = (c['y0'] + c['y1']) / 2
    return r.x0 - m <= cx <= r.x1 + m and r.y0 - m <= cy <= r.y1 + m


def page_lines(pg, drop_figs=True, extra_drop=(), only=None):
    cs = []
    for c in pg.chars:
        if only is not None:
            if not inr(c, only) or c['col'] == 0xffffff: continue
            cs.append(c); continue
        if c['col'] == 0xffffff: continue
        if drop_figs and any(inr(c, r) for r in pg.figs): continue
        if any(inr(c, r) for r in extra_drop): continue
        if c['base'] < 33 and pg.pn > 8: continue                       # 쪽 머리글 (본문은 52pt 아래부터)
        cs.append(c)
    keep = []; grid = collections.defaultdict(list)
    for c in sorted(cs, key=lambda c: (c['col'] in (0x999999,), c['base'], c['x0'])):
        if c['c'].strip():
            gx, gy = int(c['x0'] // 4), int(c['base'] // 4)
            tol = 2 if only is None else 3.5
            if any(k['c'] == c['c'] and abs(k['x0'] - c['x0']) < tol and abs(k['base'] - c['base']) < tol
                   for dx in (-1, 0, 1) for dy in (-1, 0, 1) for k in grid[(gx + dx, gy + dy)]): continue
            grid[(gx, gy)].append(c)
        keep.append(c)
    keep.sort(key=lambda c: (c['base'], c['x0']))
    lines = []
    for c in keep:
        if lines and abs(lines[-1][-1]['base'] - c['base']) < 3.2 and abs(lines[-1][0]['base'] - c['base']) < 3.2:
            lines[-1].append(c)
        else: lines.append([c])
    out = []
    for cs in lines:
        cs.sort(key=lambda c: c['x0'])
        l = mkline(cs, pg)
        if l is None: continue
        if l['y0'] > 548 and re.fullmatch(r'- ?\d+ ?-', l['plain']): continue
        out.append(l)
    return out


def mkline(cs, pg):
    vis = [c for c in cs if c['c'].strip()]
    if not vis: return None
    toks = []; prev = None
    for c in cs:
        if c['c'] in (' ', '　', '\xa0'):
            if toks and toks[-1] != ' ': toks.append(' ')
            prev = c; continue
        if prev is not None and prev['c'] not in (' ', '　', '\xa0'):
            gap = c['x0'] - prev['x1']
            if gap > 0.16 * max(c['sz'], 8) and toks and toks[-1] != ' ': toks.append(' ')
        toks.append(c); prev = c
    while toks and toks[-1] == ' ': toks.pop()
    while toks and toks[0] == ' ': toks.pop(0)
    plain = ''.join(' ' if t == ' ' else t['c'] for t in toks)
    sz = collections.Counter(c['sz'] for c in vis).most_common(1)[0][0]
    box = None
    for i, b in enumerate(pg.boxes):
        if b.x0 - 2 <= vis[0]['x0'] and vis[-1]['x1'] <= b.x1 + 2 and b.y0 - 2 <= vis[0]['y0'] and vis[0]['y1'] <= b.y1 + 2:
            box = i
    return dict(toks=toks, plain=plain, x0=vis[0]['x0'], x1=max(c['x1'] for c in vis), y0=min(c['y0'] for c in vis),
                y1=max(c['y1'] for c in vis), base=vis[0]['base'], f0=vis[0]['f'], col0=vis[0]['col'], sz=sz,
                maxsz=max(c['sz'] for c in vis), box=box, pn=pg.pn, cs=cs)


# 두 칸·세 칸으로 늘어놓은 목록·문답 — 칸마다 위에서 아래로 (쪽 그림을 보고 정함)
#   'col' : 칸 하나를 다 읽고 다음 칸 (①~⑯ 왼쪽, ⑰~㉜ 오른쪽)
#   'item': 묻는 말(왼쪽)·답(오른쪽) 묶음마다 왼쪽 다음 오른쪽 (줄 사이가 17pt 넘게 벌어지면 다음 묶음)
COLS = {86: ([180], 'col'), 295: ([215], 'col'), 312: ([210], 'col'), 454: ([210], 'col'), 501: ([200], 'col'),
        556: ([215], 'col'), 587: ([150, 248], 'col'), 589: ([210], 'col'), 649: ([200], 'col'), 650: ([200], 'col'),
        687: ([205, 233], 'col'), 688: ([198], 'col'), 721: ([238], 'col'), 890: ([220], 'col'),
        701: ([265], 'item'), 703: ([265], 'item'), 704: ([225, 265], 'item'), 707: ([262], 'item'), 708: ([222, 262], 'item')}


def split_row(l, cands, pg):
    vis = [c for c in l['cs'] if c['c'].strip()]
    cuts = []
    for a, b in zip(vis, vis[1:]):
        if b['x0'] - a['x1'] >= 9 and any(a['x1'] - 2 <= x <= b['x0'] + 4 for x in cands): cuts.append(b['x0'])
    if cuts:
        parts = []; cur = []; k = 0
        for c in l['cs']:
            if k < len(cuts) and c['x0'] >= cuts[k] - 0.1:
                if cur: parts.append(cur)
                cur = []; k += 1
            cur.append(c)
        if cur: parts.append(cur)
        res = [mkline(p, pg) for p in parts if any(c['c'].strip() for c in p)]
        for r in res: r['colpart'] = True
        return 'S', res
    if l['x1'] < min(cands) - 2: l['colpart'] = True; return 'L', [l]
    if l['x0'] >= min(cands) - 8: l['colpart'] = True; return 'R', [l]
    return 'X', [l]


def reorder_cols(pg, L):
    if pg.pn not in COLS: return L
    cands, mode = COLS[pg.pn][:2]
    GAP = COLS[pg.pn][2] if len(COLS[pg.pn]) > 2 else (32 if mode == 'item' else 19.5)
    ymin = COLS[pg.pn][3] if len(COLS[pg.pn]) > 3 else 0
    rows = [(l,) + (split_row(l, cands, pg) if l['base'] >= ymin else ('X', [l])) for l in L]
    out = []; i = 0
    while i < len(rows):
        l, kind, parts = rows[i]
        if kind not in ('S', 'R'):
            out.append(l); i += 1; continue
        # 묶음 시작: 바로 위 L 줄들(같은 칸 목록)도 넣음
        j = i
        while j < len(rows) and rows[j][1] in ('S', 'L', 'R') and (j == i or rows[j][0]['base'] - rows[j - 1][0]['base'] < GAP) \
                and (rows[i][0]['box'] is None or rows[j][0]['box'] == rows[i][0]['box']):
            j += 1
        k0 = i
        while k0 - 1 >= 0 and out and rows[k0 - 1][1] == 'L' and rows[k0][0]['base'] - rows[k0 - 1][0]['base'] < 19.5 \
                and not is_head(rows[k0 - 1][0]) and out[-1] is rows[k0 - 1][0]:
            out.pop(); k0 -= 1
        block = rows[k0:j]
        if not any(r[1] == 'S' for r in block):
            for r in block: r[0].pop('colpart', None); out.append(r[0])
            i = j; continue
        groups = [block] if mode == 'col' else []
        if mode == 'item':
            g = []
            for r in block:
                lead = r[2][0] if r[2] and r[2][0]['x0'] < min(cands) - 8 else None
                if g and ((lead is not None and re.match(r'[①-㉟]', lead['plain'])) or r[0]['base'] - g[-1][0]['base'] > 18.5):
                    groups.append(g); g = []
                g.append(r)
            if g: groups.append(g)
        bounds = sorted(cands)
        for g in groups:
            cols = collections.defaultdict(list)
            for r in g:
                for p in r[2]:
                    ci = sum(1 for x in bounds if p['x0'] >= x - 8)
                    cols[ci].append(p)
            for ci in sorted(cols):
                cols[ci][0]['newpara'] = True
                out.extend(cols[ci])
        i = j
    return out


def is_bold(c):
    return c['f'] in ('GungsuhChe', 'YetR') or c['f'] == 'Gungsuh'


def markup(l, head=False):
    """줄 → 글 (굵게 **, 밑줄 __ — 밑줄은 굵게 안쪽에)"""
    toks = l['toks']; n = len(toks)
    flags = []
    for t in toks:
        if t == ' ': flags.append((' ', False, False, False))
        else: flags.append((t['c'], (not head) and is_bold(t), t['u'], t['f'] == 'MonotypeCorsiva'))
    NEU = set(' ‘’“”\'",.?!:;…·․-()[]①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳')   # 굵은 글 사이의 문장부호·동그라미 숫자는 굵게에 넣음
    def mask(k):
        m = [False] * n; i = 0
        def nextv(j):
            while j < n and flags[j][0] in NEU and not flags[j][1 + k]: j += 1
            return j < n and flags[j][1 + k]
        while i < n:
            if flags[i][1 + k] or (k == 0 and i == 0 and re.match(r'[①-⑳]', flags[0][0]) and nextv(1)):
                j = i + 1 if not flags[i][1 + k] else i
                while j < n and (flags[j][1 + k] or (flags[j][0] in NEU and nextv(j))): j += 1
                seg = ''.join(f[0] for f in flags[i:j])
                if re.search(r'[0-9A-Za-z가-힣À-ɏḀ-ỿ]', seg):          # 동그라미 숫자만 굵은 글꼴인 곳은 굵게 하지 않음(보기에 같음)
                    for x in range(i, j): m[x] = True
                i = j
            else: i += 1
        return m
    B = mask(0); U = mask(1); I = mask(2)
    out = ''; st = []
    for i, f in enumerate(flags):
        want = [x for x, on in (('**', B[i]), ('__', U[i]), ('°°', I[i])) if on]
        k = 0
        while k < len(st) and k < len(want) and st[k] == want[k]: k += 1
        while len(st) > k: out += st.pop()
        for x in want[k:]: out += x; st.append(x)
        out += f[0]
    while st: out += st.pop()
    # 표시 안쪽 끝 빈칸은 밖으로
    out = re.sub(r'(\*\*|__|°°)( +)(\1)', r'\2', out)
    return out


# ───────────────────────── 2. 줄 잇기 (kiwi) ─────────────────────────
KIWI = None
CORPUS = None
JLOG = []
JOIN_FIX = {('계', '율도'), ('동', '물과의'), ('사', '선정을'), ('성기부', '분을'), ('독', '수리봉에서'), ('얼마', '간'), ('몸', '싸움은'), ('재', '수계'), ('정권', '시켜서는'), ('재주', '넘기'), ('아나', '함에게'), ('가사보', '관절차'), ('마하위방', '가'), ('아빠', '라셀리야'), ('대다', '수는'), ('하우스', '뵐은'), ('만달레', '이를'), ('티', '베트'), ('아마라', '푸라파를'), ('삼장법', '사는'), ('가', '산불교문화연구원'), ('포', '기라도'), ('우빠사마눗', '사띠'), ('아나타', '삔디까'), ('빨리성전', '협회에')}      # (앞 조각, 뒷조각) → 붙임 — 줄 잇기 목록을 읽어 보고 정한 것(2026-12-17)
SPACE_FIX = {('나이', '찬'), ('법과', '율로'), ('한', '발이라도'), ('공회당', '가는'), ('날', '삘린다왓차'), ('마하나마에게', '기'), ('시', '초반에는'), ('헌', '가죽'), ('다음', '문에'), ('후', '성안의'), ('년', '전인'), ('내의', '등')}     # (앞 조각, 뒷조각) → 띄움


def corpus():
    global CORPUS
    if CORPUS is None: CORPUS = '\n'.join(ALL_PLAIN)
    return CORPUS


def unmark(s): return s.replace('**', '').replace('__', '').replace('°°', '')


def morph_sep(pa, pb, fa, fb):
    """한국어 낱말이 줄 끝에서 갈린 곳 — 빈칸이 있었는지 형태소로 가림
    ① 뒷말이 조사·어미·접미사로 시작하면 붙임 ② '-어 지다/하다' 는 붙임 ③ 앞말이 조사·어미로 끝나면 띄움
    ④ 그 밖(이름+이름 등)은 책 안에서 뒷말 첫 두 글자가 낱말 첫머리에 오는 비율로"""
    global KIWI
    if KIWI is None:
        from kiwipiepy import Kiwi
        KIWI = Kiwi()
    tail = pa[-24:]; head = pb[:24]; bpos = len(tail)
    toks = KIWI.tokenize(tail + head)
    prev = nxt = None; inside = None
    for t in toks:
        if t.start < bpos < t.start + t.len: inside = t; break
        if t.start + t.len <= bpos: prev = t
        elif nxt is None and t.start >= bpos: nxt = t
    if inside is not None and not inside.tag.startswith('NN') and inside.tag not in ('SL', 'SH', 'UN', 'NR'):
        return '', 'in:' + inside.tag
    if inside is None and prev is not None and nxt is not None:
        pt, nt = prev.tag, nxt.tag
        if nt[0] in 'JE' or nt.startswith('XS') or nt == 'VCP': return '', pt + '+' + nt
        if pt.startswith('E') and prev.form in ('어', '아', '여', '해') and nxt.form in ('지', '하') and nt in ('VX', 'VV'):
            return '', pt + '+' + nt
        if pt[0] in 'JE': return ' ', pt + '+' + nt
        if pt.startswith('XP'): return '', pt
    C = corpus()
    jn = C.count(fa + fb); spn = C.count(fa + ' ' + fb)
    if jn != spn: return ('' if jn > spn else ' '), 'book1'
    if len(fb) == 1 and re.match(r'[가-힣][(,)·․]', pb): return '', 'tail1'     # '데와남삐야띳|사(Devanam…)'
    f2 = fb[:2]
    tot = len(re.findall(f2, C)); st = len(re.findall(r'(?<![가-힣])' + f2, C))
    if tot >= 3:
        r = st / tot
        if r >= 0.6: return ' ', 'start%.2f' % r
        if r <= 0.25: return '', 'start%.2f' % r
    return ('' if len(fa) == 1 else ' '), 'len'


def join(a, b):
    """문단 a 끝에 다음 줄 b 를 이음"""
    global KIWI
    b = b.lstrip()
    if not b: return a
    force = a.endswith(' ')
    a = a.rstrip(' ')
    pa = unmark(a); pb = unmark(b)
    # 로마자 낱말이 줄 끝 하이픈으로 나뉨
    if force: sep = ' '
    elif re.search(r'[A-Za-zÀ-ɏḀ-ỿ]-$', pa) and re.match(r'[a-zà-ɏḁ-ỿ]', pb):
        JLOG.append(('hyph', 0, 0, pa[-15:], pb[:15], '-'))
        sep = ''
    else:
        fa = re.search(r'[가-힣]+$', pa); fb = re.match(r'[가-힣]+', pb)
        if fa and fb and (fa.group(), fb.group()) in JOIN_FIX: sep = ''
        elif fa and fb and (fa.group(), fb.group()) in SPACE_FIX: sep = ' '
        elif re.search(r'[.?!,:;)\]』」’”]$', pa) and re.match(r'[가-힣A-Za-zÀ-ɏḀ-ỿ‘“(\[①-⑳❶-❿0-9『「]', pb): sep = ' '
        elif fa and fb:
            fa = fa.group(); fb = fb.group()
            C = corpus(); jn = len(re.findall(r'(?<![가-힣])' + fa + fb, C)) if False else C.count(fa + fb)
            spn = C.count(fa + ' ' + fb)
            if jn != spn and max(jn, spn) >= 2:
                sep = '' if jn > spn else ' '; JLOG.append(('book', jn, spn, pa[-15:], pb[:15], sep))
            else:
                sep, why = morph_sep(pa, pb, fa, fb)
                JLOG.append(('kiwi', why, 0, pa[-15:], pb[:15], sep))
        elif re.search(r'[A-Za-zÀ-ɏḀ-ỿ0-9]$', pa) and re.match(r'[A-Za-zÀ-ɏḀ-ỿ0-9(]', pb): sep = ' '
        elif re.search(r'[가-힣]$', pa) and re.match(r'[A-Za-zÀ-ɏḀ-ỿ(‘“]', pb): sep = ' '
        elif re.search(r'[A-Za-zÀ-ɏḀ-ỿ)]$', pa) and re.match(r'[가-힣]', pb):
            # '(Āsava)들이' 처럼 괄호 뒤 조사는 붙임, 낱말이면 띄움 — kiwi
            sep = ' ' if not re.match(r'(은|는|이|가|을|를|에|의|와|과|도|로|으로|에서|에게|라고|이라고|들|만|까지|부터|처럼|보다)(?![가-힣])', pb) else ''
            JLOG.append(('latko', 0, 0, pa[-15:], pb[:15], sep))
        else: sep = ''
    # 굵게·밑줄이 줄을 넘어 이어지면 표시를 합침
    if sep in ('', ' '):
        for mk in ('**', '__'):
            if a.endswith(mk) and b.startswith(mk) and not a.endswith(mk * 2):
                a = a[:-2]; b = b[2:]
    if sep == '-': return a + b
    return a + sep + b


# ───────────────────────── 3. 줄 → 문단 ─────────────────────────
MARK = re.compile(r'^(?:\*\*|__)*(?:(?:빠찟띠야|세키야|상가디세사|빠라지까|닛삭기야|아니야따|빠띠데사니야)\s*\d|[①-⑳㉑-㉟❶-❿▪❖•※◎●■□◆◇▶►→]|\d+(?:\.\d+)*[.)](?!\d)|\(\d+\)|예\)|질문 *\d|<)')
GS_NAME = re.compile(r'^(?:\*\*|__)*(?:빠찟띠야|세키야|상가디세사|빠라지까|닛삭기야|아니야따|빠띠데사니야)\s*\d')


def mark(t, l):
    """새 문단 표시로 시작하는 줄인가 — 계목 이름('빠찟띠야 44 …')은 제목 글꼴·굵은 글일 때만(본문 이어지는 줄은 아님)"""
    if not MARK.match(t): return False
    if GS_NAME.match(t):
        v = [x for x in l['toks'] if x != ' ']
        return bool(v) and (v[0]['f'] == 'YetR' or is_bold(v[0]))
    return True


SPK = re.compile(r'^[가-힣](?: ?[가-힣]){0,4} ?[:：]')     # '계 사：'·'수계자：' 말하는 이(굵은 글꼴) — 새 문단


HEAD_GS = re.compile(r'^(빠찟띠야|세키야|상가디세사|빠라지까|닛삭기야|아니야따|빠띠데사니야)\s*\d')


def is_head(l):
    if re.match(r'^[가-힣](?: ?[가-힣]){0,4} ?[:：] ?', l['plain']):     # '교수사 : …'·'계 사：…' 말하는 이 표시 — 본문
        nlab = len(re.split(r'[:：]', l['plain'])[0].replace(' ', ''))
        if sum(1 for t in l['toks'] if t != ' ' and t['f'] == 'YetR') <= nlab + 1: return False
    if l['box'] is not None and l['sz'] < 14: return False    # 상자 안 목록(장 첫머리 차례 상자 등)은 본문
    if l['plain'].startswith('(') and (l['x0'] > 150 or re.search(r'참조\)$', l['plain'])): return False   # '(… 참조)' 알림
    m = HEAD_GS.match(l['plain'])
    if m and len(re.findall(r'[가-힣]', ''.join(t['c'] for t in l['toks'] if t != ' ' and t['f'] != 'YetR' and t['col'] == 0))) >= 4:
        return False      # '세키야 1. 아랫가사를…'·'빠라지까 3. 살인 어떤 비구가…' — 제목 글꼴 머리 + 본문 글 = 문단(항목)
    if l['f0'] == 'YetR' and l['col0'] == 0 and l['sz'] < 12: return False   # 검은 본문 크기 줄('<스님이 선창하면…>')
    if l['f0'] == 'YetR': return True
    m = re.match(r'\(\d+\) ?', l['plain'])                      # '(164) 세키야 19. …' — 번호 뒤가 제목 글꼴
    if m:
        vis = [t for t in l['toks'] if t != ' ']
        k = len(m.group().replace(' ', ''))
        if len(vis) > k and vis[k]['f'] == 'YetR': return True
    if l['col0'] in (0x80, 0x660000) and l['f0'] in ('GungsuhChe', 'Gungsuh') and l['x0'] < 60 and HEAD_GS.match(l['plain']):
        return True
    if l['col0'] == 0x80 and l['f0'] == 'Gulim' and l['x0'] < 60: return True
    if l['f0'] == 'Gulim' and l['sz'] >= 14: return True
    return False


def centered(l, pg):
    c = (l['x0'] + l['x1']) / 2
    return abs(c - pg.w / 2) < 25 and l['x0'] > 80


def right(l, pg):
    return l['x1'] > 330 and l['x0'] > 200 and not centered(l, pg)


def region_right(pg, L):
    """줄이 찼는지 견줄 오른쪽 끝 — 상자마다·바깥"""
    R = {}
    for l in L:
        k = l['box']; R[k] = max(R.get(k, 0), l['x1'])
    return R


def build_page(pg, L, items):
    """줄 목록 → items 에 ('h', 제목) · ('p', 글) · ('fig', 자리) 더함"""
    R = region_right(pg, L)
    cur = None; prev = None; pend = []
    def flush():
        nonlocal cur
        if cur is not None: items.append(('p', cur, None)); cur = None
        while pend: items.append(('fig', pend.pop(0), pg.pn))
    def avail(l):
        a = pg.boxes[l['box']].x1 if l['box'] is not None else 392
        for f in pg.figs:
            if f.y0 < l['y1'] and f.y1 > l['y0'] and f.x0 > l['x0'] + 20: a = min(a, f.x0)
        return a
    figs = list(pg.figs)
    def runin(i):
        """제목 글꼴로 시작했지만 본문이 이어지는 줄(‘상가디세사 8. 악의․성냄 1 악의와 …’) — 문단"""
        l = L[i]
        if i + 1 >= len(L) or l['x1'] < 380 or l['plain'].startswith('질문'): return False
        n = L[i + 1]
        return 0 < n['base'] - l['base'] < 19.5 and not is_head(n) and not mark(n['plain'], n) and n['x0'] >= l['x0'] - 2 \
            and len(re.findall(r'[가-힣]', n['plain'])) >= 4
    for li, l in enumerate(L):
        while figs and figs[0].y0 < l['y0']:
            pend.append(figs.pop(0))
            if cur is None: flush()
        t = markup(l)
        last = items[-1] if items else None
        gap = l['base'] - prev['base'] if prev is not None else 99
        # 두 줄에 걸친 제목
        if last is not None and last[0] == 'h' and cur is None and prev is last[2] and 0 < gap < 19.5 \
                and ((l['f0'] == prev['f0'] and l['col0'] == prev['col0']) or
                     (unmark(last[1]).startswith('질문') and l['f0'] in ('Gulim', 'GulimChe'))) \
                and not re.match(r'(\d+\.|[①-⑳]|제\d+장|부록)', l['plain']):
            items[-1] = ('h', join(last[1], markup(l, head=True)), l); prev = l; continue
        if is_head(l) and not runin(li):
            flush(); items.append(('h', markup(l, head=True), l)); prev = l; continue
        if prev is not None and cur is not None and not l.get('newpara'):
            rr = R.get(prev['box'], prev['x1'])
            regright = (pg.boxes[prev['box']].x1 if prev['box'] is not None else 392)
            av = avail(prev)
            if av < regright - 20: full = prev['x1'] >= av - 14
            else: full = prev['x1'] >= rr - 10 and rr >= regright - 30
            if not full and not l.get('colpart') and not prev.get('colpart') and rr >= regright - 30 \
                    and prev['x1'] > (av if av < regright - 20 else rr) - 60:
                # 왼쪽 맞춤 문단: 다음 줄 첫 낱말이 앞 줄 남은 자리에 들어가지 않았으면 줄이 찬 것
                w = 0
                for tk in l['toks']:
                    if tk == ' ': break
                    w += tk['x1'] - tk['x0']
                room = (av if av < regright - 20 else rr) - prev['x1']
                # 문장 끝(. ) 』」)으로 끝난 줄은 다음 낱말이 안 들어가도 줄 바꿈(독송 번역 줄·목록) — 출전 표시(Cv.XII.2.8)는 이음
                if w + 2.5 > room and (not re.search(r'[.)』」]$', unmark(cur.split('\n')[-1]))
                                       or re.match(r'(?:Mv|Cv|Sv|Pv|AN|MN|DN|SN|Dhp|BMC|C)\b', unmark(t))): full = True
            same_reg = l['box'] == prev['box']
            pp = unmark(cur.split('\n')[-1])
            inline = full and re.match(r'(?:\*\*|__)*[①-⑳㉑-㉟❶-❿⓫-⓴]', t) and re.search(r'.[①-⑳㉑-㉟❶-❿⓫-⓴]', pp) \
                and re.search(r'[,·가-힣]$', pp)
            if inline:          # 문단 첫 번호의 다음 번호로 시작하면 새 항목(④ … 연식 / ⑤ 카다니야)
                ld = re.match(r'(?:\*\*|__)*([①-⑳㉑-㉟❶-❿⓫-⓴])', unmark(cur.split('\n\n')[-1]).lstrip(':> '))
                nx = re.match(r'(?:\*\*|__)*([①-⑳㉑-㉟❶-❿⓫-⓴])(?=\s|\*\*\s)', t)   # '⑤대마포'처럼 붙여 쓴 것은 문단 안 목록
                if ld and nx and ord(nx.group(1)) == ord(ld.group(1)) + 1: inline = False
            if any(unmark(t).startswith(x) for x in BREAKS.get(pg.pn, ())): full = False
            pt = unmark(t)
            # 로마자(빠알리) 줄 ↔ 한글 소리·번역 줄이 바뀌는 곳은 잇지 않음 — 한쪽은 한글이 하나도 없는 줄
            def cnt(x): return len(re.findall(r'[A-Za-zÀ-ɏḀ-ỿ]', x)), len(re.findall(r'[가-힣]', x))
            (pa_, ph_), (ta_, th_) = cnt(pp), cnt(pt)
            switch = (ph_ == 0 and pa_ >= 4 and th_ >= 4) or (th_ == 0 and ta_ >= 4 and ph_ >= 4)
            # 한글 소리 줄(GulimChe) ↔ 다른 글꼴 줄(번역·로마자)도 잇지 않음
            def dom(x):
                c = collections.Counter(t['f'] for t in x['toks'] if t != ' ')
                return c.most_common(1)[0][0] if c else ''
            if (dom(prev) == 'GulimChe') != (dom(l) == 'GulimChe'): switch = True
            if re.fullmatch(r'(?:Mv|Cv|Sv|Pv|AN|MN|DN|SN|Dhp|BMC|C)\b[\w.,\s]*', pt.strip()): switch = False    # 줄 끝에서 넘어간 출전 표시
            if switch: full = False
            spk = SPK.match(l['plain']) and is_bold([x for x in l['toks'] if x != ' '][0])
            if same_reg and 0 < gap < 19.5 and (inline or not mark(t, l)) and not spk:
                if inline: cur = join(cur.rstrip() + ' ', t)
                elif full: cur = join(cur, t)
                else: cur = cur + '\n' + t
                prev = l; continue
        flush()
        pre = ''
        if l.get('colpart'): pass
        elif centered(l, pg) and l['x1'] - l['x0'] < 300 and not (li > 0 and l['base'] - L[li - 1]['base'] < 25
                                                                   and abs(L[li - 1]['x0'] - l['x0']) < 3 and not centered(L[li - 1], pg)) \
                and (li + 1 == len(L) or L[li + 1]['base'] - l['base'] >= 19.5
                                                               or (centered(L[li + 1], pg) and abs(L[li + 1]['x0'] - l['x0']) > 2.5)
                                                               or (abs(L[li + 1]['x0'] + L[li + 1]['x1'] - l['x0'] - l['x1']) < 3)): pre = ':: '   # 다음 줄과 가운데가 같으면 가운데 맞춤 묶음
        elif right(l, pg): pre = '>> '
        cur = pre + t; prev = l
    flush()
    for f in figs: items.append(('fig', f, pg.pn))


# 표(11·546쪽)와 선으로 그린 도표(365·645쪽)
TABLES = {11, 554}
DIAGRAMS = {373: '가사 천 조각을 기운 형태 (도표)', 653: '2차 결집 이후 생겨난 종파 (도표)'}


def lines_rect(pg, thin_only=False):
    r = None
    for x0, x1, y, w, col in pg.hl:
        if y < 30: continue
        rr = fitz.Rect(x0, y - 0.5, x1, y + 0.5); r = rr if r is None else r | rr
    for x, y0, y1, w, col in pg.vl:
        if y0 < 30: continue
        rr = fitz.Rect(x - 0.5, y0, x + 0.5, y1); r = rr if r is None else r | rr
    return r


def uniq(vals, tol=2.0):
    out = []
    for v in sorted(vals):
        if not out or v - out[-1] > tol: out.append(v)
    return out


def table_md(pg):
    r = lines_rect(pg)
    xs = uniq([x for x, y0, y1, w, col in pg.vl if y0 > 30])
    ys = uniq([y for x0, x1, y, w, col in pg.hl if y > 30])
    cells = collections.defaultdict(list)
    def active(ri):           # 이 줄 칸을 실제로 가르는 세로줄만 (합친 칸)
        m = (ys[ri] + ys[ri + 1]) / 2
        return [x for x in xs if any(abs(vx - x) <= 2 and vy0 - 1 <= m <= vy1 + 1 for vx, vy0, vy1, w, col in pg.vl)]
    for c in pg.chars:
        if not inr(c, r, 1) or c['col'] == 0xffffff: continue
        cx = (c['x0'] + c['x1']) / 2; cy = (c['y0'] + c['y1']) / 2
        ri = sum(1 for y in ys if y < cy) - 1
        if ri < 0 or ri >= len(ys) - 1: continue
        ax = active(ri); k = sum(1 for x in ax if x < cx) - 1
        ci = xs.index(ax[k]) if 0 <= k < len(ax) else 0
        cells[(ri, ci)].append(c)
    nr = len(ys) - 1; nc = len(xs) - 1
    rows = []
    for ri in range(nr):
        row = []
        for ci in range(nc):
            cs = cells.get((ri, ci), [])
            if not cs: row.append(''); continue
            tmp = Page(); tmp.pn = pg.pn; tmp.chars = cs; tmp.figs = []; tmp.boxes = []; tmp.w = pg.w
            ls = page_lines(tmp); txt = ''
            for l in ls:
                m = markup(l)
                if not txt: txt = m
                elif re.search(r'[가-힣]$', unmark(txt)) and re.match(r'[가-힣]', unmark(m)): txt = join(txt, m)
                else: txt = txt + ' ' + m
            row.append(txt.replace('|', '｜'))
        if any(row): rows.append(row)
    keep = [ci for ci in range(nc) if any(row[ci] for row in rows)]
    rows = [[row[ci] for ci in keep] for row in rows]; nc = len(keep)
    md = ['| ' + ' | '.join(rows[0]) + ' |', '|' + '---|' * nc]
    for row in rows[1:]: md.append('| ' + ' | '.join(row) + ' |')
    return r, '\n'.join(md)


# 차례(3~8쪽) → %% 차례 문단 — 장 줄은 굵게, 절 줄은 '- ', 장 묶음 사이는 '~'
TOC_ITEMS = []          # (제목, 인쇄 쪽, 단계) — 목차(toc)에도 씀


def toc_page(pg, L):
    out = []; prevb = None
    for l in L:
        t = unmark(markup(l, head=True)).strip()
        if prevb is not None and l['base'] - prevb > 24 and out and out[-1] != '~': out.append('~')
        prevb = l['base']
        m = re.match(r'^(.*?)\s*-{3,}\s*(\d+)$', t) or re.match(r'^(제11장 질의응답)\s+(\d+)$', t)
        chap = l['f0'] == 'YetR' and l['col0'] == 0x660000
        if chap:
            if m: out.append('**%s** | %s' % (m.group(1), m.group(2))); TOC_ITEMS.append((m.group(1), int(m.group(2)), 0))
            else: out.append('**%s**' % t); TOC_ITEMS.append((t, None, 0))
        elif m:
            lvl = 0 if (pg.pn == 3 and l['base'] < 200) or t.startswith('법보시 하신 분') else 1
            out.append(('- ' if lvl else '') + '%s | %s' % (m.group(1).rstrip(), m.group(2)))
            TOC_ITEMS.append((m.group(1).rstrip(), int(m.group(2)), lvl))
        else:
            out.append(t)
    while out and out[-1] == '~': out.pop()
    return '%% ' + '\n'.join(out)


# ───────────────────────── 4. 장·쪽 ─────────────────────────
COVERS = {21: '제1장 도 입', 60: '제2장 계목 해설', 292: '제3장 출가 및 환계', 326: '제4장 의식', 368: '제5장 필수품',
          428: '제6장 상가의 화합', 466: '제7장 상가의 예법', 504: '제8장 보시 및 공양', 534: '제9장 기타사항',
          555: '제10장 기본계율', 628: '제11장 질의응답', 646: '제12장 불교 결집', 662: '제13장 미얀마 불교',
          689: '부록 1. 수계 절차', 718: '부록 2. 개인 의식', 740: '부록 3. 상가 의식', 772: '부록 4. 기타 의식',
          801: '부록 5. 포살', 889: '부록 6. 축 원', 922: '부록 7. 기타'}


def page_name(pn):
    if 9 <= pn <= 930: return '%d쪽' % (pn - OFF)
    return ''


ALL_PLAIN = []
TOC_SHIFT = []
TABLE_AT = {}
DIAG_AT = {}


def save_fig(r, pn, k, pad=0):
    name = '%s-p%03d-%d.jpg' % (ID, pn - OFF if pn > 8 else pn, k)
    clip = fitz.Rect(r.x0 - pad, r.y0 - pad, r.x1 + pad, r.y1 + pad) & D[pn - 1].rect
    pm = D[pn - 1].get_pixmap(dpi=150, clip=clip)
    pm.save(os.path.join(UP, name), jpg_quality=82)
    return '/uploads/' + name


def main():
    pages = {}
    for pn in range(2, D.page_count + 1):
        pg = load(pn); pages[pn] = pg
    # 줄 이음에 쓸 책 안 글(줄 가운데 빈칸은 믿을 만함)
    LINES = {}
    for pn, pg in pages.items():
        LINES[pn] = reorder_cols(pg, page_lines(pg))
        for l in LINES[pn]: ALL_PLAIN.append(l['plain'])
    body = []; toc = []; seg = 0
    def mark(pn):
        nonlocal seg
        seg += 1; body.append('=== %s ===' % page_name(pn))
    for pn in range(2, D.page_count + 1):
        pg = pages[pn]; L = LINES[pn]
        mark(pn)
        items = []
        if 3 <= pn <= 8:
            heads = [l for l in L if l['sz'] >= 20]
            for h in heads: body.append('## ' + unmark(markup(h, head=True)))
            body.append(toc_page(pg, [l for l in L if l not in heads])); continue
        if pn in TABLES or pn in DIAGRAMS:
            r = lines_rect(pg)
            if pn in TABLES: _, md = table_md(pg)
            L = [l for l in L if not (r.y0 - 2 <= (l['y0'] + l['y1']) / 2 <= r.y1 + 2)]
            pg.figs = sorted(pg.figs + [r], key=lambda f: f.y0)
            if pn in TABLES: TABLE_AT[(pn, round(r.y0))] = md
            else: DIAG_AT[(pn, round(r.y0))] = DIAGRAMS[pn]
        build_page(pg, L, items)
        figk = 0
        for kind, v, l in items:
            if kind == 'h': body.append('## ' + v.strip())
            elif kind == 'p': body.append(v)
            elif kind == 'fig':
                if (pn, round(v.y0)) in TABLE_AT: body.append(TABLE_AT[(pn, round(v.y0))]); continue
                figk += 1
                if (pn, round(v.y0)) in DIAG_AT:
                    body.append('![#%s](%s)' % (DIAG_AT[(pn, round(v.y0))], save_fig(v, pn, figk, pad=3))); continue
                ov = ' '.join(unmark(markup(x)) for x in page_lines(pg, only=v))
                alt = ov if (pn not in COVERS and re.search(r'[가-힣]{2}', ov)) else '#사진'
                body.append('![%s](%s)' % (alt, save_fig(v, pn, figk)))
    # ── 속표지(2쪽): 책 제목은 크게, '법 보 시 용'은 가운데
    p2 = [k for k, b in enumerate(body) if b == '===  ===']
    k0 = p2[0] + 1
    body[k0] = body[k0].replace('## ', '^^ ', 1)
    for k in range(k0, p2[1]):
        if body[k] == '## 법 보 시 용': body[k] = ':: **법 보 시 용**'
    k = len(body) - 1
    if body[k] == '## 메따승원': body[k] = ':: **메따승원**'
    # ── 절 제목 다음 괄호 원어 줄은 제목처럼 왼쪽에 (운영자 요청 2026-12-20 — 제목은 왼쪽, 원어 줄만 가운데라 어긋나 보이던 것)
    #    장 제목(가운데 큰 제목으로 보이는 '제N장'·'부록 N.')은 그대로 가운데
    for k in range(1, len(body)):
        if body[k].startswith(':: (') and body[k - 1].startswith('## ') and not re.match(r'## (제\s*\d+\s*장|부록\s*\d)', body[k - 1]):
            body[k] = body[k][3:]
    txt = '\n\n'.join(body)
    # ── 쪽 나누기
    segs = re.split(r'(?m)^(===.*?===)$', txt)
    pages_txt = [segs[i + 1] for i in range(1, len(segs), 2)]     # 0 = PDF 2쪽
    plain = lambda p: re.sub(r'^(?:## |\^\^ |:: |>> |\+\+ )+', '', p.strip()).replace('**', '').replace('__', '')
    def find(pn, pred):
        ps = [p for p in pages_txt[pn - 2].split('\n\n') if p.strip()]
        for p in ps:
            if pred(p): return p
        return None
    norm = lambda x: re.sub(r'[\s()（）]', '', re.sub(r'\(.*?\)', '', x))
    toc = []
    def add(title, pn, at=None, sub=False):
        e = dict(title=title, page=pn - 1, sub=sub)
        if at: e['at'] = at
        toc.append(e)
    add('속표지', 2)
    add('예경문', 2, '나모 땃사 바가와또')
    add('보시 공덕 발원', 2, '보시 공덕 발원')
    add('차례', 3)
    add('참고 문헌', 9)
    add('일러두기', 9, '❖ 일러두기')
    add('약어표', 10); add('빨리어 한글 표기', 11); add('주요 빨리 한글 표기', 12)
    cur_cover = None; miss = []
    covers = sorted(COVERS)
    for title, pg_no, lvl in TOC_ITEMS:
        if lvl == 0 and pg_no is None or title.startswith(('제', '부록')) and pg_no is None or re.match(r'(제\d+장|부록 \d)', title):
            cover = next((c for c in covers if COVERS[c].replace(' ', '') == title.replace(' ', '').split('(')[0] or
                          norm(COVERS[c]) == norm(title)), None)
            if cover is None: miss.append(title); continue
            add(COVERS[cover], cover); continue
        if lvl == 1 and pg_no:
            want = norm(title); h = None
            for pn in [pg_no + OFF + k for k in (0, 1, 2, -1, 3)]:     # 인쇄된 차례 쪽이 조금 어긋난 곳이 있음
                h = find(pn, lambda p: p.startswith('## ') and len(norm(plain(p))) >= 2 and
                         (norm(plain(p)).startswith(want) or want.startswith(norm(plain(p)))))
                if h: break
            if h is None: miss.append((title, pg_no + OFF)); add(title, pg_no + OFF, sub=True); continue
            if pn != pg_no + OFF: TOC_SHIFT.append((title, pg_no, pn - OFF))
            add(title, pn, plain(h).split('\n')[0], sub=True)
    add('법보시 하신 분', 932)
    add('판권지', 933)
    toc.sort(key=lambda e: e['page'])
    if miss: print('목차 항목을 본문에서 못 찾음:', miss)
    if TOC_SHIFT: print('차례 쪽과 실제 쪽이 다른 항목:', TOC_SHIFT)
    # ── --verify: 쪽마다 표시·빈칸을 뺀 본문 글자 = PDF 글자(머리글·쪽 번호·사진 위 글·도표 안 글 빼고)
    if '--verify' in sys.argv:
        def clean(t):
            t = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', t); t = re.sub(r'(?m)^\|(-+\|)+$', '', t)
            t = unmark(t); t = re.sub(r'(?m)^(## |\^\^ |:: |>> |%% |- |-- )', '', t); t = re.sub(r'(?m)^~$', '', t)
            t = re.sub(r' \| (\d+)$', r'\1', t, flags=re.M); t = t.replace('|', '').replace('｜', '|')
            return re.sub(r'\s', '', t)
        bad = 0
        for i, ptxt in enumerate(pages_txt):
            pn = i + 2; pg = pages[pn]
            Lv = page_lines(pg)
            if pn in TABLES or pn in DIAGRAMS:
                r = lines_rect(pg); Lv = [l for l in Lv if not (r.y0 - 2 <= (l['y0'] + l['y1']) / 2 <= r.y1 + 2)]
            pdf = ''.join(l['plain'] for l in Lv)
            if pn in TABLES: pdf += ''.join(c['c'] for c in pg.chars if inr(c, lines_rect(pg), 1) and c['col'] != 0xffffff)
            pdf = re.sub(r'\s', '', pdf)
            if 3 <= pn <= 8: pdf = re.sub(r'-{3,}', '', pdf)
            a = collections.Counter(pdf); b = collections.Counter(clean(ptxt))
            if a != b:
                bad += 1; print('  PDF %d쪽: PDF에만' % pn, dict((a - b).most_common(6)), '본문에만', dict((b - a).most_common(6)))
        print('원문 글자 대조: 다른 쪽', bad)
    # ── 쪽 이름 붙인 본문
    out = []
    for i, ptxt in enumerate(pages_txt):
        pn = i + 2
        out.append('=== %s ===' % page_name(pn))
        if ptxt.strip(): out.append(ptxt.strip('\n'))
    body_txt = '\n\n'.join(out)
    imgs = sorted(set(re.findall(r'\]\((/uploads/[^)]+)\)', body_txt)), key=body_txt.index)
    d = dict(book=ID, edition='초판', toc=toc, images=[dict(image=u, caption='') for u in imgs],
             say={u: t for u, t in SAY.items() if u in imgs}, body=body_txt)
    json.dump(d, open(OUT, 'w'), ensure_ascii=False, indent=1)
    if DEBUG:
        os.makedirs('tools/out/dl0074', exist_ok=True)
        open('tools/out/dl0074/body.txt', 'w').write(body_txt)
        open('tools/out/dl0074/joins.tsv', 'w').write('\n'.join('\t'.join(map(str, j)) for j in JLOG))
    print('쪽', len(pages_txt), '목차', len(toc), '그림', len(imgs), '줄 이음', len(JLOG))


SAY = {'/uploads/DL-0074-p645-1.jpg': '1차 결집 (테라와다)\n2차 결집 (테라와다)\n왓지뿟따까 (독자부), 마히사사까 (화지부), 마하상기까 (대중부)\n'
       '담뭇따리야, 바드라야니까, 찬나가리까, 삼미띠야, 삽밧티와다, 담마굿띠까, 에까뵤하리까, 고꿀리까\n깟시삐까\n'
       '바후리야, 빤냣띠와다\n상깐띠까\n쩨띠야와다\n숫따와다\n테라와다 (현 재)'}


if __name__ == '__main__':
    main()
