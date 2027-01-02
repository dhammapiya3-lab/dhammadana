#!/usr/bin/env python3
"""미얀마어 화면(/my/read/) 검사 — 미얀마어는 인쇄 순서대로 모두, 한국어·영어도 빠짐없이 (운영자 지침 2026-12-23)
  npm run build 뒤에  python3 tools/check_my_order.py [책 ID …]   → 모두 0 이어야 올림
만들어진 화면(dist/my/read/<ID>/<장>/index.html)을 읽어 견줌:
 ① 미얀마어 순서: 묶음의 원서 글이 옮겨 적은 글(my_order.py 가 읽는 원고)의 차례와 같은지 — 뒤로 가는 자리 0
 ② 미얀마어 빠짐: 짝 자료 원서 문단 + my-extra 새 문단이 모두 화면에 한 번씩 (원고 대비 빠짐은 my_order.py 가 알림)
 ③ 한국어: 책 본문(content/texts)의 모든 문단이 한 번씩 — 장식(❦·그림)만 있는 줄과 '역주' 칸 이름은 뺌
 ④ 영어: 영어 짝 자료의 모든 문단이 한 번씩 (sep 뺌)
 ⑤ 문단마다 보기와 문장마다 보기의 세 언어 글자가 묶음마다 같은지
 ⑥ 빈 장: 제목만 있고 글이 하나도 없는 장이 없는지 (운영자 지침 2027-01-02)"""
import bisect, glob, json, os, re, sys, collections
from lxml import html
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
J = lambda *p: json.load(open(os.path.join(R, *p), encoding='utf-8'))
L = lambda s: re.sub(r'[\W_]+', '', re.sub(r'!\[[^\]]*\]\([^)]*\)', '', s or ''), flags=re.U)
def drop(e, css):
    for x in e.xpath(css): x.drop_tree()
def txt(es, cut='.//sup|.//span[contains(@class,"fnl")]|.//span[contains(@class,"opg")]|.//p[contains(@class,"tr-l")]|.//figure'):
    o = []
    for e in es:
        e = html.fromstring(html.tostring(e, encoding='unicode')); drop(e, cut)
        for b in e.xpath('.//br|.//td'): b.tail = '\n' + (b.tail or '')
        o.append(e.text_content())
    return '\n'.join(o)
def paras(t): return [p for p in re.split(r'\n\s*\n', t) if p.strip()]
MARK = re.compile(r'\[\^[^\]]*\](?::\s?)?')
def koc(t):
    toc = t.startswith('%% '); out = []
    for l in MARK.sub('', t).split('\n'):
        l = re.sub(r'^(?:\^\^|::|>>|\+\+|\|\||%%|#{1,6}) ', '', l)
        if toc: l = re.sub(r'\s+\|\s+[^|]*$', '', re.sub(r'^-+\s*', '', l))
        if not re.match(r'^\s*\|[\s:|-]+$', l): out.append(l)
    return L('\n'.join(out))
