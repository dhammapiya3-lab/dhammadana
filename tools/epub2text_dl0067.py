#!/usr/bin/env python3
"""『불교를 수호하는 재가신자들이 알아야 할 지침』(DL-0067) 전자책 → content/texts/DL-0067.json
  python3 tools/epub2text_dl0067.py 책.epub [--verify]

전자책만 있는 책(종이책 없음) — 글자는 전자책 그대로, 쪽 번호가 없으므로 전자책 파일 하나 = 한 화면(=== ===).
- 표지는 뺌. 장 이름은 전자책 목차(toc.ncx) 그대로 — 단 목차에 책 제목으로 적힌 본문 표제지(Title.xhtml)는 '속표지',
  목차에 없는 회향 게송 쪽(Namotassa2.xhtml)은 '발원문'. 목차 아랫단계(네 종류의 사람 아래 넷)는 소제목(sub)으로.
  목차에 없는 '※ 참고 주석' 쪽(Section0007·0010·0012·0013·0016·0018)은 앞 장에 이어지는 화면.
- 각주는 각주 번호가 있는 화면 끝에 [^n]: 로(전자책 '역주' 장은 따로 두지 않음, 머리 '[역주]'는 뺌). 여러 문단 각주는 줄 바꿈으로.
- 앞부분(저자 소개·저자 서문·발간 취지·일러두기)은 <p> 하나 = 문단 하나.
  미얀마어·한국어가 번갈아 나오는 본문과 참고 주석·게송·속표지·예경문·발원문·판권은 전자책의 빈 줄(<p>&#160;</p>)로 묶음을 나눔
  (미얀마어 줄 + 한국어 줄 = 한 문단, 빠알리 주석 + 번역 = 한 문단, 게송 줄은 줄마다).
- 굵게: 전자책에서 굵은 글꼴(HCRBatang-Bold: bodyb·bodybb, NotoSansMyanmar-Bold: bodym, 판권 weight7)만 **…**.
  혼자 있는 bodybb 줄(장 제목·'※ 참고 주석:')은 '## '. 가운데 맞춤(text-align:center)은 ':: '.
- 본문 장·소제목 자리(차례 표시 id 가 있는 미얀마어 제목 줄 + 한국어 제목 줄)는 '## ' — 전자책에서는 굵은 미얀마어 줄 + 보통 한국어 줄.
- 차례 쪽은 '%% '(쪽 번호 없음 — 전자책), 두 묶음 사이 빈 줄은 '~'.
- 보이지 않는 조판 글자는 뺌: 줄 나눔 자리 U+00AD(빠알리 낱말 속), 미얀마 음절 사이 U+200B·U+2060. 줄 바꿈 없는 빈칸(U+00A0)은 빈칸으로.
- --verify: 빈칸·표시를 빼고 본문 글자 = 전자책 글자(표지·'[역주]'·각주 번호 빼고)인지 대조.
"""
import html, json, os, re, sys, zipfile
from PIL import Image

epub = sys.argv[1]; bk = 'DL-0067'
z = zipfile.ZipFile(epub)
opf = z.read('OEBPS/content.opf').decode()
items = dict(re.findall(r'<item id="([^"]+)" href="([^"]+)"', opf))
items.update({i: h for h, i in re.findall(r'<item href="([^"]+)" id="([^"]+)"', opf)})
spine = [items[i] for i in re.findall(r'<itemref idref="([^"]+)"', opf)]
ncx = z.read('OEBPS/toc.ncx').decode()
NAV = re.findall(r'<text>(.*?)</text>\s*</navLabel>\s*<content src="([^"]+)"', ncx)
SUBS = {'줄 수는 있으나 요청해서는 안 되는 사람', '요청할 수는 있으나 주어서는 안 되는 사람',
        '줄 수도 있고 요청할 수도 있는 사람', '줄 수도 없고 요청할 수도 없는 사람'}
RENAME = {'Text/Title.xhtml': '속표지'}
EXTRA = {'Text/Namotassa2.xhtml': '발원문'}
SKIP = ('Text/Cover.xhtml', 'Text/Footnotes.xhtml')
GROUPED = re.compile(r'Text/(Section\d+|Title|Namotassa\d|Copyleft)\.xhtml')
HIDE = dict.fromkeys(map(ord, '­​⁠'))


def clean(s):
    return html.unescape(s).translate(HIDE).replace('\xa0', ' ')


