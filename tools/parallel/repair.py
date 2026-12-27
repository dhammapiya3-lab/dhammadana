#!/usr/bin/env python3
"""원서 대조 문장 짝을 손으로 바로잡기 — 번호 항목마다 짝·순서를 바꿔 옮긴 목록 (운영자 요청, 2026-12-05 — 지침 '원서 대조 짝 검사' ①)

    python3 tools/parallel/repair.py <책 ID> <말> [--write]

짝짓기(align.py)를 다시 돌리지 않고 짝 자료의 문장 짝(s)·묶음만 고친다 — 다시 돌리면 다른 곳 짝이 바뀌므로(지침 (마)).
짝짓기를 다시 돌렸으면 fix_heads.py → ofn_fix.py → 이 도구 순서로 다시 돌린다 (이미 고친 곳은 건너뜀).
할 일은 tools/parallel/repair_<ID>.<말>.tsv (탭으로 나눔, # 는 설명). '첫머리'는 그 자리부터의 글(빈칸·꾸밈 표시 무시, 같은 글이 여럿이면 끝에 ~2):

  cut     <한국어 첫머리>  <원서 첫머리>
      두 자리에서 함께 새 문장 짝이 시작하게 — 두 자리를 품은 짝들을 하나로 모았다가 그 자리에서 둘로 나눔.
      원서 첫머리가 '-' 면 그 한국어 문장부터는 원서 없이, 한국어 첫머리가 '-' 면 그 원서 문장부터는 한국어 없이.
      (한 묶음 안에서만 — 두 자리가 다른 묶음이면 두 묶음을 하나로 합침)
  join    <한국어 첫머리>
      그 한국어 문장으로 시작하는 짝을 바로 앞 짝에 합침 (쪽이 넘어가며 갈린 목록 등)
  absorb  <한국어 첫머리>  [N]
      그 짝 바로 뒤의 '원서만 있는 짝'들을 그 짝에 합침 — N 을 주면 같은 묶음 안에서 N 개까지만 (2026-12-20)
  addor   <한국어 첫머리>  <원서 문단 번호>  [end]
      문장 짝에 들지 않은 원서 문단 하나(한국어판이 옮기지 않은 빠알리 게송 등)를 그 한국어 문장 짝의 원서 칸 맨 앞에 더함
      — '문장마다' 보기에서도 원서 글이 보이게 (DL-0065 원서 2쪽 빠알리 게송, 2026-12-13)
      셋째 칸에 end 를 적으면 맨 앞이 아니라 맨 끝에 더함 — 한국어판이 한 문단으로 옮긴 목록을 원서는
      항목마다 문단으로 둔 곳(DL-0079 『위나야 II』 '동물적 기술' 목록, 2026-12-20)
      sort 를 적으면 원서 차례의 제자리에 끼움 (DL-0089 미얀마어 '(၁) (၂) (၃)' 목록 가운데 항목, 2026-12-27)
  moveor  <한국어 첫머리>  <원서 첫머리>
      그 원서 첫머리로 시작하는 원서 조각만 지금 짝에서 떼어 <한국어 첫머리> 문장 짝의 원서 칸 끝으로 옮김 (한국어 짝은 그대로)
      — 멀리 떨어진 다른 글에 잘못 붙은 원서 문장 (DL-0001 자애경 끝 발원 ↔ 빠알리 게송, 2026-12-23)
  moveko  <한국어 첫머리>  <붙일 짝의 한국어 첫머리>
      그 한국어 첫머리로 시작하는 짝의 한국어를 떼어 <붙일 짝> 의 한국어 끝에 이음 (그 짝에 있던 원서는 '원서만 있는 짝'으로 남음)
      — 쪽 넘김으로 갈린 문장의 뒷부분이 멀리 떨어진 원서에 잘못 붙은 곳 (DL-0001 187/188쪽, 2026-12-23)
  ok      <한국어 첫머리>  <원서 첫머리>
      check_pairs ① 이 번호가 달라 보인다고 고른 짝이지만 읽어 보니 맞는 짝 (판 차이로 번호가 다르거나 '첫째'가 번호가 아님 등)
  regroup <한국어 첫머리>  <한국어 끝 첫머리>
  item    <한국어 첫머리>  <원서 첫머리>[ | <원서 첫머리> …]
  end
      한국어판이 목록 순서를 바꿔 옮긴 곳 — regroup 의 첫 문단부터 끝 문단까지의 묶음을 지우고 item 마다 새 묶음.
      item 의 한국어 범위는 다음 item 첫머리까지, 원서 범위는 그 첫머리부터 (원서 차례에서) 다음 첫머리까지·문단 끝까지.
      묶음 안 문장은 한국어·원서 문장 수가 같으면 하나씩, 다르면 통째로 한 짝.
"""
import json, re, sys, os, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
b, lang = sys.argv[1], sys.argv[2]
W = '--write' in sys.argv
path = f'{ROOT}/content/parallel/{b}.{lang}.json'
spec = sys.argv[sys.argv.index('--spec') + 1] if '--spec' in sys.argv else f'{ROOT}/tools/parallel/repair_{b}.{lang}.tsv'   # --spec: 여러 원서를 따로 짝지어 합치는 책(DL-0086)의 권마다 목록
d = json.load(open(path)); O = d['orig']; G = d['groups']
T = json.load(open(f'{ROOT}/content/texts/{b}.json'))['body'].replace('\r\n', '\n')
ms = list(re.finditer(r'^===\s*(.*?)\s*===\s*$', T, flags=re.M)); P = {}
for i, m in enumerate(ms):
    e = ms[i + 1].start() if i + 1 < len(ms) else len(T)
    for j, s in enumerate([x for x in re.split(r'\n\s*\n', T[m.end():e].strip()) if x.strip()]): P[f'{i + 1}:{j}'] = s.strip()
