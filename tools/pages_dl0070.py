"""『알라와까숫따』(DL-0070) — 전자책으로 만든 본문에 종이책 쪽 번호를 넣고 인쇄본 꼴을 따름.

  python3 tools/epub2text_dl0070.py 책.epub --verify        # 전자책 → content/texts/DL-0070.json (쪽 이름 없음)
  python3 tools/pages_dl0070.py 인쇄본.pdf [--diff 다른곳.tsv]   # 그 본문에 쪽 번호·인쇄본 꼴

운영자 결정(2026-12-13): "온라인 읽기(전자책)가 최신 개정판이니 내용은 바꾸지 말고 형식만 참고, 쪽수를 기재".
글자는 전자책 그대로 두고, 인쇄본 PDF('알라와까숫따본문13.pdf', 2019-09-30 InDesign, 97쪽 — 한 PDF 쪽에 책 두 쪽이
펼쳐져 있음: PDF n쪽 왼쪽 = 책 2n-2쪽, 오른쪽 = 2n-1쪽)의 쪽 경계를 글자 맞추기로 옮겨 '=== N쪽 ===' 을 넣는다
(DL-0068·0069 방식). 쪽 꼬리(머리글·쪽 번호)·각주 구역·각주 번호 위첨자는 견주지 않음.

쪽: 속표지·예경문·책 소개·차례(인쇄본 1~7쪽, 쪽 번호 없음)와 인쇄본에 없는 '알라와까숫따 게송' 장은 이름 없는 쪽,
약어 8 · 일러두기 9 · 법문 1~16 11~178 · 번역 179~186 · 마치며 188(회향)~190(교정 안내) · 판권지 191.
쪽 경계가 문단 가운데면 낱말 끝에서 나누고(쪽을 넘어간 낱말은 앞 쪽), 꾸밈 표시(** °°) 안·각주 번호 앞에서는 나누지 않음,
'해석'·'대역'·말하는 이 꼬리표만 앞 쪽에 남으면 꼬리표째 다음 쪽(인쇄본은 꼬리표와 글이 같은 쪽). 장이 바뀌면 늘 새 쪽.
쪽 첫머리에 그림만 있으면(법문 머리 그림·법고 그림) 그 그림도 그 쪽에. 각주는 그 번호가 나오는 쪽 끝에.

형식(인쇄본을 따름): 대역·위첨자 빠알리 풀이는 작은 바로 선 글씨(텍스트 JSON pli_small), 마치며 회향 묶음은 가운데(':: '),
법보시 명단 '법문 | …' 앞말 굵게, 차례 줄 끝에 쪽 번호(' | N'). 인용문·게송 들여쓰기(++)·'해석'·'대역' 꼬리표는 인쇄본도 같아 그대로.
--diff: 두 판의 글자가 다른 곳(빈칸 무시) 목록 — 두 판 견주기(지침). 본문은 고치지 않음.
끝에 빈칸·쪽 표시·꾸밈 표시를 빼고 글자가 바꾸기 전과 같은지, 각주가 모두 그대로인지 확인한다.
"""
import json, re, sys
import difflib
import pymupdf

bk = 'DL-0070'
args = sys.argv[1:]
PDF = next(a for a in args if a.lower().endswith('.pdf'))
DIFF = args[args.index('--diff') + 1] if '--diff' in args else None
SRC = f'content/texts/{bk}.json'
J = json.load(open(SRC))
assert not re.search(r'^=== \d+쪽 ===$', J['body'], re.M), '이미 쪽 번호가 있음 — epub2text_dl0070.py 부터 다시 돌릴 것'
UNNAMED = {'속표지', '예경문', '책 소개', '차례', '알라와까숫따 게송'}
PAGED = ('약어', '마치며')   # 쪽을 맞추는 구간: 약어 ~ 번역, 마치며
COPY_PAGE = '191'

