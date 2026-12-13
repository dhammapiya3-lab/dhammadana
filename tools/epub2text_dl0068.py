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
RENAME = {'Text/title.xhtml': '속표지'}
CH = {}
for title, src in NAV:
    f, _, a = src.partition('#')
    CH.setdefault(f, []).append((title, a))

# ── 1) 전자책 → 문단 목록 (장·소제목 표시를 붙여서) ──
units = []          # {'t': 문단, 'ch': 장 이름(이 문단에서 장이 시작), 'sub': 소제목, 'href': 파일}
pend = [None]


def add(t, sub=None, href=''):
    if t is None and not href == 'Text/TableOfContents.xhtml':   # 빈 줄 표시는 장 이름을 가져가지 않음
        units.append({'t': None, 'ch': None, 'sub': None, 'href': href}); return
    units.append({'t': t, 'ch': pend[0], 'sub': sub, 'href': href}); pend[0] = None


TOCU = None
for href in spine:
    if href == 'Text/cover.xhtml': continue
    nav = CH.get(href, [])
    body = read(href)
    pend[0] = RENAME.get(href) or next((t for t, a in nav if not a), None)
    subs = {a: t for t, a in nav if a}
    after_head1 = False
    for m in PAR.finditer(body):
        tag = m.group(0)
        if tag.startswith('<ul'):      # 차례 — 쪽 번호는 쪽을 정한 뒤에 넣음
            add(None, href=href); TOCU = units[-1]; TOCU['toc'] = tag
            continue
        if tag.startswith('<div'):
            continue   # 각주 상자는 그 쪽 끝에
        if tag.startswith('<blockquote'):
            groups, cur = [], []
            for a, t in re.findall(r'<p([^>]*)>(.*?)</p>', tag, re.S):
                t = text(t)
                if not t:
                    if cur: groups.append(cur); cur = []
                    continue
                cur.append((a, t))
            if cur: groups.append(cur)
            for g in groups:
                pali = any('pal' in a.split('class="')[-1].split('"')[0].split() for a, _ in g)
                lab = 'quote_kr' in g[0][0]
                lines = ['**' + t + '**' if 'quote_kr' in a else t for a, t in g]
                if href == 'Text/Section0007.xhtml':
                    add(':: ' + '\n'.join(lines), href=href)        # 회향 — 인쇄본처럼 가운데
                elif pali or lab:
                    add('\n'.join(lines), href=href)                # 빠알리 줄·대역 — 인쇄본처럼 들여 쓰지 않음
                else:
                    add('++ ' + '\n'.join(lines), href=href)        # 게송 — 들여쓰기
            continue
        a = re.match(r'<(?:p|h\d)([^>]*)>', tag).group(1)
        cls = (re.search(r'class="([^"]*)"', a) or [None, ''])[1].split()
        idm = re.search(r'id="([^"]+)"', a)
        t = text(re.sub(r'^<(?:p|h\d)[^>]*>|</(?:p|h\d)>$', '', tag))
        if not t:
            if href == 'Text/namotassa.xhtml': add(None, href=href)   # 예경문: 빈 줄로 빠알리 묶음·한국어 묶음을 나눔
            continue
        if 'head2' in cls and not idm:   # 차례 쪽 머리 '■ 차례'
            add('## ' + t, href=href)
        elif 'head2' in cls:
            sub = subs.get(idm.group(1)) if idm else None
            assert sub == t, (sub, t)
            add('## ' + t, sub=sub, href=href)
        elif 'head3' in cls:
            add(('**' + t + '**') if href == 'Text/copyright.xhtml' else '## ' + t, href=href)
        elif 'head1' in cls:
            add('**' + t + '**', href=href); after_head1 = True; continue
        elif 'head4' in cls:
            add('^^ ' + t, href=href)
        elif 'right' in cls:
            add('>> ' + t, href=href)
        elif 'center' in cls:
            add(':: ' + t, href=href)
        elif href == 'Text/namotassa.xhtml':
            pend[0] = '일러두기'; add(t, href=href)   # 예경문 쪽 끝 문단 → 따로 (인쇄본도 따로 쪽)
        elif href == 'Text/Section0007.xhtml' and after_head1 and '|' not in t:
            add('**' + t + '**', href=href)          # 마치며 '■ 법문' 바로 아래 이름 줄 — 인쇄본처럼 굵게
        elif href == 'Text/Section0007.xhtml' and re.match(r'[^|]{1,12} \| ', t):
            k, _, v = t.partition(' | '); add('**' + k + '** | ' + v, href=href)   # 법보시 명단 '법문 | …' — 인쇄본처럼 앞말 굵게
        else:
            add(t, href=href)
        after_head1 = False

# 예경문: 빈 줄 사이 가운데 맞춤 줄들은 한 문단으로
out = []
for u in units:
    if u['t'] and u['t'].startswith(':: ') and out and out[-1]['t'] and out[-1]['t'].startswith(':: ') and u['href'] == out[-1]['href'] == 'Text/namotassa.xhtml' and not u['ch']:
        out[-1]['t'] += '\n' + u['t'][3:]; continue
    out.append(u)
