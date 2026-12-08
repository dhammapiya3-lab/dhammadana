"""『물 위에 떠있는 공처럼 — 지혜에 이르는 길』(DL-0060, 묘원 지음, 행복한 숲 개정판 2009)
  → content/texts/DL-0060.json
  python3 tools/hwp2text_dl0060.py 책.hwp 책.pdf
  (다음에 python3 tools/split_chapters.py --write)

글은 한글(HWP) 파일에서, 쪽은 PDF 에서 (운영자 요청, 2026-12-07 — 『와서 보라』(DL-0056) 도구를 옮긴 것).
- 운영자가 준 파일은 인쇄본(264쪽)이 아니라 개정판 원고: 한글 파일 '물_위에_떠있는_공처럼_개정판.hwp' 와
  그것을 Hancom PDF 로 내보낸 A4 95쪽 PDF(글자층에 낱말 사이 빈칸이 빠진 곳이 많아 글은 한글 파일에서).
  쪽 번호가 어디에도 인쇄되지 않았으므로 쪽 이름은 모두 비움(===  ===) — 인쇄본 쪽 번호와 다름.
- 쪽 나눔: 한글 파일의 한글 글자를 차례대로 PDF 쪽마다 그 쪽 한글 글자 수만큼 나누고 쪽마다 글자 모음이 같은지 확인(다르면 멈춤).
- 한글 파일 문단(엔터) 하나 = 인쇄 줄 하나. 빈 문단(빈칸·U+00A0 뿐인 문단 포함)에서 연을 나누고, 한 연의 줄들은
  사이트 문단 하나 안의 줄 바꿈으로. 연은 시작한 쪽에 둠.
- 맨 앞 '물 위에 떠있는 공처럼(개정판/2009)'(차례 위에 함께 인쇄된 책 제목)은 넣지 않음(지침 — 맨 앞 책 제목은 뺌).
- 머리말: 원고에 머리말 글이 없어 운영자가 준 글(tools/dl0060/preface.txt — 글자 그대로, 끝 서명만 '>> ' 오른쪽 맞춤)을
  차례와 본문 사이 이름 없는 쪽 하나로 넣음 (운영자 요청, 2026-12-07). 그 다음 쪽에 인용 글(tools/dl0060/epigraph.txt — 운영자가 준 글,
  '―본문 중에서'는 '>> ' 오른쪽 맞춤)을 이름 없는 쪽 하나로 — '본문' 장은 이 쪽부터.
- 장: 차례(%% 한 화면, 쪽 번호가 인쇄되지 않아 줄마다 글 그대로 — 단계 표시 없음) · 본문(글 192편 가운데 본문에 있는 182편,
  'N. 제목' 굵은 줄은 '## ' 소제목 + 읽기 목차 아랫단계). 본문 장 이름 '본문'은 일반 이름(인쇄된 장 제목이 없음).
- 굵게: 한글 파일에서 굵은 글은 책 제목·'차례'·글 제목뿐 — 모두 '## ' 이거나 뺀 것이라 ** 표시 없음.
- 차례 줄 4곳은 운영자 결정(2026-12-07)으로 본문 제목에 맞춤: '92. 잘못된 것'→'92. 잘못', '104. 맞춤'→'104. 눈 맞춤',
  '136. 정신병환자와 미아'→'136. 정신질환자와 미아', '184. 城'→'184. 성(城)' (TOC_FIX). '190. 새로운 법法'은 그대로(운영자 결정).
- U+00A0 는 빈칸으로, 줄 앞뒤 빈칸은 빼고 줄 가운데 여러 칸 빈칸은 한 칸.
"""
import sys, os, re, json, bisect, collections
import xml.etree.ElementTree as ET, subprocess
import fitz

