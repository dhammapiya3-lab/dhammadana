# 『초전법륜경』(DL-0048) 미얀마어 원서 짝 — 영어 원서를 다리로 (운영자 요청, 2026-12-05 — pivot_th.py 를 옮긴 것)
#   한국어판은 영어판(U Ko Lay 영역)을 옮긴 책이라 한국어 ↔ 미얀마어를 바로 짝짓지 않고, 영어 ↔ 미얀마어 문장을 순서대로 짝지은 뒤
#   검수한 한국어 ↔ 영어 짝(content/parallel/DL-0048.en.json)의 영어 자리를 미얀마어로 바꿔 DL-0048.my.json 을 만듦.
#   python3 tools/parallel/pivot_my.py [--band 200] [--base .32]
# (아래 설명은 태국어판 그대로 — 태국어 → 미얀마어로 읽을 것)
# 『위빠싸나 성자 아짠 문』(DL-0040) 태국어 원서 짝 — 영어 원서를 다리로 (운영자 요청, 2026-11-28)
#   한국어판은 영어판(M. Siri Buddhasukh 영역)을 옮긴 책이라, 한국어 ↔ 태국어를 바로 짝지으면 한국어가 많이 줄인 곳에서 엉뚱한 짝이 생김.
#   그래서 ① 영어 원서 문장 ↔ 태국어 원서 문장을 뜻 벡터(LaBSE)로 순서대로 짝짓고(영어는 태국어를 옮긴 글이라 순서가 거의 같음)
#   ② 이미 검수한 한국어 ↔ 영어 짝(content/parallel/DL-0048.en.json)의 영어 문장 자리를 태국어 문장으로 바꿔 DL-0040.th.json 을 만듦.
#   한국어 문장 줄·묶음은 영어 짝과 같아서, 원서 대조에서 영어·태국어를 함께 보면 같은 한국어 줄 아래에 나란히 나옴.
#   짝 없는 태국어 문장(영어판이 줄인 곳)은 앞 묶음 끝에 '원서만 있는 줄'로 붙여 태국어 글이 빠짐없이 차례대로 보이게 함.
#   python3 tools/parallel/pivot_th.py [--band 300] [--base .32]
import json, re, os, sys, argparse, numpy as np
REPO = os.path.normpath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, os.path.dirname(__file__))
ap = argparse.ArgumentParser(); ap.add_argument('--band', type=int, default=200); ap.add_argument('--base', type=float, default=.32)
ap.add_argument('--book', default='DL-0048')   # DL-0055『마하시 사야도의 12연기』도 (2026-12-06 — 원서 글은 my_dl0055.py, 두 권)
ap.add_argument('--title'); ap.add_argument('--by', default='မဟာစည်ဆရာတော်ဘုရားကြီး'); ap.add_argument('--source')
A = ap.parse_args(); BK_ = A.book
DEF = {'DL-0048': ('ဓမ္မစကြာ တရားတော်', 'ဓမ္မစကြာ တရားတော် (ဗုဒ္ဓသာသနာ့နုဂ္ဂဟအဖွဲ့ချုပ် 초판 2008, 스캔본 PDF 512쪽 — 쪽 그림을 보며 옮겨 적음)'),
       'DL-0055': ('ပဋိစ္စသမုပ္ပါဒ် တရားတော်ကြီး', 'ပဋိစ္စသမုပ္ပါဒ် တရားတော်ကြီး 1권 ပထမတွဲ(2011 판, 스캔본 PDF 396쪽)·2권 ဒုတိယတွဲ(1995 판 6쇄, 스캔본 PDF 404쪽) — 쪽 그림을 보며 옮겨 적음')}
A.title = A.title or DEF[BK_][0]; A.source = A.source or DEF[BK_][1]
EN = json.load(open(os.path.join(REPO, f'content/parallel/{BK_}.en.json')))
TH = json.load(open(os.path.join(REPO, f'tools/out/parallel/{BK_}.my.paras.json')))
def _isbody(p): return p['_body'] if '_body' in p else 41 <= int(p['pdf']) <= 498
EO = EN['orig']
# ---------- 영어 단위: 한국어 짝에 쓰인 영어 글자 자리 + 그 사이 남은 글 ----------
used = {}
for g in EN['groups']:
    if g.get('toc'): continue
    for s in g['s']:
        for i, a, b in s['or']: used.setdefault(i, []).append((a, b))