KEYS = list(P)
kord = lambda k: KEYS.index(k)
MARK = re.compile(r'\*\*|°°|@@|\{\{|\}\}|__|§§|\[\^[^\]]*\]|^(?:\+\+|::|>>|\^\^|%%|\|\||##) ', re.M)


def nf(c):
    x = unicodedata.normalize('NFKC', c); return x if len(x) == 1 else c   # 호환 한자(兩 U+F978)도 같은 글자로


def norm(t): return ''.join(nf(c) for c in re.sub(r'\s+', '', MARK.sub('', t)))


_NC = {}
def normmap(t):
    """정규화한 글과, 정규화 글자마다 원래 글의 자리"""
    if t in _NC: return _NC[t]
    keep = [True] * len(t)
    for m in MARK.finditer(t):
        for j in range(m.start(), m.end()): keep[j] = False
    out, mp = [], []
    for j, c in enumerate(t):
        if keep[j] and not c.isspace(): out.append(nf(c)); mp.append(j)
    _NC[t] = (''.join(out), mp); return _NC[t]


def findpos(texts, head):
    """texts: [(열쇠, 글)] 차례대로 — head 로 시작하는 자리 (열쇠, 글자 자리); 'head~N' 은 N 번째"""
    m = re.match(r'(.*?)~(\d+)$', head); nth = int(m.group(2)) if m else 1; head = m.group(1) if m else head
    h = norm(head); c = 0
    for key, t in texts:
        nt, mp = normmap(t); j = nt.find(h)
        while j >= 0:
            c += 1
            if c == nth:
                a = mp[j]; ls = t.rfind('\n', 0, a) + 1
                if not norm(t[ls:a]): a = ls   # '## 제목'·'**1.' 처럼 줄 첫머리 꾸밈 표시는 함께
                return (key, a)
            j = nt.find(h, j + 1)
    return None


def kfind(head):
    """한국어 첫머리 — 문장 짝에 든 자리 가운데 첫째 (~N 을 주면 그 번째 그대로)"""
    if re.search(r'~\d+$', head): return findpos(allk(), head)
    for nth in range(1, 50):
        p = findpos(allk(), f'{head}~{nth}')
        if not p: return None
        if owner(True, p): return p
    return None


def kt(x): return P[x[0]][x[1]:x[2]]
def ot(x): return O[x[0]]['t'][x[1]:x[2]]


