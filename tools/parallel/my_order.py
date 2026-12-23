"""미얀마어 화면(/my/)의 인쇄 차례표 — content/my-order/<ID>.json
(운영자 지침, 2026-12-23: 미얀마어 사이트는 미얀마어가 기준 — 미얀마어 본문은 인쇄된 순서대로 모두 빠짐없이)

짝 자료(content/parallel/<ID>.my.json)의 원서 문단은 짝을 맞추느라 잘게 나뉘고 번호가 인쇄 순서와 다를 수 있다.
옮겨 적은 원서 글(tools/out/parallel/<ID>.my.paras.json — my_dl00NN.py 가 만듦, 인쇄 순서)에서 원서 문단 조각마다
글자 자리를 찾아 인쇄 순서를 적는다. 짝 자료·한국어 도서관 화면은 건드리지 않는다. tools/my_site.mjs myBook 이 읽는다.

  order : 원서 문단 번호(짝 자료) 또는 'x<n>'(content/my-extra/<ID>.json seq 의 n번째 새 문단)을 인쇄 순서대로
옮겨 적은 글 가운데 어느 조각도 덮지 않는 글자가 있으면(빠진 본문) 알리고 끝 값 1.

  python3 tools/parallel/my_order.py DL-0001 [DL-0048 …]     (짝 자료·옮겨 적은 글·my-extra 를 바꾸면 다시 돌림)
화면 검사는 빌드 뒤 python3 tools/check_my_order.py
"""
import os, re, json, sys, unicodedata, bisect
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FNM = re.compile(r'\[\^[^\]]*\]:?')
def let(s):   # 빈칸·각주 표시만 뺀 글 (문장부호·숫자는 둠 — 같은 목록이 한 쪽에 두 번 나올 때 가려냄)
    return re.sub(r'\s+', '', unicodedata.normalize('NFC', FNM.sub('', s or '')))
HEADS = {let(x) for x in ('အကြောင်းအရာ စာမျက်နှာ', 'စဉ် အကြောင်းအရာ စာမျက်နှာ', 'မာတိကာ', 'မှတ်ချက်')}   # 넣지 않는 칸 이름 (my_extra.py)
def vol(o):
    if o.get('_vol') or o.get('vol'): return int(o.get('_vol') or o.get('vol'))
    m = re.match(r'(\d)권', str(o.get('pg') or '')); return int(m.group(1)) if m else 0
