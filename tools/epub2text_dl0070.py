#!/usr/bin/env python3
"""『알라와까숫따』(DL-0070) 전자책 → content/texts/DL-0070.json
  python3 tools/epub2text_dl0070.py 책.epub [--verify]

전자책만 있는 책(종이책 PDF 없음) — 글자는 전자책 그대로, 쪽 번호가 없으므로 쪽 이름 없는 화면(=== ===).
같은 출판사(불방일) 책 epub2text_dl0068.py 를 바탕으로 함.
종이책 쪽 번호·인쇄본 꼴은 이 다음에 tools/pages_dl0070.py 인쇄본.pdf (2026-12-13).
- 표지는 뺌. 장 이름은 전자책 목차(toc.ncx) 그대로, 표제지(title.xhtml)는 '속표지'.
  예경문 쪽 끝의 '이 책은 … 편집, 재구성한 것입니다.' 문단은 성격이 달라 따로 '책 소개' 화면으로
  (이 책에는 따로 '일러두기' 장이 있어 DL-0068 처럼 '일러두기'로 부를 수 없음).
- 법문 1~16 은 법문마다 한 화면(법문 안 소제목 없음). 법문 머리 그림(img01, '그림 │ 수마나')은 법문마다 맨 위에
  ![#그림](/uploads/DL-0070-img01.jpg), 법보시 명단 쪽 법고 그림(img02)은 ![#그림](/uploads/DL-0070-img02.jpg)
  — 투명 바탕 PNG 를 흰 바탕 JPG 로(밤 화면에서도 보이게).
- 법문 머리 h1(법문 N) → '## ', 날짜(h6.adate) → ':: '.
- 각주: 법문마다(그리고 번역 장에서) 번호가 1부터 다시 시작 — 책 번호 그대로 두고(같은 번호가 여러 장에 있음,
  DL-0044·0048·0055 처럼) 각주는 그 화면 끝에. 각주 상자(div.footnote·p.footnote) 안에서 번호 없이 이어지는 문단은
  앞 각주에 줄을 바꿔 이음(각주 5 의 게송 번역 줄 등). 본문 위첨자 숫자(<sup>1</sup>, 겹친 위첨자 안의 숫자도) → [^n].
- 위첨자 원어·출처(<sup>Āḷavakasutta</sup>, <sup>(Dhp.게송303)</sup>) → °°…°°(기울임). 로마자가 없는 위첨자('(1)'·'(부처님 일대기)')는
  표시 없이 그대로. span.pal_italic → °°…°°, 굵은 이름(span.dotum bold, span.pal_bold, p.dotum bold, p.bold) → **…**.
- 인용 상자(blockquote.quote) → '++ '(들여쓰기). 상자 안 빈 줄로 묶음을 나눔, 출처 줄(p.right) → '>> '.
  '해석'·'대역' 꼬리표(p.quote_kr)는 '**해석**' 굵게 따로 줄 + 텍스트 JSON q_gap: true (불방일 책 지침, 2026-12-13).
- 가운데 맞춤 → ':: ', 오른쪽 맞춤 → '>> ', 표제지 큰 제목(head4) → '^^ ', 표제지 head3 → ':: **…**',
  판권지 책 제목(head3) → 굵게, 쪽 머리(head2: 차례·| 약 어 |·| 일 러 두 기 |) → '## '.
- 차례 → '%% '(쪽 번호 없음), 법문 묶음과 번역·게송 사이 '~'. 약어 표 → '|---|---|' 로 시작하는 머리 줄 없는 표.
  일러두기 번호 목록(ol) → 전자책이 매기는 번호를 '1. ' 글로.
- 수다원 구성요소 ❶~❹ 처럼 둘째 줄이 들여 쓴 이어지는 줄(style text-indent…margin-top:-1em)은 앞 문단에 줄 바꿈으로.
- <p> 밖에 놓인 글(Section0004 '마치 금은 등의 세간 재산이…')도 보통 문단으로.
- 구분 막대 '│'(U+2502, 법보시 명단) → '|' (지침). 보이지 않는 조판 글자(U+200C 등)는 빼고 개수를 알림.
- --verify: 빈칸·표시를 빼고 본문 글자 = 전자책 글자(표지 빼고, 각주 번호 글자 빼고)인지 차례대로 대조.
"""
import html, json, re, sys, zipfile, collections

