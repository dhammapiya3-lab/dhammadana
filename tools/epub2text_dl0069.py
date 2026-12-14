#!/usr/bin/env python3
"""『어려운 것 네 가지』(DL-0069) 전자책 → content/texts/DL-0069.json
  python3 tools/epub2text_dl0069.py 책.epub [인쇄본.pdf] [--verify] [--diff 파일.tsv]

본문 글자는 전자책(EPUB, 최신판) 그대로 — 운영자 결정(2026-12-13): "온라인 읽기(전자책)가 최신 개정판이니 내용은 바꾸지 말고
형식만 참고". 인쇄본 PDF(2017 종이책 출력본 '어려운 것 네 가지출력수정.pdf', 280쪽, PDF 쪽 = 인쇄 쪽)를 주면
그 쪽 경계를 글자 맞추기로 옮겨 '=== N쪽 ===' 을 넣는다(DL-0068 방식). PDF 를 주지 않으면 쪽 이름 없는 화면.

장: 전자책 목차(toc.ncx) 이름 그대로 — 예경문 · 속표지(title.xhtml, 목차에 없음) · 우 소다나 사야도(+ 목차에 없는
Section0014 60세 사진·글은 이어지는 쪽) · 차례 · 약어와 일러두기 · 우 소다나 사야도 회고록 · 헌사 · 법문 1~11 · 마치며 ·
판권지 · 어려운 것 네 가지 게송(뒤표지 Section0013 — 운영자 요청 2026-12-13 '뒤표지 게송 4줄을 사이트에도': 뒤표지의
제목·게송 4줄·아래 두 줄 모두, 아래 줄의 오자 '우 소나다 사야도'는 운영자 교정으로 '우 소다나 사야도'). 표지는 뺌.
쪽: 앞부분(예경문~차례)·마치며·판권지·뒤표지 게송은 인쇄본에 쪽 번호가 없어 이름 없는 쪽, 약어와 일러두기~법문 11 은 10~275쪽.

형식(인쇄본을 따름): 인용 상자의 빠알리 원문 줄·'해석'/'대역' 풀이는 들여 쓰지 않음(꼬리표는 굵게), 한국어 게송(빠알리·꼬리표
없는 묶음)은 '++ ', 상자 안 출처 줄(pal right)·날짜·서명 '>> ', 위첨자 원어·출처·대역 풀이 °°…°° 는 작은 바로 선 글씨
(텍스트 JSON pli_small), 마치며 '■ 법문'·'■ 옮김'·'■ 법보시 명단'과 이름 줄·명단 앞말 굵게, 회향 상자 가운데(':: ').
그 밖: 각주는 그 쪽 끝에 [^n]:, 소제목(h2~h5 id) '## ' + 목차 아랫단계, 약어 표 '|---|---|' 로 시작하는 머리 없는 표,
번호 목록 '1. ', 사진 두 장(설명 figcaption), 차례 '%% '(• '- ', ◦ '-- ', 간격 '~', 쪽 번호 ' | N').
<p> 없이 놓인 글 줄 3곳(Section0003·0004·0005)은 보통 문단으로. 보이지 않는 조판 글자는 뺌(이 책에는 없음).
--verify: 빈칸·표시를 빼고 본문 글자 = 전자책 글자(표지 빼고, 뒤표지 '소나다→소다나' 교정 한 곳 뺀)인지, 각주 글자도 같은지.
--diff: 인쇄본과 전자책 글자가 다른 곳(빈칸 무시) 목록을 TSV 로 — 두 판 견주기(지침), 본문은 고치지 않음.
"""
import html, json, os, re, sys, zipfile
from html.parser import HTMLParser
from io import BytesIO

args = [a for a in sys.argv[1:]]
epub = args[0]; bk = 'DL-0069'; ED = '전자책 초판'
PDF = next((a for a in args[1:] if a.lower().endswith('.pdf')), None)
DIFF = args[args.index('--diff') + 1] if '--diff' in args else None
z = zipfile.ZipFile(epub)
opf = z.read('OEBPS/content.opf').decode()
items = dict(re.findall(r'<item id="([^"]+)" href="([^"]+)"', opf))
items.update({i: h for h, i in re.findall(r'<item href="([^"]+)" id="([^"]+)"', opf)})
spine = [items[i] for i in re.findall(r'<itemref idref="([^"]+)"', opf)]
SKIP = {'Text/cover.xhtml'}
ncx = z.read('OEBPS/toc.ncx').decode()
NAV = re.findall(r'<text>(.*?)</text>\s*</navLabel>\s*<content src="([^"]+)"', ncx)
HIDE = dict.fromkeys(map(ord, '­​⁠﻿'))
BACK = 'Text/Section0013.xhtml'


