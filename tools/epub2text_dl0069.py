#!/usr/bin/env python3
"""『어려운 것 네 가지』(DL-0069) 전자책 → content/texts/DL-0069.json
  python3 tools/epub2text_dl0069.py 책.epub [--verify]

전자책만 있는 책(종이책 PDF 없음) — 글자는 전자책 그대로, 쪽 번호가 없으므로 쪽 이름 없는 화면(=== ===).
(같은 출판사 책 epub2text_dl0068.py 를 바탕으로 이 전자책 모양에 맞춤)
- 표지(cover.xhtml)와 뒤표지(Section0013 — 매뉴얼 '넣지 않을 것')는 뺌.
  장 이름은 전자책 목차(toc.ncx) 그대로, 목차에 없는 표제지(title.xhtml)는 '속표지'.
  <p> 없이 놓인 글 줄 3곳(Section0003·0004·0005)은 보통 문단으로.
  목차에 없는 Section0014(60세 사진·'이 책은 … 기획되었습니다' 글)는 앞 장 '우 소다나 사야도'에 이어지는 화면.
- 법문 1~11: 본문 소제목(h2~h5, id 가 있는 것)마다 새 화면 — 각주가 그 소제목 화면 끝에 오게. 목차 아랫단계(sub)는 그 화면.
  보이는 'h1 법문 N'(장 제목과 같음)과 '■ 차례' 같은 장 첫 줄은 '## '(읽기 화면이 장 제목과 같은 글은 숨김).
- 각주: 본문 위첨자 숫자(<sup>2</sup>) → [^n], 각주 상자(div.footnote)의 문단마다 [^n]: 로 그 화면 끝에.
- 위첨자 원어·출처(<sup>Bārāṇasī</sup>, <sup>(Dhp.182 일화)</sup>) → °°…°°(기울임). 본문 크기의 빠알리 줄·낱말(class pal)은 표시 없이.
- 인용 상자(blockquote.quote) → '++ '. 상자 안 빈 줄(<p>&#160;</p>)과 '해석'·'대역' 꼬리표(quote_kr)에서 묶음을 나눔
  (빠알리 줄 / '해석'·'대역' + 글 / 게송 연은 줄 바꿈으로 한 문단). 상자 안 출처 줄(pal right) → '>> '.
- class right(날짜·서명) → '>> ', center → ':: '(예경문·속표지는 이어진 줄을 한 문단), 표제지 큰 제목(head5) → '^^ ',
  굵은 이름(#dotumBold) → **…**, 마치며의 '■ 법문'·'■ 옮김'·'■ 법보시 명단'(head1) → 굵게, 판권지 책 제목(head3) → 굵게.
- 약어 표(table) → '| 약어 | 풀이 |' 줄(맨 앞 '|---|---|' — 머리 줄 없는 표, 첫 줄이 굵은 머리로 보이지 않게), 번호 목록(ol) → '1. …'(전자책이 화면에 매기는 번호를 글로), <br/> 는 줄 바꿈.
- 사진 두 장(age25·age60) → public/uploads/DL-0069-age25.jpg·age60.jpg, 설명은 전자책 그림 설명(figcaption) 그대로 보임.
- 차례 쪽 → '%% '(쪽 번호 없음 — 전자책): 첫 단계는 그대로, '•' 줄은 '- ', '◦' 줄은 '-- ', 전자책이 띄운 자리(li padding)는 '~'.
- 보이지 않는 조판 글자(U+00AD·U+200B·U+2060·U+FEFF)는 빼고, 줄 바꿈 없는 빈칸은 빈칸으로.
- --verify: 빈칸·표시를 빼고 본문 글자 = 전자책 글자(표지·뒤표지·그림 대체 글 빼고, 각주 번호 글자 빼고,
  목록 번호 '1.' 더한 것 빼고)인지 차례대로 대조, 각주 글자도 대조.
"""
import html, json, os, re, sys, zipfile
from html.parser import HTMLParser

epub = sys.argv[1]; bk = 'DL-0069'; ED = '전자책 초판'
z = zipfile.ZipFile(epub)
opf = z.read('OEBPS/content.opf').decode()
items = dict(re.findall(r'<item id="([^"]+)" href="([^"]+)"', opf))
items.update({i: h for h, i in re.findall(r'<item href="([^"]+)" id="([^"]+)"', opf)})
spine = [items[i] for i in re.findall(r'<itemref idref="([^"]+)"', opf)]
SKIP = {'Text/cover.xhtml', 'Text/Section0013.xhtml'}
ncx = z.read('OEBPS/toc.ncx').decode()
NAV = re.findall(r'<text>(.*?)</text>\s*</navLabel>\s*<content src="([^"]+)"', ncx)
HIDE = dict.fromkeys(map(ord, '­​⁠﻿'))