units = [u for u in out if u['t'] or u.get('toc')]
for k, u in enumerate(units):   # 빈 줄 표시(None)에 붙어 있던 장 이름을 다음 문단으로
    pass

# ── 2) 종이책(2015 교정지) PDF 쪽 경계를 글자 맞추기로 옮김 ──
PDF = next((a for a in sys.argv[2:] if a.endswith('.pdf')), None)
pagestart = {}   # 문단 번호 → [(문단 안 자리, 쪽 이름)]
if PDF:
    import difflib, pymupdf
    d = pymupdf.open(PDF)
    pdf, pdfpg = [], []
    for pn in range(6, d.page_count + 1):
        for b in d[pn - 1].get_text('dict')['blocks']:
            for l in b.get('lines', []):
                if l['bbox'][1] > 480: continue        # 쪽 번호·꼬리 글
                for sp in l['spans']:
                    if 'Helvetica' in sp['font'] and pn <= 113: continue   # 각주 번호
                    if pn <= 113 and sp['size'] < 8.3: continue           # 각주 글
                    for c in sp['text'].replace('\xad', ''):
                        if not c.isspace(): pdf.append(c); pdfpg.append(pn)
    BODY0 = next(k for k, u in enumerate(units) if u['ch'] == '법문 1')
    GATHA = next(k for k, u in enumerate(units) if u['ch'] == '통나무 비유경 게송')
    COPY = next(k for k, u in enumerate(units) if u['ch'] == '판권지')
    MACHI = next(k for k, u in enumerate(units) if u['ch'] == '마치며')
    ep, eppos = [], []
    TOK = re.compile(r'\*\*|°°|\[\^\d+\]|^(?:## |:: |\+\+ |>> |\^\^ |%% )')
    for k in list(range(BODY0, GATHA)) + list(range(MACHI, COPY)):
        t = units[k]['t']; i = 0
        while i < len(t):
            m = TOK.match(t, i) if (t.startswith(('**', '°°', '[^'), i) or i == 0) else None
            if m and m.end() > i: i = m.end(); continue
            if not t[i].isspace(): ep.append(t[i]); eppos.append((k, i))
            i += 1
    sm = difflib.SequenceMatcher(None, ''.join(pdf), ''.join(ep), autojunk=False)
    blocks = sm.get_matching_blocks()
    first = {}
    for i, p in enumerate(pdfpg): first.setdefault(p, i)
    def ep_of(i):
        for a, b, n in blocks:
            if a + n > i: return b + max(0, i - a)
        return len(ep)
    last = -1
    for p in sorted(first):
        if p > 115: break
        e = ep_of(first[p])
        if e >= len(ep) or e <= last: continue
        last = e; k, ci = eppos[e]
        pagestart.setdefault(k, []).append((ci, str(p)))
    print('일치 비율', round(sm.ratio(), 4), '쪽 경계', sum(len(v) for v in pagestart.values()))

# ── 3) 쪽 경계에서 문단 나누기 (낱말 가운데면 낱말 끝까지 앞 쪽에) ──
def safe_split(t, ci):
    """ci 앞에서 나눌 자리 — 빈칸 뒤, 꾸밈 표시 짝 바깥"""
    j = ci
    while t[j - 2:j] in ('°°', '**'): j -= 2      # 쪽 첫 낱말이 꾸밈 표시로 시작하면 표시 앞에서
    if not (j == 0 or t[j - 1].isspace()): j = ci
    while j < len(t) and not t[j - 1].isspace(): j += 1
    while j < len(t):
        head = t[:j]
        if head.count('**') % 2 == 0 and head.count('°°') % 2 == 0 and not re.search(r'\[\^\d*$', head): break
        j += 1
        while j < len(t) and not t[j - 1].isspace(): j += 1
    return j


PRE = re.compile(r'^(?:## |:: |\+\+ |>> |\^\^ )')
items = []   # [('page', 이름) | ('u', 문단 사전)]
for k, u in enumerate(units):
    t = u['t']; starts = pagestart.get(k, [])
    cuts = []
    for ci, lab in starts:
        if ci == 0 or not t[:ci].strip() or PRE.fullmatch(t[:ci]): items.append(('page', lab)); continue
        j = safe_split(t, ci)
        if j >= len(t.rstrip()): items.append(('pend', lab)); continue
        cuts.append((j, lab))
    if not cuts:
        items.append(('u', u)); continue
    pre = (PRE.match(t) or [''])[0]; s0 = 0
    for j, lab in cuts:
        items.append(('u', dict(u, t=t[s0:j].rstrip()) if s0 == 0 else dict(u, t=pre + t[s0:j].strip(), ch=None, sub=None, cont=qkind(t))))
        items.append(('page', lab)); s0 = j
    items.append(('u', dict(u, t=pre + t[s0:].strip(), ch=None, sub=None, cont=qkind(t))))