def text(s):
    s = re.sub(r'\s*\n\s*', ' ', s)
    s = re.sub(r'<sup>\s*<a[^>]*class="s_no"[^>]*>(\d+)</a>\s*</sup>', r'[^\1]', s)
    s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r'[ \t]+', ' ', clean(s)).strip()


# 각주 내용 (문단마다 한 줄)
FN = {}
fs = z.read('OEBPS/Text/Footnotes.xhtml').decode()
# 각주 32 의 둘째 문단('‘그릇에’라는 이 [말]로…')이 전자책에서 각주 상자(div) 밖에 있음 — 화면에서는 각주 32 에 이어 보이므로 그 각주에 넣음
fs = re.sub(r'</div>(\s*<p class="quarry[^>]*>.*?</p>\s*)(?=<div class="fn">)', r'\1</div>', fs, flags=re.S)
for n, t in re.findall(r'<div class="fn"><a id="q(\d+)"[^>]*>\d+</a>(.*?)</div>', fs, re.S):
    FN[n] = '\n'.join(text(p) for p in re.findall(r'<p[^>]*>(.*?)</p>', t, re.S))
assert len(FN) == 46, len(FN)

imgs = []


def image(name):
    path = f'public/uploads/{bk}-sayadaw.jpg'
    open('/tmp/_i', 'wb').write(z.read('OEBPS/Images/' + name))
    im = Image.open('/tmp/_i').convert('RGB'); im.thumbnail((1000, 1000))
    im.save(path, quality=80, optimize=True)
    url = '/' + path.replace('public/', ''); imgs.append(url)
    return f'![#마하간다용 사야도 사진]({url})'


BOLD = ('bodyb', 'bodybb', 'bodym', 'weight7')
TAG = re.compile(r'<p[^>]*>.*?</p>|<image[^>]*>', re.S)
pages, toc, fnused = [], [], []
for href in spine:
    if href in SKIP:
        continue
    s = z.read('OEBPS/' + href).decode()
    body = re.search(r'<body[^>]*>(.*)</body>', s, re.S).group(1)
    grouped = bool(GROUPED.match(href))
    paras, group = [], []   # group: [(줄, 굵게, 가운데, 큰 굵은 글)]
    head = [False]           # 차례에 오른 제목 묶음(미얀마어 제목 + 한국어 제목) → '## ' (› 가 멈추고 낭독기가 제목으로 읽게)
    starts = {}              # 목차 표시 id → 그 문단 순번

    def flush():
        global group
        if not group: return
        if len(group) == 1 and group[0][3]:
            paras.append('## ' + group[0][0])
        else:
            lines = ['**' + t + '**' if b else t for t, b, c, big in group]
            paras.append(('## ' if head[0] else ':: ' if all(g[2] for g in group) else '') + '\n'.join(lines))
        group = []; head[0] = False

    if href == 'Text/Index.xhtml':  # 차례: 줄마다(굵게), 빈 줄로 나뉜 두 묶음 사이 '~'
        lines = []
        for m in TAG.finditer(body):
            t = text(m.group(0))
            if 'class="bodybb"' in m.group(0): paras.append('## ' + t); continue
            if not t:
                if lines and lines[-1] != '~': lines.append('~')
                continue
            lines.append('**' + t + '**')
        paras.append('%% ' + '\n'.join(lines))
    else:
        for m in TAG.finditer(body):
            tag = m.group(0)
            if tag.startswith('<image'):
                flush(); paras.append(image(os.path.basename(re.search(r'xlink:href="([^"]+)"', tag).group(1)))); continue
            cls = (re.search(r'class="([^"]*)"', tag) or [None, ''])[1].split()
            idm = re.search(r'id="(target\d+)"', tag)
            t = text(tag)
            if not t:
                flush(); continue
            bold = any(c in cls for c in BOLD) and '**' not in t
            center = 'text-align: center' in tag[:200]
            big = 'bodybb' in cls
            if idm: flush(); starts[idm.group(1)] = len(paras); head[0] = grouped and href.startswith('Text/Section')
            if grouped:
                group.append((t, bold, center, big))
            elif big:
                flush(); paras.append('## ' + t)
            else:
                paras.append((':: ' if center else '') + ('**' + t + '**' if bold else t))
        flush()
    for n in re.findall(r'\[\^(\d+)\]', '\n'.join(paras)):
        paras.append(f'[^{n}]: ' + FN[n]); fnused.append(n)
    page = len(pages) + 1
    for title, src in NAV:
        f, _, anchor = src.partition('#')
        if 'Text/' + f.split('/')[-1] != href or title == '표지': continue
        if title in SUBS:
            e = {'title': title, 'page': page, 'sub': True}
            if anchor and starts.get(anchor, 0) > 0:
                e['at'] = re.sub(r'^## |\*\*', '', paras[starts[anchor]]).split('\n')[0][:12]
            toc.append(e)
        else:
            toc.append({'title': RENAME.get(href, title), 'page': page, 'sub': False})
    if href in EXTRA:
        toc.append({'title': EXTRA[href], 'page': page, 'sub': False})
    pages.append('\n\n'.join(paras))

