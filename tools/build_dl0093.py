"""『위빠싸나 빠라구』(DL-0093, 사문 범라 편역, 위빠싸나출판사 2003 초판) 글로 읽기 본문.
스캔 PDF 177쪽(자동 인식 글자층은 로마자 부호·문장부호가 틀려 쓰지 않음)을 쪽 그림을 보며 **인쇄 줄 그대로** 옮겨 적은 원고 tools/dl0093/body.md 를 모음.
쪽: PDF 쪽 = 인쇄 쪽 + 1 (PDF 2 = 속표지, PDF 176 = 인쇄 175).
쓰는 법: python3 tools/build_dl0093.py → python3 tools/split_chapters.py --write
원고 표시: '<<< 쪽 >>>', 줄 끝 '+' = 다음 줄에 띄어 이음 · '+-' = 붙여 이음(낱말이 줄 끝에서 나뉨) · 없으면 인쇄본이 일부러 바꾼 줄,
 '# ' 장 제목('#+ '·'#+- ' 이어지는 줄), '## ' 굵은 소제목('##+ ' 이어지는 줄), '> ' 번호 항목의 들여 쓴 줄, '%' 차례, '* ' 작은 글씨 풀이, 빈 줄 = 인쇄본의 벌어진 줄 사이.
이 책은 시처럼 뜻 단위로 줄을 바꾼 조판이라 줄을 그대로 두고, 오른쪽 끝까지 차서 넘어간 줄만 이음.
쪽 끝에서 나뉜 낱말은 뒷조각을 앞 쪽에 붙임. 글자는 인쇄본 그대로, 오식은 운영자가 정한 것만 고침(2027-01-03 — docs/books/DL-0093.md).
넣지 않은 것: 앞뒤 표지, 쪽 머리글·쪽 번호, 장 제목 바탕·꽃무늬와 장 끝 꽃무늬, 속표지 바탕 사진.
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, 'dl0093', 'body.md'), encoding='utf-8').read()
pp = re.split(r'^<<< (\d+) >>>\n', src, flags=re.M)[1:]
P = [(pp[i], pp[i + 1].rstrip('\n').split('\n')) for i in range(0, len(pp), 2)]
# 쪽 끝에서 나뉜 낱말 → 뒷조각을 앞 쪽으로
for (n, a), (m, b) in zip(P, P[1:]):
    if a[-1].endswith('+-'):
        mk = '> ' if b[0].startswith('> ') else ''
        w, _, rest = b[0][len(mk):].partition(' ')
        a[-1] = a[-1][:-2] + w
        if rest: b[0] = mk + rest
        else: b.pop(0)
    elif a[-1].endswith('+'): a[-1] = a[-1][:-1]
NUM = re.compile(r'\d+\. ')
def join(L):
    out = []; glue = None
    for l in L:
        if glue is not None:
            l = re.sub(r'^(> |%)', '', l)
            sp = '' if glue == '+-' or re.match(r'\([A-Za-zĀāṬṭ]', l) and re.search(r'[가-힣](__)?$', out[-1]) else ' '
            out[-1] += sp + l
        else: out.append(l)
        m = re.search(r'(\+-|\+)$', out[-1]); glue = m and m[1]
        if glue: out[-1] = out[-1][:-len(glue)]
    return out
def blocks(L):
    """쪽의 줄 → 문단들"""
    G = [[]]
    for l in L:
        if not l.strip(): G.append([])
        elif l[0] == '#' or re.match(r'\* |레띠 사야도\(Leti', l):
            if re.match(r'#+\+', l): G[-1].append(l)
            else: G.append([l])
            if l[0] == '#': pass
        else:
            if G[-1] and G[-1][0][0] == '#': G.append([])
            G[-1].append(l)
    R = []
    for g in G:
        if not g: continue
        if g[0][0] == '#':
            k = g[0].split(' ')[0]; t = g[0][len(k) + 1:]
            for x in g[1:]: q, _, y = x.partition(' '); t += ('' if q.endswith('-') else ' ') + y
            R.append(('# ' if k == '#' else '## ') + t); continue
        g = join(g)
        if g[0][0] == '%':
            o = []
            for x in g:
                x = x[1:]
                if o and ' | ' not in o[-1]: o[-1] += ' ' + x
                else: o.append(x)
            R.append('%% ' + '\n'.join(o)); continue
        # 여러 줄 굵게 → 줄마다
        if g[0].startswith('**') and g[-1].endswith('**') and len(g) > 1: g = ['**' + x.strip('*') + '**' for x in g]
        if any(x.startswith('> ') for x in g) and not any(x[0] in '①②③④⑤⑥⑦' for x in g) and not g[0].startswith('> 주시기'):
            cur = None
            for x in g:
                if NUM.match(x): cur = '++ ' + x; R.append(cur)
                elif x.startswith('> 빠라(') or x.startswith('> ') and (cur is None or not R[-1].startswith('++ ')): cur = '++ ' + x[2:]; R.append(cur)
                elif x.startswith('> '): R[-1] += '\n' + x[2:]
                else: cur = None; R.append(x)
        else: 
            g = [re.sub(r'^> ', '', x) for x in g]
            R.append('\n'.join(g))
    # 가운데·오른쪽 줄은 줄마다 문단
    return [y for x in R for y in ([z for z in x.split('\n')] if re.match(r'(::|>>) ', x) else [x])]
# 번호 제목에 이어 쓴 세 항목(96쪽)도 (4)~(7)처럼 제목 + '-글'
def split_run(b):
    m = re.match(r'\*\*(\(\d\) .+?)\*\* (-.+)$', b, re.S)
    return ['## ' + m[1], m[2]] if m else [b]
pages = [('', ['^^ 위빠싸나 빠라구', ':: Vipassanā pāragū', ':: 위빠싸나수행의 저쪽언덕', ':: 사문 범라 편역', ':: 위빠싸나출판사'])]
chap = [('속표지', 0)]
T = {'서 문': '서문', '목 차': '목차', '후 기': '후기'}
for n, L in P:
    cur = []; started = False
    for b in [y for x in blocks(L) for y in split_run(x)]:
        if b.startswith('# '):
            if cur: pages.append((n + '쪽', cur)); cur = []
            chap.append((T.get(b[2:], b[2:]), len(pages)))
            cur.append(b if b == '# 판권지' else '#' + b)
            if b == '# 판권지': cur.pop()
        else: cur.append(b)
    pages.append((n + '쪽', cur))
# 예경문: 9쪽 첫 부분
i9 = next(i for i, p in enumerate(pages) if p[0] == '9쪽')
chap.append(('예경문', i9)); chap.sort(key=lambda x: x[1])
body = '\n\n'.join((f'=== {n} ===' if n else '=== ===') + '\n\n' + '\n\n'.join(ps) for n, ps in pages)
# 읽기 목차의 아랫단계: 내용을 알 수 있는 소제목만('왜냐하면'·'그 말씀에' 같은 이음말은 본문에만)
SKIP = re.compile(r'^(그래서 경전 주석서에|그러나 생겨나는 모습이|왜냐하면|그 의미가|그 말씀에|여기에서|그런 때에는|분명하게 알도록 증거를 들자면|경전의 가르침에|그래서 『|『|담마 상가니|몸과 마음이라고 하는 것을|오온\(Khandhā\), 12처|그 뿐만 아니라 5가지|실재로 아는 것에|사람들의 종류에)')
toc = []
for k, (t, a) in enumerate(chap):
    toc.append({'title': t, 'page': a + 1, 'sub': False})
    e = chap[k + 1][1] if k + 1 < len(chap) else len(pages)
    for q in range(a, e):
        for j, b in enumerate(pages[q][1]):
            if b.startswith('## ') and not (q == a and j == 0) and not SKIP.match(b[3:]):
                x = {'title': b[3:], 'page': q + 1, 'sub': True}
                if j: x['at'] = b[3:]
                toc.append(x)
if __name__ == '__main__':
    out = {'book': 'DL-0093', 'edition': '초판', 'toc': toc, 'images': [], 'body': body}
    json.dump(out, open(os.path.join(HERE, '..', 'content', 'texts', 'DL-0093.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # 글자 대조: 원고 글자 = 본문 글자 (빈칸·표시 빼고)
    z = lambda s: re.sub(r'[\s#>*_|%+:^]', '', s)
    A = z(re.sub(r'(\+-|\+)$', '', re.sub(r'^(<<<.*|# 판권지|#+\+-? )', '', src, flags=re.M), flags=re.M)); B = z(re.sub(r'^===.*$', '', body.split('위빠싸나출판사', 1)[1], flags=re.M))
    print('쪽', len(pages), '목차', len(toc), '장', len(chap), '글자', len(body), '원고 글자와 같음' if A == B else '다름!')
    if A != B:
        k = next(i for i in range(min(len(A), len(B))) if A[i] != B[i]); print(A[k-30:k+30], '\n', B[k-30:k+30])