EU = []   # (문단, 시작, 끝)
SKIPK = ('toc', 'fn', 'pq', 'sep', 'gl', 'cite')
for i, o in enumerate(EO):
    if o['k'] in SKIPK: continue
    rs = sorted(set(used.get(i, []))); pos = 0
    for a, b in rs:
        if a > pos and re.search(r'[A-Za-z]{3}', o['t'][pos:a]): EU.append((i, pos, a))
        if b > pos: EU.append((i, max(a, pos), b)); pos = max(pos, b)
    if pos < len(o['t']) and re.search(r'[A-Za-z]{3}', o['t'][pos:]): EU.append((i, pos, len(o['t'])))
EU.sort()
# 영어판 본문 끝('May BE 2514' 날짜 줄) 뒤의 용어 풀이·부록은 태국어판에 없으므로 짝짓지 않음

# ---------- 태국어 문장 ----------
MYEND = re.compile(r'(တယ်|ဘူး|ပဲ|ပေါ့|လဲ|တုန်း|နော်|လေ|တာ|မယ်|သလား|ကော|ရော|ရဲ့|တဲ့|ပါ|သည်)၊$')
def th_sents(t):   # 미얀마어 문장: '။' 뒤, 줄 바꿈(게송 줄), 말끝 뒤 '၊' (법문을 받아 적은 글)
    out = []; a = 0
    for m in re.finditer(r'(?<=[။?!])[”’"\')\]]*\s+|\n|(?<=၊)\s+', t):
        if t[m.start() - 1:m.start()] == '၊' and not MYEND.search(t[a:m.start()]): continue
        if t[m.start()] == '\n' and not re.search(r'[။၊?!”’)]\s*$', t[:m.start()]) and not re.match(r'\s*\(', t[m.end():]): continue   # 게송 한 항목이 두 줄로 인쇄된 곳('…နှလုံးသွင်းတာက⏎သင်္ခါရ…။')은 이어 한 문장으로 (2026-12-05)
        b = m.start() if t[m.start()] == '\n' else m.end()
        if t[a:b].strip(): out.append([a, a + len(t[a:b].rstrip())])
        a = m.end()
    if t[a:].strip(): out.append([a, len(t.rstrip())])
    m2 = []
    for x, y in out:
        if m2 and (len(t[m2[-1][0]:m2[-1][1]]) < 12 or len(t[x:y].strip()) < 12): m2[-1][1] = y   # 'ဤသို့'·'…နက္ခန္ဓာ။' 같은 짧은 조각은 앞 문장에 (2026-12-05 짝 검수)
        else: m2.append([x, y])
    return m2 or [[0, len(t.rstrip())]]
TU = []
for i, p in enumerate(TH):
    if p['k'] in ('toc', 'fn', 'pq', 'sep') or not _isbody(p): continue   # 본문(PDF 41~498쪽)만 — 머리말·차례(PDF 9~40)와 빠알리 경문 부록(499~510)은 영어 짝이 없음
    for a, b in th_sents(p['t']): TU.append((i, a, b))
print('영어 단위', len(EU), '태국어 문장', len(TU))
# ---------- 뜻 벡터 ----------
cache = os.path.join(REPO, f'tools/out/parallel/{BK_}.pivot.emb.pkl')   # 문장 글 → 뜻 벡터 (글자를 고친 문장만 다시 계산)
import pickle
et = [EO[i]['t'][a:b] for i, a, b in EU]; tt = [TH[i]['t'][a:b] for i, a, b in TU]
C = pickle.load(open(cache, 'rb')) if os.path.exists(cache) else {}
need = [x for x in dict.fromkeys(et + tt) if x not in C]
if need:
    model = SentenceTransformer('sentence-transformers/LaBSE') if 'SentenceTransformer' in globals() else None
    from sentence_transformers import SentenceTransformer as _ST
    model = _ST('sentence-transformers/LaBSE')
    for x, v in zip(need, model.encode(need, batch_size=64, normalize_embeddings=True, show_progress_bar=False)): C[x] = v
    pickle.dump(C, open(cache, 'wb'))
EE = np.array([C[x] for x in et]); TE = np.array([C[x] for x in tt])
print('새로 계산한 문장', len(need), flush=True)
N, M = len(EU), len(TU)
# 번호 항목 짝 — 영어 'N. …' ↔ 미얀마어 '(N) …' 이 같은 짝에 들게 (운영자 요청 2026-12-05: (၇)↔7. Sorrow, (၉)↔9. Association …)
MYD = str.maketrans('၀၁၂၃၄၅၆၇၈၉', '0123456789')
def _en_no(t):   # 영어 단위 첫머리나 '…: 1) …' 처럼 단위 안 첫 번호
    m = re.match(r'\s*(\d{1,2})[.)]\s+[A-Z(“"]', t) or re.search(r'(?:^|[:.]\s)(\d{1,2})\)\s+[A-Z(“"]', t); return int(m.group(1)) if m else 0