def paras(bid):
    if bid == 'DL-0005':       # 옮겨 적은 글 파일을 바로 읽음 (my_dl0005.py 앞부분과 같은 규칙 — 그 도구는 짝짓기까지 해서 모델이 필요함)
        out = []; pg = ''
        for blk in re.split(r'\n\s*\n', open(os.path.join(REPO, 'tools/parallel/dl0005_my.txt'), encoding='utf-8').read().strip()):
            ls = blk.split('\n')
            if ls[0].startswith('@'): pg = ls[0][1:].strip(); ls = ls[1:]
            if not ls: continue
            t = re.sub(r'^(## |>> )', '', '\n'.join(ls).strip()); n = int(pg) if pg.isdigit() else None
            out.append({'pdf': str(n // 2 + 4) if n is not None else '2' if pg == '' else '50', 'k': 'p', 't': t})
        return out
    return json.load(open(os.path.join(REPO, f'tools/out/parallel/{bid}.my.paras.json'), encoding='utf-8'))

def main(bid):
    P = paras(bid)
    O = json.load(open(os.path.join(REPO, f'content/parallel/{bid}.my.json'), encoding='utf-8'))['orig']
    xf = os.path.join(REPO, f'content/my-extra/{bid}.json')
    X = json.load(open(xf, encoding='utf-8')) if os.path.exists(xf) else {'seq': [], 'fix': []}
    X.setdefault('seq', [])   # 앞쪽 장만 정한 책(front_or — DL-0086)은 seq 가 없음
    fix = {}
    for x in X.get('fix', []): fix.setdefault(x['o'], []).append(x)
    # 옮겨 적은 글을 한 줄로 (각주는 본문과 따로 — 쪽 아래 각주가 본문 문단 사이에 끼므로)
    st = {0: '', 1: ''}; where = {0: [], 1: []}; pgpos = {0: {}, 1: {}}
    for j, p in enumerate(P):
        c = 1 if p['k'] == 'fn' else 0; t = let(p['t'])
        pgpos[c].setdefault((vol(p), int(p['pdf'])), len(st[c]))
        where[c].append((len(st[c]), j)); st[c] += t
    occ = {c: bytearray(len(st[c])) for c in st}
    items = [(i, o, let(o['t'])) for i, o in enumerate(O)] + [(f'x{n}', o, let(o['t'])) for n, o in enumerate(X['seq']) if 't' in o]
    pos = {}; bad = []
    def near(c, o):
        v, d = vol(o), int(re.match(r'\d+', str(o['pdf'])).group())
        ks = sorted(k for k in pgpos[c]); i = bisect.bisect_left(ks, (v, d)); return pgpos[c][ks[min(i, len(ks) - 1)]] if ks else 0
    for key, o, t in sorted(items, key=lambda x: -len(x[2])):
        if not t: continue
        best = None
        for c in ((1, 0) if o['k'] == 'fn' or FNM.match(o['t']) else (0, 1)):
            n0 = near(c, o); s = st[c]
            cand = []; a = s.find(t)
            while a >= 0:
                if not any(occ[c][a:a + len(t)]): cand.append((abs(a - n0), a, len(t)))
                a = s.find(t, a + 1)
            if not cand and len(t) > 24:      # 짝 자료에서 몇 글자 고친 곳·각주를 이어 붙인 곳 — 첫머리로
                for h in (24, 14):
                    a = s.find(t[:h])
                    while a >= 0:
                        if not any(occ[c][a:a + h]): cand.append((abs(a - n0), a, len(t)))
                        a = s.find(t[:h], a + 1)
                    if cand: break
            if cand:
                m = min(cand); best = (c, m[1], m[2]); break
        if not best: bad.append((key, o['pdf'], o['k'], o['t'][:60])); continue
        c, a, l = best; pos[key] = (c, a)
        for q in range(a, min(a + l, len(occ[c]))): occ[c][q] = 1
    def j_of(c, a): L = where[c]; i = bisect.bisect_right([x[0] for x in L], a) - 1; return L[i][1], a - L[i][0]
    for key, o, t in items:
        if not t and key not in pos: pos[key] = None
    rank = {k: j_of(*v) for k, v in pos.items() if v}
    prev = (-1, 0)
    seqk = [k for k, _, _ in items]
    for k in seqk:                      # 글자가 없는 줄(구분 줄 ❋·*)은 앞 문단 바로 뒤
        if k in rank: prev = rank[k]
        else: rank[k] = (prev[0], prev[1] + .5)
    order = sorted(seqk, key=lambda k: (rank[k], seqk.index(k)))
    # 덮지 않은 글자 = 빠진 글
    miss = []
    for c in st:
        i = 0
        while i < len(occ[c]):
            if occ[c][i]: i += 1; continue
            e = i
            while e < len(occ[c]) and not occ[c][e]: e += 1
            miss.append((c, i, e)); i = e
    rep = []
    for c, a, e in miss:
        j, off = j_of(c, a); s = st[c][a:e]
        while s:                         # 문단 경계마다 나눠 봄
            L = len(let(P[j]['t'])) - off; part = s[:L] if L > 0 else ''; s = s[len(part):]
            if part and c and all(st[1].count(part[q:q + 12]) > 1 for q in range(0, max(1, len(part) - 11), 12)): part = ''   # 앞 각주 끝에 이어 붙인 각주 글(옮겨 적은 글에는 두 번)
            if part and re.search(r'[\u1000-\u109f]', part) and part not in HEADS and let(P[j]['t']) not in HEADS: rep.append((vol(P[j]) or '', P[j]['pdf'], P[j]['k'], len(part), part[:70]))
            j += 1; off = 0
            if j >= len(P): break
            while j < len(P) and (P[j]['k'] == 'fn') != bool(c): j += 1
            if j >= len(P): break
    inv = sum(1 for a, b in zip(order, order[1:]) if isinstance(a, int) and isinstance(b, int) and b < a)
    print(f'{bid}: 원서 문단 {len(O)} · 새 문단 {len(items) - len(O)} · 번호가 거꾸로인 자리 {inv} · 자리를 못 찾은 문단 {len(bad)} · 화면에 없는 글 {len(rep)}곳 {sum(r[3] for r in rep)}글자')
    for b in bad: print('  자리 못 찾음', *b)
    for r in rep: print('  빠짐', *r)
    f = os.path.join(REPO, f'content/my-order/{bid}.json'); os.makedirs(os.path.dirname(f), exist_ok=True)
    json.dump({'book': bid, 'note': '미얀마어 화면 인쇄 차례 — tools/parallel/my_order.py 가 만듦(손으로 고치지 않음)', 'order': order}, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return bool(bad)
if __name__ == '__main__':
    sys.exit(1 if any([main(b) for b in sys.argv[1:]]) else 0)
