"""미얀마어 화면(/my/)에만 넣는 원서 문단 — 짝 자료(content/parallel/<ID>.my.json)에 빠진 원서 글
(운영자 결정, 2026-12-19 — DL-0048·DL-0055: 앞쪽(속표지·판권·머리말), DL-0048 원서 26쪽 각주와 부록 참고 줄,
DL-0055 2권 저자 약전. 정오표는 쪽으로 넣지 않음(본문에 이미 반영). 짝 자료는 건드리지 않는다.)

옮겨 적은 원서 글(my_dl00NN.py 가 만드는 tools/out/parallel/<ID>.my.paras.json — 인쇄 순서 그대로)과
짝 자료의 원서 문단(orig)을 견주어, 짝 자료에 없는 문단을 찾고 인쇄 순서에서의 자리를 정해
content/my-extra/<ID>.json 으로 적는다. tools/my_site.mjs 가 읽어 미얀마어 화면에만 보인다.

  front : 책 맨 앞 장들 [{ko_t, my_t, items}] — 본문 첫 문단보다 앞에 인쇄된 것(속표지·판권·머리말·차례)
  at    : [{after: 짝 자료 원서 문단 번호, items}] — 그 문단이 든 묶음 바로 뒤에 넣음
  items : {pg, pdf, k, t} 새 문단(글자는 옮겨 적은 글 그대로) 또는 {o: [첫 번호, 끝 번호]} 짝 자료의 차례 문단을 이 자리로 옮김
          (차례는 짝 자료에서 책 끝에 놓여 있어 미얀마어 화면 마지막 장 끝에 보이던 것 — 인쇄 순서대로 앞으로)

넣지 않는 것(여기 EXCL — 보고에 적음): 그림 자리 표시 '[그림]'(그림 없음)·그림 속 글(DL-0055 2권 392·394쪽 — 2026-12-23 부터 content/my-fig 로 그림·표를 따로 넣음),
쪽 아래 각주 구역 이름 'မှတ်ချက်', 차례 쪽마다 되풀이된 칸 이름('အကြောင်းအရာ စာမျက်နှာ')과 둘째 쪽부터의 'မာတိကာ',
DL-0055 2권 정오표(PDF 401~403).

  python3 tools/parallel/my_dl0048.py && python3 tools/parallel/my_extra.py DL-0048
  python3 tools/parallel/my_dl0055.py && python3 tools/parallel/my_extra.py DL-0055
  (짝 자료나 옮겨 적은 글이 바뀌면 다시 돌림 — 짝 자료의 원서 문단 번호가 열쇠)
"""
import os, re, json, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ns = lambda s: re.sub(r'\s+|\[\^[^\]]*\]:?', '', s or '')

# 책마다: 앞쪽 장 나눔(권, PDF 쪽 범위, 한국어 장 이름, 미얀마어 장 이름 — None 이면 그 장 첫 제목)
CONF = {
    'DL-0048': dict(body=(0, 41), front=[((0, 5, 8), '속표지 · 판권', 'ဓမ္မစကြာ တရားတော်'),
                           ((0, 9, 26), '머리말', None),
                           ((0, 27, 40), '차례', 'မာတိကာ')]),
    'DL-0055': dict(front=[((1, 5, 14), '속표지 · 판권', 'ပဋိစ္စသမုပ္ပါဒ် တရားတော်ကြီး (ပထမတွဲ)'),
                           ((1, 15, 26), '머리말', None),
                           ((1, 27, 38), '차례', 'မာတိကာ')],
                    body=(1, 39), skip=lambda p: p['_vol'] == 2 and int(p['pdf']) >= 401),   # 정오표
}
TOC_HEAD = {'အကြောင်းအရာစာမျက်နှာ', 'စဉ်အကြောင်းအရာစာမျက်နှာ'}

def vol(o):
    if '_vol' in o: return o['_vol']
    m = re.match(r'(\d)권', o.get('pg', '')); return int(m.group(1)) if m else 0

