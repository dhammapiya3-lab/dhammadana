"""『담마짝까(dhammacakka, 법륜)란 무엇인가?』(DL-0087, 빤디따라마 쉐따웅꼰 사야도지 법문, 아야 마나삐까 옮김) PDF → content/texts/DL-0087.json
  python3 tools/pdf2text_dl0087.py 책.pdf [--verify] [--joins]

PDF 41쪽 (한글 파일을 Microsoft Print To PDF 로 낸 A4, 2025-11-06). PDF 쪽 = 인쇄 쪽('- 1 -') + 3.
넣지 않은 것: PDF 1쪽(앞표지 — 연꽃 그림), 2쪽(제목만 있는 반표제). 둘 다 PDF 3·4쪽에 같은 글이 있음.
장 셋: PDF 3쪽 = 속표지(제목·법문·번역) + 머리말('* 이 법문은…', 쪽을 하나 더 두어 나눔), PDF 4쪽부터 본문(소제목 없음).
글자층은 DL-0086 과 같음: 낱말 사이 빈칸은 글자 사이 간격으로만 남음, 굵은 줄은 채움+테두리로 두 번 찍음(rawdict 는 한 번).
문단: 첫 줄 들여쓰기(+11~12pt) 또는 덜 찬 줄 뒤 = 새 문단. 쪽을 넘는 문단은 인쇄된 쪽에서 나누고(앞 책 DL-0086 운영자 요청대로)
  잘린 낱말은 앞 쪽에 붙이며, 텍스트 JSON `cont` 에 이어짐을 적음.
줄 끝에서 낱말이 잘리는 조판이고 줄 끝 빈칸이 없음 → 띄움/붙임은 tools/dl0087_joins.json 에 줄마다(kiwi 초안 → 모두 읽고 바로잡음).
글자는 PDF 그대로(오자·곧은 따옴표도). 제목의 '․'(U+2024)만 인쇄본에 보이는 모양대로 '·'(화면 글꼴에서는 마침표처럼 내려앉아 보임).  --verify: 빈칸·표시를 뺀 본문 글자 = PDF 글자.
"""
import sys, re, json, os, collections
import pymupdf
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BK, ED = 'DL-0087', '초판 2쇄'
JF = os.path.join(REPO, 'tools/dl0087_joins.json')
src = pymupdf.open([a for a in sys.argv[1:] if not a.startswith('--')][0])
MK = '--joins' in sys.argv
JO = json.load(open(JF)) if os.path.exists(JF) and not MK else {}
if MK:
    from kiwipiepy import Kiwi
    kw = Kiwi()


def lines(p):
    rows = collections.defaultdict(list)
    for b in p.get_text('rawdict')['blocks']:
        for l in b.get('lines', []):
            for s in l['spans']:
                for c in s['chars']:
                    if c['c'].strip(): rows[round(c['origin'][1])].append((c['origin'][0], c['bbox'][2], c['c']))
    out = []
    for y in sorted(rows):
        r = sorted(rows[y]); t = r[0][2]
        for a, b in zip(r, r[1:]):
            g = b[0] - a[1]
            t += (' ' if g > 4 and b[2] not in '.,' else '') + b[2]
        out.append((y, r[0][0], r[-1][1], t))
    return out


def join(n, y, a, b):
    k = f'{n}:{y}'
    if k in JO: return ' ' if JO[k] else ''
    if not MK: sys.exit(f'줄 이음이 정해지지 않은 곳 {k}: …{a[-12:]} | {b[:12]}')
    if a[-1] in '.,?!:;': v = 1
    else:
        x, z = a[-30:].lstrip(), b[:30]
        q = kw.space(x + z); c = len(re.sub(r'\s', '', x)); i = m = 0
        while m < c: m += not q[i].isspace(); i += 1
        v = int(q[i:i + 1].isspace())
    JO[k] = v
    return ' ' if v else ''


L = lines(src[2])
assert L[1][3] == '이란 무엇인가?' and L[3][3] == '우 빤디따 큰스님', L[:5]
TITLE = (L[0][3] + L[1][3]).replace('․', '·')
pages = [('', ['^^ ' + TITLE, '>> ' + L[2][3] + '\n' + L[3][3], '>> ' + L[4][3]], ''), ('', [], '')]


def body(n, L, P, prev):
    """prev: 앞 쪽에서 이어지는 문단이 있으면 그 [쪽 문단 목록]"""
    cont = ''; full = prev is not None; last = prev
    for i, (y, x0, x1, t) in enumerate(L):
        if last is not None and full and x0 < 80:
            sep = join(n, y, last[-1], t)
            if last is not P:      # 쪽 첫 줄 — 앞 쪽 문단이 이어짐
                if not sep:        # 잘린 낱말의 뒷조각은 앞 쪽으로
                    h, _, t = t.partition(' '); last[-1] += h
                P.append(t); cont = ' '
            else: P[-1] += sep + t
        else: P.append(t)
        last = P; full = x1 > 500
    return cont, (P if full else None)


body(3, L[5:], pages[1][1], None)
prev = None
for n in range(4, len(src) + 1):
    L = lines(src[n - 1]); foot = L.pop(); assert foot[3] == f'- {n - 3} -', foot
    P = []
    if n == 4:
        assert (L[0][3] + L[1][3]).replace('․', '·') == TITLE, L[:3]
        P += ['^^ ' + TITLE, ':: ' + L[2][3]]; Q = []; c, r = body(n, L[3:], Q, None); P += Q
        prev = P if r else None
    else: c, prev = body(n, L, P, prev)
    pages.append((f'{n - 3}쪽', P, c))
if MK: json.dump(JO, open(JF, 'w'), separators=(',', ':'))

text = ''.join(f'=== {p} ===\n\n' + ''.join(q + '\n\n' for q in P) for p, P, _ in pages).replace('===  ===', '=== ===').rstrip() + '\n'
toc = [dict(title='속표지', page=1, sub=False), dict(title='머리말', page=2, sub=False), dict(title=TITLE, page=3, sub=False)]
J = {'book': BK, 'edition': ED, 'toc': toc, 'images': [], 'body': text, 'cont': {str(i + 1): c for i, (_, _, c) in enumerate(pages) if c}}
json.dump(J, open(os.path.join(REPO, f'content/texts/{BK}.json'), 'w'), ensure_ascii=False, indent=1)
print('쪽', len(pages), '문단', sum(len(P) for _, P, _ in pages), '이어진 쪽', len(J['cont']))

if '--verify' in sys.argv:
    b = re.sub(r'^===.*===$', '', text, flags=re.M); b = re.sub(r'^(\^\^ |>> |:: )', '', b, flags=re.M)
    raw = ''
    for i, p in enumerate(src):      # 따로 한 번 더: texttrace 의 채움(type 0) 글자로
        if i < 2: continue
        rows = collections.defaultdict(list)
        for s in p.get_texttrace():
            if s['type'] == 0:
                for c in s['chars']:
                    if chr(c[0]).strip(): rows[round(c[2][1])].append((c[2][0], chr(c[0])))
        ys = sorted(rows)
        for y in ys[:-1] if i > 2 else ys: raw += ''.join(c for _, c in sorted(rows[y]))
    f = lambda s: re.sub(r'\s', '', s)
    A, B = f(b), f(raw).replace('․', '·'); print('본문 글자', len(A), 'PDF 글자', len(B), '같음' if A == B else '다름')
    if A != B:
        i = next((i for i, (x, y) in enumerate(zip(A, B)) if x != y), min(len(A), len(B))); print(A[i - 20:i + 20], '|', B[i - 20:i + 20])
