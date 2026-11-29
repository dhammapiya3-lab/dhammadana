#!/usr/bin/env python3
"""『법구경 이야기』 1~3권(DL-0023·0024·0025) ↔ VRI 6차 결집본 법구경 주석서(Dhammapada-aṭṭhakathā) — 영어 원서를 다리로 (운영자 요청, 2026-11-30)
원서: github.com/VipassanaTech/tipitaka-xml romn/s0502a.att.xml (UTF-16, 받은 파일을 그대로 줌 — 저장소에 두지 않음)
  python3 tools/parallel/pi_dl0023.py s0502a.att.xml [DL-0023 DL-0024 DL-0025]
원서 글자는 XML 그대로 — 태그만 빼고, 판본 주석 <note> 는 [ ] 로, 쪽 표시 <pb> 는 뺌(쪽은 PTS 판 쪽 pg 'Dhp-a I 3').
한국어판은 영어 원서(Burlingame·Ānandajoti, 이 주석서를 옮긴 것)와 이미 짝지어져 검수됨(content/parallel/<ID>.en.json) — 그래서
  ① 영어 원서 문장(한국어 짝에 쓰인 글자 자리 단위) ↔ 빠알리 문장(게송은 줄)을 이야기마다 순서대로 짝짓고(뜻 벡터 LaBSE + 이름 낱말이 겹치는지 +
     PTS 쪽 자리 — 영어 원서에 '{1.3}' 처럼 PTS 쪽이 적혀 있어 빠알리 <pb ed="P"> 와 맞댐),
  ② 영어 짝의 영어 자리를 빠알리로 바꿔 <ID>.pi.json 을 만듦(pivot_th.py 와 같은 방식). 이야기 제목·품 제목은 제목끼리.
  영어 원서의 빠알리 게송 줄(pv)과 짝지어진 빠알리 게송은 그 다음 영어 번역 게송 줄들에 나눠 붙임.
  영어판이 옮기지 않은 빠알리 글(게송 낱말 풀이 등)은 앞 묶음 끝에 '빠알리만 있는 줄'로 붙여 빠알리 글이 빠짐없이 차례대로 보이게 함.
확인 목록: tools/out/parallel/<ID>.pi.pivot.tsv"""
import json, re, os, sys, pickle, unicodedata, numpy as np
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, 'tools/out/parallel')
SRC = sys.argv[1]; BOOKS = sys.argv[2:] or ['DL-0023', 'DL-0024', 'DL-0025']
RANGE = {'DL-0023': (1, 4), 'DL-0024': (5, 14), 'DL-0025': (15, 26)}
ROM = ['', 'I', 'II', 'III', 'IV', 'V']
BASE, SKIPP, SKIPE, NAMEW, BAND = .18, -.01, -.06, .10, 2.5
# ---------- 빠알리 ----------
x = open(SRC, 'rb').read(); x = (x.decode('utf-16') if x[:2] in (b'\xff\xfe', b'\xfe\xff') else x.decode('utf-8')).replace('\r\n', '\n')
def cl(s): return re.sub(r'<[^>]+>', '', re.sub(r'<note>(.*?)</note>', r'[\1]', s))
P = []; vg = 0; st = 0; cur = None
for m in re.finditer(r'<p rend="([a-z0-9]+)"(?: n="(\d+)")?>(.*?)</p>', x, flags=re.S):
    rend, n, body = m.groups()
    t = ''; br = []
    for seg in re.split(r'(<pb [^>]*/>)', body):
        mm = re.match(r'<pb ed="P" n="(\d+)\.(\d+)"', seg)
        if mm: br.append([len(t), int(mm.group(1)) * 1000 + int(mm.group(2))]); continue
        if not seg.startswith('<pb'): t += cl(seg)
    # 빈칸 겹침만 하나로 (쪽 자리도 함께 옮김)
    out = ''; mp = []
    for c in t:
        mp.append(len(out))
        if c == ' ' and (not out or out[-1] in ' \n'): continue
        out += c
    mp.append(len(out))
    lead = len(out) - len(out.lstrip()); out = out.strip()
    br = [[max(0, min(mp[a] - lead, len(out))), g] for a, g in br]
    if rend == 'chapter': vg += 1; st = 0
    if rend == 'subhead' and re.match(r'\d+\. ', out): st += 1
    if rend in ('hangnum',) or rend.startswith('gatha'):
        if rend == 'hangnum' or cur is None or cur.get('closed'):
            cur = {'k': 'v', 't': '', 'br': [], 'vg': vg, 'st': st}; P.append(cur)
        if rend == 'hangnum': cur['t'] = out + ' '; cur['br'] += br; continue
        if cur['t'] and not cur['t'].endswith(' '): cur['t'] += '\n'
        off = len(cur['t']); cur['br'] += [[a + off, g] for a, g in br]; cur['t'] += out
        if rend == 'gathalast': cur['closed'] = True
        continue
    cur = None
    k = 'h' if rend in ('chapter', 'subhead') else 'pq' if rend in ('book', 'nikaya', 'title') else 'p'
    P.append({'k': k, 't': out, 'br': br, 'vg': vg, 'st': st, 'sub': rend == 'subhead' and bool(re.match(r'\d+\. ', out)), 'chap': rend == 'chapter'})
