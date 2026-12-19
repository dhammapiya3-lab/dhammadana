"""『위나야 I』(DL-0078)·『위나야 II』(DL-0079) 원서 글 뽑기 — Ṭhānissaro Bhikkhu, The Buddhist Monastic Code I·II (2026-12-20)

  python3 tools/parallel/en_bmc.py 1|2 원서.epub 원서.pdf
  → tools/out/parallel/DL-0078.en.paras.json (1권) · DL-0079.en.paras.json (2권), 그리고 …anchors.json(규칙 번호 id → 문단 번호)

원서 두 파일 (dhammatalks.org/vinaya/bmc/ 에서 받은 것):
- EPUB 'BuddhistMonasticCode_251013.epub' — 두 권을 한 파일로(Section0001~0032 = 1권, 0033~0074 = 2권, Section0062 는 목록에 없음)
- PDF 'BuddhistMonasticCode_251113.pdf' — 같은 글을 calibre 8.7.0 으로 PDF 로 낸 것(2025-11-13, 1,424쪽). 쪽 맨 위 숫자 = PDF 쪽 − 1 (PDF 1쪽 표지만 숫자 없음 — 1,423쪽 모두 확인)

글은 EPUB 에서 뽑고(문단·제목 구조가 그대로 있음) 쪽은 PDF 에서 찾음:
- 두 파일의 글자를 빈칸 빼고 책 전체에서 견줌 — 다른 곳은 ① 문단 첫 낱말을 작은 대문자로 꾸민 곳(EPUB 'This volume' ↔ PDF 'THIS VOLUME' — 글자는 EPUB 그대로)
  ② 쪽 제목 'Copyright'·'Quotation'·'BMC II Cover'(EPUB 에만 있는 쪽 이름) ③ PDF 가 몇 곳 대문자 빠알리 글자를 한 번 더 찍은 것('PAÑCĀHA' 둘레의 'Ñ'·'Ā' — 글자층 찌꺼기)
  ④ **2권 부록 2 'E. Probation for an applicant previously ordained in another religion' 의 'Transaction statement: (Mv.I.38.4)' 묶음(빠알리 3문단 + 영어 3문단)은 PDF 에 없음** — PDF 1326쪽 끝에서 잘려 다음 쪽이 부록 3 으로 시작함(calibre 가 쪽 끝 글을 잃은 것). EPUB 글을 넣고 쪽은 1326쪽(PDF 1326쪽)으로 둠.
- 문단 하나 = EPUB 의 h1~h6 · p · 표 하나(줄마다 한 줄, 칸은 빈칸 둘로) · 표 제목(caption). 'CHAPTER TWO' 같은 장 머리·h 는 제목 h, '*    *    *' 는 구분 sep, 나머지는 본문 p.
  <br/> 은 줄 바꿈, 그 밖의 빈칸·줄 바꿈은 빈칸 하나. HTML 풀이 글(<!-- -->)은 뺌. 원서에는 각주가 없음.
- 쪽: 문단 글(빈칸 빼고, 대소문자 무시)의 첫머리를 PDF 글에서 차례대로 찾아 그 글이 시작하는 PDF 쪽(pdf)과 인쇄 쪽(pg = pdf − 1).
"""
import sys, re, json, os, html, unicodedata
import pymupdf
from bs4 import BeautifulSoup, NavigableString, Comment

VOL, EPUB, PDF = int(sys.argv[1]), sys.argv[2], sys.argv[3]
BOOK = {1: 'DL-0078', 2: 'DL-0079'}[VOL]
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import zipfile
Z = zipfile.ZipFile(EPUB)
opf = Z.read('content.opf').decode()
spine = [x for x in re.findall(r'<itemref idref="([^"]+)"', opf) if x.startswith('Section')]
spine = [x for x in spine if (int(x[7:11]) <= 32) == (VOL == 1)]