# ── 본문 → 장 화면(chunk)마다 문단·각주 ──
chunks = J['body'].split('=== ===\n')[1:]
title_of = {t['page']: t['title'] for t in J['toc'] if not t['sub']}
assert len(title_of) == len(chunks) and all(not t['sub'] for t in J['toc'])
CH = []   # {'title', 'paras': [글], 'fn': {번호: 각주 문단}}
for i, c in enumerate(chunks, 1):
    ps = [p for p in c.strip('\n').split('\n\n') if p]
    fn = {re.match(r'\[\^(\d+)\]:', p).group(1): p for p in ps if re.match(r'\[\^\d+\]:', p)}
    CH.append({'title': title_of[i], 'paras': [p for p in ps if not re.match(r'\[\^\d+\]:', p)], 'fn': fn})

# ── 형식 ──
for c in CH:
    if c['title'] == '마치며':
        out, roll = [], False
        for p in c['paras']:
            if p.startswith('++ '): p = ':: ' + p[3:]                       # 회향 — 인쇄본처럼 가운데
            if p == '**법보시 명단**': roll = True
            elif roll and re.match(r'[^|\n*]{1,12} \| ', p):
                k, _, v = p.partition(' | '); p = f'**{k}** | {v}'           # 명단 앞말 굵게
            out.append(p)
        c['paras'] = out

# ── 인쇄본 글자 (책 쪽마다) ──
def pdf_chars(path, first=5, last=96):
    d = pymupdf.open(path); out = []
    for pn in range(first, last + 1):
        halves = {0: [], 1: []}
        for b in d[pn - 1].get_text('rawdict')['blocks']:
            for l in b.get('lines', []):
                for sp in l['spans']:
                    t = ''.join(ch['c'] for ch in sp['chars'])
                    if not t.strip(): continue
                    side = 1 if sp['bbox'][0] >= 380 else 0
                    halves[side].append((sp['origin'][1], sp['bbox'][0], sp['size'], sp['font'], t, l['bbox'][1]))
        for side in (0, 1):
            bp = 2 * pn - 2 + side
            sps = [s for s in halves[side] if s[5] < 480]                          # 쪽 꼬리
            lm = 430 if side else 70
            fny = min([s[5] for s in sps if s[2] < 7.5 and 'Bold' in s[3] and s[1] < lm and re.match(r'\s*\d', s[4])] + [9e9])
            sps = [s for s in sps if s[5] < fny - 0.5]                             # 각주 구역
            sps = [s for s in sps if not (s[2] < 8.5 and re.fullmatch(r'\s*\d+\s*', s[4]))]   # 각주 번호 위첨자
            main = sorted({round(s[0], 1) for s in sps if s[2] >= 8.5})
            def base(s):
                if s[2] >= 8.5: return s[0]
                c = [m for m in main if -1.5 <= m - s[0] <= 9]
                return c[0] if c else s[0]
            for s in sorted(sps, key=lambda s: (round(base(s)), s[1])):
                for ch in s[4]:
                    if not ch.isspace() and ch not in '\xad\u200c\x07|': out.append((ch, bp))   # 막대 '|' 는 견주지 않음(본문도 뺌)
    return out

P = pdf_chars(PDF)
PS = ''.join(a for a, _ in P)

TOK = re.compile(r'\*\*|°°|\[\^\d+\]|!\[[^\]]*\]\([^)]*\)|\|---\|---\||^(?:## |:: |\+\+ |>> |\^\^ |%% )')
ep, epos = [], []
on = False
for ci, c in enumerate(CH):
    if c['title'] in PAGED: on = True
    if c['title'] in ('알라와까숫따 게송', '판권지'): on = False
    if c['title'] == '마치며': on = True
    if not on: continue
    for pi, t in enumerate(c['paras']):
        i = 0
        while i < len(t):
            m = TOK.match(t, i) if (i == 0 or t[i] in '*°[!|') else None
            if m and m.end() > i: i = m.end(); continue
            if not t[i].isspace() and t[i] != '|': ep.append(t[i]); epos.append((ci, pi, i))
            i += 1
ES = ''.join(ep)
sm = difflib.SequenceMatcher(None, PS, ES, autojunk=False)
blocks = sm.get_matching_blocks()
first = {}
for i, (_, p) in enumerate(P): first.setdefault(p, i)