miss = sorted(set(FN) - set(fnused), key=int)
if miss: raise SystemExit('본문에 없는 각주: ' + ', '.join(miss))
if len(fnused) != len(set(fnused)): raise SystemExit('각주 번호 겹침')
body = ''.join(f'=== ===\n{p}\n\n' for p in pages).rstrip() + '\n'
# 각주 안 '▸ ' 줄(전자책에서 이어지는 각주 문단 표시)은 표시를 빼고, 그 각주는 fn_gap 에 적어 화면에서 한 줄 띄워 보이게 (운영자 요청, 2026-12-13 — PDF 와 같은 꼴)
fn_gap = []
for bl in re.split(r'\n\s*\n', body):
    m = re.match(r'\[\^(\d+)\]:', bl)
    if m and re.search(r'(?m)^▸ ', bl): fn_gap.append(m.group(1))
body = re.sub(r'(?m)^▸ ', '', body)
out = {'book': bk, 'edition': '초판', 'toc': toc, 'images': [{'image': u, 'caption': ''} for u in dict.fromkeys(imgs)], 'fn_gap': fn_gap, 'body': body}
json.dump(out, open(f'content/texts/{bk}.json', 'w'), ensure_ascii=False, indent=2)
open(f'content/texts/{bk}.json', 'a').write('\n')
print(len(pages), '화면', len(FN), '각주', [t['title'] for t in toc])

if '--verify' in sys.argv:
    def bare(s):
        return re.sub(r'\s+', '', s)
    src = ''
    for href in spine:
        if href == 'Text/Cover.xhtml': continue
        s = z.read('OEBPS/' + href).decode()
        s = re.search(r'<body[^>]*>(.*)</body>', s, re.S).group(1)
        s = re.sub(r'<sup>.*?</sup>', '', s, flags=re.S)
        s = re.sub(r'<a [^>]*class="q_no[^"]*"[^>]*>\d+</a>', '', s)
        s = s.replace('<p class="quarry fn-head">[역주]</p>', '')
        src += bare(clean(re.sub(r'<[^>]+>', '', s)))
    src = src.replace('▸', '')   # 이어지는 각주 문단 표시는 뺐음 (fn_gap)
    got = body
    got = re.sub(r'^=== .*?===$', '', got, flags=re.M)
    got = re.sub(r'^\[\^\d+\]: ', '', got, flags=re.M)
    got = re.sub(r'\[\^\d+\]', '', got)
    got = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', got)
    got = re.sub(r'^(## |:: |%% )', '', got, flags=re.M)
    got = got.replace('**', '')
    got = re.sub(r'^~$', '', got, flags=re.M)
    # 본문 글자는 전자책 차례(spine) 순서, 각주는 그 화면 끝 → 글자 모음으로 대조
    from collections import Counter
    a, b = Counter(src), Counter(bare(got))
    print('전자책 글자', sum(a.values()), '본문 글자', sum(b.values()), '다른 글자', dict(a - b), dict(b - a))
    # 각주 빼고 차례대로도 대조
    nofn = re.sub(r'^\[\^\d+\]: .*?(?=\n\n|\Z)', '', body, flags=re.M | re.S)
    nofn = re.sub(r'^=== .*?===$|\[\^\d+\]|!\[[^\]]*\]\([^)]*\)|^~$', '', nofn, flags=re.M)
    nofn = bare(re.sub(r'^(## |:: |%% )', '', nofn, flags=re.M).replace('**', ''))
    fsrc = fs[fs.index('<body'):]
    fsrc = re.sub(r'<a [^>]*class="q_no[^"]*"[^>]*>\d+</a>', '', fsrc).replace('<p class="quarry fn-head">[역주]</p>', '')
    fsrc = bare(clean(re.sub(r'<[^>]+>', '', fsrc))).replace('▸', '')
    main = src.replace(fsrc, '', 1)
    print('각주 빼고 차례대로 같음:', main == nofn)