epub = sys.argv[1]; bk = 'DL-0070'; ED = '전자책 초판'
z = zipfile.ZipFile(epub)
opf = z.read('OEBPS/content.opf').decode()
items = dict(re.findall(r'<item id="([^"]+)" href="([^"]+)"', opf))
items.update({i: h for h, i in re.findall(r'<item href="([^"]+)" id="([^"]+)"', opf)})
spine = [items[i] for i in re.findall(r'<itemref idref="([^"]+)"', opf)]
ncx = z.read('OEBPS/toc.ncx').decode()
NAV = re.findall(r'<text>(.*?)</text>\s*</navLabel>\s*<content src="([^"]+)"', ncx)
HIDDEN = '­​‌‍⁠﻿'
HIDE = dict.fromkeys(map(ord, HIDDEN))
HIDCOUNT = collections.Counter()
IMG = {'img01.png': '![#그림](/uploads/DL-0070-img01.jpg)', 'img02.png': '![#그림](/uploads/DL-0070-img02.jpg)'}


def read(href):
    s = z.read('OEBPS/' + href).decode()
    s = re.search(r'<body[^>]*>(.*)</body>', s, re.S).group(1)
    return re.sub(r'<div style="display: none;">.*?</div>', '', s, flags=re.S)


FNBOX = re.compile(r'<div class="footnote">(?:\s*<div>)?(.*?)(?:</div>\s*)?</div>|<p class="footnote">(.*?)</p>', re.S)

# 각주 상자 → 파일마다 {번호: html}
FNHTML = {}
for href in spine:
    d = FNHTML[href] = {}
    last = None
    for m in FNBOX.finditer(read(href)):
        ps = re.findall(r'<p[^>]*>(.*?)</p>', m.group(1), re.S) if m.group(1) is not None else [m.group(2)]
        for p in ps:
            q = p.translate(HIDE)
            mm = re.match(r'\s*(\d+)\s+(.*)', q, re.S)
            if mm:
                last = mm.group(1); assert last not in d, (href, last); d[last] = mm.group(2)
            else:
                assert last, (href, p[:60]); d[last] += '<br/>' + p   # 번호 없는 문단 = 앞 각주가 이어짐
CUR = None   # 지금 읽는 파일 (각주 번호 확인용)


def sup_digit(m):
    n = m.group(1)
    assert n in FNHTML[CUR], (CUR, n)
    return f'[^{n}]'


def sup(m):
    x = m.group(1)
    if not re.search(r'[A-Za-zĀ-ž]', x):
        return x.strip()
    return f'°°{x.strip()}°°'


def text(s, count=True):
    if count:
        for ch in s:
            if ch in HIDDEN: HIDCOUNT[hex(ord(ch))] += 1
    s = s.translate(HIDE)
    s = re.sub(r'\s*<br\s*/?>\s*', '\x00', s)
    s = re.sub(r'\s*\n\s*', ' ', s)
    s = re.sub(r'<sup[^>]*>\s*(\d+)\s*</sup>', sup_digit, s)          # 각주 번호(겹친 위첨자 안도)
    s = re.sub(r'<sup[^>]*>(.*?)</sup>', sup, s, flags=re.S)
    s = re.sub(r'<span class="pal_italic">(.*?)</span>', r'°°\1°°', s, flags=re.S)
    s = re.sub(r'<span class="(?:dotum bold|pal_bold)">(.*?)</span>', r'**\1**', s, flags=re.S)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s).replace('\xa0', ' ').replace('│', '|')
    s = re.sub(r'[ \t]+', ' ', s).strip().replace(' \x00', '\x00').replace('\x00 ', '\x00')
    s = s.replace('°°°°', '')
    s = re.sub(r'°°([^°]*?)(\[\^\d+\])°°', r'°°\1°°\2', s)   # 겹친 위첨자 안 각주 번호는 기울임 밖으로
    return s.replace('\x00', '\n')


PAR = re.compile(r'<blockquote[^>]*>.*?</blockquote>|<div class="footnote">(?:\s*<div>.*?</div>\s*)?.*?</div>|<table.*?</table>|<ol[^>]*>.*?</ol>'
                 r'|<img [^>]*>|<(?:p|h\d)[^>]*>.*?</(?:p|h\d)>', re.S)
pages = []   # [장 이름 또는 None, [문단]]
RENAME = {'Text/title.xhtml': '속표지'}
CH = {}
for title, src in NAV:
    f, _, a = src.partition('#')
    CH.setdefault(f, []).append((title, a))


def new(ch=None):
    pages.append([ch, []])


