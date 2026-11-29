#!/usr/bin/env python3
"""『붓다의 깨달음』(DL-0022, 맛지마 니까야 선집 26경) ↔ VRI 6차 결집본 맛지마 니까야 빠알리 원문 짝짓기.
원서: github.com/VipassanaTech/tipitaka-xml romn/s0201m·s0202m·s0203m.mul.xml (UTF-16)
다리: SuttaCentral bilara-data root/pli/ms/sutta/mn/mnN_root-pli-ms.json — 단락 번호(mn2:3.1 의 3)가
      한국어판(보디 스님 영역)의 단락 번호 **N** 과 같으므로, VRI 글을 이 분절 글과 낱말로 맞대어 단락·문장 자리를 얻음.
  python3 tools/parallel/pi_dl0022.py <VRI·SC 파일 폴더>
원서 글자는 VRI XML 그대로 — 태그만 빼고 <note> 판본 주석은 [ ], <pb> 는 뺌, VRI 문단 번호 'N. ' 는 남김.
원서 쪽 pg = PTS 판 'M I 12'. 짝: 한국어 단락(**N**·**N~M**) ↔ 같은 번호의 빠알리 단락(SC 범위 단락 22-26 이면 묶음을 합침),
문장 짝은 단락 안에서 한국어 문장 ↔ SC 분절(빠알리 문장)을, 분절마다의 Sujato 영역(<폴더>/en/mnN.json, bilara translation/en/sujato)과 LaBSE 로 견주어 순서대로."""
import json, re, os, sys, unicodedata, datetime, difflib, math
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ID = 'DL-0022'
SRC = sys.argv[1]
MNS = [2, 4, 7, 8, 9, 10, 19, 20, 21, 26, 27, 29, 36, 38, 39, 41, 61, 63, 95, 105, 112, 118, 135, 148, 149, 152]
VOL = {'1': 'I', '2': 'II', '3': 'III'}

def rd(p):
    b = open(p, 'rb').read()
    return (b.decode('utf-16') if b[:2] in (b'\xff\xfe', b'\xfe\xff') else b.decode('utf-8')).replace('\r\n', '\n')
def clean(s):
    s = re.sub(r'<note>(.*?)</note>', r'[\1]', s)
    s = re.sub(r'<pb [^>]*/>', '', s)
    s = re.sub(r'<hi rend="dot">\.</hi>', '. ', s)
    s = re.sub(r'<[^>]+>', '', s)
    return re.sub(r' {2,}', ' ', s).strip()
def norm_w(w):
    w = w.lower().replace('ṅ', 'ṁ').replace('ṃ', 'ṁ').replace('ṁ', 'm')
    w = unicodedata.normalize('NFD', w)
    return re.sub(r'[^a-z]', '', re.sub(r'[̀-ͯ]', '', w))

# ---- VRI: 경마다 문단
O = []; SUT = {}      # mn → (원서 문단 시작, 끝)
pts = ''
GN = 0   # 경 번호는 품마다 1부터 다시 세므로 차례대로 셈
for f in ('s0201m', 's0202m', 's0203m'):
    x = rd(os.path.join(SRC, f + '.xml'))
    cur = None; gat = None
    for m in re.finditer(r'<(p|head|trailer) rend="([a-z0-9]+)"(?: n="\d+")?>(.*?)</\1>', x, flags=re.S):
        tag, rend, body = m.groups()
        pbs = re.findall(r'<pb ed="P" n="(\d)\.(\d+)"', body)
        first_pts = f'M {VOL[pbs[0][0]]} {int(pbs[0][1])}' if pbs and body.lstrip().startswith('<pb') else None
        if rend == 'subhead' and re.match(r'\d+\. ', clean(body)):
            GN += 1; n = GN
            if cur is not None: SUT[cur] = (SUT[cur][0], len(O))
            cur = n if n in MNS else None; gat = None
            if cur is not None:
                SUT[cur] = (len(O), None)
                O.append({'pg': pts, 'k': 'h', 't': clean(body), 'mn': n})
        elif rend == 'chapter':
            if cur is not None: SUT[cur] = (SUT[cur][0], len(O))
            cur = None
        elif cur is not None:
            t = clean(body)
            if not t: continue
            pg = first_pts or pts
            if rend.startswith('gatha'):
                if gat is not None: O[gat]['t'] += '\n' + t
                else: O.append({'pg': pg, 'k': 'p', 't': t, 'mn': cur}); gat = len(O) - 1
                if rend == 'gathalast': gat = None
            else:
                gat = None
                k = 'h' if rend == 'subhead' else 'pq' if rend == 'centre' else 'p'
                O.append({'pg': pg, 'k': k, 't': t, 'mn': cur})
        if pbs: pts = f'M {VOL[pbs[-1][0]]} {int(pbs[-1][1])}'
    if cur is not None: SUT[cur] = (SUT[cur][0], len(O))