def _my_no(t):
    m = re.match(r'\s*\(([၀-၉]{1,2})\)\s', t); return int(m.group(1).translate(MYD)) if m else 0
ENUM = np.array([_en_no(x) for x in et]); TNUM = np.array([_my_no(x) for x in tt])
# 게송·인용 줄('| ' 줄 — 미얀마어 기억용 게송 ဆောင်ပုဒ်·빠알리 인용)인 미얀마어 문장
TPV = np.array([TH[i]['k'] == 'pv' for i, a, b in TU])
TNUM[TPV] = 0   # 게송의 (၁)(၂)… 는 게송 번호라 본문 항목 번호와 견주지 않음
# ---------- 대강의 길: 영어 단위 64개씩 · 태국어 문장 묶음 평균으로 ----------
S = EE @ TE.T
# 띠의 가운데 선: 영어 20단위·태국어 30문장씩 묶은 평균 벡터로 먼저 순서 있는 큰 길(DTW)을 찾음
BE, BT = 20, 30
def blocks(X, n):
    k = (len(X) + n - 1) // n; Y = np.array([X[q * n:(q + 1) * n].mean(0) for q in range(k)]); return Y / np.linalg.norm(Y, axis=1, keepdims=True)
Eb, Tb = blocks(EE, BE), blocks(TE, BT); Sb = Eb @ Tb.T
nb, mb = Sb.shape; D2 = np.full((nb + 1, mb + 1), -1e9); D2[0, :] = 0; D2[:, 0] = 0; P2 = np.zeros((nb + 1, mb + 1), int)
for x in range(1, nb + 1):
    for y in range(1, mb + 1):
        c = [D2[x - 1, y - 1] + Sb[x - 1, y - 1], D2[x - 1, y] + Sb[x - 1, y - 1] - .05, D2[x, y - 1] - .02]
        k = int(np.argmax(c)); D2[x, y] = c[k]; P2[x, y] = k
x, y = nb, int(np.argmax(D2[nb])); bmap = {}
while x > 0 and y > 0:
    bmap.setdefault(x - 1, []).append(y - 1)
    k = P2[x, y]
    if k == 0: x, y = x - 1, y - 1
    elif k == 1: x -= 1
    else: y -= 1
ctr = np.zeros(N)
for i in range(N):
    q = i // BE; ys = bmap.get(q) or bmap.get(min(bmap, key=lambda z: abs(z - q)))
    ctr[i] = (np.mean(ys) + .5) * BT
ctr = np.maximum.accumulate(ctr)
# ---------- 순서 지키는 짝짓기 (띠 안에서) ----------
MOVES = [(1, 1), (1, 2), (2, 1), (1, 3), (3, 1), (2, 2), (1, 4), (2, 3), (1, 5), (0, 1), (1, 0)]
NEG = -1e9
lo_ = np.clip(ctr - A.band, 0, M).astype(int); hi_ = np.clip(ctr + A.band, 0, M).astype(int)
# 시작이 0, 끝이 M 이 되게 띠를 넓힘
lo_[0] = 0; hi_[-1] = M
PE = np.vstack([np.zeros((1, EE.shape[1])), np.cumsum(EE, 0)]); PT = np.vstack([np.zeros((1, TE.shape[1])), np.cumsum(TE, 0)])
def sim(i0, i1, j0, j1):
    if i1 - i0 == 1 and j1 - j0 == 1: return float(S[i0, j0])
    e = PE[i1] - PE[i0]; t = PT[j1] - PT[j0]
    return float(e @ t / (np.linalg.norm(e) * np.linalg.norm(t) + 1e-9))
# 줄마다 띠 [LO[i], HI[i]) 안에서 점수 배열 — (0,1) 태국어 건너뛰기는 줄 안에서 왼쪽→오른쪽으로 이어 받음
LO = np.zeros(N + 1, int); HI = np.zeros(N + 1, int)
for i in range(N + 1):
    c = ctr[min(i, N - 1)]
    LO[i] = max(0, int(c) - A.band); HI[i] = min(M, int(c) + A.band) + 1