def read(href):
    s = z.read('OEBPS/' + href).decode()
    s = re.search(r'<body[^>]*>(.*)</body>', s, re.S).group(1)
    s = re.sub(r'(?m)^  ([^<\s][^\n]*?)\s*$', r'  <p>\1</p>', s)   # <p> 없이 놓인 글 줄 → 보통 문단
    if href == BACK:
        s = s.replace('우 소나다 사야도', '우 소다나 사야도')   # 뒤표지 오자 — 운영자 교정(2026-12-13)
    return re.sub(r'<div style="display: none;">.*?</div>', '', s, flags=re.S)


FNHTML = {}
for href in spine:
    if href in SKIP: continue
    for d in re.findall(r'<div class="footnote">(.*?)</div>', read(href), re.S):
        for p in re.findall(r'<p[^>]*>(.*?)</p>', d, re.S):
            m = re.match(r'\s*(\d+)\s+(.*)', p, re.S)
            assert m, p[:60]
            FNHTML[m.group(1)] = m.group(2)


def sup(m):
    x = m.group(1)
    if re.fullmatch(r'\s*(\d+)\s*', x):
        n = x.strip(); assert n in FNHTML, x
        return f'[^{n}]'
    if not re.search(r'[A-Za-z]', x):
        return x.strip()
    return f'°°{x.strip()}°°'


def text(s):
    s = re.sub(r'\s*<br\s*/?>\s*', '\x00', s)
    s = re.sub(r'\s*\n\s*', ' ', s)
    s = re.sub(r'<sup[^>]*>(.*?)</sup>', sup, s, flags=re.S)
    s = re.sub(r'<span id="dotumBold">(.*?)</span>', r'**\1**', s, flags=re.S)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s).translate(HIDE).replace('\xa0', ' ')
    s = re.sub(r'[ \t]+', ' ', s).strip().replace(' \x00', '\x00').replace('\x00 ', '\x00')
    return s.replace('\x00', '\n')


FN = {n: text(h) for n, h in FNHTML.items()}


class Toc(HTMLParser):
    """차례 ul.nav → 줄 목록 [단계, 글, 위 간격, 아래 간격]"""
    def __init__(s):
        super().__init__(); s.lines = []; s.stack = []; s.buf = None

    def handle_starttag(s, tag, at):
        at = dict(at)
        if tag == 'li':
            st = at.get('style', '')
            top = 'padding:1em' in st; s.stack.append('padding-bottom:1em' in st or top)
            s.lines.append(['', top, False])
        elif tag == 'a': s.buf = ''

    def handle_endtag(s, tag):
        if tag == 'a': s.lines[-1][0] = s.buf; s.buf = None
        elif tag == 'li' and s.stack.pop(): s.lines[-1][2] = True

    def handle_data(s, d):
        if s.buf is not None: s.buf += d


def toc_lines(tag):
    t = Toc(); t.feed(tag)
    out = []; gap = False
    for tx, top, bot in t.lines:
        tx = text(html.escape(tx))
        if (gap or top) and out and out[-1][0] != '~': out.append(('~', ''))
        out.append((('- ' if tx.startswith('•') else '-- ' if tx.startswith('◦') else ''), tx))
        gap = bot
    return out


def cls_of(a):
    return (re.search(r'class="([^"]*)"', a) or [None, ''])[1].split()


# ── 1) 전자책 → 문단 목록 ──
PAR = re.compile(r'<blockquote[^>]*>.*?</blockquote>|<div class="footnote">.*?</div>|<figure>.*?</figure>'
                 r'|<table.*?</table>|<ol[^>]*>.*?</ol>|<ul class="nav">.*</ul>'
                 r'|<(p|h\d)[^>]*>.*?</\1>', re.S)