assert sorted(SUT) == MNS, sorted(set(MNS) - set(SUT))

# ---- SC 분절 → VRI 글자 자리 (낱말로 맞댐)
def words(t):
    for m in re.finditer(r'\[[^\]]*\]|[^\s\[\]]+', t):
        if m.group(0).startswith('['): continue
        w = norm_w(m.group(0))
        if w: yield w, m.start(), m.end()
SEG = {}   # mn → [(seg id, sec 범위(a,b), [(원서 번호, a, b)…])]
for mn in MNS:
    s0, s1 = SUT[mn]
    vw = []   # (낱말, 원서 번호, 시작, 끝)
    for i in range(s0, s1):
        if O[i]['k'] in ('p', 'h'):
            for w, a, b in words(O[i]['t']): vw.append((w, i, a, b))
    S = json.load(open(os.path.join(SRC, f'mn{mn}.json')))
    sw = []; segs = []
    for k, t in S.items():
        sid = k.split(':')[1]; sec = sid.split('.')[0]
        if sec == '0': continue
        a, _, b = sec.partition('-'); rng = (int(a), int(b or a))
        st = len(sw)
        sw += [w for w, _, _ in words(t)]
        segs.append([k, rng, st, len(sw)])
    sm = difflib.SequenceMatcher(None, [w for w, *_ in vw], sw, autojunk=False)
    s2v = [None] * (len(sw) + 1)
    for a, b, n in sm.get_matching_blocks():
        for d in range(n): s2v[b + d] = a + d
    # 맞지 않은 SC 낱말은 앞 낱말 자리 다음으로
    last = 0
    for j in range(len(sw)):
        if s2v[j] is None: s2v[j] = last
        else: last = s2v[j] + 1
    s2v[len(sw)] = len(vw)
    out = []
    for si, (k, rng, st, en) in enumerate(segs):
        va = s2v[st] if st < len(sw) else len(vw)
        vb = s2v[segs[si + 1][2]] if si + 1 < len(segs) else len(vw)
        if si + 1 == len(segs): vb = len(vw)
        spans = []
        for w, i, a, b in vw[va:vb]:
            if spans and spans[-1][0] == i: spans[-1][2] = b
            else: spans.append([i, a, b])
        out.append((k, rng, spans))
    # 첫 분절 앞 글(경 머리)과 마지막 분절 뒤는 이웃에 붙음
    SEG[mn] = out

# ---- 한국어 본문
T = json.load(open(os.path.join(REPO, 'content/texts', ID + '.json')))
body = T['body'].replace('\r\n', '\n')
pages = []
for m in re.finditer(r'^===\s*(.*?)\s*===\s*$', body, flags=re.M): pages.append([m.group(1), m.end()])
for i, p in enumerate(pages):
    end = pages[i + 1][1] - len(re.search(r'===[^\n]*===\s*$', body[:pages[i + 1][1]]).group(0)) if i + 1 < len(pages) else len(body)
    p.append(body[p[1]:end].strip())
def paras(t): return ['\n'.join(l.strip() for l in s.strip().split('\n')) for s in re.split(r'\n\s*\n', t or '') if s.strip()]
KO = []
for n, (lab, _, txt) in enumerate(pages, 1):
    for s, para in enumerate(paras(txt)):
        KO.append({'key': f'{n}:{s}', 't': para})
KT = {k['key']: k['t'] for k in KO}
# 경 · 단락
ksec = {}   # mn → [[(a,b), [열쇠…]]]
ktitle = {}
mn = None
for k in KO:
    t = k['t']
    m = re.match(r'## \d+ .*?\bMN ?(\d+)\s*$', t)
    if m and int(m.group(1)) in MNS:
        mn = int(m.group(1)); ktitle[mn] = k['key']; ksec[mn] = []; continue
    if mn is None or t.startswith('[^') or t.startswith('%%'): continue
    if re.match(r'## \d+ ', t) and 'MN' in t: mn = None; continue
    m = re.match(r'\*\*(\d+)(?:\s*[~\-–]\s*(\d+))?\*\*', t)
    if m:
        ksec[mn].append([(int(m.group(1)), int(m.group(2) or m.group(1))), [k['key']]])
    elif ksec[mn]:
        ksec[mn][-1][1].append(k['key'])
    elif t.startswith('## ') or t.startswith('::'):
        pass
