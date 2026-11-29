#!/usr/bin/env python3
"""『빨리어 예경독송집』(DL-0031) ↔ Daily Chants (3rd Edition) 짝짓기 — pair_dl0032.py 를 옮긴 것.
원서 글은 DL-0032 와 같은 책: tools/out/parallel/DL-0032.en.paras.json (en_dl0032.py 결과)를 그대로 씀.
DL-0031 묶음은 소리 줄(**…**) / 로마자 줄 / 번역 줄이 한 문단이고, 소리와 로마자가 한 줄('**이띠삐 소 바가와-** itipi so bhagavā')인 곳도 있음 —
줄 끝의 한글 없는 로마자 조각을 빠알리로 보고, 문단 안 나머지 한글 줄(굵지 않은 줄)을 번역으로 봄.
python3 tools/parallel/pair_dl0031.py
--- 아래는 DL-0032 설명
두 책 모두 빠알리 원문 줄이 있으므로 뜻 비교(LaBSE)가 아니라 빠알리 글자로 짝지음:
한국어 문단의 로마자 빠알리 줄(부호·대소문자·문장부호 무시)을 원서 빠알리 줄 흐름에서 찾음.
묶음 = 한국어 빠알리 문단 + 뒤 번역 문단 ↔ 그 빠알리가 맞은 원서 문단들(빠알리 줄 + 영어 번역).
문장 짝: 빠알리 줄(소리 줄 포함) ↔ 원서 빠알리 줄, 한국어 번역 ↔ 원서 영어 번역.
python3 tools/parallel/pair_dl0032.py  (먼저 en_dl0032.py)"""
sys_path_dir = None
import json, re, os, sys, unicodedata, datetime, difflib
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import transsplit
ID = 'DL-0031'
T = json.load(open(os.path.join(REPO, 'content/texts', ID + '.json')))
O = json.load(open(os.path.join(REPO, 'tools/out/parallel', 'DL-0032.en.paras.json')))
for o in O:
    if o['k'] == 'h': o['t'] = re.sub(r'(?<=[a-zāīūṁṇ])\d+$', '', o['t'])
    if o['k'] == 'p' and 'pali' not in o and o['t'] in ('The Success Safeguard', '(Robes, Almsfood, Lodgings and Medicine)', 'Summary', 'The Section Derived from the Discourses', 'The Discourse on the Characteristic of Non-Self'):
        o['k'] = 'h'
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
        KO.append({'key': f'{n}:{s}', 'pg': lab, 't': para})
KO_T = {k['key']: k['t'] for k in KO}
def norm(s):
    s = s.lower().replace('ṅ', 'ṁ').replace('ṃ', 'ṁ').replace('ṁ', 'm')   # saṅgha = saṁgha
    s = unicodedata.normalize('NFD', s)
    s = re.sub(r'[\u0300-\u036f]', '', s)
    return re.sub(r'[^a-z]', '', s)
LAT = re.compile(r'[A-Za-zāīūṁṃṅñṭḍṇḷĀĪŪṀṂṄÑṬḌṆḶ]')
HAN = re.compile(r'[가-힣]')
def is_roman(line):
    l = re.sub(r'\[\^[^\]]+\]|\*\*|°°', '', line)
    a = len(LAT.findall(l)); h = len(HAN.findall(l))
    return a >= 4 and a > 3 * h