# 'pend' — 쪽이 문단 끝 다음에서 바뀜 → 다음 문단 앞으로
fix = []
for kind, v in items:
    fix.append(('page', v) if kind == 'pend' else (kind, v))
items = fix
# '대역' 꼬리표만 앞 쪽 끝에 남으면 다음 쪽으로 (인쇄본은 꼬리표와 풀이가 같은 쪽)
for k in range(len(items) - 1):
    if items[k][0] == 'u' and items[k][1]['t'] == '**대역**' and items[k + 1][0] == 'page':
        items[k], items[k + 1] = items[k + 1], items[k]

# 쪽을 넘어간 조각이 빠알리 원문(P)·해석/대역(L) 묶음의 일부인지 — 화면 묶음 간격 q_cont (운영자 요청 2026-12-13)
def qkind(t):
    if re.match(r'\*\*(해석|대역)\*\*\n', t): return 'L'
    if not re.search(r'[가-힣]', re.sub(r'[❶-❿①-⑳]', '', t)) and re.search(r'[A-Za-zā-ž]', t): return 'P'
    return ''

# ── 4) 쪽 만들기: 장이 바뀌면 늘 새 쪽(같은 쪽 이름을 한 번 더) ──
pages = []   # [쪽 이름 or '', [문단]]
cur = None; label = ''
for kind, v in items:
    if kind == 'page':
        label = v; cur = None; continue
    u = v
    if u['ch']:
        if u['ch'] in ('통나무 비유경 게송',): label = ''          # 인쇄본에 없는 장 — 쪽 이름 없이
        if u['ch'] == '판권지': label = '116' if PDF else ''
        cur = None
    if cur is None:
        pages.append([label if PDF else '', [], []]); cur = pages[-1]
        if not PDF and u['ch'] is None and u['sub'] is None and pages[:-1]: pass
    elif not PDF and u['sub']:
        pages.append(['', [], []]); cur = pages[-1]
    if u['ch']: cur[2].append(('ch', u['ch'], None))
    if u['sub']: cur[2].append(('sub', u['sub'], len(cur[1])))
    cur[1].append(u)
    if u['href'] in ('Text/namotassa.xhtml', 'Text/title.xhtml', 'Text/TableOfContents.xhtml') and PDF:
        label = ''   # 앞부분은 쪽 이름 없이

# 차례 — 쪽 번호
toc = []
for i, (lab, us, marks) in enumerate(pages, 1):
    for kind, title, at in marks:
        e = {'title': title, 'page': i, 'sub': kind == 'sub'}
        if kind == 'sub' and at: e['at'] = re.sub(r'^## ', '', us[at]['t'])[:12]
        toc.append(e)
plab = {i: lab for i, (lab, _, _) in enumerate(pages, 1)}
pnum = {t['title']: plab[t['page']] for t in toc}
lines = []
for item in re.finditer(r'<li( style="padding-bottom:1em;")?>\s*<a[^>]*>(.*?)</a>|</ul></li>', TOCU['toc']):
    if item.group(0) == '</ul></li>': lines.append('~'); continue
    t = text(item.group(2)); name = t.lstrip('• ').strip()
    n = pnum.get(name, '') if PDF else ''
    lines.append(('- ' if t.startswith('•') else '') + (t if t.startswith('•') else '**' + t + '**') + (f' | {n}' if n else ''))
TOCU['t'] = '%% ' + '\n'.join(lines)

# 각주는 그 쪽 끝에
used = []
for pg in pages:
    ns = re.findall(r'\[\^(\d+)\]', '\n'.join(u['t'] for u in pg[1]))
    pg.append([f'[^{n}]: {FN[n]}' for n in ns]); used += ns
assert sorted(used, key=int) == sorted(FN, key=int) and len(used) == len(set(used)), (used, sorted(FN))

body = ''.join((f'=== {lab}쪽 ===\n' if lab else '=== ===\n') + '\n\n'.join([u['t'] for u in us] + fns) + '\n\n' for lab, us, _, fns in pages).rstrip() + '\n'
qcont = {f'{i}:{k}': u['cont'] for i, (_, us, _, _) in enumerate(pages, 1) for k, u in enumerate(us) if u.get('cont')}
out = {'book': bk, 'edition': ED, 'pli_small': True, 'q_gap': True, 'q_cont': qcont, 'toc': toc, 'images': [], 'body': body}
with open(f'content/texts/{bk}.json', 'w') as f:
    json.dump(out, f, ensure_ascii=False, indent=2); f.write('\n')
print(len(pages), '쪽', len(FN), '각주', len([t for t in toc if not t['sub']]), '장')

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
    got = re.sub(r'^=== .*?===$|\[\^\d+\]|^~$| \| \d+$', '', got, flags=re.M)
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