FNS = []   # 화면마다 (파일, 그 화면에 나온 각주 번호)
for href in spine:
    if href == 'Text/cover.xhtml': continue
    CUR = href
    nav = CH.get(href, [])
    body = read(href)
    chap = RENAME.get(href) or next((t for t, a in nav if not a), None)
    assert chap, href
    new(chap)
    pos = 0
    toks = []
    for m in PAR.finditer(body):
        loose = re.sub(r'<[^>]+>', '', body[pos:m.start()]).strip()
        if loose: toks.append('<p>' + body[pos:m.start()].strip() + '</p>')
        toks.append(m.group(0)); pos = m.end()
    assert not re.sub(r'<[^>]+>', '', body[pos:]).strip(), (href, body[pos:][:80])
    for tag in toks:
        P = pages[-1][1]
        if tag.startswith('<img'):
            nm = re.search(r'Images/([^"]+)"', tag).group(1); P.append(IMG[nm]); continue
        if tag.startswith('<div') or tag.startswith('<p class="footnote"'):
            continue   # 각주 상자는 화면 끝에
        if tag.startswith('<table'):
            rows = ['|---|---|']
            for tr in re.findall(r'<tr>(.*?)</tr>', tag, re.S):
                tds = [text(td) for td in re.findall(r'<td[^>]*>(.*?)</td>', tr, re.S)]
                rows.append('| ' + ' | '.join(tds) + ' |')
            P.append('\n'.join(rows)); continue
        if tag.startswith('<ol'):
            for i, li in enumerate(re.findall(r'<li>(.*?)</li>', tag, re.S), 1):
                P.append(f'{i}. ' + text(li))
            continue
        if tag.startswith('<blockquote'):
            cur = []
            def flush():
                global cur
                if cur: P.append('++ ' + '\n'.join(cur)); cur = []
            for a, t in re.findall(r'<p([^>]*)>(.*?)</p>', tag, re.S):
                t = text(t)
                if not t: flush(); continue
                if 'class="right"' in a:
                    flush(); P.append('>> ' + t); continue
                if 'bold' in a and 'dotum' in a:
                    if cur not in (['**해석**'], ['**대역**']): flush()   # '해석' 머리 다음 바로 말하는 이면 머리와 한 묶음
                    cur.append('**' + t + '**'); continue
                if 'quote_kr' in a and t in ('해석', '대역'):
                    flush(); cur.append('**' + t + '**'); continue   # 해석·대역 꼬리표: 굵게 따로 줄 (불방일 책 지침 2026-12-13)
                if href == 'Text/DharmaPatronsList.xhtml' and re.search(r'class="[^"]*\bpal\b', a):
                    flush()      # 법보시 회향: 빠알리 줄 + 한국어 줄 = 한 문단
                cur.append(t)
            flush()
            if href == 'Text/gatha.xhtml':   # 게송 장: 전자책이 줄마다 가운데 맞춤
                P[:] = [':: ' + x[3:] if x.startswith('++ ') else x for x in P]
            continue
        a = re.match(r'<(?:p|h\d)([^>]*)>', tag).group(1)
        cls = (re.search(r'class="([^"]*)"', a) or [None, ''])[1].split()
        inner = re.sub(r'^<(?:p|h\d)[^>]*>|</(?:p|h\d)>$', '', tag)
        t = text(inner)
        if not t:
            if href in ('Text/namotassa.xhtml', 'Text/contents.xhtml'): P.append(None)   # 빈 줄로 묶음 나눔
            continue
        if href == 'Text/contents.xhtml' and 'quote_link_c' in cls:
            if P and P[-1] and P[-1].startswith('%% '): P[-1] += '\n' + t
            elif P and P[-1] is None and len(P) > 1 and P[-2].startswith('%% '): P.pop(); P[-1] += '\n~\n' + t
            else: P.append('%% ' + t)
        elif 'head2' in cls:
            P.append('## ' + t)
        elif 'adate' in cls:
            P.append(':: ' + t)
        elif 'head4' in cls:
            P.append('^^ ' + t)
        elif 'head3' in cls:
            P.append('**' + t + '**' if href == 'Text/copyright.xhtml' else ':: ' + '\n'.join('**' + x.strip('*') + '**' for x in t.split('\n')))
        elif 'right' in cls:
            P.append('>> ' + t)
        elif 'center' in cls:
            P.append(':: ' + t)
        elif 'bold' in cls:
            P.append('**' + t + '**')
        elif 'margin-top:-1em' in a:     # ❶ 친근현선(…), / 참사람들을 … — 둘째 줄
            assert P and P[-1] and P[-1][0] in '❶❷❸❹', P[-1]
            P[-1] += '\n' + t
        elif href == 'Text/namotassa.xhtml':
            new('책 소개'); pages[-1][1].append(t)   # 예경문 쪽 끝 문단 → 따로
        else:
            P.append(t)