RENAME = {'Text/title.xhtml': '속표지', BACK: '어려운 것 네 가지 게송'}
CH = {}
for title, src in NAV:
    f, _, a = src.partition('#')
    CH.setdefault(f, []).append((title, a))
units = []; pend = [None]; IMAGES = []; TOCU = None


def add(t, href, sub=None, **kw):
    units.append(dict(t=t, ch=pend[0], sub=sub, href=href, **kw)); pend[0] = None


for href in spine:
    if href in SKIP: continue
    nav = CH.get(href, [])
    pend[0] = RENAME.get(href) or next((t for t, a in nav if not a), None)
    first_in_file = len(units)
    after_head1 = False
    for m in PAR.finditer(read(href)):
        tag = m.group(0)
        if tag.startswith('<ul'):
            add(None, href, toc=toc_lines(tag)); TOCU = units[-1]; continue
        if tag.startswith('<div'):
            continue
        if tag.startswith('<figure'):
            src = re.search(r'src="\.\./Images/([^"]+)"', tag).group(1)
            cap = text(re.search(r'<figcaption>(.*?)</figcaption>', tag, re.S).group(1))
            name = f'/uploads/{bk}-{os.path.splitext(src)[0]}.jpg'
            IMAGES.append((src, name, cap)); add(f'![{cap}]({name})', href); continue
        if tag.startswith('<table'):
            rows = ['| ' + ' | '.join(text(c) for c in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)) + ' |'
                    for tr in re.findall(r'<tr>(.*?)</tr>', tag, re.S)]
            add('\n'.join(['|---|---|'] + rows), href); continue   # 구분 줄로 시작 = 머리 줄 없는 표
        if tag.startswith('<ol'):
            for i, li in enumerate(re.findall(r'<li>(.*?)</li>', tag, re.S), 1):
                add(f'{i}. ' + text(li), href, num=True)
            continue
        if tag.startswith('<blockquote'):
            groups, cur = [], []
            for a, t in re.findall(r'<p([^>]*)>(.*?)</p>', tag, re.S):
                c = cls_of(a); t = text(t)
                if not t or 'quote_kr' in c:
                    if cur: groups.append(cur); cur = []
                    if not t: continue
                if 'right' in c:
                    if cur: groups.append(cur); cur = []
                    groups.append('>> ' + t); continue
                cur.append((c, t))
            if cur: groups.append(cur)
            for g in groups:
                if isinstance(g, str): add(g, href); continue
                pali = any('pal' in c for c, _ in g); lab = 'quote_kr' in g[0][0]
                lines = ['**' + t + '**' if 'quote_kr' in c else t for c, t in g]
                if href in ('Text/Section0012.xhtml', BACK):
                    add(':: ' + '\n'.join(lines), href)        # 회향·뒤표지 게송 — 가운데 (뒤표지는 운영자 요청 2026-12-14)
                elif pali or lab:
                    add('\n'.join(lines), href, lab=lab, pal=not lab)       # 빠알리 원문·해석·대역 — 인쇄본처럼 들여 쓰지 않음
                else:
                    add('++ ' + '\n'.join(lines), href)        # 한국어 게송 — 들여쓰기
            continue
        a = re.match(r'<(?:p|h\d)([^>]*)>', tag).group(1)
        c = cls_of(a); idm = re.search(r'id="([^"]+)"', a); hx = re.match(r'<h(\d)', tag)
        t = text(re.sub(r'^<(?:p|h\d)[^>]*>|</(?:p|h\d)>$', '', tag))
        if not t:
            if href in ('Text/namotassa.xhtml', 'Text/title.xhtml'): add(None, href, blank=True)
            continue
        if hx and hx.group(1) == '1':
            add('## ' + t, href)                             # 보이는 '법문 N' — 장 제목과 같음
        elif hx and idm:
            add('## ' + t, href, sub=t)                      # 소제목
        elif t.startswith('■ ') and href != 'Text/Section0012.xhtml':
            add('## ' + t, href)
        elif 'head1' in c:
            add('**' + t + '**', href); after_head1 = True; continue
        elif 'head3' in c:
            add(('## ' if href == BACK else '**') + t + ('' if href == BACK else '**'), href)
        elif 'head5' in c:
            add('^^ ' + t, href)
        elif 'right' in c:
            add('>> ' + t, href)
        elif 'center' in c:
            add(':: ' + t, href)
        elif href == 'Text/Section0012.xhtml' and after_head1 and '|' not in t:
            add('**' + t + '**', href)                       # '■ 법문' 아래 이름 줄 — 인쇄본처럼 굵게
        elif href == 'Text/Section0012.xhtml' and re.match(r'[^|]{1,12} \| ', t):
            k, _, v = t.partition(' | '); add('**' + k + '** | ' + v, href)   # 법보시 명단 앞말 굵게
        else:
            add((':: ' if href == BACK else '') + t, href)   # 뒤표지 게송 아래 두 줄 — 가운데 (운영자 요청 2026-12-14)
        after_head1 = False
    if len(units) > first_in_file: units[first_in_file]['newfile'] = True