LO[0] = 0; HI[N] = M + 1
for i in range(1, N + 1): LO[i] = min(LO[i], HI[i - 1] - 1); HI[i] = max(HI[i], LO[i] + 1)   # 띠가 끊기지 않게
for i in range(N - 1, -1, -1): HI[i] = max(HI[i], min(LO[i + 1] + 1, M + 1))
# 제목은 제목끼리: 영어 제목(소제목이 많음)이 태국어 본문 문장과 짝지어지지 않게
EH = np.concatenate([[0], np.cumsum([EO[i]['k'] == 'h' for i, a, b in EU])]); THh = np.concatenate([[0], np.cumsum([TH[i]['k'] == 'h' for i, a, b in TU])])
SC = [None] * (N + 1); BK = [None] * (N + 1)
for i in range(N + 1): SC[i] = np.full(HI[i] - LO[i], NEG); BK[i] = np.zeros((HI[i] - LO[i], 2), int)
SC[0][0] = 0.0
SKIP = -0.02
for i in range(N + 1):
    lo, hi = LO[i], HI[i]; sc = SC[i]; bk = BK[i]
    for k in range(1, hi - lo):   # (0,1) 태국어 문장 건너뛰기
        if sc[k - 1] + SKIP > sc[k]: sc[k] = sc[k - 1] + SKIP; bk[k] = (i, lo + k - 1)
    if i == N: break
    js = np.arange(lo, hi)
    ok = sc > NEG / 2
    if not ok.any(): continue
    js = js[ok]; v = sc[ok]
    for di, dj in MOVES:
        if di == 0: continue
        ni = i + di
        if ni > N: continue
        nj = js + dj; m_ = (nj >= LO[ni]) & (nj < HI[ni]) & (nj <= M)
        if not m_.any(): continue
        j0 = js[m_]; j1 = nj[m_]
        if dj == 0: g = np.full(len(j0), SKIP)
        else:
            e = PE[ni] - PE[i]; t = PT[j1] - PT[j0]
            sim_ = (t @ e) / (np.linalg.norm(t, axis=1) * np.linalg.norm(e) + 1e-9)
            g = (sim_ - A.base) * (di + dj) / 2 - .5 * ((EH[ni] - EH[i] > 0) != (THh[j1] - THh[j0] > 0))
            en_ = [ENUM[e] for e in range(i, ni) if ENUM[e]]
            if en_:   # 번호 항목: 같은 번호가 이 짝 안에 있으면 더하고, 번호가 엇갈리면 뺌
                tn = np.stack([TNUM[np.minimum(j0 + q, M - 1)] * (q < dj) for q in range(max(dj, 1))], 1)
                hasn = (tn > 0).sum(1); mt = sum((tn == n).any(1).astype(float) for n in en_)
                g = g + np.where(hasn > 0, .3 * mt - .2 * ((len(en_) - mt) + (hasn - mt)), 0)
        nv = v[m_] + g; tgt = j1 - LO[ni]
        # 같은 칸에 여러 후보가 오면 가장 큰 것
        order = np.argsort(nv); tgt_o = tgt[order]; nv_o = nv[order]; src_o = j0[order]
        better = nv_o > SC[ni][tgt_o]
        SC[ni][tgt_o[better]] = nv_o[better]; BK[ni][tgt_o[better]] = np.stack([np.full(better.sum(), i), src_o[better]], 1)
    if i % 1000 == 0: print('짝짓기', i, '/', N, flush=True)
# 끝: 마지막 영어 단위 줄에서 가장 좋은 칸 (그 뒤 태국어 — 부록 등 — 은 짝 없음)
i = N; k = int(np.argmax(SC[N])); j = LO[N] + k
pairs = []
while i > 0 or j > 0:
    pi, pj = BK[i][j - LO[i]]
    if (pi, pj) == (0, 0) and (i, j) != (0, 0) and not (i > 0 and SC[i][j - LO[i]] > NEG / 2): break
    if i > pi and j > pj: pairs.append((list(range(pi, i)), list(range(pj, j))))
    if (pi, pj) == (i, j): break
    i, j = int(pi), int(pj)
pairs.reverse()
# 짝 하나에 영어 여럿 · 미얀마어 여럿이 묶이면(2:2 등) 영어 단위마다 미얀마어 문장을 차례대로 나눔 — 전에는 모두 첫 영어 단위(첫 한국어 줄)로 가서 (၆)(၇) 이 6. 줄에 함께 붙었음 (2026-12-05)
def _split(es, ts):
    if len(es) < 2 or len(ts) < 2: return [(es, ts)]
    ne, nt = len(es), len(ts)
    def sc(e, tl):
        if not tl: return -.15
        v = float(np.mean([S[e, t] for t in tl if not TPV[t]] or [.3])) - A.base
        n = ENUM[e]; nums = [TNUM[t] for t in tl if TNUM[t]]
        if n and nums: v += .3 if n in nums else -.3
        return v * len(tl) ** .5
    best = {}   # (영어 k개, 미얀마어 x개 사용) → (점수, 경계들)
    best[(0, 0)] = (0.0, [])
    for k in range(ne):
        for x in range(nt + 1):
            if (k, x) not in best: continue
            v0, cut = best[(k, x)]
            for y in range(x, nt + 1):
                if k == ne - 1 and y != nt: continue
                v = v0 + sc(es[k], ts[x:y])
                if (k + 1, y) not in best or v > best[(k + 1, y)][0]: best[(k + 1, y)] = (v, cut + [y])
    cut = best[(ne, nt)][1]; out = []; x = 0
    for e, y in zip(es, cut): out.append(([e], ts[x:y])); x = y
    return out
