"""『위빳싸나 수행방법 • 수행보고 방법 길라잡이』(DL-0086, 마하시 사야도·빤디따라마 쉐따웅꼰 사야도 법문, 아야 마나삐까 옮김) PDF → content/texts/DL-0086.json
  python3 tools/pdf2text_dl0086.py 책.pdf [--verify] [--joins]

PDF 53쪽 (한글 파일을 Microsoft Print To PDF 로 낸 A4, 2025-11-06). PDF 쪽 = 쪽 아래 인쇄 쪽('- 1 -'). 표지·차례·판권지 없음.
장 둘: 1쪽 '위빳사나 수행 방법 안내'(소제목 없음), 21쪽(장 표지) '수행 보고 방법 길라잡이'(소제목 '## ' — 읽기 목차 아랫단계).
글자층: 낱말 사이 빈칸은 글자 사이 간격(5pt 넘게)으로만 남음. 부호 글자(ā ṇ ñ…)는 다른 글꼴로 따로 찍히고 그 자리에
  빈칸 글자가 겹쳐 있음 → 빈칸 글자는 모두 버리고 보이는 글자를 가로 자리 차례로 늘어놓아 간격으로 빈칸을 되살림(가장자리까지 늘린 줄의 넓은 빈칸은 하나로).
굵은 줄(장 제목·지은이·소제목)은 글자를 채움+테두리(type 1)로 두 번 찍음 → 한 번만.
문단: 첫 줄 들여쓰기(+7.5pt 또는 +15pt)·빈 줄 뒤·덜 찬 줄 뒤 = 새 문단. 그 밖의 줄은 앞 줄에 이음.
  줄 끝에서 낱말이 잘리는 조판(글자 단위 줄 나눔)이고 줄 끝 빈칸은 남아 있지 않음 → 띄울지 붙일지는 tools/dl0086_joins.json 에
  줄마다 적어 둠(kiwi 띄어쓰기로 초안 → 모두 읽고 바로잡음). --joins 는 이 파일의 초안을 만들고 목록을 보여 줌.
줄마다 두는 곳: 22쪽 경구 '1.'~'10.', 34쪽 '∙' 항목(→ '● ' 매달린 들여쓰기), 35쪽 (1)~(3), 잇달은 '⇒' 줄.
글자는 PDF 그대로(오자·곧은 따옴표도 그대로).  --verify: 빈칸·표시를 뺀 본문 글자 = PDF 글자(쪽마다).
"""
import sys, re, json, os, collections, warnings
warnings.filterwarnings('ignore')
import pymupdf

args = [a for a in sys.argv[1:] if not a.startswith('--')]
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, ED = 'DL-0086', '초판'
JF = os.path.join(REPO, 'tools/dl0086_joins.json')
src = pymupdf.open(args[0])
MK_JOINS = '--joins' in sys.argv
JO = json.load(open(JF)) if os.path.exists(JF) and not MK_JOINS else {}
if MK_JOINS:
    from kiwipiepy import Kiwi
    kw = Kiwi()
NEWJ = {}


def lines(p):
    """[(바탕선 y, x0, x1, 글, 굵게, 크기)]"""
    bold = set()
    for s in p.get_texttrace():
        if s['type'] == 1:
            for c in s['chars']: bold.add(round(c[2][1]))
    rows = collections.defaultdict(list)
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    if c['c'].strip(): rows[round(c['origin'][1])].append((c['origin'][0], c['bbox'][2], c['c'], s['size']))
    out = []
    for y in sorted(rows):
        r = sorted(rows[y]); t = r[0][2]
        for a, b in zip(r, r[1:]):
            t += (' ' if b[0] - a[1] > 4 else '') + b[2]
        out.append((y, r[0][0], r[-1][1], t, y in bold, r[0][3]))
    return out


def join(n, y, a, b):
    """앞 줄 끝 + 다음 줄 첫머리: 띄우면 ' ', 붙이면 ''"""
    k = f'{n}:{y}'
    if k in JO: return ' ' if JO[k] else ''
    if not MK_JOINS: sys.exit(f'줄 이음이 정해지지 않은 곳 {k}: …{a[-12:]} | {b[:12]}')
    if a[-1] in '.,?!:;': v, d = 1, 9
    else:
        x, z = a[-30:].lstrip(), b[:30]
        q = kw.space(x + z)      # 붙여 넣고 kiwi 가 그 자리를 띄우는지
        c = len(re.sub(r'\s', '', x)); i = m = 0
        while m < c: m += not q[i].isspace(); i += 1
        v = d = int(q[i:i + 1].isspace())
    NEWJ[k] = v; WR.append((k, d, a[-14:], b[:12], v))
    return ' ' if v else ''