def split_ranges(rs, pos, korean):
    """범위 목록 rs 를 pos(열쇠, 자리)에서 앞·뒤로"""
    before, after = [], []
    order = (lambda k: kord(k)) if korean else (lambda k: k)
    for r in rs:
        if order(r[0]) < order(pos[0]) or (r[0] == pos[0] and r[2] <= pos[1]): before.append(r)
        elif order(r[0]) > order(pos[0]) or (r[0] == pos[0] and r[1] >= pos[1]): after.append(r)
        else: before.append([r[0], r[1], pos[1]]); after.append([r[0], pos[1], r[2]])
    trim = lambda rs, f: [r for r in rs if f(r).strip()]
    f = kt if korean else ot
    return trim(before, f), trim(after, f)


def owner(korean, pos):
    """pos 를 품은 (묶음, 문장 짝) 번호"""
    for gi, g in enumerate(G):
        if g.get('toc'): continue
        for si, s in enumerate(g['s']):
            for r in s['ko' if korean else 'or']:
                if r[0] == pos[0] and r[1] <= pos[1] < r[2]: return gi, si
    return None


def group_texts(korean, gis):
    seen, out = set(), []
    for gi in gis:
        for s in G[gi]['s']:
            for r in s['ko' if korean else 'or']:
                if r[0] not in seen: seen.add(r[0]); out.append((r[0], P[r[0]] if korean else O[r[0]]['t']))
    return out


def merge_groups(g0, g1):
    """묶음 g0~g1 을 하나로"""
    if g0 == g1: return g0
    ng = {'ko': [], 'or': [], 's': []}
    for g in G[g0:g1 + 1]:
        ng['ko'] += [k for k in g['ko'] if k not in ng['ko']]; ng['or'] += [i for i in g['or'] if i not in ng['or']]; ng['s'] += g['s']
        for k, v in g.items():
            if k not in ng and k not in ('sc',): ng[k] = v
    ng['or'].sort(); G[g0:g1 + 1] = [ng]
    return g0


def has_pair(kpos, opos):
    for g in G:
        for s in g.get('s', []):
            if s['ko'] and s['or'] and kpos and opos and s['ko'][0][0] == kpos[0] and s['ko'][0][1] == kpos[1] and s['or'][0][0] == opos[0] and s['or'][0][1] == opos[1]: return True
    return False


def allk():
    return [(k, P[k]) for k in KEYS]


def allo():
    return [(i, o['t']) for i, o in enumerate(O)]


def sents(t, korean):
    """글을 문장 자리로 — 한국어 . ? ! 。 뒤, 원서 . ? ! ။ 뒤 빈칸"""
    cuts = [0]
    for m in re.finditer(r'(?<=[\.\?\!။])[’”\'"\)]*\s+(?=\S)', t):
        if re.fullmatch(r'\s*(\(?[0-9၀-၉]{1,3}[\.\)။]|[a-zA-Z][\.\)]|[ivxIVX]+\.)\s*', t[cuts[-1]:m.end()]): continue   # '1. ' 번호만은 문장이 아님
        cuts.append(m.end())
    cuts.append(len(t))
    return [strip_r(t, a, z) for a, z in zip(cuts, cuts[1:]) if t[a:z].strip()]


def strip_r(t, a, z):
    while a < z and t[a].isspace(): a += 1
    while z > a and t[z - 1].isspace(): z -= 1
    return a, z


