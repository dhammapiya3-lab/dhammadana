#!/usr/bin/env python3
"""『통나무 비유경』(DL-0068) 전자책 → content/texts/DL-0068.json
  python3 tools/epub2text_dl0068.py 책.epub [--verify]

전자책만 있는 책(종이책 PDF 없음) — 글자는 전자책 그대로, 쪽 번호가 없으므로 쪽 이름 없는 화면(=== ===).
- 표지는 뺌. 장 이름은 전자책 목차(toc.ncx) 그대로, 목차에 책 제목으로 적힌 표제지(title.xhtml)는 '속표지'.
  예경문 쪽 끝의 '이 책은 … 편집 재구성한 것입니다.' 문단은 성격이 달라 따로 '일러두기' 화면으로.
- 법문 1~4 는 소제목(head2)마다 새 화면 — 각주가 그 소제목 화면 끝에 오게. 목차의 아랫단계 항목(sub)은 그 화면.
- 각주: 본문 위첨자 숫자(<sup>1</sup>, 'Dhanañcaya 15' 처럼 빠알리 위첨자 끝에 붙은 번호도) → [^n],
  각주 상자(div.footnote)의 문단마다 [^n]: 로 그 화면 끝에.
- 빠알리 위첨자(대역의 낱말 풀이 <sup>bhagavā</sup>세존께서는, 한글 뒤 원어 <sup>Dārukkhandhopamasutta</sup>) → °°…°°(기울임).
  한자만 있는 위첨자(六內入處·漏盡通·不死)는 표시 없이 그대로. 본문 크기의 빠알리 줄·낱말(class pal, span id=pal)은 표시 없이 그대로.
- 인용 상자(blockquote.quote) → '++ '(들여쓰기). 상자 안 빈 줄(<p>&#160;</p>)로 묶음을 나눔 —
  빠알리 줄 / '대역' + 대역 글 / 게송 연은 줄 바꿈으로 한 문단.
- 소제목 head2·head3 → '## ', 마치며의 head1('■ 법문') → 굵게, 판권지 head3 책 제목 → 굵게, class right → '>> ',
  가운데 맞춤(center) → ':: ', 표제지 큰 제목(head4) → '^^ ', 굵은 이름(#dotumBold) → **…**.
- 차례 쪽 → '%% ' (쪽 번호 없음 — 전자책), 법문 묶음 사이 '~', 아랫단계는 '- '.
- --verify: 빈칸·표시를 빼고 본문 글자 = 전자책 글자(표지 빼고, 각주 번호 글자 빼고)인지 차례대로 대조.
"""
import html, json, re, sys, zipfile

epub = sys.argv[1]; bk = 'DL-0068'; ED = '전자책 초판'
z = zipfile.ZipFile(epub)
opf = z.read('OEBPS/content.opf').decode()
items = dict(re.findall(r'<item id="([^"]+)" href="([^"]+)"', opf))
items.update({i: h for h, i in re.findall(r'<item href="([^"]+)" id="([^"]+)"', opf)})
spine = [items[i] for i in re.findall(r'<itemref idref="([^"]+)"', opf)]
ncx = z.read('OEBPS/toc.ncx').decode()
NAV = re.findall(r'<text>(.*?)</text>\s*</navLabel>\s*<content src="([^"]+)"', ncx)
HIDE = dict.fromkeys(map(ord, '­​⁠﻿'))


def read(href):
    s = z.read('OEBPS/' + href).decode()
    s = re.search(r'<body[^>]*>(.*)</body>', s, re.S).group(1)
    return re.sub(r'<div style="display: none;">.*?</div>', '', s, flags=re.S)   # 숨긴 h1·h2 (전자책 목차용)


# 각주 상자 → 번호: 글
FN, FNHTML = {}, {}
for href in spine:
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
    t = re.match(r'(.*?)\s+(\d+)\s*$', x, re.S)
    if t and t.group(2) in FNHTML:
        return f'°°{t.group(1).strip()}°°[^{t.group(2)}]'
    if not re.search(r'[A-Za-z]', x):
        return x.strip()    # 한자 풀이(六內入處)는 기울이지 않고 그대로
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


for n, h in FNHTML.items():
    FN[n] = text(h)

PAR = re.compile(r'<blockquote[^>]*>.*?</blockquote>|<div class="footnote">.*?</div>|<(?:p|h\d)[^>]*>.*?</(?:p|h\d)>|<ul class="nav">.*</ul>', re.S)
pages = []   # [chapter title or None, sub title or None, [paragraphs]]
RENAME = {'Text/title.xhtml': '속표지'}
CH = {}
for title, src in NAV:
    f, _, a = src.partition('#')
    CH.setdefault(f, []).append((title, a))


def new(ch=None, sub=None):
    pages.append([ch, sub, []])


