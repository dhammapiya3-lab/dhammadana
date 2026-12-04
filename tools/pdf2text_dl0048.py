"""『초전법륜경』(DL-0048, 마하시 사야도 지음 · 김한상 옮김, 행복한 숲 1판 2011) PDF → content/texts/DL-0048.json

쓰는 법:
  python3 tools/dl0048/extract.py 책.pdf /tmp/dl0048_lines.json   # 그림으로 그려진 부호 되살리기 + 줄
  python3 tools/pdf2text_dl0048.py /tmp/dl0048_lines.json

PDF 쪽 = 인쇄 쪽(504쪽). 본문 10.6pt 명조, 오른쪽 끝 340pt 양쪽 맞춤, 문단 사이 빈 줄.
- 줄 잇기: 앞 줄이 오른쪽 끝(336pt 넘게)까지 찼고 줄 사이가 벌어지지 않았으면 같은 문단(줄 끝에 빈칸 글자가 있으면 띄움,
  없으면 붙임 — 한국어 낱말 가운데 줄바꿈), 아니면 새 문단.
- 12pt 제목 → ## , 16pt '제N장' → 장, 9.4pt '역 주' → ## 역주 (장 끝 미주, 장마다 1부터).
- 본문의 작은 'N)'(8.3pt 아래 AmeriGarmnd) → [^N], 미주 첫머리 굵은 'N)' → [^N]: .
- 굵은 글꼴(…Bold·고딕 GO120/GO130)은 **…**.
- U+F000(한컴 글꼴의 낫표 자리)은 차례대로 『 / 』.
"""
import sys, json, re, os, collections

LINES = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else 'content/texts/DL-0048.json'
P = json.load(open(LINES))
from collections import Counter
for _pg in P:                     # 줄 크기 = 가장 많이 쓰인 글자 크기 (작은 각주 번호가 섞여도)
    for _l in _pg:
        _c = Counter(round(c[3], 1) for c in _l['chars'] if '가' <= c[0] <= '힣') or \
             Counter(round(c[3], 1) for c in _l['chars'] if c[0].strip())
        if _c: _l['size'] = max(_c.items(), key=lambda kv: (kv[1], kv[0]))[0]
RIGHT = 333.0
LEFT = 70.9

# 장(목차) — (제목, 시작 쪽, 끝 쪽)
CHAPS = [('제1장', 27, 93), ('제2장', 95, 146), ('제3장', 147, 204), ('제4장', 205, 270), ('제5장', 271, 348),
         ('제6장', 349, 392), ('제7장', 393, 444), ('제8장', 445, 498)]
SKIP_PAGES = {1, 502, 503, 504}

def is_bold(f):
    return 'Bold' in f or 'GO130' in f

def line_text(l, body_size):
    """글자 → 글(각주 번호·굵게 표시 넣음)"""
    cs = l['chars']
    out = []; i = 0; n = len(cs)
    while i < n:
        c = cs[i]
        # 작은 숫자+')' = 각주 번호
        if c[0].isdigit() and c[3] <= 8.3 and body_size >= 9.4 and 'Ameri' in c[4]:
            j = i
            while j < n and cs[j][0].isdigit() and cs[j][3] <= 8.3: j += 1
            if j < n and cs[j][0] == ')' and cs[j][3] <= 8.3:
                out.append(('[^' + ''.join(x[0] for x in cs[i:j]) + ']', False)); i = j + 1; continue
        out.append((c[0], is_bold(c[4]) and c[0] not in ' \xa0'))
        i += 1
    # 굵게 묶기 (문장부호·빈칸만 굵은 곳은 묶지 않음)
    s = ''; k = 0
    while k < len(out):
        if out[k][1]:
            j = k
            while j < len(out) and (out[j][1] or (out[j][0] in ' ' and j + 1 < len(out) and out[j+1][1])): j += 1
            run = ''.join(x[0] for x in out[k:j])
            if re.search(r'[0-9A-Za-z가-힣À-ɏḀ-ỿ]', run):
                core = run.rstrip(); s += '**' + core + '**' + run[len(core):]
            else:
                s += run
            k = j
        else:
            s += out[k][0]; k += 1
    return s.replace('\xa0', ' ')