pairs = [q for es, ts in pairs for q in _split(es, ts)]
e2t = {}
for es, ts in pairs:
    for e in es: e2t[e] = ts
print('영어↔미얀마어 짝', len(pairs), '태국어 짝이 있는 영어 단위', len(e2t), '/', N)
# ---------- 한국어 짝으로 옮기기 ----------
eidx = {}
for k, (i, a, b) in enumerate(EU): eidx.setdefault(i, []).append((a, b, k))
def units_of(i, a, b): return [k for (x, y, k) in eidx.get(i, []) if x < b and a < y]
# 태국어 원서 글을 묶음마다의 조각으로 (같은 태국어 문단이 여러 묶음에 나뉘어도 겹쳐 보이지 않게)
tused = set(); orig = []; groups = []; tk2o = {}
def piece(ts):
    # 태국어 문장 번호들 → 같은 문단끼리 이은 조각 [(orig 번호, 시작, 끝)]
    out = []; cur = None
    for t in sorted(ts):
        i, a, b = TU[t]
        if cur and cur[0] == i and cur[2] <= a and not re.search(r'\S', TH[i]['t'][cur[2]:a].replace(' ', '')):
            cur[2] = b
        else:
            cur = [i, a, b]; out.append(cur)
    res = []
    for i, a, b in out:
        p = TH[i]; orig.append({'pg': p['pg'], 'pdf': p['pdf'], 'k': p['k'], 't': p['t'][a:b]}); res.append(len(orig) - 1)
    return res
PST = {}   # 원서 조각 → (태국어 문단, 시작, 끝)
for g in EN['groups']:
    if g.get('toc'): continue
    rows = []
    for s in g['s']:
        ts = sorted({t for (i, a, b) in s['or'] for u in units_of(i, a, b) for t in e2t.get(u, [])} - tused)
        tused.update(ts); rows.append((s, ts))
    allt = sorted(t for _, ts in rows for t in ts)
    if not allt: continue
    # 묶음 안 태국어 문장을 같은 문단끼리 이어 하나의 조각으로 (문장마다 따로 문단이 되지 않게)
    pcs = []; cur = None
    for t in allt:
        i, a, b = TU[t]
        if cur and cur[0] == i and cur[2] <= a and not TH[i]['t'][cur[2]:a].strip(): cur[2] = b; cur[3].append(t)   # 이어진 문장만 한 조각으로 (사이에 다른 묶음 문장이 있으면 글이 두 번 나왔음 — 2026-11-30 고침)
        else: cur = [i, a, b, [t]]; pcs.append(cur)
    t2 = {}
    ng = {'ko': g['ko'], 'or': [], 's': []}
    for i, a, b, tl in pcs:
        p = TH[i]; orig.append({'pg': p['pg'], 'pdf': p['pdf'], 'k': p['k'], 't': p['t'][a:b]}); o = len(orig) - 1; ng['or'].append(o); PST[o] = (i, a, b)
        for t in tl: t2[t] = (o, TU[t][1] - a, TU[t][2] - a)
    for s, ts in rows:
        if not s['ko'] and not ts: continue
        # 게송·인용 줄(pv)이 본문 문장과 한 줄에 섞이면 따로 원서만 있는 줄로 — 본문 문장 앞이면 앞에, 뒤면 뒤에 (2026-12-05)
        pv = [t for t in ts if TPV[t]]; pr = [t for t in ts if not TPV[t]]
        if pv and pr:
            pre = [t for t in pv if t < pr[0]]; post = [t for t in pv if t > pr[0]]
            for t in pre: ng['s'].append({'ko': [], 'or': [list(t2[t])], '_t': t})
            ts = pr
        else: post = []
        sc = float(np.mean([S[u, t] for (i, a, b) in s['or'] for u in units_of(i, a, b) for t in ts])) if ts else None
        e = {'ko': s['ko'], 'or': [list(t2[t]) for t in ts], '_t': max(ts) if ts else -1}
        if sc is not None: e['sc'] = round(sc, 3)
        ng['s'].append(e)
        for t in post: ng['s'].append({'ko': [], 'or': [list(t2[t])], '_t': t})
    if g.get('note'): ng['note'] = f"원서와 순서가 다릅니다 — 원서 {TH[TU[allt[0]][0]]['pg']}쪽(PDF {TH[TU[allt[0]][0]]['pdf']}쪽)에 있는 글입니다."   # 영어 짝에서 차례를 옮긴 묶음만
    groups.append(ng)