# 문장 나누기 (한국어)
def ksents(key):
    t = KT[key]; out = []; st = 0
    for m in re.finditer(r'[.?!]["”’]*(?:\[\^[^\]]+\])?\s+|\n', t):
        e = m.end()
        if t[st:e].strip(): out.append([key, st, e if t[e - 1] not in ' \n' else e - 1])
        st = e
    if t[st:].strip(): out.append([key, st, len(t)])
    return [s for s in out if len(re.sub(r'\[\^[^\]]+\]|\*\*\d+(~\d+)?\*\*|\s', '', t[s[1]:s[2]])) > 0]
def klen(s): return len(re.sub(r'\[\^[^\]]+\]|\*\*|\s', '', KT[s[0]][s[1]:s[2]]))
def plen(sp): return sum(b - a for _, a, b in sp)

from sentence_transformers import SentenceTransformer
import numpy as np
MODEL = SentenceTransformer('sentence-transformers/LaBSE')
EN = {}   # SC 분절 열쇠 → Sujato 영역 (한국어 ↔ 빠알리 분절을 잇는 다리)
for mn in MNS:
    EN.update(json.load(open(os.path.join(SRC, 'en', f'mn{mn}.json'))))
def vecs(txts):
    v = MODEL.encode(txts, batch_size=64, normalize_embeddings=True, show_progress_bar=False)
    return np.asarray(v)
def ktext(s): return re.sub(r'\[\^[^\]]+\]|\*\*\d+(~\d+)?\*\*|\*\*|°°|§§|^\+\+ |^>> |^:: ', '', KT[s[0]][s[1]:s[2]]).strip()
def align(ks, ps):
    """한국어 문장 ks ↔ 빠알리 분절 ps — 분절마다 Sujato 영역과 LaBSE 뜻 비교, 순서 지키는 짝짓기"""
    LK = [klen(s) for s in ks]; LP = [plen(p[2]) for p in ps]
    KV = vecs([ktext(s) or '.' for s in ks]); PV = vecs([EN.get(p[0], '').strip() or '.' for p in ps])
    n, m = len(ks), len(ps); INF = -1e18
    D = [[INF] * (m + 1) for _ in range(n + 1)]; P = [[None] * (m + 1) for _ in range(n + 1)]
    D[0][0] = 0
    MOV = [(1, 1), (1, 2), (2, 1), (2, 2), (1, 3), (3, 1), (1, 4), (4, 1), (2, 3), (3, 2), (1, 5), (1, 0), (0, 1)]
    def sim(i, i2, j, j2):
        a = KV[i:i2].sum(0); b = PV[j:j2].sum(0)
        return float(a @ b / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-9))
    for i in range(n + 1):
        for j in range(m + 1):
            if D[i][j] == INF: continue
            for di, dj in MOV:
                if i + di > n or j + dj > m: continue
                if di and dj:
                    g = sim(i, i + di, j, j + dj) - 0.2 - 0.04 * (di + dj - 2)
                    g *= (di + dj)
                else: g = 0
                if D[i][j] + g > D[i + di][j + dj]: D[i + di][j + dj] = D[i][j] + g; P[i + di][j + dj] = (i, j)
    res = []; i, j = n, m
    while (i, j) != (0, 0):
        pi, pj = P[i][j]; res.append((pi, i, pj, j)); i, j = pi, pj
    res = res[::-1]
    # 짝 없는 빠알리 분절은 앞(없으면 뒤) 짝에 붙임 — 빠알리 글이 빠지지 않게
    out = []
    for r in res:
        if (r[0] == r[1] or r[2] == r[3]) and out: out[-1][1] = r[1]; out[-1][3] = r[3]; continue
        out.append(list(r))
    if len(out) > 1 and (out[0][0] == out[0][1] or out[0][2] == out[0][3]): out[1][0] = out[0][0]; out[1][2] = out[0][2]; out = out[1:]
    return [tuple(x) for x in out], LK, LP, sim