HWP, PDF = sys.argv[1], sys.argv[2]
BK, ED = 'DL-0060', '개정판'
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = '/tmp/dl0060'
os.makedirs(WORK, exist_ok=True)
xmlp = os.path.join(WORK, 'book.xml')
if not os.path.exists(xmlp) or os.path.getmtime(xmlp) < os.path.getmtime(HWP):
    with open(xmlp, 'wb') as f: subprocess.run(['hwp5proc', 'xml', HWP], stdout=f, check=True)
root = ET.parse(xmlp).getroot()
DI = root.find('DocInfo')
CS = list(DI.iter('CharShape'))
def csf(i):
    c = CS[int(i)]; return int(c.get('basesize')), c.get('bold') == '1'

P = []
for cs_ in root.find('BodyText').iter('ColumnSet'):
    for p in cs_.findall('Paragraph'):
        segs = []
        for l in p.findall('LineSeg'):
            for e in l:
                if e.tag == 'Text': segs.append((e.text or '', e.get('charshape-id')))
                elif e.tag == 'ControlChar' and e.get('name') == 'LINE_BREAK': segs.append(('\n', e.get('charshape-id')))
                elif e.tag == 'ControlChar' and e.get('name') == 'TAB': segs.append(('\t', e.get('charshape-id')))
                elif e.tag == 'FieldHyperLink':
                    for x in e.iter('Text'): segs.append((x.text or '', x.get('charshape-id')))
        assert not list(p.iter('GShapeObjectControl')) and not list(p.iter('TableControl'))
        t = ''.join(s for s, c in segs)
        bold = sum(len(s.strip()) for s, c in segs if c and csf(c)[1])
        P.append(dict(t=t, bold=bold > 0 and bold >= len(t.strip()) * 0.8))

# ---- 쪽 나눔 ----
H = re.compile('[가-힣]')
d = fitz.open(PDF)
NPG = d.page_count
def pdfchars(n):
    return [c for c in d[n - 1].get_text() if H.match(c)]
stream = [(i, ch) for i, q in enumerate(P) for ch in q['t'] if H.match(ch)]
bb, bp = [0], 0
for n in range(1, NPG + 1):
    pc = pdfchars(n); seg = stream[bp:bp + len(pc)]
    if collections.Counter(c for _, c in seg) != collections.Counter(pc):
        x, y = collections.Counter(c for _, c in seg), collections.Counter(pc)
        sys.exit(f'PDF {n}쪽 글자가 한글 파일과 다름 {dict((x - y).most_common(5))} {dict((y - x).most_common(5))}')
    bp += len(pc); bb.append(bp)
assert bp == len(stream), (bp, len(stream))
first = {}
for j, (i, ch) in enumerate(stream): first.setdefault(i, j)
PGOF, cur = [], 1
for i, q in enumerate(P):
    if i in first: cur = min(NPG, bisect.bisect_right(bb, first[i]))
    PGOF.append(cur)
print('쪽마다 한글 글자 모음이 PDF 와 같음:', NPG, '쪽, 한글', len(stream))

def clean(s):
    s = s.replace('\xa0', ' ').replace('　', ' ').replace('\t', ' ')
    return re.sub(r'(?<=\S) {2,}', ' ', s).strip()

pages = collections.OrderedDict()
chapters, subs = [], []
def add(n, s, kind=None, title=None):
    pages.setdefault(n, []).append(s)
    if kind:
        a = re.sub(r'^(## |%% )', '', s).strip()[:20]
        (chapters if kind == 'ch' else subs).append((title or re.sub(r'^## ', '', s).strip(), n, len(pages[n]) - 1, a))

TOC_FIX = {'92. 잘못된 것': '92. 잘못', '104. 맞춤': '104. 눈 맞춤',
           '136. 정신병환자와 미아': '136. 정신질환자와 미아', '184. 城': '184. 성(城)'}