def ep_of(i):
    for a, b, n in blocks:
        if a + n > i: return b + max(0, i - a)
    return len(ep)

starts = {}   # (장, 문단) → [(자리, 쪽 이름)]
last = -1
for p in sorted(first):
    e = ep_of(first[p])
    if e >= len(ep) or e <= last: continue
    last = e
    ci, pi, i = epos[e]
    starts.setdefault((ci, pi), []).append((i, str(p)))
print('일치 비율', round(sm.ratio(), 4), '쪽 경계', sum(map(len, starts.values())), '/', len(first))

if DIFF:
    rows = []
    for op, a1, a2, b1, b2 in sm.get_opcodes():
        if op == 'equal': continue
        pa, pb = PS[a1:a2], ES[b1:b2]
        kind = '문장부호' if re.fullmatch(r'[^\w가-힣]*', pa + pb) else '글자'
        rows.append((P[min(a1, len(P) - 1)][1], kind, PS[max(0, a1 - 12):a1] + '[' + pa + ']' + PS[a2:a2 + 12],
                     ES[max(0, b1 - 12):b1] + '[' + pb + ']' + ES[b2:b2 + 12]))
    with open(DIFF, 'w') as f:
        f.write('인쇄 쪽\t종류\t종이책(2019 인쇄본 PDF)\t전자책(사이트 본문)\n')
        for r in rows: f.write('\t'.join(map(str, r)) + '\n')
    print('두 판이 다른 곳', len(rows), '(문장부호만', sum(r[1] == '문장부호' for r in rows), ')')


def safe_split(t, ci):
    j = ci
    while t[j - 2:j] in ('°°', '**'): j -= 2
    if not (j == 0 or t[j - 1].isspace()): j = ci
    while j < len(t) and not t[j - 1].isspace(): j += 1
    while j < len(t):
        head = t[:j]
        if head.count('**') % 2 == 0 and head.count('°°') % 2 == 0 and not re.search(r'\[\^\d*$', head): break
        j += 1
        while j < len(t) and not t[j - 1].isspace(): j += 1
    return j


PRE = re.compile(r'^(?:## |:: |\+\+ |>> |\^\^ )')
LABEL = re.compile(r'(?:\+\+ )?\*\*[^*\n]+\*\*\s*')
noch = lambda h: not re.sub(r'[\s|]', '', re.sub(r'^(?:## |:: |\+\+ |>> |\^\^ |%% )|\*\*|°°', '', h))   # 견줄 글자가 없음

# 쪽을 넘어간 조각이 빠알리 원문(P)·해석/대역(L) 묶음의 일부인지 — 화면 묶음 간격 q_cont (지침, 2026-12-13 — DL-0068·0069 와 같게)
def qkind(t):
    if re.match(r'(?:\+\+ )?\*\*(해석|대역)\*\*\n', t): return 'L'
    if not re.search(r'[가-힣]', re.sub(r'[❶-❿①-⑳]', '', t)) and re.search(r'[A-Za-zā-ž]', t): return 'P'
    return ''
CONT = set()   # (조각 글, 종류)
id_ = lambda frag, whole: (frag, qkind(whole))