# 가운데 맞춤 줄이 이어지면(예경문·속표지) 한 문단으로
for pg in pages:
    out = []
    for p in pg[1]:
        if p and p.startswith(':: ') and out and out[-1] and out[-1].startswith(':: ') and pg[0] in ('예경문',):
            out[-1] += '\n' + p[3:]
        else:
            out.append(p)
    pg[1] = [p for p in out if p]

# 각주는 그 화면 끝에 — 화면이 어느 파일인지 다시 셈
fi = 0
order = [h for h in spine if h != 'Text/cover.xhtml']
scr_file = []
for h in order:
    scr_file.append(h)
    if h == 'Text/namotassa.xhtml': scr_file.append(h)
assert len(scr_file) == len(pages), (len(scr_file), len(pages))
total = 0
for pg, h in zip(pages, scr_file):
    ns = re.findall(r'\[\^(\d+)\]', '\n'.join(pg[1]))
    assert len(ns) == len(set(ns)), (h, ns)
    if ns or FNHTML[h]:
        assert sorted(ns, key=int) == sorted(FNHTML[h], key=int), (h, ns, sorted(FNHTML[h]))
    CUR = h
    pg[1] += [f'[^{n}]: {text(FNHTML[h][n])}' for n in ns]; total += len(ns)

toc = [{'title': ch, 'page': i, 'sub': False} for i, (ch, _) in enumerate(pages, 1)]
body = ''.join('=== ===\n' + '\n\n'.join(p) + '\n\n' for _, p in pages).rstrip() + '\n'
out = {'book': bk, 'edition': ED, 'q_gap': True, 'toc': toc,
       'images': [{'image': '/uploads/DL-0070-img01.jpg', 'caption': ''}, {'image': '/uploads/DL-0070-img02.jpg', 'caption': ''}],
       'body': body}
with open(f'content/texts/{bk}.json', 'w') as f:
    json.dump(out, f, ensure_ascii=False, indent=2); f.write('\n')
print(len(pages), '화면', total, '각주', len(toc), '장', '보이지 않는 글자', dict(HIDCOUNT))

if '--verify' in sys.argv:
    bare = lambda s: re.sub(r'\s+', '', s)
    src = ''
    for href in order:
        s = read(href)
        s = FNBOX.sub('', s)
        s = re.sub(r'<sup[^>]*>\s*\d+\s*</sup>', '', s)
        src += bare(html.unescape(re.sub(r'<[^>]+>', '', s)).translate(HIDE).replace('│', '|'))
    got = re.sub(r'^\[\^\d+\]: .*?(?=\n\n|\Z)', '', body, flags=re.M | re.S)
    got = re.sub(r'^=== ===$|\[\^\d+\]|^~$|^\|---\|---\|$|^!\[#그림\]\(/uploads/[^)]*\)$', '', got, flags=re.M)
    got = re.sub(r'^(## |:: |%% |\+\+ |>> |\^\^ )', '', got, flags=re.M).replace('**', '').replace('°°', '')
    got = re.sub(r'(?m)^\d\. (?=본문|M85|대역할|빠알리어는|반복|인용문)', '', got)          # 일러두기 번호(전자책이 매김)
    got = re.sub(r'(?m)^\| (.*?) \| (.*?) \|$', r'\1\2', got)                         # 약어 표
    print('본문 글자 차례대로 같음:', bare(got) == src, len(src))
    if bare(got) != src:
        import difflib
        a, b = src, bare(got)
        for op in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
            if op[0] != 'equal': print(op[0], repr(a[op[1]-15:op[2]+15]), repr(b[op[3]-15:op[4]+15]))
    fs = fg = ''
    for h in order:
        for n in sorted(FNHTML[h], key=int):
            fs += bare(html.unescape(re.sub(r'<[^>]+>', '', FNHTML[h][n])).translate(HIDE))
    fg = bare(''.join(re.sub(r'\[\^\d+\]: ', '', p).replace('°°', '').replace('**', '')
                      for p in re.findall(r'(?ms)^\[\^\d+\]: .*?(?=\n\n|\Z)', body)))
    print('각주 글자 같음:', fs == fg, total, '개')