# 짝 없는 태국어 문장: 바로 앞 태국어 문장이 들어간 묶음 끝에 원서만 있는 줄로
assigned = {}; used2 = set(); gts = []
for g in EN['groups']:
    if g.get('toc'): continue
    ts_all = []
    for s in g['s']:
        ts = sorted({t for (i, a, b) in s['or'] for u in units_of(i, a, b) for t in e2t.get(u, [])} - used2)
        used2.update(ts); ts_all += ts
    if ts_all: gts.append(ts_all)
for gi, ts in enumerate(gts):
    for t in ts: assigned[t] = gi
orphans = [t for t in range(M) if t not in assigned]
def ins(g, e):   # 태국어 차례대로 — 바로 앞 태국어 문장이 든 줄 다음에
    k = max([q for q, x in enumerate(g['s']) if x.get('_t', -1) < e['_t'] and x.get('_t', -1) >= 0] or [len(g['s']) - 1])
    g['s'].insert(k + 1, e)
lastg = 0; nadd = 0; tmin, tmax = min(assigned), max(assigned); nout = 0
for t in range(M):
    if t in assigned: lastg = assigned[t]; continue
    if t < tmin or t > tmax: nout += 1; continue   # 첫 짝 앞(คำนำ 등)·마지막 짝 뒤(부록 17~19)의 태국어는 한국어판·영어판에 없어 넣지 않음
    i, a, b = TU[t]; g = groups[lastg]; p = TH[i]; nadd += 1
    lo_ = g['or'][-1]; pi_, pa, pb = PST[lo_]
    if pi_ == i and pb <= a and not p['t'][pb:a].strip():   # 앞 조각에 바로 이어지는 문장이면 그 조각을 늘림
        orig[lo_]['t'] = p['t'][pa:b]; PST[lo_] = (i, pa, b); ins(g, {'ko': [], 'or': [[lo_, a - pa, b - pa]], '_t': t}); continue
    orig.append({'pg': p['pg'], 'pdf': p['pdf'], 'k': p['k'], 't': p['t'][a:b]}); o = len(orig) - 1; PST[o] = (i, a, b)
    g['or'].append(o); ins(g, {'ko': [], 'or': [[o, 0, b - a]], '_t': t})
for g in groups:
    for x in g['s']: x.pop('_t', None)
print('묶음', len(groups), '원서 조각', len(orig), '짝 없는 태국어 문장', nadd, '앞뒤라 뺀 태국어 문장', nout)