def main(bid):
    C = CONF[bid]
    P = json.load(open(os.path.join(REPO, f'tools/out/parallel/{bid}.my.paras.json'), encoding='utf-8'))
    PAR = json.load(open(os.path.join(REPO, f'content/parallel/{bid}.my.json'), encoding='utf-8'))
    O = PAR['orig']
    for p in P: p.setdefault('_vol', 0)
    # 짝 자료 원서 문단을 쪽마다 이어 붙인 글
    from collections import defaultdict
    pg = defaultdict(str)
    for o in O: pg[(vol(o), int(o['pdf']))] += ns(o['t'])
    A = ''.join(ns(o['t']) for o in O)
    W = 6
    def cover(t, S):
        segs = [t[i:i + W] for i in range(0, max(1, len(t) - W + 1), W)]
        return sum(s in S for s in segs) / len(segs)
    # 1) 문단마다: 있음 / 없음 / 넣지 않음
    stat = []
    seen_matika = set()
    for p in P:
        t = ns(p['t']); v, d = p['_vol'], int(p['pdf'])
        if not t: stat.append('skip'); continue
        near = ''.join(pg[(v, d + k)] for k in (-1, 0, 1, 2))
        present = cover(t, near) >= 0.95 or (len(t) > 40 and cover(t, A) >= 0.97)   # 쪽을 넘어 앞 각주에 이어 붙인 각주 글 등
        if not present and '\n' in p['t']:    # 게송 줄 묶음을 짝 자료가 여러 문단으로 나눈 곳 — 줄마다
            present = all(cover(ns(l), near) >= 0.95 for l in p['t'].split('\n') if ns(l))
        if present: stat.append('have'); continue
        if C.get('skip') and C['skip'](p): stat.append('excl'); continue
        if p['t'].strip() == '[그림]' or p['t'].startswith('[그림]\n'): stat.append('excl'); continue
        if p['k'] == 'fn' and p['t'].strip() == 'မှတ်ချက်': stat.append('excl'); continue
        if t in TOC_HEAD: stat.append('excl'); continue
        if p['k'] == 'h' and t == 'မာတိကာ':
            if v in seen_matika: stat.append('excl'); continue
            seen_matika.add(v)
        stat.append('miss')
    # 2) 짝 자료 원서 문단마다 인쇄 자리(옮겨 적은 글 문단 번호, 그 안 글자 자리)
    tocO = [i for i, o in enumerate(O) if o['k'] == 'toc']
    tocP = [j for j, p in enumerate(P) if p['k'] == 'toc']
    assert len(tocO) == len(tocP), ('차례 수가 다름', len(tocO), len(tocP))
    key = {}
    for i, j in zip(tocO, tocP):
        assert ns(O[i]['t']) == ns(P[j]['t']), ('차례 글이 다름', i, j)
        key[i] = (j, 0)
    byp = defaultdict(list)
    for j, p in enumerate(P):
        if stat[j] == 'have' and p['k'] != 'toc': byp[(p['_vol'], int(p['pdf']))].append(j)
    for i, o in enumerate(O):
        if i in key: continue
        t = ns(o['t'])
        if not t: continue
        h = t[:14]
        for k in (0, -1, 1, -2, 2):
            hit = [j for j in byp[(vol(o), int(o['pdf']) + k)] if h in ns(P[j]['t']) and (o['k'] == 'fn') == (P[j]['k'] == 'fn')]
            if hit: key[i] = (hit[0], ns(P[hit[0]]['t']).find(h)); break
    nokey = [i for i in range(len(O)) if i not in key]
    for i in range(len(O)):                       # 못 찾은 문단은 바로 앞 문단 뒤에
        if i not in key: key[i] = (key[i - 1][0], key[i - 1][1] + 1) if i else (0, 0)
    # 3) 미얀마어 화면의 묶음(tools/my_site.mjs myBook 과 같은 규칙)
    gOf = {}
    for gi, g in enumerate(PAR['groups']):
        for o in g.get('or', []): gOf.setdefault(o, gi)
    done = set(); blocks = []
    for i in range(len(O)):
        if i in done: continue
        gi = gOf.get(i)
        if gi is None: done.add(i); blocks.append([i]); continue
        ors = sorted(o for o in PAR['groups'][gi].get('or', []) if o not in done); done.update(ors); blocks.append(ors)
    # 여러 권 책: 권에 걸친 묶음은 권마다 나눔(2권 앞쪽·차례는 2권 첫머리에 인쇄됨)
    split = []
    nb = []
    for b in blocks:
        if len({vol(O[o]) for o in b}) > 1:   # 두 권에 걸친 묶음(차례, 1권 끝 줄 + 2권 첫 쪽들)은 권마다 — 2권 앞쪽이 그 사이에 인쇄됨
            cur = [b[0]]
            for o in b[1:]:
                if vol(O[o]) != vol(O[cur[-1]]): nb.append(cur); split.append(o); cur = [o]
                else: cur.append(o)
            nb.append(cur)
        else: nb.append(b)
    blocks = nb
    # 4) 지금 화면 차례는 그대로 두고(짝 자료 순서 — 2026-12-19 바로잡음), 자리가 어긋난 묶음만 옮기고 새 문단을 끼움:
    #    ㉠ 차례 묶음(짝 자료 끝에 있어 마지막 장 끝에 보이던 것) ㉡ 짝 없는 원서 각주(책 끝에 모여 보이던 것)
    #    ㉢ 짝 자료 끝에 덧붙은 조각 묶음 가운데 앞 묶음보다 4쪽 넘게 앞쪽 글(장 끝에 따로 보이던 제목 등)
    pk = lambda o: (vol(O[o]), int(O[o]['pdf']))
    move = set(); hi = (0, 0)
    for n, b in enumerate(blocks):
        mn = min(pk(o) for o in b)
        if all(O[o]['k'] == 'toc' for o in b) or (len(b) == 1 and O[b[0]]['k'] == 'fn' and b[0] not in gOf) \
           or (mn[0] == hi[0] and mn[1] + 3 < hi[1]) or mn[0] < hi[0]:
            move.add(n); continue
        hi = max(hi, max(pk(o) for o in b))
    stable = [n for n in range(len(blocks)) if n not in move]
    kmin = {n: min(key[o] for o in blocks[n]) for n in range(len(blocks))}
    ins = defaultdict(list)          # 넣을 자리: 이 묶음 앞 (None = 책 끝)
    def place(k, item):
        for n in stable:
            if kmin[n] > k: ins[n].append((k, item)); return
        ins[None].append((k, item))
    for n in move: place(kmin[n], {'b': blocks[n][0]})
    for j, p in enumerate(P):
        if stat[j] != 'miss': continue
        it = {k: p[k] for k in ('pg', 'pdf', 'k', 't')}
        if re.fullmatch(r'\d권', it['pg'] or ''): it['pg'] = ''   # 쪽 번호가 인쇄되지 않은 쪽(속표지·판권) — '원서 N쪽' 표시를 하지 않음
        if p['_vol']: it['vol'] = p['_vol']
        place((j, 0), it)
    first_body = min(j for j, p in enumerate(P) if stat[j] == 'have' and p['k'] not in ('toc', 'fn') and (p['_vol'], int(p['pdf'])) >= C['body'])
    seq = []
    for n in stable + [None]:
        for k, it in sorted(ins[n], key=lambda x: x[0]): seq.append((k, 1, it))
        if n is not None: seq.append((kmin[n], 0, {'b': blocks[n][0]}))
    front = [dict(ko_t=ko, my_t=my) for r, ko, my in C['front']]
    out = []
    for (j, _), _, it in seq:
        if j < first_body and (P[j]['_vol'], int(P[j]['pdf'])) < C['body']:
            p = P[j]; f = None
            for fi, (r, ko, my) in enumerate(C['front']):
                v, a, b = r
                if p['_vol'] == v and a <= int(p['pdf']) <= b: f = fi
            assert f is not None, ('앞쪽 장을 정하지 못함', p['_vol'], p['pdf'], p['t'][:30])
            it = dict(it, f=f)
        out.append(it)
    res = dict(book=bid, note='미얀마어 화면 차례(인쇄 순서)와 그 화면에만 넣는 원서 문단 — tools/parallel/my_extra.py 가 만듦(손으로 고치지 않음). '
                              'b = 짝 자료 묶음(첫 원서 문단 번호), 글이 있는 항목 = 짝 자료에 없는 원서 문단(옮겨 적은 글 그대로), f = 앞쪽 장 번호',
               front=front, split=split, seq=out, fix=[])
    f = os.path.join(REPO, f'content/my-extra/{bid}.json')
    if os.path.exists(f): res['fix'] = json.load(open(f, encoding='utf-8')).get('fix', [])
    os.makedirs(os.path.dirname(f), exist_ok=True)
    with open(f, 'w', encoding='utf-8') as w:
        w.write('{\n' + ',\n'.join(f'"{k}": ' + (json.dumps(v, ensure_ascii=False) if k != 'seq' else '[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in v) + '\n]') for k, v in res.items()) + '\n}\n')
    from collections import Counter
    moved = 0; prev = None
    order = [x['b'] for x in out if 'b' in x]
    rk = {b[0]: n for n, b in enumerate(blocks)}
    moved = len(move)
    print(bid, '묶음', len(blocks), '새 문단', sum(1 for x in out if 't' in x), '앞쪽', Counter(x.get('f') for x in out if 'f' in x),
          '자리를 옮긴 곳', moved, '권 경계에서 나눈 묶음(첫 원서 문단)', split, '인쇄 자리 못 찾은 문단', nokey[:10])
    # 넣은 자리 앞뒤를 보여 줌(읽어서 확인)
    def lab(x):
        if 'b' in x:
            b = blocks[rk[x['b']]]; o = O[b[0]]; return f"[묶음 {o.get('pg')}·PDF {o['pdf']} {o['k']}] {O[b[-1]]['t'][-22:]!r}"
        return f"[새 {x.get('vol', '')} PDF {x['pdf']} {x['k']}] {x['t'][:22]!r}"
    for n, x in enumerate(out):
        is_new = 't' in x or rk.get(x.get('b'), 0) in move
        if is_new and 'f' not in x:
            prv = out[n - 1] if n else None
            if prv is None or not ('t' in prv or rk.get(prv.get('b'), 0) in move):
                print('  자리:', lab(prv) if prv else '(처음)')
            print('     +', ('옮김 ' if 'b' in x else '') + lab(x))
            nx = out[n + 1] if n + 1 < len(out) else None
            if nx is None or not ('t' in nx or rk.get(nx.get('b'), 0) in move):
                print('     다음:', lab(nx) if nx else '(끝)')
    for j, p in enumerate(P):
        if stat[j] == 'excl': print('  넣지 않음', p['_vol'] or '', p['pdf'], p['k'], p['t'][:40].replace('\n', '/'))

if __name__ == '__main__':
    for b in sys.argv[1:]: main(b)