def x0(l):
    cs = [c for c in l['chars'] if c[0].strip()]
    return min(c[1] for c in cs) if cs else 999
def x1(l):
    cs = [c for c in l['chars'] if c[0].strip()]
    return max(c[2] for c in cs) if cs else 0

def body_lines(pno):
    out = []
    for l in P[pno - 1]:
        if l['y0'] > 528: continue                    # 쪽 아래 쪽 번호·머리글
        t = ''.join(c[0] for c in l['chars'])
        if not t.strip(): continue
        out.append(l)
    out.sort(key=lambda l: (l['y0'], x0(l)))
    return out

HYPH = []
HANG = []
from kiwipiepy import Kiwi
KIWI = Kiwi()
def join(a, b):
    # 로마자 낱말이 줄 끝에서 하이픈으로 나뉜 곳은 붙임 (…-sutta 처럼 겹낱말 줄표는 그대로)
    if re.search(r'[A-Za-zÀ-ɏḀ-ỿ]-$', a.rstrip()) and not b.lstrip().startswith('sutta'):
        HYPH.append(a.rstrip()[-15:] + '|' + b.lstrip()[:15])
        return a.rstrip()[:-1] + b.lstrip()
    if a.endswith(' ') or a.endswith('\xa0'):
        return a.rstrip() + ' ' + b.lstrip()
    if b[:1] in (' ', '\xa0') and re.search(r'[가-힣]$', a) and re.match(r'\s*[가-힣]', b):
        # 매달린 들여쓰기 줄(앞 빈칸은 들여쓰기) — 뒷말이 조사·어미로 시작하면 붙이고, 아니면 띄움
        w1 = re.search(r'[가-힣]+$', a).group(); w2 = re.match(r'\s*([가-힣]+)', b).group(1)
        toks = KIWI.tokenize(w1 + w2)
        pos = 0; first = None
        for tk in toks:
            if tk.start >= len(w1): first = tk; break
        glue = (first is not None and first.start == len(w1) and first.tag[0] in 'JEX') or w2.startswith('니다')
        HANG.append((w1, w2, glue))
        return a + ('' if glue else ' ') + b.lstrip()
    if b[:1] in (' ', '\xa0'):
        return a.rstrip() + ' ' + b.lstrip()
    if re.search(r'[,.?!]$', a) and not re.match(r'[,.?!”’)\]』」]', b.lstrip()):
        return a + ' ' + b.lstrip()
    return a + b.lstrip()