TITLE = '물 위에 떠있는 공처럼(개정판/2009)'
assert clean(P[0]['t']) == TITLE
heads, toc_rows = [], []
def add_supplement(n):
    """보충 한글 파일(hwp5txt)의 141~150편: 제목 줄 = '## ', 빈 줄로 연을 나눔."""
    txt = open(os.path.join(REPO, 'tools/dl0060/supplement.txt'), encoding='utf-8').read()
    st = []
    def fl():
        if st: add(n, '\n'.join(st)); st.clear()
    for ln in txt.split('\n'):
        t = clean(ln)
        if not t: fl(); continue
        if re.match(r'1(4[1-9]|50)\. ', t) and not st:
            add(n, '## ' + t, 'sub'); continue
        st.append(t)
    fl()
i, stanza, sp = 1, [], None
def flush():
    global stanza
    if stanza: add(sp, '\n'.join(stanza))
    stanza = []
while i < len(P):
    q = P[i]; n = PGOF[i]; pt = clean(q['t'])
    if not pt: flush(); i += 1; continue
    if pt == '차례' and q['bold']:
        add(n, '## 차례', 'ch', '차례'); i += 1; continue
    if not heads and not q['bold']:      # 차례 줄
        toc_rows.append(TOC_FIX.get(pt, pt)); i += 1; continue
    if q['bold']:                        # 글 제목
        assert re.match(r'\d+\. ', pt), (i, pt)
        flush()
        if pt.startswith('151. '):         # 141~150 — 원고에 빠져 운영자가 준 보충 한글 파일에서 (2026-12-07, tools/dl0060/supplement.txt)
            add_supplement(n)
        if toc_rows:
            add(1, '%% ' + '\n'.join(toc_rows)); toc_rows = []
        add(n, '## ' + pt, 'sub'); heads.append(pt); i += 1; continue
    if not stanza: sp = n
    stanza.append(pt); i += 1
flush()

# 머리말 — 원고(한글 파일·PDF)에 없어 운영자가 채팅으로 준 글 그대로 (2026-12-07, tools/dl0060/preface.txt)
PRE = os.path.join(REPO, 'tools/dl0060/preface.txt')
pre = [x.strip() for x in open(PRE, encoding='utf-8').read().split('\n\n') if x.strip()]
for k, x in enumerate(pre):
    add(6.5, x, 'ch' if k == 0 else None, '머리말')
# 머리말 다음 쪽의 인용 글(본문 31편에서 뽑은 글) — 운영자가 준 글 그대로 (2026-12-07, tools/dl0060/epigraph.txt)
EPI = os.path.join(REPO, 'tools/dl0060/epigraph.txt')
epi = [x.strip() for x in open(EPI, encoding='utf-8').read().split('\n\n') if x.strip()]
for k, x in enumerate(epi):
    add(6.7, x, 'ch' if k == 0 else None, '본문')

order = [n for n in sorted(pages) if pages[n]]
idx = {k: j for j, k in enumerate(order)}
items = sorted([(n, j, t, a, False) for t, n, j, a in chapters] + [(n, j, t, a, True) for t, n, j, a in subs], key=lambda x: (x[0], x[1], x[4]))
toc = []
for n, j, t, a, sb in items:
    e = dict(title=t, page=idx[n] + 1, sub=sb)
    if j > 0 and a: e['at'] = a
    toc.append(e)
body = ''
for n in order:
    body += "===  ===\n\n" + '\n\n'.join(pages[n]) + '\n\n'
body = body.rstrip() + '\n'
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
old = json.load(open(out)) if os.path.exists(out) else {}
res = {'book': BK, 'edition': ED, 'toc': toc, 'images': [], 'body': body}
for k in ('say', 'ph', 'fn_site', 'p_site'):
    if k in old: res[k] = old[k]
json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
print('장', len(chapters), '글 제목', len(subs), '쪽', len(order), '→', out)
json.dump(dict(heads=heads, toc_rows=None), open(os.path.join(WORK, 'heads.json'), 'w'), ensure_ascii=False)