# ── 쪽 나누기 ──
pages = []   # [쪽 이름, [문단], 장 번호]
toc_at = {}
label = ''
for ci, c in enumerate(CH):
    t0 = c['title']
    if t0 in UNNAMED: label = ''
    if t0 == '판권지': label = COPY_PAGE
    pages.append([label, [], ci]); toc_at[t0] = len(pages)

    def newpage(lab):
        cur = pages[-1]
        if all(p.startswith('![') for p in cur[1]):   # 그림만 있는 쪽 머리 — 그림도 새 쪽으로
            cur[0] = lab
        else:
            pages.append([lab, [], ci])

    for pi, t in enumerate(c['paras']):
        cuts = []
        for i, lab in starts.get((ci, pi), []):
            head = t[:i]
            if i == 0 or noch(head) or LABEL.fullmatch(head):
                newpage(lab); label = lab; continue
            j = safe_split(t, i)
            if noch(t[:j]):
                newpage(lab); label = lab; continue
            if j >= len(t.rstrip()) or LABEL.fullmatch(t[:j]):
                if j >= len(t.rstrip()): cuts.append((None, lab))
                else: newpage(lab); label = lab
                continue
            cuts.append((j, lab))
        pre = (PRE.match(t) or [''])[0]; s0 = 0; pend = None
        for j, lab in cuts:
            if j is None: pend = lab; continue
            if s0: CONT.add(id_(pre + t[s0:j].strip(), t))
            pages[-1][1].append(t[s0:j].rstrip() if s0 == 0 else pre + t[s0:j].strip())
            pages.append([lab, [], ci]); label = lab; s0 = j
        if s0: CONT.add(id_(pre + t[s0:].strip(), t))
        pages[-1][1].append(t if s0 == 0 else pre + t[s0:].strip())
        if pend: pages.append([pend, [], ci]); label = pend
pages = [p for p in pages if p[1]]
# 장 첫 쪽 다시 셈 (빈 쪽을 뺐으므로)
toc_at = {}
for k, (lab, ps, ci) in enumerate(pages, 1):
    toc_at.setdefault(CH[ci]['title'], k)

# 차례 줄 끝에 쪽 번호
plab = {CH[ci]['title']: lab for lab, ps, ci in reversed(pages)}
for pg in pages:
    for k, p in enumerate(pg[1]):
        if p.startswith('%% '):
            lines = p[3:].split('\n')
            lines = [l + (f' | {plab[l]}' if plab.get(l) else '') for l in lines]
            pg[1][k] = '%% ' + '\n'.join(lines)

# 각주는 그 쪽 끝에
used = []
body = ''
for lab, ps, ci in pages:
    ns = []
    for n in re.findall(r'\[\^(\d+)\]', '\n'.join(ps)):
        if n not in ns: ns.append(n)
    fns = [CH[ci]['fn'][n] for n in ns]; used += [(ci, n) for n in ns]
    body += (f'=== {lab}쪽 ===\n' if lab else '=== ===\n') + '\n\n'.join(ps + fns) + '\n\n'
body = body.rstrip() + '\n'
want = [(ci, n) for ci, c in enumerate(CH) for n in c['fn']]
assert sorted(used) == sorted(want) and len(used) == len(set(used)), '각주 짝이 맞지 않음'

toc = [{'title': c['title'], 'page': toc_at[c['title']], 'sub': False} for c in CH]
qcont = {}
for k, (lab, ps, ci) in enumerate(pages, 1):
    for i, p in enumerate(ps):
        for frag, kd in CONT:
            if kd and frag == p: qcont[f'{k}:{i}'] = kd
out = dict(J); out['body'] = body; out['toc'] = toc; out['pli_small'] = True; out['q_cont'] = qcont
keys = ['book', 'edition', 'pli_small', 'q_gap', 'q_cont', 'toc', 'images', 'body']
out = {k: out[k] for k in keys if k in out} | {k: v for k, v in out.items() if k not in keys}
with open(SRC, 'w') as f:
    json.dump(out, f, ensure_ascii=False, indent=2); f.write('\n')

# ── 확인: 글자가 그대로인지 ──
FND = re.compile(r'^\[\^\d+\]: .*?(?=\n\n|\Z)', re.M | re.S)
bare = lambda s: re.sub(r'\s+', '', re.sub(r'^=== .*?===$|^(?:## |:: |\+\+ |>> |\^\^ |%% )| \| \d+$|\*\*', '', FND.sub('', s), flags=re.M))
same = bare(J['body']) == bare(body) and sorted(FND.findall(J['body'])) == sorted(FND.findall(body))
labs = [lab for lab, _, _ in pages if lab]
print('q_cont', qcont)
print(len(pages), '쪽', '이름 있는 쪽', len(labs), labs[0], '~', labs[-1], '| 글자 같음:', same, '| 각주', len(used))
assert same