def read(href):
    s = z.read('OEBPS/' + href).decode()
    s = re.search(r'<body[^>]*>(.*)</body>', s, re.S).group(1)
    # <p> 없이 body 바로 아래 놓인 글 줄(Section0003·0004·0005 한 줄씩) → 보통 문단
    s = re.sub(r'(?m)^  ([^<\s][^\n]*?)\s*$', r'  <p>\1</p>', s)
    return re.sub(r'<div style="display: none;">.*?</div>', '', s, flags=re.S)   # 숨긴 h1 (전자책 목차용)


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
    """차례 ul.nav → 줄 목록 (단계, 글, 위 간격, 아래 간격)"""
    def __init__(s):
        super().__init__(); s.lines = []; s.depth = -1; s.stack = []; s.buf = None

    def handle_starttag(s, tag, at):
        at = dict(at)
        if tag == 'ul': s.depth += 1
        elif tag == 'li':
            st = at.get('style', '')
            top = 'padding:1em' in st; bot = 'padding-bottom:1em' in st or top
            s.stack.append(bot)
            s.lines.append([s.depth, '', top, False])
        elif tag == 'a': s.buf = ''

    def handle_endtag(s, tag):
        if tag == 'ul': s.depth -= 1
        elif tag == 'a':
            s.lines[-1][1] = s.buf; s.buf = None
        elif tag == 'li':
            if s.stack.pop(): s.lines[-1][3] = True

    def handle_data(s, d):
        if s.buf is not None: s.buf += d


def toc_par(tag):
    t = Toc(); t.feed(tag)
    out = []; gap = False
    for depth, tx, top, bot in t.lines:
        tx = text(html.escape(tx))
        if (gap or top) and out and out[-1] != '~': out.append('~')
        out.append(('- ' if tx.startswith('•') else '-- ' if tx.startswith('◦') else '') + tx)
        gap = bot
    return '%% ' + '\n'.join(out)


PAR = re.compile(r'<blockquote[^>]*>.*?</blockquote>|<div class="footnote">.*?</div>|<figure>.*?</figure>'
                 r'|<table.*?</table>|<ol[^>]*>.*?</ol>|<ul class="nav">.*</ul>'
                 r'|<(p|h\d)[^>]*>.*?</\1>', re.S)
pages = []   # [chapter, sub, [paragraphs]]
RENAME = {'Text/title.xhtml': '속표지'}
CH = {}
for title, src in NAV:
    f, _, a = src.partition('#')
    CH.setdefault(f, []).append((title, a))
IMAGES = []


def new(ch=None, sub=None):
    pages.append([ch, sub, []])


def cls_of(a):
    return (re.search(r'class="([^"]*)"', a) or [None, ''])[1].split()