n = 0
ops = [l.rstrip('\n').split('\t') for l in open(spec, encoding='utf-8') if l.strip() and not l.startswith('#')] if os.path.exists(spec) else []
i = 0
while i < len(ops):
    o = ops[i]
    if o[0] == 'ok': i += 1; continue
    if o[0] == 'cut':
        kh, oh = o[1], o[2]
        kp = None if kh == '-' else kfind(kh)
        op = None
        if oh != '-':
            # 원서 첫머리는 한국어 자리 둘레(앞뒤 6묶음)에서 먼저 찾음 — 같은 글이 책 다른 곳에도 있을 수 있음
            if kp:
                g0 = owner(True, kp)[0]
                near = sorted({r[0] for g in G[max(0, g0 - 6):g0 + 7] for s in g.get('s', []) for r in s['or']} | {x for g in G[max(0, g0 - 6):g0 + 7] for x in g.get('or', [])})
                op = findpos([(x, O[x]['t']) for x in near], oh)
            if not op: op = findpos(allo(), oh)
        if kh != '-' and not kp: sys.exit(f'멈춤: 한국어 "{kh}" 를 찾지 못함')
        if oh != '-' and not op: sys.exit(f'멈춤: 원서 "{oh}" 를 찾지 못함')
        if kp and op and has_pair(kp, op): i += 1; continue
        if kp and oh == '-' and any(x[0] == 'moveor' and x[1] == kh for x in ops[i + 1:]):   # 뒤에서 moveor 로 원서를 받은 곳 — 이미 나뉘어 있으면 건너뜀 (2026-12-24)
            A0 = owner(True, kp)
            if A0 and G[A0[0]]['s'][A0[1]]['ko'][0][:2] == list(kp) and G[A0[0]]['s'][A0[1]]['or']: i += 1; continue
        if not kp and op:   # 이미 '원서만 있는 짝'으로 나뉨
            B0 = owner(False, op)
            if B0 and not G[B0[0]]['s'][B0[1]]['ko'] and G[B0[0]]['s'][B0[1]]['or'][0][:2] == list(op): i += 1; continue
        if kp and not op:   # 이미 '한국어만 있는 짝'으로 나뉨
            A0 = owner(True, kp)
            if A0 and not G[A0[0]]['s'][A0[1]]['or'] and G[A0[0]]['s'][A0[1]]['ko'][0][:2] == list(kp): i += 1; continue
        A = owner(True, kp) if kp else None; B = owner(False, op) if op else None
        if (kp and not A) or (op and not B): sys.exit(f'멈춤: "{kh}"/"{oh}" 자리가 문장 짝에 없음')
        gs = [x[0] for x in (A, B) if x]
        if max(gs) - min(gs) > 3: sys.exit(f'멈춤: "{kh}"·"{oh}" 자리가 묶음 {min(gs)}~{max(gs)} 로 너무 멂 — 첫머리를 더 길게')
        g0 = merge_groups(min(gs), max(gs))
        if A and B and A[0] != B[0]:   # 합친 뒤 문장 짝 번호 다시
            A = owner(True, kp); B = owner(False, op)
        g = G[g0]
        sis = [x[1] for x in (A, B) if x]; s0, s1 = min(sis), max(sis)
        blk = g['s'][s0:s1 + 1]
        K = [r for s in blk for r in s['ko']]; M = [r for s in blk for r in s['or']]
        if kp: Kb, Ka = split_ranges(K, kp, True)
        else: Kb, Ka = K, []
        if op: Mb, Ma = split_ranges(M, op, False)
        else: Mb, Ma = M, []
        new = [x for x in ({'ko': Kb, 'or': Mb}, {'ko': Ka, 'or': Ma}) if x['ko'] or x['or']]
        g['s'][s0:s1 + 1] = new; n += 1
        print(f'나눔: {kh[:20]!r} ↔ {oh[:30]!r}')
        i += 1; continue
    if o[0] == 'join':
        # 한국어 첫머리로 시작하는 문장 짝을 바로 앞 문장 짝에 합침 (앞 짝이 다른 묶음이면 묶음도 합침)
        kp = kfind(o[1])
        if not kp: sys.exit(f'멈춤: 한국어 "{o[1]}" 를 찾지 못함')
        gi, si = owner(True, kp)
        s0 = G[gi]['s'][si]
        if not (s0['ko'] and s0['ko'][0][0] == kp[0] and s0['ko'][0][1] == kp[1]):
            # 이미 앞 짝과 합쳐짐 (짝 가운데) — 건너뜀
            i += 1; continue
        if si == 0:
            if gi == 0: sys.exit('멈춤: 맨 앞 짝')
            gp = gi - 1; sp = len(G[gp]['s']) - 1; merge_groups(gp, gi); gi = gp; si = sp + 1
        g = G[gi]; a, b2 = g['s'][si - 1], g['s'][si]
        g['s'][si - 1:si + 1] = [{'ko': a['ko'] + b2['ko'], 'or': a['or'] + b2['or']}]; n += 1
        print(f'앞 짝에 합침: {o[1][:20]!r}')
        i += 1; continue
    if o[0] == 'addor':
        kp = kfind(o[1]); oi = int(o[2])
        if not kp: sys.exit(f'멈춤: 한국어 "{o[1]}" 를 찾지 못함')
        if any(r[0] == oi for g in G for x in g.get('s', []) for r in x['or']): i += 1; continue
        gi, si = owner(True, kp)
        rr = [oi, 0, len(O[oi]['t'])]
        if len(o) > 3 and o[3] == 'end': G[gi]['s'][si]['or'].append(rr)
        elif len(o) > 3 and o[3] == 'sort': G[gi]['s'][si]['or'].append(rr); G[gi]['s'][si]['or'].sort()
        else: G[gi]['s'][si]['or'].insert(0, rr)
        if oi not in G[gi]['or']: G[gi]['or'] = sorted(G[gi]['or'] + [oi])
        n += 1; print(f'원서 {oi} 를 짝에 더함: {o[1][:20]!r}')
        i += 1; continue
    if o[0] == 'moveko':
        kp, tp = kfind(o[1]), kfind(o[2])
        if not kp or not tp: sys.exit(f'멈춤: moveko "{o[1]}"·"{o[2]}" 를 찾지 못함')
        A, B = owner(True, tp), owner(True, kp)
        if A == B: i += 1; continue
        if abs(A[0] - B[0]) > 3: sys.exit(f'멈춤: moveko "{o[1]}" 가 너무 멂')
        merge_groups(min(A[0], B[0]), max(A[0], B[0])); A, B = owner(True, tp), owner(True, kp)
        g = G[A[0]]; sa, sb = g['s'][A[1]], g['s'][B[1]]
        if sb['ko'][0][:2] != list(kp): sys.exit(f'멈춤: moveko "{o[1]}" 가 짝의 첫머리가 아님')
        sa['ko'] += sb['ko']; sb['ko'] = []; sa.pop('sc', None); sb.pop('sc', None)
        if not sb['or']: g['s'].pop(B[1])
        n += 1; print(f'한국어 옮김: {o[1][:20]!r} → {o[2][:20]!r}')
        i += 1; continue
    if o[0] == 'moveor':
        kp, op = kfind(o[1]), findpos(allo(), o[2])
        if not kp or not op: sys.exit(f'멈춤: moveor "{o[1]}"·"{o[2]}" 를 찾지 못함')
        A, B = owner(True, kp), owner(False, op)
        if not B: sys.exit(f'멈춤: 원서 "{o[2]}" 가 문장 짝에 없음')
        if A == B: i += 1; continue
        sb = G[B[0]]['s'][B[1]]
        r = next(r for r in sb['or'] if r[0] == op[0] and r[1] <= op[1] < r[2])
        if r[1] != op[1]: sys.exit(f'멈춤: 원서 "{o[2]}" 가 조각의 첫머리가 아님')
        sb['or'].remove(r); sb.pop('sc', None)
        if not any(x[0] == r[0] for s in G[B[0]]['s'] for x in s['or']): G[B[0]]['or'] = [x for x in G[B[0]]['or'] if x != r[0]]
        ga = G[A[0]]; ga['s'][A[1]]['or'].append(r); ga['s'][A[1]].pop('sc', None)
        if r[0] not in ga['or']: ga['or'] = sorted(ga['or'] + [r[0]])
        n += 1; print(f'원서 조각 옮김: {o[2][:30]!r} → {o[1][:20]!r}')
        i += 1; continue
    if o[0] == 'absorb':
        # 한국어 첫머리로 시작하는 문장 짝에, 바로 뒤에 이어지는 '한국어 없는 짝'(원서만)을 모두 합침 (묶음을 넘으면 묶음도 합침)
        kp = kfind(o[1])
        if not kp: sys.exit(f'멈춤: 한국어 "{o[1]}" 를 찾지 못함')
        A = owner(True, kp); gi, si = A
        gj, sj = gi, si
        lim = int(o[2]) if len(o) > 2 and o[2].strip() else None; cnt = 0
        while True:
            if lim is not None and cnt >= lim: break
            ni, nj = (gj, sj + 1) if sj + 1 < len(G[gj]['s']) else (gj + 1, 0)
            if lim is not None and ni != gi: break
            if ni >= len(G) or G[ni].get('toc') or not G[ni]['s'] or G[ni]['s'][nj]['ko'] or not G[ni]['s'][nj]['or']: break
            gj, sj = ni, nj; cnt += 1
        if (gj, sj) == (gi, si): i += 1; continue
        if gj > gi:
            off = sum(len(G[x]['s']) for x in range(gi, gj)); merge_groups(gi, gj); sj += off
        g = G[gi]; blk = g['s'][si:sj + 1]
        g['s'][si:sj + 1] = [{'ko': [r for x in blk for r in x['ko']], 'or': [r for x in blk for r in x['or']]}]; n += 1
        print(f'합침: {o[1][:20]!r} + 원서만 있는 짝 {len(blk) - 1}')
        i += 1; continue
    if o[0] == 'regroup':
        k0, k1 = findpos(allk(), o[1]), findpos(allk(), o[2])
        items = []
        i += 1
        while ops[i][0] != 'end': items.append(ops[i]); i += 1
        i += 1
        if not k0 or not k1: sys.exit(f'멈춤: regroup "{o[1]}"·"{o[2]}" 를 찾지 못함')
        gis = sorted({gi for gi, g in enumerate(G) if not g.get('toc') and any(kord(k) >= kord(k0[0]) and kord(k) <= kord(k1[0]) for k in g['ko'])})
        if not gis: sys.exit('멈춤: regroup 묶음 없음')
        # 이미 regroup 한 곳인지: 묶음 수가 item 수와 같고 첫 짝이 맞으면 건너뜀
        if any(G[gi].get('rg') for gi in gis): continue
        if gis != list(range(gis[0], gis[-1] + 1)): sys.exit('멈춤: regroup 묶음이 이어지지 않음')
        inr = lambda k: kord(k0[0]) <= kord(k) <= kord(k1[0])
        allS = [s for gi in gis for s in G[gi]['s']]
        inS = [s for s in allS if s['ko'] and all(inr(r[0]) for r in s['ko'])]
        inO = {r[0] for s in inS for r in s['or']}
        inS += [s for s in allS if not s['ko'] and s['or'] and all(r[0] in inO for r in s['or'])]
        pre = [s for s in allS[:allS.index(next(x for x in allS if x in inS))] if s not in inS]
        post = [s for s in allS if s not in inS and s not in pre]
        for x in pre + post: x['or'] = [r for r in x['or'] if r[0] not in inO]   # 묶음 안 원서 문단은 item 이 가짐
        pre = [x for x in pre if x['ko'] or x['or']]; post = [x for x in post if x['ko'] or x['or']]
        KR = [r for s in inS for r in s['ko']]
        MR = [r for s in inS for r in s['or']]
        kparas = sorted({r[0] for r in KR} | {k for gi in gis for k in G[gi]['ko'] if inr(k)}, key=kord)
        oparas = sorted({r[0] for r in MR})
        ktx = [(k, P[k]) for k in kparas]; otx = [(x, O[x]['t']) for x in oparas]
        kstarts = []
        for it in items:
            if it[1].strip() == '-': kstarts.append(None); continue   # 원서에만 있는 글 — 한국어 없는 묶음
            p = findpos(ktx, it[1])
            if not p: sys.exit(f'멈춤: item 한국어 "{it[1]}" 를 찾지 못함')
            kstarts.append(p)
        if kstarts[0] is None or kstarts[0][1] != 0 or kstarts[0][0] != kparas[0]: sys.exit('멈춤: 첫 item 은 regroup 첫 문단 첫머리여야 함')
        ostarts = []
        for ii, it in enumerate(items):
            for h in [x.strip() for x in it[2].split('|')] if len(it) > 2 and it[2].strip() else []:
                p = findpos(otx, h)
                if not p: sys.exit(f'멈춤: item 원서 "{h}" 를 찾지 못함')
                ostarts.append((p, ii))
        ostarts.sort(key=lambda x: (x[0][0], x[0][1]))
        # 한국어 범위
        END = (kparas[-1], len(P[kparas[-1]]))
        def nextk(ii):
            for x in kstarts[ii + 1:]:
                if x: return x
            return END
        def krange(a, z):
            out = []
            for k in kparas:
                if kord(k) < kord(a[0]) or kord(k) > kord(z[0]): continue
                s0 = a[1] if k == a[0] else 0; s1 = z[1] if k == z[0] else len(P[k])
                if s1 > s0: out.append([k, *strip_r(P[k], s0, s1)])
            return [r for r in out if r[2] > r[1]]
        def orange(p, nxt):
            x, a = p; z = len(O[x]['t'])
            if nxt and nxt[0] == x: z = nxt[1]
            return [[x, *strip_r(O[x]['t'], a, z)]]
        oR = {ii: [] for ii in range(len(items))}
        for j, (p, ii) in enumerate(ostarts):
            nxt = ostarts[j + 1][0] if j + 1 < len(ostarts) else None
            oR[ii] += orange(p, nxt)
        newg = []
        for ii, it in enumerate(items):
            Kr = krange(kstarts[ii], nextk(ii)) if kstarts[ii] else []
            Mr = oR[ii]
            # 문장 나누기
            ks = [[k, a + x, a + y] for k, a, z in Kr for x, y in sents(P[k][a:z], True)]
            os_ = [[x, a + u, a + v] for x, a, z in Mr for u, v in sents(O[x]['t'][a:z], False)]
            if ks and os_ and len(ks) == len(os_): S = [{'ko': [p], 'or': [q]} for p, q in zip(ks, os_)]
            elif not os_: S = [{'ko': [p], 'or': []} for p in ks]      # 원서가 없는 item — 한국어 문장마다
            elif not ks: S = [{'ko': [], 'or': [q]} for q in os_]
            else: S = [{'ko': Kr, 'or': Mr}]
            # 문단 나란히 보기에는 원서 문단을 한 번만 — 문단 첫머리를 가진 item 에만 (가운데부터 쓴 item 은 문장마다 보기에서만)
            newg.append({'ko': sorted({r[0] for r in Kr}, key=kord), 'or': sorted({r[0] for r in Mr if not O[r[0]]['t'][:r[1]].strip()}), 'rg': 1, 's': S})
        # 쓰이지 않은 문단 확인
        usedK = {r[0] for g in newg for s in g['s'] for r in s['ko']}; usedO = {r[0] for g in newg for s in g['s'] for r in s['or']}
        lostO = [x for x in oparas if x not in usedO]
        if lostO: print('  알림: 짝이 없어진 원서 문단', lostO, '— 첫 묶음에 넣어 보임'); newg[0]['or'] = sorted(set(newg[0]['or']) | set(lostO))
        mk = lambda S: {'ko': sorted({r[0] for x in S for r in x['ko']}, key=kord), 'or': sorted({r[0] for x in S for r in x['or']}), 's': S}
        G[gis[0]:gis[-1] + 1] = ([mk(pre)] if pre else []) + newg + ([mk(post)] if post else []); n += 1
        print(f'다시 묶음: {o[1][:20]!r}~ → 묶음 {len(newg)}')
        continue
    sys.exit(f'멈춤: 모르는 일 {o[0]}')

for g in G:
    for s in g.get('s', []):
        for r in s['ko']: assert 0 <= r[1] <= r[2] <= len(P[r[0]]), r
        for r in s['or']: assert 0 <= r[1] <= r[2] <= len(O[r[0]]['t']), r
        if any(s.get(k) for k in ('ko', 'or')) and 'sc' in s and False: pass
    # 묶음의 문단 목록을 문장 짝에 맞춤 (짝 없이 보이는 원서 문단은 남김)
    if g.get('s') and not g.get('toc'):
        g['ko'] = sorted(set(g['ko']) | {r[0] for s in g['s'] for r in s['ko']}, key=kord)
print(f'{b} {lang}: 고친 곳 {n}' + ('' if W else ' (미리 보기 — --write 로 저장)'))
if W and n: json.dump(d, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