CL={'ㄱ':'K','ㄲ':'K','ㅋ':'K','ㅈ':'C','ㅉ':'C','ㅊ':'C','ㄷ':'T','ㄸ':'T','ㅌ':'T','ㅂ':'P','ㅃ':'P','ㅍ':'P','ㅁ':'M','ㄴ':'N','ㅅ':'S','ㅆ':'S','ㅎ':'H','ㄹ':'L','ㅇ':'O'}
INI='ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
def hsk(s):
    out=[]
    for ch in s:
        o=ord(ch)
        if 0xAC00<=o<=0xD7A3: out.append(CL[INI[(o-0xAC00)//588]])
    return ''.join(out)
RC=[('kh','K'),('gh','K'),('ch','C'),('jh','C'),('ṭh','T'),('ḍh','T'),('th','T'),('dh','T'),('ph','P'),('bh','P'),('k','K'),('g','K'),('c','C'),('j','C'),('ṭ','T'),('ḍ','T'),('t','T'),('d','T'),('p','P'),('b','P'),('m','M'),('n','N'),('ñ','N'),('ṇ','N'),('s','S'),('h','H'),('l','L'),('ḷ','L'),('r','L'),('v','O'),('y','O')]
def rsk(s):
    s=s.lower(); out=[]; i=0; prev_v=True
    s=re.sub(r'[^a-zāīūṁṃṅñṭḍṇḷ]',' ',s)
    for w in s.split():
        i=0; onset=None
        while i<len(w):
            if w[i] in 'aeiouāīū':
                out.append(onset or 'O'); onset=None
                while i<len(w) and w[i] in 'aeiouāīū': i+=1
                continue
            for a,b in RC:
                if w.startswith(a,i): onset=b; i+=len(a); break
            else: i+=1
    return ''.join(out)
def sim(h,r): a,b=hsk(h),rsk(r); return difflib.SequenceMatcher(None,a,b).ratio(), a, b
def is_sound(line, rom_line):
    """한글 소리 줄인가 — 로마자 줄과 자음 뼈대(ㄱㄲㅋ=k·kh·g …)가 0.75 넘게 같으면"""
    if not HAN.search(line) or is_roman(line): return False
    return sim(line, rom_line)[0] >= 0.75
def lines_of(t):
    """문단의 줄 (시작 글자, 끝 글자, 글)"""
    out = []; pos = 0
    for l in t.split('\n'):
        out.append((pos, pos + len(l), l)); pos += len(l) + 1
    return out
# ---- 원서 빠알리 흐름
S = []; SM = []   # 글자, (원서 번호)
for i, o in enumerate(O):
    if o['k'] == 'p' and 'pali' in o:
        for ch in norm(o['pali']):
            S.append(ch); SM.append(i)
S = ''.join(S)
ptr = 0
JUMP = [False]
def find(q, ptr):
    JUMP[0] = False
    if len(q) < 5: return -1
    j = S.find(q, ptr, ptr + 6000)
    if j >= 0: return j
    JUMP[0] = True
    if len(q) >= 18:
        j = S.find(q, ptr)
        if j >= 0: return j
        j = S.find(q)
        if j >= 0: return j
    return -1
import difflib
def fuzzy(q, ptr):
    if len(q) < 12: return -1, 0
    b0 = max(0, ptr - 1500); w = S[b0:ptr + 4000]
    m = difflib.SequenceMatcher(None, q, w, autojunk=False).find_longest_match(0, len(q), 0, len(w))
    if m.size >= max(10, 0.6 * len(q)):
        st = b0 + m.b - m.a
        return max(0, st), m.size / len(q)
    return -1, 0
# ---- 한국어 문단마다 빠알리 줄 찾기
_TOC = T.get('toc', [])
_p = lambda ttl: next(t['page'] for t in _TOC if t['title'].strip() == ttl)
# '독 송'(법과 율 ~ 출가자의 삶) 묶음은 경전 구절 발췌 — 원서에 없는 글이라, 같은 정형구가 원서의 다른 경에 맞지 않게 뺌
SKIP_PG = range(_p('독 송'), _p('불 공'))
for k in KO:
    t = k['t']
    if int(k['key'].split(':')[0]) in SKIP_PG: k['type'] = 'skip'; continue
    if t.startswith(('%%', '![', '|', '[^')) or t.startswith('## ') or t.startswith('^^'):
        k['type'] = 'skip'; continue
    L = lines_of(t)
    rom = []
    for x in L:
        if re.match(r'(::|>>|\^\^) ', x[2]): continue
        if is_roman(x[2]): rom.append(x); continue
        m = re.search(r'(?<![가-힣])[A-Za-zāīūṁṃṅñṭḍṇḷ][^가-힣]*$', x[2])
        if m and HAN.search(x[2][:m.start()]) and len(LAT.findall(m.group(0))) >= 6 and not x[2].lstrip().startswith('('):
            rom.append((x[0] + m.start(), x[1], m.group(0)))
    if not rom:
        k['type'] = 'ko'; continue
    k['type'] = 'pali'; k['hits'] = []
    # 문단 전체 빠알리로 먼저 자리를 잡음 (DL-0031 은 원서와 차례가 다른 곳이 많음)
    qq = ''.join(norm(re.sub(r'\[\^[^\]]+\]', '', l)) for _, _, l in rom)
    if len(qq) >= 15:
        jj = S.find(qq, max(0, ptr - 3000), ptr + 6000)
        if jj < 0: jj = S.find(qq, ptr)
        if jj < 0: jj = S.find(qq)
        if jj >= 0: ptr = jj
    elif len(qq) >= 10 and S.count(qq) == 1 and S.find(qq, max(0, ptr - 3000), ptr + 6000) < 0:
        ptr = S.find(qq)   # 짧아도 원서에 한 번만 나오면 그 자리
    for a, b, l in rom:
        q = norm(re.sub(r'\[\^[^\]]+\]', '', l))
        j = find(q, ptr)
        if j < 0:
            # 낱말 조각으로 (판본 차이·줄 나눔이 다를 때)
            parts = [norm(x) for x in re.split(r'[,;:.!?]\s*|\s{1}(?=[A-Z])', l)]
            got = []
            for pq in parts:
                jj = find(pq, ptr) if len(pq) >= 8 else -1
                if jj >= 0: got.append((jj, len(pq)))
            if got:
                ids = sorted({SM[x] for jj, n in got for x in range(jj, jj + n)})
                k['hits'].append((a, b, ids, sum(n for _, n in got) / max(1, len(q)), True, len(q)))
                ptr = max(jj + n for jj, n in got)
            else:
                jj, sc = fuzzy(q, ptr)
                if jj >= 0:
                    ids = sorted({SM[x] for x in range(jj, min(len(S), jj + len(q)))})
                    k['hits'].append((a, b, ids, sc, False, len(q))); ptr = jj + len(q)
                else:
                    k['hits'].append((a, b, [], 0, False, 0))
            continue
        ids = sorted({SM[x] for x in range(j, j + len(q))})
        k['hits'].append((a, b, ids, 1.0, JUMP[0], len(q))); ptr = j + len(q)
# ---- 묶음 만들기
groups = []
i = 0
while i < len(KO):
    k = KO[i]
    if k.get('type') != 'pali' or not any(h[2] for h in k['hits']):
        i += 1; continue
    # 가장 큰 덩어리만 (원서에서 멀리 떨어진 곳에 맞은 줄은 뺌)
    hs = [h for h in k['hits'] if h[2]]
    cl = []
    for h in sorted(hs, key=lambda h: h[2][0]):
        if cl and h[2][0] - cl[-1][-1][2][-1] <= 12: cl[-1].append(h)
        else: cl.append([h])
    best = max(cl, key=lambda c: sum(h[5] for h in c))
    k['hits'] = [h if h in best else (h[0], h[1], [], 0, False, 0) for h in k['hits']]
    if all(h[4] for h in best) and sum(h[5] for h in best) < 60:
        k['hits'] = [(h[0], h[1], [], 0, False, 0) for h in k['hits']]
        k['dropped'] = 1; i += 1; continue
    ors = sorted({x for h in best for x in h[2]})
    ko = [k['key']]; trans = []
    rs = {(h[0], h[1]) for h in k['hits']}
    LL = lines_of(k['t']); snd = set()
    for n, (a, b, l) in enumerate(LL):
        if any(a <= h0 < b for h0, _ in rs): continue
        for m in (n - 1, n + 1):
            # 소리 줄은 로마자만 있는 줄의 바로 앞·뒤 (한 줄에 소리와 로마자가 함께 있는 줄 옆은 번역 줄)
            if 0 <= m < len(LL) and any(LL[m][0] == h0 for h0, _ in rs) and is_sound(l, LL[m][2]): snd.add(n)
    k['snd'] = snd
    inner = [(a, b) for n, (a, b, l) in enumerate(LL) if HAN.search(l) and n not in snd and not l.lstrip().startswith(('**', '①', '❖')) and '**' not in l[:3] and not any(a <= h0 < b for h0, _ in rs)]
    k['inner'] = inner
    j = i + 1
    while j < len(KO) and KO[j].get('type') == 'ko' and not re.match(r'^(::|>>|\^\^)', KO[j]['t']):
        ko.append(KO[j]['key']); trans.append(KO[j]); j += 1
    groups.append({'kk': k, 'ko': ko, 'trans': trans, 'or': ors})
    i = j
# 원서 번호가 겹치는 이웃 묶음은 하나로
mg = []
for g in groups:
    if mg and set(g['or']) & set(mg[-1]['or']):
        m = mg[-1]; m['ko'] += g['ko']; m['trans'] += g['trans']; m['or'] = sorted(set(m['or']) | set(g['or'])); m.setdefault('more', []).append(g['kk'])
    else: mg.append(g)
groups = mg
# 원서 번호 사이 빈칸 채우기 (빠알리 없는 사이 문단은 넣지 않음, 연속일 때만)
res = []
for g in groups:
    ors = g['or']
    if ors[-1] - ors[0] < 2 * len(ors) + 3:
        ors = [x for x in range(ors[0], ors[-1] + 1) if O[x]['k'] == 'p' and 'pali' in O[x]]
    s = []
    for kk in [g['kk']] + g.get('more', []):
        L = lines_of(kk['t'])
        for a, b, ids, sc, *_ in kk['hits']:
            if not ids: continue
            # 앞의 소리 줄(한글 소리)도 함께
            idx = [n for n, x in enumerate(L) if x[0] <= a <= x[1]][0]
            sn = kk.get('snd', set())
            a0 = L[idx][0] if L[idx][0] < a else L[idx - 1][0] if idx > 0 and (idx - 1) in sn else a
            if L[idx][0] == a and idx + 1 < len(L) and (idx + 1) in sn and not (idx > 0 and (idx - 1) in sn): b = L[idx + 1][1]   # 로마자 줄 다음에 오는 소리 줄
            if s and s[-1]['_ids'] is not None and set(s[-1]['_ids']) & set(ids):
                s[-1]['ko'].append([kk['key'], a0, b]); s[-1]['_ids'] = sorted(set(s[-1]['_ids']) | set(ids))
                s[-1]['sc'] = round(min(s[-1]['sc'], sc), 3); continue
            s.append({'ko': [[kk['key'], a0, b]], 'sc': round(sc, 3), '_ids': ids})
    for x in s:
        x['or'] = [[i, 2, 2 + len(O[i]['pali'])] for i in x['_ids']]
    en = [[x, len(O[x]['pali']) + 5, len(O[x]['t'])] for x in ors if O[x].get('en')]
    kin = [[kk['key'], a, b] for kk in [g['kk']] + g.get('more', []) for a, b in kk.get('inner', [])] + [[t['key'], 0, len(t['t'])] for t in g['trans']]
    if kin and en:
        s.append({'ko': kin, 'or': en, 'sc': 0.9, '_ids': None})
    s = transsplit.split(s, KO_T, O)   # 번역 짝을 원서 문단마다 나누고 원서 차례대로 (2026-11-29)
    for x in s: x.pop('_ids')
    res.append({'ko': g['ko'], 'or': ors, 'ka': '', 's': s})
# 장·절 제목 짝: 장 첫 묶음 바로 앞의 원서 제목 문단 ↔ 장 첫머리 한국어 제목 문단(## · ::)
KI = {k['key']: n for n, k in enumerate(KO)}
used = {x for g in res for x in g['or']}
toc0 = T.get('toc', [])
for ti, t in enumerate(toc0):
    p0 = t['page']; p1 = toc0[ti + 1]['page'] if ti + 1 < len(toc0) else 10**6
    gs = [g for g in res if p0 <= int(g['ko'][0].split(':')[0]) < max(p1, p0 + 1)]
    if not gs: continue
    g0 = gs[0]; m = min(g0['or'])
    hs = []; j = m - 1
    while j >= 0 and j > m - 40 and j not in used:
        if O[j]['k'] == 'sep' or re.fullmatch(r'Day [A-Z].*|Foreword', O[j]['t']): break
        if O[j]['k'] == 'h' and not re.fullmatch(r'Introductory Verses|The Safeguard|Summary|\(Spoken by.*', O[j]['t']): hs.append(j)
        elif hs and O[j]['k'] == 'p' and 'pali' in O[j]: break
        j -= 1
    hs = sorted(hs)
    if not hs: continue
    kh = []
    for k in KO[:KI[g0['ko'][0]]][::-1]:
        if int(k['key'].split(':')[0]) < p0: break
        if re.match(r'(## |:: |\^\^ )', k['t']): kh.append(k)
        elif k.get('type') == 'pali': break
    kh = kh[::-1]
    if not kh: continue
    used |= set(hs)
    res.insert(res.index(g0), {'ko': [k['key'] for k in kh], 'or': hs, 'ka': '', 'hd': 1,
        's': [{'ko': [[k['key'], 0, len(k['t'])] for k in kh], 'or': [[x, 0, len(O[x]['t'])] for x in hs], 'sc': 0.9}]})
# 장 이름(ka)
toc = T.get('toc', [])
pg2 = {}
for n, (lab, _, _) in enumerate(pages, 1): pg2[n] = lab
for g in res:
    n = int(g['ko'][0].split(':')[0])
    nm = ''
    for t in toc:
        if t['page'] <= n: nm = t['title'].strip()
    g['ka'] = nm
out = {'book': ID, 'lang': 'en', 'title': 'Daily Chants (Third Edition)', 'by': 'Pa-Auk Tawya Meditation Centre',
       'source': 'Daily Chants (3rd edition), Pa-Auk Tawya Meditation Centre — Pa-Auk Forest Monastery (Main) · Pa-Auk Tawya Meditation Centre (Pyin Oo Lwin) · Pa-Auk Meditation Centre (Singapore), July 2023',
       'made': datetime.date.today().isoformat(),
       'method': '빠알리 원문 글자 맞추기(부호·대소문자·문장부호 무시) — 한국어 문단의 로마자 빠알리 줄을 원서 빠알리 줄에서 찾음',
       'note': '짝 자료: groups[].ko = 한국어 문단 열쇠 "쪽 순번:문단 순번"(content/texts 본문 기준), or = 원서 문단 번호, s = 문장 짝 [문단 열쇠·번호, 시작 글자, 끝 글자], sc = 빠알리 글자가 맞은 정도(0~1)',
       'orig': [{k: v for k, v in o.items() if k in ('pg', 'k', 't', 'pdf')} for o in O], 'groups': res}
json.dump(out, open(os.path.join(REPO, 'content/parallel', ID + '.en.json'), 'w'), ensure_ascii=False, separators=(',', ':'))
# 보고
pk = [k for k in KO if k.get('type') == 'pali']
miss = [(k['key'], k['t'][a:b]) for k in pk for a, b, ids, sc, *_ in k['hits'] if not ids]
part = [(k['key'], round(sc, 2), k['t'][a:b]) for k in pk for a, b, ids, sc, *_ in k['hits'] if ids and sc < 1]
used = {x for g in res for x in g['or']}
unused = [i for i, o in enumerate(O) if o['k'] == 'p' and 'pali' in o and i not in used]
rep = os.path.join(REPO, 'tools/out/parallel', ID + '.en.report.txt')
with open(rep, 'w') as f:
    f.write(f'묶음 {len(res)}, 한국어 빠알리 줄 {sum(len(k["hits"]) for k in pk)}, 못 찾음 {len(miss)}, 일부만 {len(part)}, 짝 없는 원서 빠알리 문단 {len(unused)}\n')
    f.write('\n== 못 찾은 한국어 빠알리 줄\n'); [f.write(f'{a}\t{b}\n') for a, b in miss]
    f.write('\n== 일부만 맞은 줄\n'); [f.write(f'{a}\t{b}\t{c}\n') for a, b, c in part]
    f.write('\n== 소리 줄로 본 줄 가운데 뼈대가 0.8 아래인 것 (확인용)\n')
    for k in KO:
        LL = k['t'].split('\n')
        for n in sorted(k.get('snd', ())):
            nb = [LL[m] for m in (n - 1, n + 1) if 0 <= m < len(LL) and is_roman(LL[m])]
            sc = max([sim(LL[n], r)[0] for r in nb] or [0])
            if sc < 0.8: f.write(f"{k['key']}\t{round(sc, 2)}\t{LL[n]}\n")
    f.write('\n== 짝 없는 원서 빠알리 문단\n'); [f.write(f'{i}\t{O[i]["pdf"]}\t{O[i]["pali"]}\n') for i in unused]
print(open(rep).read().split('\n')[0])