for q in P: q.pop('closed', None); q['t'] = q['t'].rstrip()
# 게송 낱말 풀이(Tattha …·Tassattho …)부터 'Desanāvasāne …' 앞까지 — 영어판·한국어판이 옮기지 않은 곳이 거의 다라 짝짓기에서 덜 끌리게
_gl = False
for q in P:
    if q['k'] in ('h', 'v'): _gl = False; continue
    if re.match(r'(Tattha |Tassattho|Tassa attho|Tatrāyaṃ)', q['t']): _gl = True
    elif re.match(r'(Desan|Gāthāpariyos|Desanāpariyos)', q['t']): _gl = False
    q['gl'] = _gl
# 쪽 자리: 빠알리 글 전체를 한 줄로 이은 자리 → PTS 쪽(소수 — 쪽 안 비율)
def coords(paras):
    cum = 0; marks = []; start = []
    for q in paras:
        start.append(cum)
        for a, g in q['br']: marks.append((cum + a, g))
        cum += len(q['t']) + 1
    return start, marks
pst, pmarks = coords(P)
import bisect
_XS = {}
def _xs(marks):
    k = id(marks)
    if k not in _XS or len(_XS[k]) != len(marks): _XS[k] = [m[0] for m in marks]
    return _XS[k]
def interp(marks, pos):
    xs = _xs(marks); i = bisect.bisect_right(xs, pos) - 1
    if i < 0: return marks[0][1] - 1 + 0.999
    a, g = marks[i]
    if i + 1 < len(marks):
        b, g2 = marks[i + 1]; span = (g2 - g) if g2 // 1000 == g // 1000 and g2 > g else 1
        return g + (pos - a) / max(1, b - a) * span
    return g + min(.99, (pos - a) / 2500)
def pg_at(marks, pos):
    xs = _xs(marks); i = bisect.bisect_right(xs, pos) - 1
    g = marks[max(0, i)][1] if i >= 0 else marks[0][1] - 1
    return f'Dhp-a {ROM[g // 1000]} {g % 1000}'
def psents(t, k):
    if k == 'v':
        out = []; pos = 0
        for line in t.split('\n'):
            out.append([pos, pos + len(line)]); pos += len(line) + 1
        return out
    cuts = [0] + [m.end() for m in re.finditer(r'[.?!]’*(?=\s+[‘A-ZĀĪŪṬḌÑṄṆḶṂṚ“])', t)] + [len(t)]
    sp = []
    for a, b in zip(cuts, cuts[1:]):
        a2 = a + len(t[a:b]) - len(t[a:b].lstrip())
        if b > a2: sp.append([a2, b])
    m = []
    for a, b in sp:
        if m and (b - m[-1][0] < 0 or len(t[m[-1][0]:m[-1][1]]) < 20): m[-1][1] = b
        else: m.append([a, b])
    if len(m) > 1 and len(t[m[-1][0]:m[-1][1]]) < 20: m[-2][1] = m[-1][1]; m.pop()
    return m or [[0, len(t)]]