# ---------- 한국어판 '초전법륜경 원문'(17~25쪽) ↔ 원서 부록 빠알리 경문(PDF 499~510) — 손으로 정한 문단 짝 (2026-12-05) ----------
# 영어판에는 이 부분이 없어 영어를 다리로 쓸 수 없음. 빠알리 경문과 한국어 번역을 문단마다 맞춤.
#   한국어 열쇠(쪽 순번:문단) 여럿 = 원서 부록 문단 첫머리 여럿 ('첫머리<글' 은 그 문단에서 '글' 앞까지, '첫머리>글' 은 '글'부터 끝까지)
HAND = '' if BK_ != 'DL-0048' else """6:0+6:1+6:2 = ဓမ္မစက္ကပ္ပဝတ္တနခေါ်+ဓမ္မစကြာသုတ်ပါဠိတော်
6:3 = ဧဝံ မေ သုတံ<တတြ ခေါ
6:4 = ဧဝံ မေ သုတံ>တတြ ခေါ
6:5 = ဒွေ, မေ ဘိက္ခဝေ<ကတမေ
6:6 = ဒွေ, မေ ဘိက္ခဝေ>ကတမေ
6:7 = ယော စာယံ ကာမေသု+ယော စာယံ အတ္တကိလမထာ
6:8 = ဧတေ ခေါ ဘိက္ခဝေ ဥဘော
7:0 = ကတမာ စ သာ ဘိက္ခဝေ
7:1 = အယမေဝ အရိယော အဋ္ဌင်္ဂိကော မဂ္ဂေါ။ သေယျထိဒံ
7:2 = အယံ ခေါ သာ ဘိက္ခဝေ
7:3 = ဣဒံ ခေါ ပန ဘိက္ခဝေ ဒုက္ခံ အရိယသစ္စံ
7:4 = ဇာတိပိ ဒုက္ခာ+မရဏမ္ပိ ဒုက္ခံ
8:0 = ဣဒံ ခေါ ပန ဘိက္ခဝေ ဒုက္ခသမုဒယံ
8:1 = ယာ, ယံ တဏှာ
8:2+8:3 = ဣဒံ ခေါ ပန ဘိက္ခဝေ ဒုက္ခနိရောဓံ
8:4+8:5 = ဣဒံ ခေါ ပန ဘိက္ခဝေ ဒုက္ခနိရောဓဂါမိနီ
8:6 = “ဣဒံ ဒုက္ခံ အရိယသစ္စ”န္တိ
9:0 = “တံ ခေါ ပနိဒံ ဒုက္ခံ အရိယသစ္စံ ပရိညေယျ
9:1 = “တံ ခေါ ပနိဒံ ဒုက္ခံ အရိယသစ္စံ ပရိညာတ
9:2 = “ဣဒံ ဒုက္ခသမုဒယံ
9:3 = “တံ ခေါ ပနိဒံ ဒုက္ခသမုဒယံ[^463.◆] အရိယသစ္စံ ပဟာတဗ္ဗ
9:4 = “တံ ခေါ ပနိဒံ ဒုက္ခသမုဒယံ[^463.◆] အရိယသစ္စံ ပဟီန
10:0 = “ဣဒံ ဒုက္ခနိရောဓံ
10:1 = “တံ ခေါ ပနိဒံ ဒုက္ခနိရောဓံ[^464.*] အရိယသစ္စံ သစ္ဆိကာတဗ္ဗ
10:2 = “တံ ခေါ ပနိဒံ ဒုက္ခနိရောဓံ[^464.*] အရိယသစ္စံ သစ္ဆိကတ
10:3 = “ဣဒံ ဒုက္ခနိရောဓဂါမိနီ
10:4 = “တံ ခေါ ပနိဒံ ဒုက္ခနိရောဓဂါမိနီ ပဋိပဒါ အရိယသစ္စံ ဘာဝေတဗ္ဗ
11:0 = “တံ ခေါ ပနိဒံ ဒုက္ခနိရောဓဂါမိနီ ပဋိပဒါ အရိယသစ္စံ ဘာဝိတ
11:1 = ယာဝကီဝဉ္စ+နေဝ တာဝါဟံ
11:2 = ယတော စ ခေါ မေ+အထာဟံ ဘိက္ခဝေ
11:3 = ဉာဏဉ္စ ပန မေ
12:0 = ဣဒမဝေါစ ဘဂဝါ
12:1 = ဣမသ္မိံ စ ပန
12:2+12:3 = ပဝတ္တိတေ စ ပန
12:4+12:5 = ဘုမ္မာနံ ဒေဝါနံ
12:6+13:0 = စာတုမဟာရာဇိကာနံ
13:1 = ဣတိဟ တေန+အယဉ္စ ဒသသဟဿီ
13:2 = အထ ခေါ ဘဂဝါ ဣမံ
13:3+13:4 = အထ ခေါ အာယသ္မာ အညာသိကောဏ္ဍညော
13:5 = “လဘေယျာဟံ
14:0+14:1 = “ဧဟိ ဘိက္ခူ”တိ"""
import importlib.util as _iu
_sp = _iu.spec_from_file_location('toc', os.path.join(os.path.dirname(__file__), 'toc.py')); _tm = _iu.module_from_spec(_sp); _sp.loader.exec_module(_tm)
_KT = json.load(open(os.path.join(REPO, f'content/texts/{BK_}.json')))['body']
KOT = {f'{n}:{k}': p for n, pg in enumerate(_tm._pages(_KT), 1) for k, p in enumerate(_tm._paras(pg))}
APX = [i for i, p in enumerate(TH) if BK_ == 'DL-0048' and int(p['pdf']) >= 499 and p['k'] != 'fn']
def _norm(x): return re.sub(r'\s', '', x)
hand = []; hused = set()
for line in (HAND.strip().split('\n') if HAND else []):
    kk, _, rr = line.partition(' = ')
    ks = kk.split('+'); parts = []
    for r in rr.split('+'):
        m = re.match(r'(.*?)([<>])(.*)$', r); r0 = m.group(1) if m else r
        i = next(i for i in APX if _norm(TH[i]['t']).startswith(_norm(r0)) and (i not in hused or m))
        t_ = TH[i]['t']
        if m:
            c = t_.index(m.group(3)); a, b = (0, len(t_[:c].rstrip())) if m.group(2) == '<' else (c, len(t_))
        else: a, b = 0, len(t_)
        if b >= len(TH[i]['t'].rstrip()): hused.add(i)
        parts.append((i, a, b))
    for k in ks: assert k in KOT, k
    hand.append((ks, parts))