NOTE = [0]
XS = {}
def page_paras(pno, in_notes):
    """한 쪽 → 문단 [(종류, 글, 이어짐?)] — 종류: p, h, note, notehead"""
    res = []
    prev = None; px = LEFT
    for l in body_lines(pno):
        size = l['size']
        t = line_text(l, size)
        raw = ''.join(c[0] for c in l['chars']).strip()
        fonts = {c[4] for c in l['chars'] if c[0].strip()}
        # 역 주 머리
        if raw.replace(' ', '') == '역주' and size < 10:
            res.append(['notehead', '## 역주']); prev = None; in_notes = True; continue
        if raw and set(raw) <= set('＊*'):
            prev = None; continue                       # 미주 위 점선 장식
        if size >= 15.5 and re.match(r'제\s*\d+\s*장', raw):
            res.append(['h', '## ' + raw.replace(' ', '')]); prev = None; continue
        if size >= 11.5:
            if prev is not None and prev[0] == 'h' and l['y0'] - prev[1] < 20 and not res[-1][1].startswith('## 제'):
                res[-1][1] = join(res[-1][1] + ' ', t.strip()) if False else res[-1][1] + t.strip()
            else:
                res.append(['h', '## ' + t.strip()])
            prev = ('h', l['y0'], x1(l), size); continue
        if in_notes:
            m = re.match(r'\s*(\d+)\)\s*', raw)
            first_bold = [c for c in l['chars'] if c[0].strip()][:1]
            if m and ((first_bold and is_bold(first_bold[0][4])) or int(m.group(1)) == NOTE[0] + 1):
                NOTE[0] = int(m.group(1))
                # 굵은 번호 떼기
                m2 = re.match(r'^\s*\*\*\d+\)\s*(.*?)\*\*(.*)$', t)
                if m2:     # 굵은 번호와 함께 묶인 글 (‘ 같은 부호뿐이면 굵게 표시 안 함)
                    g1 = m2.group(1)
                    tt = (g1 if not re.search(r'[0-9A-Za-z가-힣]', g1) else '**' + g1 + '**') + m2.group(2)
                else:
                    tt = re.sub(r'^\s*\d+\)\s*', '', t)
                res.append(['note', '[^%s]: ' % m.group(1) + tt.lstrip()]); prev = ('note', l['y0'], x1(l), size); continue
            if res and res[-1][0] in ('note', 'cont') and prev is not None:
                res[-1][1] = join(res[-1][1], t); prev = ('note', l['y0'], x1(l), size); continue
            if not res and prev is None:
                res.append(['cont', t]); prev = ('note', l['y0'], x1(l), size); continue
        new = True
        if prev is not None and prev[0] in ('p', 'cont'):
            gap = l['y0'] - prev[1]
            new = gap > prev[3] * 2.4 or prev[2] < RIGHT
            if x0(l) > 250 or (len(prev) > 5 and prev[5] > 250):
                new = True      # 오른쪽에 붙인 줄(날짜·서명)
            if len(prev) > 5 and prev[5] < LEFT + 6 and x0(l) >= LEFT + 12:
                new = True      # 꽉 찬 줄 다음 들여 쓴 줄 = 새 문단 첫 줄
        if prev is None and not res and pno > 17:
            # 쪽 첫 줄 — 앞 쪽에서 이어지는지는 나중에 정함
            px = x0(l); res.append(['cont', t]); XS[id(res[-1])] = [x0(l)]; prev = ('cont', l['y0'], x1(l), size, px, x0(l)); continue
        verse = (prev is not None and prev[0] in ('p', 'cont') and len(prev) > 4 and prev[2] < RIGHT
                 and l['y0'] - prev[1] <= prev[3] * 2.4 and x0(l) > LEFT + 6 and abs(x0(l) - prev[4]) < 3
                 and res and res[-1][0] in ('p', 'cont'))
        LM = r'(\*\*)?\(?\d+(\*\*)?[).]'
        if verse and (re.match(LM, t.strip()) or re.match(LM, res[-1][1].split('\n')[-1].strip())):
            verse = False; new = True      # 번호 목록은 항목마다 문단
        if verse:
            pl = res[-1][1].split('\n')[-1].strip()
            cl = t.strip()
            lat = lambda z: len(re.findall(r'[A-Za-zÀ-ɏḀ-ỿ]', z)) > len(z) * 0.5
            _all = ''.join(r[1] for r in res)
            open_q = _all.count('“') > _all.count('”')       # 큰따옴표 안(게송 인용) — 계속 묶음
            if (re.search(r'[.?!][”’]?$', pl) and not re.match(r'(\*\*)?\(?\d+(\*\*)?[).]', cl)
                    and not open_q and not (lat(pl) and lat(cl))):
                verse = False
            if x1(l) >= RIGHT and not open_q:
                verse = False      # 꽉 찬 줄은 산문 (큰따옴표 인용 안은 빼고)
        if verse:
            # 들여 쓴 짧은 줄 묶음(게송·목록) — 한 문단 안 줄 바꿈
            res[-1][1] = res[-1][1].rstrip() + '\n' + t.strip(); res[-1].append('V') if 'V' not in res[-1] else None
        elif (not new and res and res[-1][0] in ('p', 'cont') and x0(l) > LEFT + 6 and abs(x0(l) - px) < 3
              and re.match(r'(\*\*)?\(?\d+(\*\*)?[).]', t.strip())
              and re.match(r'(\*\*)?\(?\d+(\*\*)?[).]', res[-1][1].split('\n')[-1].strip())):
            # 번호 항목 — 항목마다 따로 문단
            res.append(['p', t]); px = x0(l)
        elif new:
            res.append(['p', t]); px = x0(l)
        else:
            res[-1][1] = join(res[-1][1], t)
        XS.setdefault(id(res[-1]), []).append(x0(l))
        prev = ('p' if res[-1][0] != 'cont' else 'cont', l['y0'], x1(l), size, px if not verse else x0(l), x0(l))
    for r in res:
        xs = XS.get(id(r), [])
        block = len(xs) >= 2 and all(x > LEFT + 6 for x in xs)     # 통째로 들여 쓴 묶음(인용·게송)
        if r[0] == 'p' and ('V' in r[2:] or block) and not re.match(r'(\*\*)?\(?\d+(\*\*)?[).]', r[1].strip()):
            r[1] = '++ ' + r[1].lstrip()
        elif r[0] == 'cont' and block and not re.match(r'(\*\*)?\(?\d+(\*\*)?[).]', r[1].strip()):
            r[1] = '\x01' + r[1].lstrip()     # 앞 쪽에 이어 붙지 않으면 '++ '
    return [r[:2] for r in res], in_notes