PU = []   # (문단, 시작, 끝)
for i, q in enumerate(P):
    if q['vg'] < 1 or q['k'] in ('h', 'pq') or not q['t']: continue
    for a, b in psents(q['t'], q['k']): PU.append((i, a, b))
def ncoord(i, a, b): return interp(pmarks, pst[i] + a), interp(pmarks, pst[i] + max(a, b - 1))
PUC = [ncoord(*u) for u in PU]
def fold(s):
    s = unicodedata.normalize('NFD', s.lower()); return ''.join(c for c in s if not unicodedata.combining(c))
PUF = [fold(P[i]['t'][a:b]) for i, a, b in PU]
# ---------- 뜻 벡터 ----------
cache = os.path.join(OUT, 'DL-0023.pi.emb.pkl')
C = pickle.load(open(cache, 'rb')) if os.path.exists(cache) else {}
def embed(xs):
    need = [s for s in dict.fromkeys(xs) if s not in C]
    if need:
        from sentence_transformers import SentenceTransformer
        mdl = SentenceTransformer('sentence-transformers/LaBSE')
        for q in range(0, len(need), 512):
            ch = need[q:q + 512]
            for s, v in zip(ch, mdl.encode(ch, batch_size=64, normalize_embeddings=True, show_progress_bar=False)): C[s] = v.astype(np.float32)
            pickle.dump(C, open(cache, 'wb')); print('뜻 벡터', q + len(ch), '/', len(need), flush=True)
    return np.array([C[s] for s in xs])
try:
    from wordfreq import zipf_frequency
except Exception:
    zipf_frequency = lambda w, l: 0
STOPN = set('the and that this with when then they there what which have from were said been your into them their will would upon also even only some more most other such very like than these those thus here where while after before again because should could about over once ever never every all any our out who whom whose how why yes not now one two three four five six seven eight nine ten hundred thousand'.split())
def names(t):
    out = set()
    for w in re.findall(r"[A-Za-zĀāĪīŪūṬṭḌḍÑñṄṅṆṇḶḷṂṃṁṚṛ]{4,}", t):
        f = fold(w)
        if f in STOPN: continue
        has = f != w.lower() or (w[0].isupper() and zipf_frequency(w.lower(), 'en') < 2.8)
        if has: out.add(f[:max(4, len(f) - 2)])
    return out