for href in spine:
    if href == 'Text/cover.xhtml': continue
    nav = CH.get(href, [])
    body = read(href)
    chap = RENAME.get(href) or next((t for t, a in nav if not a), None)
    new(chap)
    subs = {a: t for t, a in nav if a}
    for m in PAR.finditer(body):
        tag = m.group(0)
        P = pages[-1][2]
        if tag.startswith('<ul'):      # 차례
            lines = []
            for item in re.finditer(r'<li( style="padding-bottom:1em;")?>\s*<a[^>]*>(.*?)</a>|</ul></li>', tag):
                if item.group(0) == '</ul></li>':
                    lines.append('~'); continue
                t = text(item.group(2))
                lines.append(('- ' if t.startswith('•') else '') + t)
            P.append('%% ' + '\n'.join(lines))
            continue
        if tag.startswith('<div'):
            continue   # 각주 상자는 화면 끝에
        if tag.startswith('<blockquote'):
            groups, cur = [], []
            for a, t in re.findall(r'<p([^>]*)>(.*?)</p>', tag, re.S):
                t = text(t)
                if not t:
                    if cur: groups.append(cur); cur = []
                    continue
                cur.append(t)
            if cur: groups.append(cur)
            P.extend('++ ' + '\n'.join(g) for g in groups)
            continue
        a = re.match(r'<(?:p|h\d)([^>]*)>', tag).group(1)
        cls = (re.search(r'class="([^"]*)"', a) or [None, ''])[1].split()
        idm = re.search(r'id="([^"]+)"', a)
        t = text(re.sub(r'^<(?:p|h\d)[^>]*>|</(?:p|h\d)>$', '', tag))
        if not t:
            if href == 'Text/namotassa.xhtml': P.append(None)   # 예경문: 빈 줄로 빠알리 묶음·한국어 묶음을 나눔
            continue
        if 'head2' in cls and not idm:   # 차례 쪽 머리 '■ 차례'
            P.append('## ' + t)
        elif 'head2' in cls:            # 소제목 → 새 화면
            sub = subs.get(idm.group(1)) if idm else None
            assert sub == t, (sub, t)
            new(None, sub); pages[-1][2].append('## ' + t)
        elif 'head3' in cls:
            P.append(('**' + t + '**') if href == 'Text/copyright.xhtml' else '## ' + t)
        elif 'head1' in cls:
            P.append('**' + t + '**')
        elif 'head4' in cls:
            P.append('^^ ' + t)
        elif 'right' in cls:
            P.append('>> ' + t)
        elif 'center' in cls:
            P.append(':: ' + t)
        elif href == 'Text/namotassa.xhtml':
            new('일러두기'); pages[-1][2].append(t)   # 예경문 쪽 끝 문단 → 따로
        else:
            P.append(t)

# 가운데 맞춤 줄이 이어지면(예경문) 한 문단으로
for pg in pages:
    out = []
    for p in pg[2]:
        if p and p.startswith(':: ') and out and out[-1] and out[-1].startswith(':: ') and pg[0] == '예경문':
            out[-1] += '\n' + p[3:]
        else:
            out.append(p)
    pg[2] = [p for p in out if p]

# 각주는 그 화면 끝에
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
out = {'book': bk, 'edition': ED, 'toc': toc, 'images': [], 'body': body}
with open(f'content/texts/{bk}.json', 'w') as f:
    json.dump(out, f, ensure_ascii=False, indent=2); f.write('\n')
print(len(pages), '화면', len(FN), '각주', len([t for t in toc if not t['sub']]), '장')

if '--verify' in sys.argv:
    bare = lambda s: re.sub(r'\s+', '', s)
    src = ''
    for href in spine:
        if href == 'Text/cover.xhtml': continue
        s = read(href)
        s = re.sub(r'<div class="footnote">.*?</div>', '', s, flags=re.S)
        s = re.sub(r'<sup[^>]*>\s*\d+\s*</sup>', '', s)
        s = re.sub(r'(<sup[^>]*>[^<]*?)\s+\d+\s*</sup>', r'\1</sup>', s)
        src += bare(html.unescape(re.sub(r'<[^>]+>', '', s)).translate(HIDE))
    got = re.sub(r'^\[\^\d+\]: .*?(?=\n\n|\Z)', '', body, flags=re.M | re.S)
    got = re.sub(r'^=== ===$|\[\^\d+\]|^~$', '', got, flags=re.M)
    got = re.sub(r'^(## |:: |%% |\+\+ |>> |\^\^ |- )', '', got, flags=re.M).replace('**', '').replace('°°', '')
    print('본문 글자 차례대로 같음:', bare(got) == src, len(src))
    if bare(got) != src:
        import difflib
        a, b = src, bare(got)
        for op in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op[0] != 'equal': print(op[0], repr(a[op[1]-10:op[2]+10]), repr(b[op[3]-10:op[4]+10]))
    fs = bare(''.join(html.unescape(re.sub(r'<[^>]+>', '', h)).translate(HIDE) for n, h in sorted(FNHTML.items(), key=lambda x: int(x[0]))))
    fg = bare(''.join(re.sub(r'\[\^\d+\]', '', FN[n]).replace('°°', '') for n in sorted(FN, key=int)))
    print('각주 글자 같음:', fs == fg, len(FN), '개')