# 이어진 가운데 맞춤 줄(예경문·속표지)은 한 문단으로, 빈 줄 표시는 없앰
out = []
for u in units:
    if u['t'] and u['t'].startswith(':: ') and out and out[-1]['t'] and out[-1]['t'].startswith(':: ') \
            and u['href'] == out[-1]['href'] and u['href'] in ('Text/namotassa.xhtml', 'Text/title.xhtml') and not u['ch']:
        out[-1]['t'] += '\n' + u['t'][3:]; continue
    out.append(u)
for k, u in enumerate(out):     # 빈 줄 표시에 붙은 장 이름·새 파일 표시는 다음 문단으로
    if u.get('blank') and k + 1 < len(out):
        if u['ch']: out[k + 1]['ch'] = out[k + 1]['ch'] or u['ch']
        if u.get('newfile'): out[k + 1]['newfile'] = True
units = [u for u in out if not u.get('blank')]

# ── 2) 인쇄본 PDF 쪽 경계 ──
pagestart = {}
FRONT_END = next(k for k, u in enumerate(units) if u['ch'] == '약어와 일러두기')
BODY_END = next(k for k, u in enumerate(units) if u['ch'] == '마치며')
TOK = re.compile(r'\*\*|°°|\[\^\d+\]|\|---\|---\||^(?:## |:: |\+\+ |>> |\^\^ |%% )')
if PDF:
    import difflib, pymupdf
    d = pymupdf.open(PDF)
    pdf, pdfpg = [], []
    for pn in range(10, 276):
        page = d[pn - 1]; fny = 9e9
        for b in page.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                if any(sp['font'].startswith('HelveticaBold') for sp in l['spans']): fny = min(fny, l['bbox'][1] - 1)
        for b in page.get_text('dict')['blocks']:
            for l in b.get('lines', []):
                if l['bbox'][1] >= 540 or l['bbox'][1] >= fny: continue   # 쪽 꼬리·각주 구역
                for sp in l['spans']:
                    if sp['font'].startswith('Helvetica'): continue      # 각주 번호
                    for ch in sp['text'].replace('\xad', ''):
                        if not ch.isspace(): pdf.append(ch); pdfpg.append(pn)
    ep, eppos = [], []
    for k in range(FRONT_END, BODY_END):
        t = units[k]['t']; i = 0
        while i < len(t):
            m = TOK.match(t, i) if (i == 0 or t.startswith(('**', '°°', '[^', '|---'), i)) else None
            if m and m.end() > i: i = m.end(); continue
            if not t[i].isspace() and t[i] != '|': ep.append(t[i]); eppos.append((k, i))
            i += 1
    PS, ES = ''.join(pdf), ''.join(ep)
    sm = difflib.SequenceMatcher(None, PS, ES, autojunk=False)
    blocks = sm.get_matching_blocks()
    first = {}
    for i, p in enumerate(pdfpg): first.setdefault(p, i)

    def ep_of(i):
        for a, b, n in blocks:
            if a + n > i: return b + max(0, i - a)
        return len(ep)
    last = -1
    for p in sorted(first):
        e = ep_of(first[p])
        if e >= len(ep) or e <= last: continue
        last = e; k, ci = eppos[e]
        pagestart.setdefault(k, []).append((ci, str(p)))
    print('일치 비율', round(sm.ratio(), 4), '쪽 경계', sum(len(v) for v in pagestart.values()), '/', len(first))
    if DIFF:   # 두 판이 다른 곳 (빈칸 무시)
        rows = []
        for op, a1, a2, b1, b2 in sm.get_opcodes():
            if op == 'equal': continue
            pa, pb = PS[a1:a2], ES[b1:b2]
            kind = '문장부호' if re.fullmatch(r'[^\w가-힣]*', pa + pb) else '글자'
            rows.append((pdfpg[min(a1, len(pdfpg) - 1)], kind, PS[max(0, a1 - 12):a1] + '[' + pa + ']' + PS[a2:a2 + 12],
                         ES[max(0, b1 - 12):b1] + '[' + pb + ']' + ES[b2:b2 + 12]))
        with open(DIFF, 'w') as f:
            f.write('인쇄 쪽\t종류\t종이책(2017 출력본)\t전자책(사이트 본문)\n')
            for r in rows: f.write('\t'.join(map(str, r)) + '\n')
        print('두 판이 다른 곳', len(rows), '(문장부호만', sum(r[1] == '문장부호' for r in rows), ')')