S = lambda s: re.sub(r'\s+', '', s)
bad = 0
ids = sys.argv[1:] or sorted(os.path.basename(p)[:7] for p in glob.glob(os.path.join(R, 'content/my-order/*.json')))
for b in ids:
    par = J('content/parallel', b + '.my.json'); O = [o['t'] for o in par['orig']]
    xf = os.path.join(R, 'content/my-extra', b + '.json'); ex = J('content/my-extra', b + '.json') if os.path.exists(xf) else {}
    order = J('content/my-order', b + '.json')['order']; seq = ex.get('seq', []); fix = ex.get('fix', [])
    def T(k):
        t = O[k] if isinstance(k, int) else seq[int(k[1:])]['t']
        for f in fix:
            if f['o'] == k: t = t.replace(f['from'], f['to'])
        return S(MARK.sub('', t).replace('**', ''))
    isfn = lambda k: (O[k].startswith('[^') if isinstance(k, int) else seq[int(k[1:])].get('k') == 'fn')
    want = [(T(k), isfn(k)) for k in order]; want = [w for w in want if w[0]]
    n = len(glob.glob(os.path.join(R, f'dist/my/read/{b}/*/index.html')))
    my, fn, KO, EN, h1, vdiff, KT = [], [], [], [], [], [], []; empty = []
    VA, VB = [[collections.Counter() for _ in range(3)] for _ in range(2)]
    for i in range(1, n + 1):
        d = html.parse(os.path.join(R, f'dist/my/read/{b}/{i}/index.html')).getroot()
        h1.append(S(''.join(d.xpath('//h1[contains(@class,"ch-t")]/text()'))))
        KT.append(''.join(d.xpath('//h1/small/text()')))
        if not any(S(txt([x])) for x in d.xpath('//div[contains(concat(" ",@class," ")," blk ")]')): empty.append(f'빈 장: {i}장 {h1[-1]} · {KT[-1]} — 제목만 있고 글이 없음')
        for blk in d.xpath('//div[contains(concat(" ",@class," ")," blk ")]'):
            M, K, E, Q = (blk.xpath(f'./div[@class="{c}"]') for c in ('my', 'ko', 'en', 'sents'))
            for p in (M[0].xpath('./p|./h3') if M else []):
                if 'tr-l' in (p.get('class') or ''): continue
                (fn if (p.get('class') or '') == 'fn' else my).append(S(txt([p])))
            KO.append(txt(K)); EN.append(txt(E))
            if Q:
                q = [txt(Q[0].xpath(x)) for x in ('.//p[@class="sm"]|.//h3|./p', './/p[@class="sk"]', './/p[@class="se"]')]
                for j, (a, c) in enumerate(zip((txt(M), txt(K), txt(E)), q)): VA[j].update(S(a)); VB[j].update(S(c))
    for nm, a, c in zip(('미얀마어', '한국어', '영어'), VA, VB):   # 나뉜 묶음은 한국어 문단이 놓인 조각이 두 보기에서 다를 수 있어 책 전체로 견줌
        if a != c: vdiff.append((nm, '문단에만', dict((a - c).most_common(8)), '문장에만', dict((c - a).most_common(8))))
    # ①② — 화면 글을 이어 붙인 것이 차례표 글을 이은 것과 같아야 함(장 이름으로 쓴 제목 한 줄은 두 번 나올 수 있음)
    errs = empty[:]
    for nm, got, w in (('본문', my, [t for t, f in want if not f]), ('각주', fn, [t for t, f in want if f])):
        g = [x for x in got if x]; gi = 0
        cg, cw = collections.Counter(g), collections.Counter(w)
        for t, c in cw.items():
            if cg[t] < c - h1.count(t): errs.append(f'미얀마어 {nm} 빠짐: {t[:60]}')
        for t, c in cg.items():
            if cw[t] < c: errs.append(f'미얀마어 {nm} 겹침·모르는 글: {t[:60]}')
        pos = collections.defaultdict(list)
        for j, t in enumerate(w): pos[t].append(j)
        # 같은 글이 여러 번 나오면 나온 차례대로 자리를 주고, 가장 긴 오름차순 사슬 밖의 것이 순서가 다른 곳
        # (장 이름으로 올라간 제목이 같은 제목 가운데 앞의 것인지 뒤의 것인지 모르므로 둘 다 해 보고 어긋난 곳이 적은 쪽 — DL-0092, 2027-01-03)
        def chain(first):
            seen = collections.Counter({t: max(0, cw[t] - cg[t]) for t in cw} if first else {}); ps = []
            for t in g:
                if t in pos and seen[t] < len(pos[t]): ps.append((pos[t][seen[t]], t)); seen[t] += 1
            tail, ti, prev = [], [], [None] * len(ps)
            for j, (v, t) in enumerate(ps):
                k = bisect.bisect_left(tail, v)
                prev[j] = ti[k - 1] if k else None
                if k == len(tail): tail.append(v); ti.append(j)
                else: tail[k] = v; ti[k] = j
            keep = set(); j = ti[-1] if ti else None
            while j is not None: keep.add(j); j = prev[j]
            return ps, keep
        ps, keep = min((chain(True), chain(False)), key=lambda r: len(r[0]) - len(r[1]))
        errs += [f'미얀마어 {nm} 순서: {t[:60]}' for j, (v, t) in enumerate(ps) if j not in keep]
    # ③④ — 문단마다 화면에 있는지, 글자 수가 같은지(겹침)
    def cover(nm, ps, G):
        g = '\0'.join(L(x) for x in G); tot = 0; g2 = g
        for p in sorted(ps, key=len, reverse=True):
            tot += len(p)
            j = g2.find(p)
            if j < 0: errs.append(f'{nm} 빠짐: {p[:60]}')
            else: g2 = g2[:j] + '\0' + g2[j + len(p):]
        for t in sorted({L(x) for x in KT}, key=len, reverse=True):
            if nm == '한국어' and t: g2 = re.sub('(?<=\0)' + re.escape(t) + '(?=\0|$)|^' + re.escape(t) + '(?=\0|$)', '\0', g2)
        if nm == '한국어': g2 = '\0'.join(x for x in g2.split('\0') if not any(x in L(t) for t in KT if t))   # 본문 두 문단을 이은 장 이름의 남은 조각
        left = g2.replace('\0', '')
        if left: errs.append(f'{nm} 넘침 {len(left)}글자: ' + ' / '.join(x[:30] for x in g2.split('\0') if x)[:200])
        return tot
    kp = [koc(p) for pg in J('content/texts', b + '.json')['pages'] for p in paras(pg['text'])] if isinstance(J('content/texts', b + '.json').get('pages'), list) else [koc(p) for pg in J('dist/texts', b + '.json')['pages'] for p in paras(pg['text'])]
    kt = cover('한국어', [p for p in kp if p and p != '역주'], KO + ['\0'] + [x for t in KT for x in (t, '\0')]); et = 0
    ef = os.path.join(R, 'content/parallel', b + '.en.json')
    if any(EN): et = cover('영어', [p for p in (L(MARK.sub('', o['t'])) for o in J('content/parallel', b + '.en.json')['orig'] if o['k'] != 'sep') if p], EN)
    errs += [f'보기 다름 {v}' for v in vdiff]
    print(f'{b}: 장 {n} · 미얀마어 문단 {len(want)} · 한국어 {kt}글자 · 영어 {et}글자 — ' + ('모두 통과' if not errs else f'확인할 곳 {len(errs)}'))
    for e in errs[:int(os.environ.get('MAX', 25))]: print('   ', e)
    bad += len(errs)
sys.exit(1 if bad else 0)