# ---------- 차례 (7~15쪽) ----------
def toc_page():
    rows = []
    for pno in range(7, 16):
        for l in body_lines(pno):
            raw = ''.join(c[0] for c in l['chars']).strip()
            if not raw or raw.startswith('차례'): continue
            if re.match(r'제\s*\d+\s*장$', raw):
                if rows: rows.append('~')
                rows.append('**' + raw.replace(' ', '') + '**'); continue
            m = re.match(r'(.*?)\s*[－―-]\s*(\d+)\s*$', raw)
            if m:
                if m.group(1) in ('옮긴이의 말',) and rows and rows[-1] != '~': rows.append('~')
                rows.append('%s | %s' % (m.group(1), m.group(2)))
            else:
                rows.append(raw)
    return '%% ' + '\n'.join(rows)

body = []
toc = []
def page_mark(n): body.append('=== %d쪽 ===' % n)

# 판권지
page_mark(2)
toc.append({'title': '판권지', 'page': 2, 'sub': False})
body.append('## 판권지')
for l in body_lines(2):
    t = line_text(l, l['size']).strip()
    t = re.sub(r'\s*\|\s*', ' | ', t)
    body.append(t)
# 속표지
page_mark(3); toc.append({'title': '속표지', 'page': 3, 'sub': False})
body.append(':: 마하시 시리즈 ②')
body.append('![#마하시 사야도 사진](/uploads/DL-0048-p003-photo.jpg)')
body.append('^^ 초전법륜경')
body.append(':: 마하시 아가 마하 빤디따 지음')
body.append(':: 김한상 옮김')
body.append(':: DHAMMACAKKAPAVATTANA SUTTA')
body.append(':: The Great Discourse on the wheel of Dhamma')
body.append(':: 행복한 숲')
# 출판 허가서
page_mark(4); toc.append({'title': '출판 허가서', 'page': 4, 'sub': False})
body.append('![#출판 허가서 Publishing Permission Letter](/uploads/DL-0048-p004-permission.jpg)')
# 마하시 사야도 사진
page_mark(5); toc.append({'title': '마하시 사야도', 'page': 5, 'sub': False})
body.append('![#마하시 사야도 사진](/uploads/DL-0048-p005-mahasi.jpg)')
# 차례
page_mark(7); toc.append({'title': '차례', 'page': 7, 'sub': False})
body.append(toc_page())