# ---------- 책마다 ----------
for B in BOOKS:
    lo_v, hi_v = RANGE[B]
    EN = json.load(open(os.path.join(REPO, 'content/parallel', B + '.en.json'))); EO = EN['orig']
    # 영어 단위 (pivot_th.py 와 같음)
    used = {}
    for g in EN['groups']:
        if g.get('toc'): continue
        for s in g['s']:
            for i, a, b in s['or']: used.setdefault(i, []).append((a, b))
    EU = []
    for i, o in enumerate(EO):
        if o['k'] in ('toc', 'fn', 'pq', 'sep', 'gl', 'cite'): continue
        rs = sorted(set(used.get(i, []))); pos = 0
        for a, b in rs:
            if a > pos and re.search(r'[A-Za-z]{3}', o['t'][pos:a]): EU.append((i, pos, a))
            if b > pos: EU.append((i, max(a, pos), b)); pos = max(pos, b)
        if pos < len(o['t']) and re.search(r'[A-Za-z]{3}', o['t'][pos:]): EU.append((i, pos, len(o['t'])))
    EU.sort()
    # 영어 쪽 자리: '{1.3}' 표시 — 각주·머리 정보(pq)는 빼고 한 줄로
    cum = 0; est = {}; emarks = []
    for i, o in enumerate(EO):
        if o['k'] in ('fn', 'pq', 'toc'): continue
        est[i] = cum
        for m in re.finditer(r'\{(\d)\.(\d+)\}', o['t']): emarks.append((cum + m.start(), int(m.group(1)) * 1000 + int(m.group(2))))
        cum += len(o['t']) + 1
    EUC = [(interp(emarks, est[i] + a), interp(emarks, est[i] + max(a, b - 1))) for i, a, b in EU]
    # 이야기 나누기: 영어 'N.M The Story …' 제목, 빠알리 품·이야기 제목
    estory = {}; cur_s = None; ehead = {}
    for i, o in enumerate(EO):
        if o['k'] == 'h':
            m = re.match(r'(\d+)\.(\d+) ', o['t']); m2 = re.match(r'(\d+)\. The Chapter', o['t'])
            if m: cur_s = (int(m.group(1)), int(m.group(2))); ehead[i] = ('s', cur_s)
            elif m2: cur_s = None; ehead[i] = ('v', int(m2.group(1)))
            elif cur_s and i - 1 in ehead and ehead[i - 1][0] == 's' and ' ' not in o['t'].strip()[:-1].replace('Kassapadasabalassa ', ''): ehead[i] = ('s', cur_s)   # 빠알리 이야기 이름 줄
        estory[i] = cur_s
    phead = {}
    for i, q in enumerate(P):
        if q.get('sub'): phead[('s', (q['vg'], q['st']))] = i
        if q.get('chap'): phead[('v', q['vg'])] = i
    e2p = {}   # 영어 단위 번호 → 빠알리 단위 번호 목록 (제목은 'H<문단>')
    for k, (i, a, b) in enumerate(EU):
        if i in ehead and ehead[i] in phead: e2p[k] = ['H%d' % phead[ehead[i]]]
    names_e = [names(EO[i]['t'][a:b]) for i, a, b in EU]
    stories = sorted({estory[i] for i, a, b in EU if estory.get(i)})
    assert all(lo_v <= s[0] <= hi_v for s in stories)
    et = [EO[i]['t'][a:b] for i, a, b in EU]
    pids_all = [k for k, (i, a, b) in enumerate(PU) if lo_v <= P[i]['vg'] <= hi_v]
    pt = [P[PU[k][0]]['t'][PU[k][1]:PU[k][2]] for k in pids_all]
    EE = embed(et); PEall = embed(pt); PE = {k: PEall[n] for n, k in enumerate(pids_all)}
    if os.environ.get('EMBED_ONLY'): continue
    pairs = []; rep = []; FLAGS = []
    for sk in stories:
        es = [k for k, (i, a, b) in enumerate(EU) if estory.get(i) == sk and EO[i]['k'] != 'h']
        ps = [k for k in pids_all if (P[PU[k][0]]['vg'], P[PU[k][0]]['st']) == sk]
        if not es or not ps: continue
        # 게송 먼저: 영어 원서의 빠알리 게송(pv) ↔ 이 이야기의 빠알리 게송 문단 가운데 글자가 가장 비슷한 것 → 그 다음 영어 번역 게송 문단의 단위들에 줄 차례대로
        import difflib
        def fz(t): return re.sub(r'[^a-z]', '', fold(re.sub(r'^\d+\.\s*', '', t)))
        lockE, lockP = set(), set()
        vparas = sorted({PU[k][0] for k in ps if P[PU[k][0]]['k'] == 'v'})
        for i in sorted({EU[k][0] for k in es if EO[EU[k][0]]['k'] == 'pv'}):
            ft = fz(EO[i]['t']); best = (0, None)
            for vi in vparas:
                r = difflib.SequenceMatcher(None, ft, fz(P[vi]['t']), autojunk=False).ratio()
                if r > best[0]: best = (r, vi)
            if best[0] < .6: continue
            vi = best[1]; pl = [k for k in ps if PU[k][0] == vi and k not in lockP]
            tgt = i + 1 if i + 1 < len(EO) and EO[i + 1]['k'] == 'p' else i
            eu = [k for k in es if EU[k][0] == tgt]
            if not pl or not eu: continue
            for li, p_ in enumerate(pl): e2p.setdefault(eu[li * len(eu) // len(pl)], []).append(p_)
            lockP.update(pl); lockE.update(eu); lockE.update(k for k in es if EU[k][0] == i)
            rep.append((sk, 9, ' '.join(et[k] for k in eu), ' '.join(P[PU[k][0]]['t'][PU[k][1]:PU[k][2]] for k in pl)))
        es = [k for k in es if k not in lockE]; ps = [k for k in ps if k not in lockP]
        if not es or not ps: continue
        n, m = len(es), len(ps)
        Ev = EE[es]; Pv = np.array([PE[k] for k in ps])
        cE = np.vstack([np.zeros((1, Ev.shape[1])), np.cumsum(Ev, 0)]); cP = np.vstack([np.zeros((1, Pv.shape[1])), np.cumsum(Pv, 0)])
        ex0 = np.array([EUC[k][0] for k in es]); ex1 = np.array([EUC[k][1] for k in es])
        py0 = np.array([PUC[k][0] for k in ps]); py1 = np.array([PUC[k][1] for k in ps])
        pvk = [EO[EU[k][0]]['k'] == 'pv' for k in es]; vk = [P[PU[k][0]]['k'] == 'v' for k in ps]
        glk = [bool(P[PU[k][0]].get('gl')) for k in ps]
        evs = [EO[EU[k][0]]['k'] in ('pv', 'hv') or '\n' in EO[EU[k][0]]['t'] for k in es]   # 영어 게송 문단(줄 바꿈이 있는 문단)
        ctr = (ex0 + ex1) / 2; pc = (py0 + py1) / 2
        LO = np.zeros(n + 1, int); HI = np.zeros(n + 1, int)
        for q in range(n + 1):
            c = ctr[min(q, n - 1)]
            LO[q] = int(np.searchsorted(pc, c - BAND)); HI[q] = int(np.searchsorted(pc, c + BAND)) + 1
        LO[0] = 0; HI[n] = m + 1
        for q in range(1, n + 1): LO[q] = min(LO[q], HI[q - 1] - 1); HI[q] = max(HI[q], LO[q] + 1)
        for q in range(n - 1, -1, -1): HI[q] = max(HI[q], min(LO[q + 1] + 1, m + 1)); LO[q] = min(LO[q], LO[q + 1])
        HI = np.minimum(HI, m + 1)
        NEG = -1e9; SC = [np.full(HI[q] - LO[q], NEG) for q in range(n + 1)]; BK = [np.zeros((HI[q] - LO[q], 2), int) for q in range(n + 1)]
        SC[0][0] = 0.
        MOVES = [(1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 2), (1, 4), (1, 5), (1, 6), (1, 0)]
        def gain(i0, i1, j0, j1):
            e = cE[i1] - cE[i0]; t = cP[j1] - cP[j0]
            s = float(e @ t / (np.linalg.norm(e) * np.linalg.norm(t) + 1e-9))
            nm = set().union(*[names_e[es[q]] for q in range(i0, i1)])
            txt = ' '.join(PUF[ps[q]] for q in range(j0, j1)); hit = sum(1 for w in nm if w in txt)
            gap = max(0., py0[j0] - ex1[i1 - 1], ex0[i0] - py1[j1 - 1])
            pv_e = any(pvk[i0:i1]); pv_p = any(vk[j0:j1])
            g = (s - BASE) * (i1 - i0 + j1 - j0) / 2 + NAMEW * min(hit, 4) - .5 * max(0., gap - .6)
            if pv_e and not all(vk[j0:j1]): g -= .6
            g -= .25 * sum(glk[j0:j1])
            if pv_e and pv_p: g += .3
            if any(vk[j0:j1]) and not all(vk[j0:j1]): g -= .3          # 빠알리 게송 줄과 산문을 한 짝에 섞지 않음
            if len({P[PU[ps[q]][0]]['k'] == 'v' and PU[ps[q]][0] for q in range(j0, j1)} - {False}) > 1: g -= .2   # 서로 다른 게송을 한 짝에
            if all(vk[j0:j1]) and all(evs[i0:i1]): g += .15
            if all(vk[j0:j1]) and not any(evs[i0:i1]): g -= .1
            return g
        for i in range(n + 1):
            lo, hi = LO[i], HI[i]; sc = SC[i]; bk = BK[i]
            for kk in range(1, hi - lo):
                if sc[kk - 1] + SKIPP > sc[kk]: sc[kk] = sc[kk - 1] + SKIPP; bk[kk] = (i, lo + kk - 1)
            if i == n: break
            for kk in range(hi - lo):
                v = sc[kk]
                if v < NEG / 2: continue
                j = lo + kk
                for di, dj in MOVES:
                    ni, nj = i + di, j + dj
                    if ni > n or nj > m or nj < LO[ni] or nj >= HI[ni]: continue
                    g = SKIPE * di if dj == 0 else gain(i, ni, j, nj)
                    t = nj - LO[ni]
                    if v + g > SC[ni][t]: SC[ni][t] = v + g; BK[ni][t] = (i, j)
        i = n; j = m
        if SC[n][j - LO[n]] < NEG / 2: j = LO[n] + int(np.argmax(SC[n]))
        res = []
        while i > 0 or j > 0:
            pi_, pj_ = (int(v) for v in BK[i][j - LO[i]])
            if (pi_, pj_) == (i, j): break
            if i > pi_ and j > pj_: res.append((list(range(pi_, i)), list(range(pj_, j))))
            i, j = pi_, pj_
        res.reverse()
        # 짝 없이 남은 빠알리 문장이 1~3개뿐이고 앞뒤가 짝지어졌으면 앞 짝에 붙임(영어 한 문장이 빠알리 여러 문장을 옮긴 곳) — 더 긴 것(게송 낱말 풀이 등)은 빠알리만
        if res:
            got = {q for _, pj in res for q in pj}; owner = {}
            for r_, (ei, pj) in enumerate(res):
                for q in pj: owner[q] = r_
            q = 0
            while q < m:
                if q in got: q += 1; continue
                q2 = q
                while q2 < m and q2 not in got: q2 += 1
                if q > 0 and q2 < m and q2 - q <= 3 and not any(vk[q:q2]) and not any(glk[q:q2]) and (q - 1) in owner:
                    res[owner[q - 1]][1].extend(range(q, q2))
                q = q2
        # 이웃 짝 사이 경계 다듬기: 빠알리 문장 하나를 앞·뒤 짝으로 옮겨 두 짝 점수 합이 오르면 옮김 (게송 줄은 옮기지 않음)
        for _ in range(4):
            ch_ = 0
            for r_ in range(len(res) - 1):
                (e1, p1), (e2, p2) = res[r_], res[r_ + 1]
                if not p1 or not p2 or p1[-1] + 1 != p2[0]: continue
                base_ = gain(e1[0], e1[-1] + 1, p1[0], p1[-1] + 1) + gain(e2[0], e2[-1] + 1, p2[0], p2[-1] + 1)
                best = (base_ + .02, None)
                if len(p1) > 1 and not vk[p1[-1]]:
                    v_ = gain(e1[0], e1[-1] + 1, p1[0], p1[-1]) + gain(e2[0], e2[-1] + 1, p1[-1], p2[-1] + 1)
                    if v_ > best[0]: best = (v_, 'f')
                if len(p2) > 1 and not vk[p2[0]]:
                    v_ = gain(e1[0], e1[-1] + 1, p1[0], p2[0] + 1) + gain(e2[0], e2[-1] + 1, p2[0] + 1, p2[-1] + 1)
                    if v_ > best[0]: best = (v_, 'b')
                if best[1] == 'f': res[r_ + 1] = (e2, [p1[-1]] + p2); res[r_] = (e1, p1[:-1]); ch_ += 1
                elif best[1] == 'b': res[r_] = (e1, p1 + [p2[0]]); res[r_ + 1] = (e2, p2[1:]); ch_ += 1
            if not ch_: break
        def cosb(ei, pj):
            e = cE[ei[-1] + 1] - cE[ei[0]]; t = Pv[pj].sum(0); return float(e @ t / (np.linalg.norm(e) * np.linalg.norm(t) + 1e-9))
        def hitb(ei, pj):
            nm = set().union(*[names_e[es[q]] for q in ei]); txt = ' '.join(PUF[ps[q]] for q in pj); return sum(1 for w in nm if w in txt)
        for r_, (ei, pj) in enumerate(res):   # 확인할 곳: 앞뒤 짝의 빠알리가 더 비슷한 짝
            own = cosb(ei, pj); oh = hitb(ei, pj)
            for d_ in (-1, 1):
                if 0 <= r_ + d_ < len(res):
                    pj2 = res[r_ + d_][1]; c2 = cosb(ei, pj2); h2 = hitb(ei, pj2)
                    if (c2 > own + .12 and h2 >= oh) or (h2 > oh + 1 and c2 > own - .05):
                        FLAGS.append((sk, round(own, 3), round(c2, 3), d_, et[es[ei[0]]][:200], ' '.join(P[PU[ps[q]][0]]['t'][PU[ps[q]][1]:PU[ps[q]][2]] for q in pj)[:200], ' '.join(P[PU[ps[q]][0]]['t'][PU[ps[q]][1]:PU[ps[q]][2]] for q in pj2)[:200]))
        for ei, pj in res:
            g = gain(ei[0], ei[-1] + 1, pj[0], pj[-1] + 1)
            pairs.append(([es[q] for q in ei], [ps[q] for q in pj]))
            rep.append((sk, round(g, 3), ' '.join(et[es[q]] for q in ei), ' '.join(P[PU[ps[q]][0]]['t'][PU[ps[q]][1]:PU[ps[q]][2]] for q in pj)))
    for es_, ps_ in pairs:
        for e in es_: e2p.setdefault(e, []).extend(ps_)
    # ---------- 한국어 짝으로 옮기기 ----------
    eidx = {}
    for k, (i, a, b) in enumerate(EU): eidx.setdefault(i, []).append((a, b, k))
    def units_of(i, a, b): return [k for (x_, y_, k) in eidx.get(i, []) if x_ < b and a < y_]
    def ptxt(u): return P[PU[u][0]]['t'][PU[u][1]:PU[u][2]]
    orig = []; groups = []; PST = {}; tused = set(); hused = set()
    def addpiece(i, a, b, k=None):
        orig.append({'pg': pg_at(pmarks, pst[i] + a), 'k': k or ('p'), 't': P[i]['t'][a:b]}); o = len(orig) - 1; PST[o] = (i, a, b); return o
    gidx_of = {}
    for g in EN['groups']:
        if g.get('toc'): continue
        rows = []
        for s in g['s']:
            us = [u for (i, a, b) in s['or'] for u in units_of(i, a, b)]
            ps_ = []
            for u in us:
                for p_ in e2p.get(u, []):
                    if isinstance(p_, str):
                        if p_ not in hused: hused.add(p_); ps_.append(p_)
                    elif p_ not in tused: tused.add(p_); ps_.append(p_)
            rows.append((s, ps_))
        allp = [p_ for _, ps_ in rows for p_ in ps_]
        if not allp: continue
        ng = {'ko': g['ko'], 'or': [], 's': []}; t2 = {}
        heads = [p_ for p_ in allp if isinstance(p_, str)]; body_ = sorted(p_ for p_ in allp if not isinstance(p_, str))
        for h in heads:
            hi_ = int(h[1:]); o = addpiece(hi_, 0, len(P[hi_]['t']), 'h'); ng['or'].append(o); t2[h] = (o, 0, len(P[hi_]['t']))
        pcs = []; curp = None
        for u in body_:
            i, a, b = PU[u]
            if curp and curp[0] == i and curp[2] <= a and not P[i]['t'][curp[2]:a].strip(): curp[2] = b; curp[3].append(u)
            else: curp = [i, a, b, [u]]; pcs.append(curp)
        for i, a, b, ul in pcs:
            o = addpiece(i, a, b); ng['or'].append(o)
            for u in ul: t2[u] = (o, PU[u][1] - a, PU[u][2] - a)
        for s, ps_ in rows:
            if not s['ko'] and not ps_: continue
            e = {'ko': s['ko'], 'or': [list(t2[p_]) for p_ in sorted(ps_, key=lambda z: (-1, 0) if isinstance(z, str) else (0, z))], '_t': max([p_ for p_ in ps_ if not isinstance(p_, str)] or [-1])}
            ng['s'].append(e)
        if g.get('note'): ng['note'] = g['note']
        groups.append(ng)
        for u in body_: gidx_of[u] = len(groups) - 1
    # 짝 없는 빠알리 문장: 바로 앞 빠알리 문장이 든 묶음 끝에
    lastg = None; nadd = 0; pmin, pmax = min(gidx_of), max(gidx_of)
    for u in pids_all:
        if u in gidx_of: lastg = gidx_of[u]; continue
        if u < pmin or u > pmax or lastg is None: continue
        i, a, b = PU[u]; g = groups[lastg]; nadd += 1
        lo_ = g['or'][-1]; pi_, pa, pb = PST[lo_]
        e = {'ko': [], 'or': None, '_t': u}
        if pi_ == i and pb <= a and not P[i]['t'][pb:a].strip():
            orig[lo_]['t'] = P[i]['t'][pa:b]; PST[lo_] = (i, pa, b); e['or'] = [[lo_, a - pa, b - pa]]
        else:
            o = addpiece(i, a, b); g['or'].append(o); e['or'] = [[o, 0, b - a]]
        kq = max([q for q, z in enumerate(g['s']) if 0 <= z.get('_t', -1) < u] or [len(g['s']) - 1])
        g['s'].insert(kq + 1, e)
    for g in groups:
        for z in g['s']: z.pop('_t', None)
    # 확인: 빠알리 조각이 서로 겹치지 않음(글이 두 번 나오지 않음)
    seen = {}; dup = 0
    for o_, (i, a, b) in PST.items():
        if orig[o_]['k'] == 'h': continue
        for c in range(a, b):
            if (i, c) in seen and not P[i]['t'][c].isspace(): dup += 1
            seen[(i, c)] = 1
    print(B, '두 번 나온 빠알리 글자', dup)
    ne = sum(1 for k in range(len(EU)) if EO[EU[k][0]]['k'] != 'h' and k in e2p)
    print(B, '영어 단위', len(EU), '빠알리가 붙은 영어 단위', ne, '빠알리 단위', len(pids_all), '짝지은 빠알리', len(gidx_of), '빠알리만 있는 줄', nadd, '묶음', len(groups), flush=True)
    res = {'book': B, 'lang': 'pi', 'title': 'Dhammapada-aṭṭhakathā', 'by': 'Buddhaghosa (전승)', 'source': 'VRI Chaṭṭha Saṅgāyana Tipiṭaka (tipitaka-xml romn/s0502a.att.xml)',
           'made': '2026-11-30', 'method': '영어 원서(The Dhamma Verses Commentary) 짝을 다리로 — 영어 ↔ 빠알리 이야기마다 순서대로(LaBSE·이름 낱말·PTS 쪽)',
           'orig': orig, 'groups': groups}
    json.dump(res, open(os.path.join(REPO, 'content/parallel', B + '.pi.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
    with open(os.path.join(OUT, B + '.pi.flags.tsv'), 'w') as f:
        for z in FLAGS: f.write('\t'.join(str(v).replace('\n', '/') for v in z) + '\n')
    print(B, '확인할 곳(앞뒤 짝이 더 비슷함)', len(FLAGS))
    with open(os.path.join(OUT, B + '.pi.pivot.tsv'), 'w') as f:
        for sk, g, e, p in rep: f.write(f'{sk[0]}.{sk[1]}\t{g}\t' + e.replace('\n', '/') + '\t' + p.replace('\n', '/') + '\n')