groups = []
for mn in MNS:
    segs = SEG[mn]
    # 경 제목
    s0 = SUT[mn][0]
    groups.append({'ko': [ktitle[mn]], 'or': [s0], 's': [{'ko': [[ktitle[mn], 0, len(KT[ktitle[mn]])]], 'or': [[s0, 0, len(O[s0]['t'])]], 'sc': 1}], 'ka': KT[ktitle[mn]][3:]})
    # 단락 묶음: 한국어 단락 범위와 SC 단락 범위가 겹치면 합침
    units = [[a, b, keys] for (a, b), keys in ksec[mn]]
    for k, rng, sp in segs:
        hit = [u for u in units if not (rng[1] < u[0] or rng[0] > u[1])]
        if len(hit) > 1:
            a = min(u[0] for u in hit); b = max(u[1] for u in hit); ks = [x for u in hit for x in u[2]]
            units = [u for u in units if u not in hit] + [[a, b, ks]]
            units.sort(key=lambda u: u[0])
    for a, b, keys in units:
        ps = [p for p in segs if not (p[1][1] < a or p[1][0] > b) and p[2]]
        if not ps: continue
        ks = [s for kk in keys for s in ksents(kk)]
        ors = sorted({i for p in ps for i, _, _ in p[2]})
        g = {'ko': keys, 'or': ors, 'ka': KT[ktitle[mn]][3:], 's': []}
        if ks:
            al, LK, LP, simf = align(ks, ps)
            for i, i2, j, j2 in al:
                kk = []
                for s in ks[i:i2]:
                    if kk and kk[-1][0] == s[0]: kk[-1][2] = s[2]
                    else: kk.append(list(s))
                oo = []
                for p in ps[j:j2]:
                    for x in p[2]:
                        if oo and oo[-1][0] == x[0]: oo[-1][2] = x[2]
                        else: oo.append(list(x))
                if not kk and not oo: continue
                sc = round(simf(i, i2, j, j2), 3) if i2 > i and j2 > j else 0
                g['s'].append({'ko': kk, 'or': oo, 'sc': sc})
        groups.append(g)
# 묶음 차례: 한국어 차례대로
order = {k['key']: n for n, k in enumerate(KO)}
groups.sort(key=lambda g: order[g['ko'][0]])
# 같은 원서 문단이 두 묶음에 들어가면(단락이 VRI 문단 가운데에서 갈림) 그대로 둠 — 문장 짝은 글자 자리로 나뉨
out = {'book': ID, 'lang': 'pi', 'title': 'Majjhimanikāya (Mūlapaṇṇāsa · Majjhimapaṇṇāsa · Uparipaṇṇāsa)', 'by': 'Chaṭṭha Saṅgāyana (VRI)',
       'source': 'Majjhimanikāya, Suttapiṭaka — Chaṭṭha Saṅgāyana Tipiṭaka (Vipassana Research Institute), github.com/VipassanaTech/tipitaka-xml romn/s0201m·s0202m·s0203m.mul.xml',
       'made': datetime.date.today().isoformat(),
       'method': '단락 번호로 짝지음 — 한국어 **N** 단락 ↔ 같은 번호의 빠알리 단락(SuttaCentral 분절 빠알리를 다리로 VRI 글자 자리를 얻음), 문장은 단락 안에서 SuttaCentral 분절의 영역(Bhikkhu Sujato)을 다리로 LaBSE 뜻 비교 + 순서 지키는 짝짓기',
       'note': '원서 쪽(pg)은 PTS 판 쪽(VRI 파일의 쪽 표시 ed="P", M I 12 = 맛지마 니까야 1권 12쪽). 원서 글자는 XML 그대로, 판본 주석은 [ ]. 문장 짝은 대략 맞춘 것',
       'orig': [{k: v for k, v in o.items() if k in ('pg', 'k', 't')} for o in O], 'groups': groups}
json.dump(out, open(os.path.join(REPO, 'content/parallel', ID + '.pi.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
json.dump(O, open(os.path.join(REPO, 'tools/out/parallel', ID + '.pi.paras.json'), 'w'), ensure_ascii=False, indent=0)
# 보고
miss = {mn: sorted({u for u in [x for (a, b), _ in ksec[mn] for x in range(a, b + 1)]} - {x for _, r, _ in SEG[mn] for x in range(r[0], r[1] + 1)}) for mn in MNS}
nk = sum(len(v) for v in ksec.values())
used = {i for g in groups for i in g['or']}
un = [i for i, o in enumerate(O) if o['k'] == 'p' and i not in used]
rep = os.path.join(REPO, 'tools/out/parallel', ID + '.pi.report.txt')
with open(rep, 'w') as f:
    f.write(f'묶음 {len(groups)}, 한국어 단락 {nk}, 원서 문단 {len(O)}, 짝 없는 원서 문단 {len(un)}\n')
    for mn in MNS:
        f.write(f'MN{mn}: 한국어 단락 {len(ksec[mn])}, SC 에 없는 한국어 단락 번호 {miss[mn]}\n')
    lo = [(g['ka'][:20], s) for g in groups for s in g['s'] if s['sc'] < .5]
    f.write(f'\n== 뜻 비슷함 0.5 아래 문장 짝 {len(lo)}\n')
    for ka, s in lo:
        f.write(f"{ka}\t{s['sc']}\t{' / '.join(KT[k][a:b] for k, a, b in s['ko'])[:80]}\t{' / '.join(O[i]['t'][a:b] for i, a, b in s['or'])[:80]}\n")
    f.write('\n== 짝 없는 원서 문단\n'); [f.write(f"{i}\t{O[i]['t'][:100]}\n") for i in un]
print(open(rep).read().split('\n== 길이')[0])