def emit_pages(p0, p1, title, first_page_head=None):
    in_notes = False; NOTE[0] = 0
    first = True
    for pno in range(p0, p1 + 1):
        if pno in SKIP_PAGES: continue
        paras, in_notes = page_paras(pno, in_notes)
        if not paras: continue
        page_mark(pno)
        for kind, t in paras:
            t = t.strip()
            if kind == 'cont':
                # 앞 쪽 마지막 문단에 이어 붙일지: 앞 문단이 문장 끝이 아니고, 쪽 첫 줄이 들여쓰기가 아니면
                last = None
                for k in range(len(body) - 1, -1, -1):
                    if body[k].startswith('=== '): continue
                    last = k; break
                if last is not None and not body[last].startswith(('## ', '%% ', '![', '^^', '::')) and CONT.get(pno, True):
                    # 쪽 표시는 그대로 두고, 글은 앞 쪽 문단에 이어 붙임
                    body[last] = join(body[last] + (' ' if CONTSP.get(pno) else ''), t.lstrip('\x01')); continue
                kind = 'p'
                if t.startswith('\x01'): t = '++ ' + t[1:]
            body.append(t)
            if kind == 'h' and not t.startswith('## 제') and not t.startswith('## 역주'):
                toc.append({'title': re.sub(r'\[\^[^\]]*\]', '', t[3:]).strip(), 'page': pno, 'sub': True, 'at': t[3:].strip()})
            if kind == 'notehead':
                toc.append({'title': '역주', 'page': pno, 'sub': True, 'at': '역주'})

CONT = {}

CONTSP = {}
def need_cont(pno):
    """쪽 첫 줄이 앞 쪽 문단의 이어짐인지 — 앞 쪽 마지막 줄이 오른쪽 끝까지 찼고 이 쪽 첫 줄이 들여쓰지 않았으면 이어짐"""
    prevs = body_lines(pno - 1) if pno > 1 else []
    cur = body_lines(pno)
    if not prevs or not cur: return False
    a, b = prevs[-1], cur[0]
    CONTSP[pno] = ''.join(c[0] for c in a['chars']).endswith((' ', '\xa0')) or ''.join(c[0] for c in b['chars'])[:1] in (' ', '\xa0')
    if a['size'] >= 11.5 or b['size'] >= 11.5: return False
    full = x1(a) >= RIGHT
    raw_b = ''.join(c[0] for c in b['chars']).strip()
    if re.match(r'\d+\)', raw_b) and any(is_bold(c[4]) for c in b['chars'][:2]): return False
    # 들여 쓴 인용 묶음 안이면 앞 쪽 마지막 줄과 같은 자리에서 시작
    if full and x0(a) > LEFT + 6 and abs(x0(b) - x0(a)) < 3: return True
    return full and x0(b) < LEFT + 6

for pno in range(17, 502):
    CONT[pno] = need_cont(pno)

# 초전법륜경 원문
toc.append({'title': '초전법륜경 원문', 'page': 17, 'sub': False})
page_mark(17)
body.append('## 초전법륜경 원문')
ls = body_lines(17)
done = 0
for l in ls:
    raw = ''.join(c[0] for c in l['chars']).strip()
    if raw == 'Dhammacakkapavattana sutta': body.append(':: ' + raw); done += 1; continue
    if raw == '초전법륜경' and l['size'] >= 14: body.append(':: **초전법륜경**'); done += 1; continue
    break
# 17쪽 나머지
in_notes = False
paras, _ = page_paras(17, False)
paras = [p for p in paras if p[1].strip() not in ('Dhammacakkapavattana sutta',) and not p[1].startswith('## 초전법륜경') and p[1].strip() != '초전법륜경']
for kind, t in paras: body.append(t.strip())
emit_pages(18, 25, '초전법륜경 원문')