def safe_split(t, ci):
    j = ci
    while t[j - 2:j] in ('°°', '**'): j -= 2
    if not (j == 0 or t[j - 1].isspace()): j = ci
    while j < len(t) and not t[j - 1].isspace(): j += 1
    while j < len(t):
        head = t[:j]
        if head.count('**') % 2 == 0 and head.count('°°') % 2 == 0 and not re.search(r'\[\^\d*$', head): break
        j += 1
        while j < len(t) and not t[j - 1].isspace(): j += 1
    return j


# ── 3) 쪽 경계에서 문단 나누기 ──
PRE = re.compile(r'^(?:## |:: |\+\+ |>> |\^\^ )')
items = []
for k, u in enumerate(units):
    t = u['t'] or ''; cuts = []
    for ci, lab in pagestart.get(k, []):
        head = t[:ci]
        if ci == 0 or not head.strip() or PRE.fullmatch(head) or re.fullmatch(r'\*\*[^*\n]+\*\*\s*', head) \
                or head.strip() == '|---|---|':
            items.append(('page', lab)); continue        # 문단 첫머리(꼬리표만 앞이면 꼬리표와 함께 다음 쪽)
        j = safe_split(t, ci)
        if j >= len(t.rstrip()): items.append(('pend', lab)); continue
        if re.fullmatch(r'\*\*[^*\n]+\*\*\s*', t[:j]): items.append(('page', lab)); continue
        cuts.append((j, lab))
    if not cuts: items.append(('u', u)); continue
    pre = (PRE.match(t) or [''])[0]; s0 = 0
    for j, lab in cuts:
        items.append(('u', dict(u, t=t[s0:j].rstrip()) if s0 == 0 else dict(u, t=pre + t[s0:j].strip(), ch=None, sub=None, newfile=False, cont=True)))
        items.append(('page', lab)); s0 = j
    items.append(('u', dict(u, t=pre + t[s0:].strip(), ch=None, sub=None, newfile=False, cont=True)))
items = [('page', v) if kind == 'pend' else (kind, v) for kind, v in items]

# ── 4) 쪽 만들기 ──
pages = []; cur = None; label = ''
for kind, v in items:
    if kind == 'page':
        label = v; cur = None; continue
    u = v
    if u['ch'] in ('마치며', '판권지', '어려운 것 네 가지 게송'): label = ''
    if u['ch'] or (not PDF and u['sub']) or (u.get('newfile') and not label): cur = None
    if cur is None:
        pages.append([label if PDF else '', [], []]); cur = pages[-1]
    if u['ch']: cur[2].append(('ch', u['ch'], None))
    if u['sub']: cur[2].append(('sub', u['sub'], len(cur[1])))
    cur[1].append(u)

toc = []
for i, (lab, us, marks) in enumerate(pages, 1):
    for kind, title, at in marks:
        e = {'title': title, 'page': i, 'sub': kind == 'sub'}
        if kind == 'sub' and at: e['at'] = re.sub(r'^## ', '', us[at]['t'])[:12]
        toc.append(e)
plab = {i: lab for i, (lab, _, _) in enumerate(pages, 1)}
key = lambda s: re.sub(r'[\s•◦]', '', s)
pnum = {}
for t in toc: pnum.setdefault(key(t['title']), plab[t['page']])
lines = []
for pre, tx in TOCU['toc']:
    if pre == '~': lines.append('~'); continue
    n = pnum.get(key(tx), '') if PDF else ''
    body = ('**' + tx + '**') if (not pre and re.match(r'\d\.', tx)) else tx
    lines.append(pre + body + (f' | {n}' if n else ''))
