#!/usr/bin/env python3
"""『빠릿따 독송예경문』(DL-0032) ↔ Daily Chants (3rd Edition) 짝짓기.
두 책 모두 빠알리 원문 줄이 있으므로 뜻 비교(LaBSE)가 아니라 빠알리 글자로 짝지음:
한국어 문단의 로마자 빠알리 줄(부호·대소문자·문장부호 무시)을 원서 빠알리 줄 흐름에서 찾음.
묶음 = 한국어 빠알리 문단 + 뒤 번역 문단 ↔ 그 빠알리가 맞은 원서 문단들(빠알리 줄 + 영어 번역).
문장 짝: 빠알리 줄(소리 줄 포함) ↔ 원서 빠알리 줄, 한국어 번역 ↔ 원서 영어 번역.
python3 tools/parallel/pair_dl0032.py  (먼저 en_dl0032.py)"""
sys_path_dir = None
import json, re, os, sys, unicodedata, datetime
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import transsplit
ID = 'DL-0032'
T = json.load(open(os.path.join(REPO, 'content/texts', ID + '.json')))
O = json.load(open(os.path.join(REPO, 'tools/out/parallel', ID + '.en.paras.json')))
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
    w = S[ptr:ptr + 4000]
    m = difflib.SequenceMatcher(None, q, w, autojunk=False).find_longest_match(0, len(q), 0, len(w))
    if m.size >= max(10, 0.6 * len(q)):
        st = ptr + m.b - m.a
        return max(0, st), m.size / len(q)
    return -1, 0
# ---- 한국어 문단마다 빠알리 줄 찾기
SKIP_PG = range(6, 17)   # 쪽 순번 6~16: 삼귀의와 오계·팔계 — 원서에 없는 장
for k in KO:
    t = k['t']
    if int(k['key'].split(':')[0]) in SKIP_PG: k['type'] = 'skip'; continue
    if t.startswith(('%%', '![', '|', '[^')) or t.startswith('## ') or t.startswith('^^'):
        k['type'] = 'skip'; continue
    L = lines_of(t)
    rom = [x for x in L if is_roman(x[2]) and not re.match(r'(::|>>|\^\^) ', x[2])]
    if not rom:
        k['type'] = 'ko'; continue
    k['type'] = 'pali'; k['hits'] = []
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
            idx = [n for n, x in enumerate(L) if x[0] == a][0]
            a0 = L[idx - 1][0] if idx > 0 and not is_roman(L[idx - 1][2]) and HAN.search(L[idx - 1][2]) and '**' in L[idx - 1][2] else a
            if s and s[-1]['_ids'] is not None and set(s[-1]['_ids']) & set(ids):
                s[-1]['ko'].append([kk['key'], a0, b]); s[-1]['_ids'] = sorted(set(s[-1]['_ids']) | set(ids))
                s[-1]['sc'] = round(min(s[-1]['sc'], sc), 3); continue
            s.append({'ko': [[kk['key'], a0, b]], 'sc': round(sc, 3), '_ids': ids})
    for x in s:
        x['or'] = [[i, 2, 2 + len(O[i]['pali'])] for i in x['_ids']]
    en = [[x, len(O[x]['pali']) + 5, len(O[x]['t'])] for x in ors if O[x].get('en')]
    if g['trans'] and en:
        s.append({'ko': [[t['key'], 0, len(t['t'])] for t in g['trans']], 'or': en, 'sc': 0.9, '_ids': None})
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
    f.write('\n== 짝 없는 원서 빠알리 문단\n'); [f.write(f'{i}\t{O[i]["pdf"]}\t{O[i]["pali"]}\n') for i in unused]
print(open(rep).read().split('\n')[0])