for name, a, b in CHAPS:
    toc.append({'title': name, 'page': a, 'sub': False})
    emit_pages(a, b, name)

# 옮긴이의 말·덧붙이는 글
for name, a, b in [('옮긴이의 말', 499, 500), ('덧붙이는 글', 501, 501)]:
    toc.append({'title': name, 'page': a, 'sub': False})
    for pno in range(a, b + 1):
        page_mark(pno)
        paras, _ = page_paras(pno, False)
        for kind, t in paras:
            t = t.strip()
            if t == name: t = '## ' + name
            if kind == 'cont':
                if pno > a and CONT.get(pno):
                    for k in range(len(body) - 1, -1, -1):
                        if not body[k].startswith('=== '):
                            body[k] = join(body[k] + (' ' if CONTSP.get(pno) else ''), t); break
                    continue
            if re.fullmatch(r'2011년 5월|김한상 합장', t): t = '>> ' + t
            body.append(t)

text = '\n\n'.join(body).replace('\x01', '++ ')
# U+F000 → 『 / 』 (차례대로)
out = []; opened = False
for ch in text:
    if ch == '':
        out.append('』' if opened else '『'); opened = not opened
    else:
        if ch == '『': opened = True
        elif ch == '』': opened = False
        out.append(ch)
text = ''.join(out)
# 글꼴 문제로 ④ 가 '曆' 으로 뽑힌 곳 (쪽 그림으로 확인, 31쪽 대력大曆은 그대로)
for a, b2 in [('③ 축생, 曆 아수라', '③ 축생, ④ 아수라'), ('曆 있는 그대로의 법을', '④ 있는 그대로의 법을'),
              # 줄 가운데 남은 하이픈 뒤 빈칸 (운영자 요청 2026-11-30)
              ('suvisudd- haṃ', 'suvisuddhaṃ'), ('sammā- sambodhiṃ', 'sammā-sambodhiṃ'),
              ('pahāna- paṭivedha', 'pahāna-paṭivedha'), ('bhāvanā- paṭivedha', 'bhāvanā-paṭivedha')]:
    assert text.count(a) == 1, a
    text = text.replace(a, b2)
text = re.sub(r'\*\*(\d+)\*\*\.', r'**\1.**', text)       # 번호 뒤 마침표만 다른 글꼴인 곳 — 표시만 맞춤
# 인쇄본에 ā 대신 찍힌 ã 를 ā 로 (운영자 요청 2026-11-30)
text = text.replace('ã', 'ā')
# 30쪽 각주 번호 8) 뒤에 조판에서 남은 작은 굵은 '8' 을 뺌 (운영자 요청 2026-11-30)
assert text.count('이시빠타나[^8]**8**') == 1
text = text.replace('이시빠타나[^8]**8**', '이시빠타나[^8]')
text = re.sub(r'[ \t]+\n', '\n', text)
text = re.sub(r'(?<=\S)  +', ' ', text)

# 목차의 page = 쪽 표시 순번(1부터)
_marks = re.findall(r'^=== (\d+)쪽 ===$', text, re.M)
_idx = {}
for _k, _m in enumerate(_marks, 1): _idx.setdefault(int(_m), _k)
for e in toc: e['page'] = _idx[e['page']]
res = {'book': 'DL-0048', 'edition': '1판', 'toc': toc,
       'images': [{'image': '/uploads/DL-0048-p003-photo.jpg', 'caption': '마하시 사야도 사진'},
                  {'image': '/uploads/DL-0048-p004-permission.jpg', 'caption': '출판 허가서'},
                  {'image': '/uploads/DL-0048-p005-mahasi.jpg', 'caption': '마하시 사야도 사진'}],
       'body': text}
json.dump(res, open(OUT, 'w'), ensure_ascii=False, indent=1)
print('매달린 줄', HANG)
print('글자', len(text), '목차', len(toc), '줄 끝 하이픈 붙임', len(HYPH))