WR = []
PAGES = []; VT = {}
chapters = []
cur = None        # 이어 쓸 문단 [쪽, 번호]
prev_y = None
full = True         # 앞 줄이 오른쪽 끝까지 찼는지 (덜 찼으면 들여쓰기가 없어도 새 문단 — 5·7·28쪽 세 곳)
for n in range(1, len(src) + 1):
    L = lines(src[n - 1])
    foot = L.pop(); assert foot[3] == f'- {n} -', foot
    P = []; PAGES.append(P)
    VT[n] = ''.join(l[3] for l in L)
    prev_y = None
    for y, x0, x1, t, b, z in L:
        gap = prev_y is not None and y - prev_y > 40
        prev_b = P and P[-1][0]
        if b:
            if z > 25: P.append(['T', '^^ ' + t]); chapters.append((t, n, None, False)); cur = None
            elif x0 > 100:
                if P and P[-1][0] == 'R': P[-1][1] += '\n**' + t + '**'
                else: P.append(['R', '>> **' + t + '**'])
                cur = None
            else: P.append(['H', '## ' + t]); chapters.append((t, n, t, True)); cur = None
            prev_y = y; continue
        item = None
        if n == 22 and re.match(r'\d+\. ', t): item = 'N'
        elif t.startswith('∙'): item = 'D'; t = '● ' + t[1:].strip()
        elif n == 35 and re.match(r'\(\d\) ', t): item = 'N'
        elif t.startswith('⇒'): item = 'A'
        if item:
            if P and P[-1][0] == item and not gap and cur: P[-1][1] += '\n' + t
            elif n == 35 and item == 'N' and cur and not gap: P[cur[1]][1] += '\n' + t
            else: P.append([item, t])
            cur = (n, len(P) - 1); prev_y = y; continue
        inlist = cur and PAGES[cur[0] - 1][cur[1]][0] in 'ND'
        if cur and not gap and (x0 < 60 and full or inlist) and not (inlist and x0 < 60):
            q = PAGES[cur[0] - 1][cur[1]]
            q[1] += join(n, y, q[1], t) + t
        else:
            P.append(['B', t]); cur = (n, len(P) - 1)
        prev_y = y; full = x1 > 537.5

if MK_JOINS:
    json.dump(NEWJ, open(JF, 'w'), separators=(',', ':'))
    for w in WR: print(w[0], f'{w[1]}', w[2] + ('␣' if w[4] else '|') + w[3], sep='\t')

toc = [dict(title=t, page=n, sub=s, **({'at': re.sub(r'\*', '', a)[:20]} if a else {})) for t, n, a, s in chapters]
# 쪽 첫머리에서 시작하는 소제목은 at 없이
for c in toc:
    if c.get('at') and PAGES[c['page'] - 1][0][1] == '## ' + c['title']: del c['at']
body = ''.join(f'=== {i + 1}쪽 ===\n\n' + ''.join(q[1] + '\n\n' for q in P) for i, P in enumerate(PAGES)).rstrip() + '\n'
out = os.path.join(REPO, 'content/texts', f'{BK}.json')
json.dump({'book': BK, 'edition': ED, 'toc': toc, 'images': [], 'body': body}, open(out, 'w'), ensure_ascii=False, indent=1)
print('쪽', len(PAGES), '문단', sum(map(len, PAGES)), '장', sum(not c['sub'] for c in toc), '소제목', sum(c['sub'] for c in toc), '→', out)

if '--verify' in sys.argv:
    # 문단은 시작한 쪽에 두므로 책 전체를 차례대로 견줌
    b = re.sub(r'^===.*===$', '', body, flags=re.M)
    b = re.sub(r'^(\^\^ |>> |## )', '', b, flags=re.M).replace('**', '').replace('●', '∙')
    raw = ''
    for p in src:   # 따로 한 번 더: texttrace 의 채움(type 0) 글자로
        rows = collections.defaultdict(list)
        for s in p.get_texttrace():
            if s['type'] == 0:
                for c in s['chars']:
                    if chr(c[0]).strip(): rows[round(c[2][1])].append((c[2][0], chr(c[0])))
        for y in sorted(rows)[:-1]: raw += ''.join(c for _, c in sorted(rows[y]))
    f = lambda s: re.sub(r'\s', '', s)
    A, B = f(b), f(raw)
    print('본문 글자', len(A), 'PDF 글자', len(B), '같음' if A == B else '다름')
    if A != B:
        i = next((i for i, (x, y) in enumerate(zip(A, B)) if x != y), min(len(A), len(B)))
        print(A[i - 20:i + 20], '|', B[i - 20:i + 20])