hg = []; last_i = APX[0] - 1 if APX else 0
for ks, parts in hand:
    g = {'ko': ks, 'or': [], 'ka': re.sub(r'^(## |:: )', '', KOT[ks[0]])[:24], 'pin': 1, 's': []}
    for i, a, b in parts:
        # 앞 짝과 이 문단 사이의 원서 제목(괄호 속 소제목)은 원서만 있는 줄로
        for j in range(last_i + 1, i):
            if j in APX and TH[j]['k'] == 'h' and j not in hused:
                p = TH[j]; orig.append({'pg': p['pg'], 'pdf': p['pdf'], 'k': 'h', 't': p['t']}); g['or'].append(len(orig) - 1); g['s'].append({'ko': [], 'or': [[len(orig) - 1, 0, len(p['t'])]]}); hused.add(j)
        last_i = max(last_i, i)
        p = TH[i]; orig.append({'pg': p['pg'], 'pdf': p['pdf'], 'k': p['k'], 't': p['t'][a:b]}); g['or'].append(len(orig) - 1)
    g['s'].append({'ko': [[k, 0, len(KOT[k])] for k in ks], 'or': [[o, 0, len(orig[o]['t'])] for o in g['or'] if orig[o]['k'] != 'h' or len(g['or']) == len(parts)]})
    hg.append(g)
# 남은 부록 글(구족계를 받음·경 끝맺음)은 마지막 묶음 끝에 원서만 있는 줄로
for j in APX:
    if j > last_i and TH[j]['k'] in ('p', 'h', 'pv'):
        p = TH[j]; orig.append({'pg': p['pg'], 'pdf': p['pdf'], 'k': p['k'], 't': p['t']}); hg[-1]['or'].append(len(orig) - 1); hg[-1]['s'].append({'ko': [], 'or': [[len(orig) - 1, 0, len(p['t'])]]})
groups = hg + groups
print('원문 부록 묶음', len(hg))
# 원서 각주: 원서 조각에 든 각주 표시 [^쪽.◆] 의 풀이를 원서 글 끝에 (누르면 원서 각주 창) — 2026-12-05
_refs = {m for o in orig for m in re.findall(r'\[\^([^\]]+)\](?!:)', o['t'])}
for p in TH:
    m = re.match(r'\[\^([^\]]+)\]:', p['t']) if p['k'] == 'fn' else None
    if m and m.group(1) in _refs: orig.append({'pg': p['pg'], 'pdf': p['pdf'], 'k': 'fn', 't': p['t']})
# 원서 차례 항목(차례 줄 대조는 toc.py DL-0048 my 가 이것으로 만듦)
for p in TH:
    if p['k'] == 'toc': orig.append({'pg': p['pg'], 'pdf': p['pdf'], 'k': 'toc', 't': p['t']})
# 원서 조각 번호를 원서 글 차례대로 다시 매김 — 짝 없는 문장 조각이 뒤에 붙어 번호가 글 차례와 어긋나면 repair.py cut 이 원서 글을 엉뚱한 차례로 나눔 (2026-12-06 DL-0055)
if BK_ == 'DL-0055':
    _k = lambda o: (0, PST[o][0], PST[o][1]) if o in PST else (1, o, 0)
    _ord = sorted(range(len(orig)), key=_k); _new = {o: n for n, o in enumerate(_ord)}
    orig = [orig[o] for o in _ord]
    for g in groups:
        g['or'] = sorted(_new[o] for o in g['or'])
        for s in g['s']: s['or'] = [[_new[o], a, b] for o, a, b in s['or']]
res = {'book': BK_, 'lang': 'my', 'title': A.title, 'by': A.by, 'source': A.source, 'orig': orig, 'groups': groups}
json.dump(res, open(os.path.join(REPO, f'content/parallel/{BK_}.my.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
# 확인 목록
rep = os.path.join(REPO, f'tools/out/parallel/{BK_}.my.pivot.tsv')
with open(rep, 'w') as f:
    for es, ts in pairs:
        if not ts: f.write('\t'.join(['-', ' '.join(EO[EU[e][0]]['t'][EU[e][1]:EU[e][2]] for e in es), '']) + '\n'); continue
        f.write('\t'.join([str(round(sim(es[0], es[-1] + 1, ts[0], ts[-1] + 1), 3)), ' '.join(EO[EU[e][0]]['t'][EU[e][1]:EU[e][2]] for e in es), ' '.join(TH[TU[t][0]]['t'][TU[t][1]:TU[t][2]] for t in ts)]) + '\n')
print('영어↔태국어 짝 목록 →', rep)