BLOCK = {'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'table', 'caption'}


def text_of(el):
    out = []
    for d in el.descendants:
        if isinstance(d, Comment): continue
        if isinstance(d, NavigableString):
            if any(p.name in ('script', 'style') for p in d.parents): continue
            out.append(re.sub(r'\s+', ' ', str(d)))
        elif d.name == 'br': out.append('\n')
    t = ''.join(out)
    t = '\n'.join(re.sub(r' +', ' ', l).strip() for l in t.split('\n'))
    return t.strip()


paras = []; anchors = {}
INLINE = {'a', 'em', 'i', 'strong', 'b', 'span', 'sup', 'sub', 'small', 'br', 'u', 'cite', 'code'}


def emit(t, k, f, el=None):
    if not t: return
    if el is not None:
        if el.get('id') and (el.name == 'h3' or re.match(r'(Pr|Sg|Ay|NP|Pc|Pd|Sk|As)\d', el['id'])): anchors[el['id']] = len(paras)
        for a in el.find_all(id=True):
            if a['id'] not in anchors and re.match(r'(Pr|Sg|Ay|NP|Pc|Pd|Sk|As)\d', a['id']): anchors[a['id']] = len(paras)
    paras.append({'k': k, 't': t, 'f': f})


def walk(node, f):
    buf = []   # 블록 태그 밖에 놓인 글(div 안에 바로 쓴 글 등) — 이어진 것끼리 한 문단

    def flush():
        if buf:
            w = BeautifulSoup('<x></x>', 'html.parser').x
            t = text_of_list(buf); buf.clear()
            emit(t, 'p', f)
    for ch in list(node.children):
        if isinstance(ch, Comment): continue
        if isinstance(ch, NavigableString): buf.append(ch); continue
        if ch.name in INLINE: buf.append(ch); continue
        if ch.name in ('script', 'style'): continue
        if ch.name == 'table':
            flush(); rows = []
            for cap in ch.find_all('caption'): emit(text_of(cap), 'h', f, cap)
            for tr in ch.find_all('tr'):
                cells = [text_of(td) for td in tr.find_all(['td', 'th'])]
                rows.append('  '.join(c for c in cells if c))
            emit('\n'.join(r for r in rows if r), 'p', f, ch); continue
        if ch.name in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p'):
            flush(); cls = ch.get('class') or []
            k = 'h' if ch.name[0] == 'h' or 'chapterheading' in cls else 'sep' if 'stars' in cls else 'p'
            emit(text_of(ch), k, f, ch); continue
        flush(); walk(ch, f)
    flush()


def text_of_list(nodes):
    out = []
    for n in nodes:
        if isinstance(n, NavigableString): out.append(re.sub(r'\s+', ' ', str(n)))
        elif n.name == 'br': out.append('\n')
        else: out.append(text_of(n, inner=True))
    t = ''.join(out)
    return '\n'.join(re.sub(r' +', ' ', l).strip() for l in t.split('\n')).strip()


_text_of = text_of
def text_of(el, inner=False):
    out = []
    for d in el.descendants:
        if isinstance(d, Comment): continue
        if isinstance(d, NavigableString):
            out.append(re.sub(r'\s+', ' ', str(d)))
        elif d.name == 'br': out.append('\n')
    t = ''.join(out)
    if inner: return t
    return '\n'.join(re.sub(r' +', ' ', l).strip() for l in t.split('\n')).strip()


for f in spine:
    soup = BeautifulSoup(Z.read(f).decode(), 'html.parser')
    anchors['file:' + f] = len(paras)
    walk(soup.body, f)

# ---------- 쪽 (PDF) ----------
def key(t): return unicodedata.normalize('NFC', re.sub(r'\s+', '', t)).casefold()
D = pymupdf.open(PDF)
stream = []; pgof = []
rng = range(0, 756) if VOL == 1 else range(755, D.page_count)
for i in rng:
    lines = D[i].get_text().split('\n')
    if lines and lines[0].strip() == str(i): lines = lines[1:]
    k = key(' '.join(lines))
    stream.append(k); pgof += [i + 1] * len(k)
S = ''.join(stream)
# EPUB 글(문단마다, 빈칸 빼고·대소문자 무시)과 PDF 글을 글자마다 diff 로 맞춰 문단 첫 글자의 PDF 자리를 찾음
import subprocess, tempfile
K = [key(p['t']) for p in paras]; EK = ''.join(K)
td = tempfile.mkdtemp(); open(td + '/e', 'w').write('\n'.join(EK)); open(td + '/s', 'w').write('\n'.join(S))
dr = subprocess.run(['diff', td + '/e', td + '/s'], capture_output=True, text=True).stdout
emap = list(range(len(EK)))   # EPUB 글자 → PDF 글자 (같은 곳은 그대로 밀림)
ops = []
for l in dr.split('\n'):
    m = re.match(r'(\d+)(?:,(\d+))?([acd])(\d+)(?:,(\d+))?$', l)
    if m: ops.append((int(m[1]), int(m[2] or m[1]), m[3], int(m[4]), int(m[5] or m[4])))
# 같은 구간의 엇갈림(offset)을 차례로 계산
import bisect
marks = []; off = 0
for a1, a2, op, b1, b2 in ops:
    if op == 'a':   # PDF 에만 있는 글(b1~b2): EPUB a1 뒤에 끼어듦
        off += b2 - b1 + 1; marks.append((a1, off))
    elif op == 'd':   # EPUB 에만 (a1~a2)
        marks.append((a1 - 1, off)); off -= a2 - a1 + 1; marks.append((a2, off))
    else:
        marks.append((a1 - 1, off)); off += (b2 - b1) - (a2 - a1); marks.append((a2, off))
mk = [m[0] for m in marks]
def epos2s(i):   # i: EPUB 글자 번호(0부터)
    j = bisect.bisect_right(mk, i) - 1
    return i + (marks[j][1] if j >= 0 else 0)
cum = 0; miss = []
for n, p in enumerate(paras):
    sp = min(max(0, epos2s(cum)), len(pgof) - 1)
    p['pdf'] = pgof[sp]; p['pg'] = str(p['pdf'] - 1)
    cum += len(K[n])
# PDF 에 없는 2권 부록 2 'Transaction statement: (Mv.I.38.4)' 묶음 — 그 글이 있어야 할 PDF 1326쪽으로
for n, p in enumerate(paras):
    if p['t'] == 'Transaction statement: (Mv.I.38.4)':
        for q in paras[n:n + 7]: q['pdf'] = 1326; q['pg'] = '1325'
        print('PDF 에 없는 묶음(EPUB 에만):', n, '~', n + 6, '→ PDF 1326쪽')
# 1권 용어 풀이(Glossary): 한국어판 '용어 해설'은 가나다순으로 다시 늘어놓아 순서가 다름 → 낱말로 따로 짝지음(align.py --gl-sp) — 항목마다 k gl, term
if VOL == 1:
    for p in paras:
        m = re.match(r'([^:\n]{1,60}):\s', p['t'])
        if p['f'] == 'Section0029.html' and p['k'] == 'p' and m: p['k'] = 'gl'; p['term'] = m.group(1)
out = [{'pg': p['pg'], 'pdf': p['pdf'], 'k': p['k'], 't': p['t'], **({'term': p['term']} if p.get('term') else {})} for p in paras]
od = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(od, exist_ok=True)
json.dump(out, open(os.path.join(od, f'{BOOK}.en.paras.json'), 'w'), ensure_ascii=False, indent=0)
json.dump(anchors, open(os.path.join(od, f'{BOOK}.en.anchors.json'), 'w'), ensure_ascii=False, indent=0)
print(BOOK, '원서 문단', len(out), '제목', sum(p['k'] == 'h' for p in out), '구분', sum(p['k'] == 'sep' for p in out),
      '/ 쪽', out[0]['pdf'], '~', out[-1]['pdf'], '/ 쪽 못 찾음', len(miss))
for n in miss[:30]: print('  쪽 못 찾음', n, out[n]['pdf'], out[n]['t'][:70].replace('\n', ' '))

# ---------- 대조: 뽑은 글(빈칸 빼고) = EPUB 글(빈칸 빼고) ----------
def raw(f):
    s = Z.read(f).decode(); s = re.sub(r'<!--.*?-->', '', s, flags=re.S); s = re.sub(r'<head>.*?</head>', '', s, flags=re.S)
    return re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>', ' ', s)))
E = ''.join(raw(f) for f in spine); O = ''.join(re.sub(r'\s+', '', p['t']) for p in out)
if E == O: print('대조: 뽑은 글 = EPUB 글 (빈칸 빼고 한 글자도 다르지 않음)')
else:
    import subprocess, tempfile
    td = tempfile.mkdtemp(); open(td + '/e', 'w').write('\n'.join(E)); open(td + '/o', 'w').write('\n'.join(O))
    r = subprocess.run(['diff', td + '/e', td + '/o'], capture_output=True, text=True).stdout
    for l in r.split('\n'):
        m = re.match(r'(\d+)(?:,(\d+))?([acd])(\d+)(?:,(\d+))?$', l)
        if m: a = int(m[1]); print('  다름', l, repr(E[max(0, a - 25):a + 15]))