TOCU['t'] = '%% ' + '\n'.join(lines)
missing = [tx for pre, tx in TOCU['toc'] if pre != '~' and PDF and key(tx) not in pnum]
if missing: print('차례에서 쪽을 못 찾음:', missing)

used = []
for pg in pages:
    ns = re.findall(r'\[\^(\d+)\]', '\n'.join(u['t'] for u in pg[1]))
    pg.append([f'[^{n}]: {FN[n]}' for n in ns]); used += ns
assert sorted(used, key=int) == sorted(FN, key=int) and len(used) == len(set(used)), (used, sorted(FN))

body = ''.join((f'=== {lab}쪽 ===\n' if lab else '=== ===\n') + '\n\n'.join([u['t'] for u in us] + fns) + '\n\n'
               for lab, us, _, fns in pages).rstrip() + '\n'

from PIL import Image
imgs = []
for src, name, cap in IMAGES:
    Image.open(BytesIO(z.read('OEBPS/Images/' + src))).convert('RGB').save('public' + name, quality=88)
    imgs.append({'image': name, 'caption': cap})
# 쪽을 넘어간 빠알리·해석·대역 조각 — 화면에서 묶음 간격을 한 묶음으로 (q_cont, 운영자 요청 2026-12-13)
qcont = {f'{i}:{k}': ('L' if u.get('lab') else 'P') for i, (_, us, _, _) in enumerate(pages, 1) for k, u in enumerate(us)
         if u.get('cont') and (u.get('lab') or u.get('pal'))}
outj = {'book': bk, 'edition': ED, 'pli_small': True, 'q_gap': True, 'q_cont': qcont, 'toc': toc, 'images': imgs, 'body': body}
with open(f'content/texts/{bk}.json', 'w') as f:
    json.dump(outj, f, ensure_ascii=False, indent=2); f.write('\n')
print(len(pages), '쪽', len(FN), '각주', len([t for t in toc if not t['sub']]), '장', sum(t['sub'] for t in toc), '소제목')

if '--verify' in args:
    bare = lambda s: re.sub(r'\s+', '', s)
    src = ''
    for href in spine:
        if href in SKIP: continue
        s = read(href)
        s = re.sub(r'<div class="footnote">.*?</div>', '', s, flags=re.S)
        s = re.sub(r'<sup[^>]*>\s*\d+\s*</sup>', '', s)
        src += bare(html.unescape(re.sub(r'<[^>]+>', '', s)).translate(HIDE))
    got = re.sub(r'^\[\^\d+\]: .*?(?=\n\n|\Z)', '', body, flags=re.M | re.S)
    got = re.sub(r'^=== .*?===$|\[\^\d+\]|^~$|^\|---\|---\|$| \| \d+$', '', got, flags=re.M)
    got = re.sub(r'^!\[(.*?)\]\(.*?\)$', r'\1', got, flags=re.M)
    got = re.sub(r'^\d+\. (?=본문|S6|빠알리어는)', '', got, flags=re.M)
    got = re.sub(r'^(## |:: |%% |\+\+ |>> |\^\^ |-- |- )', '', got, flags=re.M)
    got = got.replace('**', '').replace('°°', '').replace('|', '')
    srcx = src.replace('|', '')
    print('본문 글자 차례대로 같음:', bare(got) == srcx, len(srcx))
    if bare(got) != srcx:
        import difflib
        a, b = srcx, bare(got)
        for op in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()[:20]:
            if op[0] != 'equal': print(op[0], repr(a[op[1]-15:op[2]+15]), repr(b[op[3]-15:op[4]+15]))
    fs = bare(''.join(html.unescape(re.sub(r'<[^>]+>', '', h)).translate(HIDE) for n, h in sorted(FNHTML.items(), key=lambda x: int(x[0]))))
    fg = bare(''.join(re.sub(r'\[\^\d+\]', '', FN[n]).replace('°°', '').replace('**', '') for n in sorted(FN, key=int)))
    print('각주 글자 같음:', fs == fg, len(FN), '개')