for href in spine:
    if href in SKIP: continue
    nav = CH.get(href, [])
    body = read(href)
    chap = RENAME.get(href) or next((t for t, a in nav if not a), None)
    if chap or not pages: new(chap)
    else: new()          # Section0014: 앞 장에 이어지는 화면
    first = True
    for m in PAR.finditer(body):
        tag = m.group(0)
        P = pages[-1][2]
        if tag.startswith('<ul'):
            P.append(toc_par(tag)); continue
        if tag.startswith('<div'):
            continue   # 각주 상자는 화면 끝에
        if tag.startswith('<figure'):
            src = re.search(r'src="\.\./Images/([^"]+)"', tag).group(1)
            cap = text(re.search(r'<figcaption>(.*?)</figcaption>', tag, re.S).group(1))
            name = f'/uploads/{bk}-{os.path.splitext(src)[0]}.jpg'
            IMAGES.append((src, name, cap))
            P.append(f'![{cap}]({name})'); continue
        if tag.startswith('<table'):
            rows = []
            for tr in re.findall(r'<tr>(.*?)</tr>', tag, re.S):
                cells = [text(c) for c in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
                rows.append('| ' + ' | '.join(cells) + ' |')
            P.append('\n'.join(['|---|---|'] + rows)); continue   # 구분 줄로 시작 = 머리 줄 없는 표
        if tag.startswith('<ol'):
            for i, li in enumerate(re.findall(r'<li>(.*?)</li>', tag, re.S), 1):
                P.append(f'{i}. ' + text(li))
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
                cur.append(t)
            if cur: groups.append(cur)
            P.extend(g if isinstance(g, str) else '++ ' + '\n'.join(g) for g in groups)
            continue
        a = re.match(r'<(?:p|h\d)([^>]*)>', tag).group(1)
        c = cls_of(a)
        idm = re.search(r'id="([^"]+)"', a)
        hx = re.match(r'<h(\d)', tag)
        t = text(re.sub(r'^<(?:p|h\d)[^>]*>|</(?:p|h\d)>$', '', tag))
        if not t:
            if href in ('Text/namotassa.xhtml', 'Text/title.xhtml'): P.append(None)   # 빈 줄로 묶음 나눔
            continue
        if hx and hx.group(1) == '1':            # 보이는 '법문 N' — 장 제목과 같음
            P.append('## ' + t)
        elif hx and idm:                         # 소제목 → 새 화면
            new(None, t); pages[-1][2].append('## ' + t)
        elif t.startswith('■ ') and href != 'Text/Section0012.xhtml':
            P.append('## ' + t)                  # 장 첫 줄 '■ 차례' 등
        elif 'head1' in c:
            P.append('**' + t + '**')
        elif 'head3' in c:
            P.append('**' + t + '**')
        elif 'head5' in c:
            P.append('^^ ' + t)
        elif 'right' in c:
            P.append('>> ' + t)
        elif 'center' in c:
            P.append(':: ' + t)
        else:
            P.append(t)
        first = False

# 이어진 가운데 맞춤 줄은 한 문단으로 (예경문·속표지)
for pg in pages:
    out = []
    for p in pg[2]:
        if p and p.startswith(':: ') and out and out[-1] and out[-1].startswith(':: '):
            out[-1] += '\n' + p[3:]
        else:
            out.append(p)
    pg[2] = [p for p in out if p]

used = []
for pg in pages:
    ns = re.findall(r'\[\^(\d+)\]', '\n'.join(pg[2]))
    pg[2] += [f'[^{n}]: {FN[n]}' for n in ns]; used += ns
assert sorted(used, key=int) == sorted(FN, key=int) and len(used) == len(set(used)), (used, sorted(FN))

toc = []
for i, (ch, sub, _) in enumerate(pages, 1):
    if ch: toc.append({'title': ch, 'page': i, 'sub': False})
    if sub: toc.append({'title': sub, 'page': i, 'sub': True})
body = ''.join('=== ===\n' + '\n\n'.join(p) + '\n\n' for _, _, p in pages).rstrip() + '\n'

# 사진
from PIL import Image
imgs = []
for src, name, cap in IMAGES:
    from io import BytesIO
    im = Image.open(BytesIO(z.read('OEBPS/Images/' + src))).convert('RGB')
    im.save('public' + name, quality=88)
    imgs.append({'image': name, 'caption': cap})

out = {'book': bk, 'edition': ED, 'toc': toc, 'images': imgs, 'body': body}
with open(f'content/texts/{bk}.json', 'w') as f:
    json.dump(out, f, ensure_ascii=False, indent=2); f.write('\n')
print(len(pages), '화면', len(FN), '각주', len([t for t in toc if not t['sub']]), '장', len(toc) - len([t for t in toc if not t['sub']]), '소제목')

if '--verify' in sys.argv:
    bare = lambda s: re.sub(r'\s+', '', s)
    src = ''
    for href in spine:
        if href in SKIP: continue
        s = read(href)
        s = re.sub(r'<div class="footnote">.*?</div>', '', s, flags=re.S)
        s = re.sub(r'<sup[^>]*>\s*\d+\s*</sup>', '', s)
        src += bare(html.unescape(re.sub(r'<[^>]+>', '', s)).translate(HIDE))
    got = re.sub(r'^\[\^\d+\]: .*?(?=\n\n|\Z)', '', body, flags=re.M | re.S)
    got = re.sub(r'^=== ===$|\[\^\d+\]|^~$|^\|---\|---\|$', '', got, flags=re.M)
    got = re.sub(r'^!\[(.*?)\]\(.*?\)$', r'\1', got, flags=re.M)
    got = re.sub(r'^\d+\. (?=본문|S6|빠알리어는)', '', got, flags=re.M)
    got = re.sub(r'^(## |:: |%% |\+\+ |>> |\^\^ |-- |- )', '', got, flags=re.M)
    got = got.replace('**', '').replace('°°', '').replace('|', '')
    srcx = src.replace('|', '')
    print('본문 글자 차례대로 같음:', bare(got) == srcx, len(srcx))
    if bare(got) != srcx:
        import difflib
        a, b = srcx, bare(got)
        for op in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op[0] != 'equal': print(op[0], repr(a[op[1]-15:op[2]+15]), repr(b[op[3]-15:op[4]+15]))
    fs = bare(''.join(html.unescape(re.sub(r'<[^>]+>', '', h)).translate(HIDE) for n, h in sorted(FNHTML.items(), key=lambda x: int(x[0]))))
    fg = bare(''.join(re.sub(r'\[\^\d+\]', '', FN[n]).replace('°°', '').replace('**', '') for n in sorted(FN, key=int)))
    print('각주 글자 같음:', fs == fg, len(FN), '개')
    print('보이지 않는 조판 글자:', {hex(k): sum(z.read('OEBPS/' + h).decode().count(chr(k)) for h in spine) for k in HIDE})
