#!/usr/bin/env python3
"""원서 대조 짝 자료 검사 (운영자 요청, 2026-12-05 — '오늘 원서 대조 개선한 내용을 지침으로, 같은 문제가 생기지 않게')

    python3 tools/parallel/check_pairs.py [책 ID…]   (빼면 content/parallel 의 모든 원서 대조)

찾는 것 (모두 '확인할 곳' — 줄을 읽고 판단):
 ① 번호 어긋남: 문장 짝의 한국어 번호(1. 2) ① 첫째)와 원서 번호((၁) ၁။ 1. (1))가 다르고, 이웃 줄(±3)에 맞는 번호가 있는 곳
    — 번호 항목은 항목마다 짝이어야 함 (『초전법륜경』 (၇)·(၉) ↔ 7.·9.)
 ② 제목 섞임: 한 문장 짝 안에 제목(한국어 '## '·'^^ ' 문단, 원서 h)과 본문 문장이 함께 든 곳
    — '…생깁니다. 1. 좌선할 때' 처럼 제목이 앞 문장에 붙어 두 번 보임 (『마음가짐이 바르게…』)
 ③ 원서 각주: 이름 없는 원서 각주 문단(쪽을 넘어 이어지는 각주가 앞 각주에 붙지 않음 → 각주 창에 앞부분만),
    풀이가 없는 각주 표시
 ④ 원서 게송·인용 줄: 짧은 줄 여럿으로 된 원서 문단인데 게송 표시(k pv 또는 v)가 없는 곳 — 화면에서 본문과 구분되지 않음
"""
import json, re, sys, glob, os, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DIG = str.maketrans('၀၁၂၃၄၅၆၇၈၉๐๑๒๓๔๕๖๗๘๙', '01234567890123456789')
CIRC = {c: i + 1 for i, c in enumerate('①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳')}
ORD = {'첫째': 1, '둘째': 2, '셋째': 3, '넷째': 4, '다섯째': 5, '여섯째': 6, '일곱째': 7, '여덟째': 8, '아홉째': 9, '열째': 10}


def kparas(b):
    T = json.load(open(f'{ROOT}/content/texts/{b}.json')); body = T['body'].replace('\r\n', '\n')
    ms = list(re.finditer(r'^===\s*(.*?)\s*===\s*$', body, flags=re.M)); P = {}
    for i, m in enumerate(ms):
        e = ms[i + 1].start() if i + 1 < len(ms) else len(body)
        for j, s in enumerate([x for x in re.split(r'\n\s*\n', body[m.end():e].strip()) if x.strip()]):
            P[f'{i + 1}:{j}'] = s.strip()
    return P


def clean(t): return re.sub(r'(?m)\*\*|°°|@@|\{\{|\}\}|__|^(\+\+|::|>>|\^\^|%%|\|\||##) ', '', t.strip())


def knums(t):
    t = clean(t); s = set()
    for m in re.finditer(r'(?:^|\s)[\(\[]?(\d{1,2})[\.\)\]](?=\s|$)', t): s.add(int(m.group(1)))
    s |= {CIRC[c] for c in t if c in CIRC}
    for w, n in ORD.items():
        if re.search(r'(?:^|\s)' + w + r'(?:[,\s]|$)', t): s.add(n)
    return s


def onums(t):
    t = clean(t).translate(DIG); s = set()
    for m in re.finditer(r'\((\d{1,2})\)(?!\s*(?:ချက်|မျိုး|ပါး|ခု|နှစ်|ယောက်|ရက်|ခါ|ဘုံ|သင်္ချေ))', t): s.add(int(m.group(1)))
    for m in re.finditer(r'(?:^|\s)(\d{1,2})[။\.](?=\s)', t): s.add(int(m.group(1)))
    return s


def check(path):
    b, lang = os.path.basename(path).split('.')[:2]
    d = json.load(open(path)); O = d['orig']; P = kparas(b)
    # 읽어 보니 맞는 짝(repair_<ID>.<말>.tsv 의 ok)과 순서를 바꿔 옮겨 손으로 묶은 곳(rg)은 ① 에서 뺌
    oks = []
    rp = f'{ROOT}/tools/parallel/repair_{b}.{lang}.tsv'
    if os.path.exists(rp):
        nz = lambda t: unicodedata.normalize('NFKC', re.sub(r'\s+', '', clean(t)))
        oks = [(nz(l.split('\t')[1]), nz(l.split('\t')[2])) for l in open(rp, encoding='utf-8') if l.startswith('ok\t')]
    rows = []
    for gi, g in enumerate(d['groups']):
        if g.get('toc'): continue
        for s in g.get('s', []):
            if not s.get('ko') or not s.get('or'): continue
            kt = ' '.join(P.get(k, '')[a:e] for k, a, e in s['ko'])
            ot = ' '.join(O[i]['t'][a:e] for i, a, e in s['or'])
            rows.append((gi, s, kt, ot))
    out = {'①': [], '②': [], '③': [], '④': []}
    for n, (gi, s, kt, ot) in enumerate(rows):
        K, M = knums(kt), onums(ot)
        g = d['groups'][gi]; nk, no = unicodedata.normalize('NFKC', re.sub(r'\s+', '', clean(kt))), unicodedata.normalize('NFKC', re.sub(r'\s+', '', clean(ot)))
        if g.get('rg') or any(nk.startswith(a) and no.startswith(c) for a, c in oks): K = M = set()
        if (K or M) and not (K and M and K & M):
            nb = rows[max(0, n - 3):n + 4]
            if [x for x in K if any(x in onums(r[3]) for r in nb)] or [x for x in M if any(x in knums(r[2]) for r in nb)]:
                out['①'].append(f'G{gi} K{sorted(K)} {clean(kt)[:60]!r} ↔ 원서{sorted(M)} {ot[:60]!r}')
        kh = {bool(re.match(r'(## |\^\^ )', P.get(k, ''))) for k, _, _ in s['ko']}
        oh = {O[i]['k'] == 'h' for i, _, _ in s['or']}
        if len(kh) > 1 or len(oh) > 1:
            out['②'].append(f'G{gi} {clean(kt)[:70]!r} ↔ {ot[:50]!r}')
    labs = {m.group(1) for o in O if o['k'] == 'fn' for m in [re.match(r'\[\^([^\]]+)\]:', o['t'])] if m}
    for i, o in enumerate(O):
        if o['k'] == 'fn' and not re.match(r'\[\^[^\]]+\]:', o['t']):
            out['③'].append(f'원서 {i} ({o.get("pg")}쪽) 이름 없는 각주: {o["t"][:50]!r}')
        if o['k'] != 'fn':
            for r in re.findall(r'\[\^([^\]]+)\](?!:)', o['t']):
                if r not in labs: out['③'].append(f'원서 {i} 각주 표시 [^{r}] 의 풀이 없음')
        L = [l for l in o['t'].split('\n') if l.strip()]
        if o['k'] == 'p' and not o.get('v') and len(L) >= 2 and all(len(l) <= 70 for l in L) \
           and not any(re.match(r'\s*(\([0-9၀-၉]+\)|[0-9၀-၉]+[\.။)]|[–•✻\-*])', l) for l in L):
            out['④'].append(f'원서 {i} ({o.get("pg")}쪽) {L[0][:40]!r} …')
    sp = f'{ROOT}/tools/parallel/verse_skip.tsv'
    sk = [l.rstrip('\n').split('\t', 1)[1] for l in open(sp, encoding='utf-8') if l.startswith(f'{b}.{lang}\t')] if os.path.exists(sp) else []
    out['④'] = [x for x in out['④'] if not any(h in O[int(x.split()[1])]['t'][:200] for h in sk)]   # 게송이 아닌 짧은 줄 문단 (verse_skip.tsv)
    if len(out['④']) > 0.3 * sum(1 for o in O if o['k'] == 'p'): out['④'] = []   # 잠언집처럼 거의 모든 문단이 짧은 줄인 책(DL-0005)은 따로 표시하지 않음
    return b, lang, len(rows), out


if __name__ == '__main__':
    ids = sys.argv[1:]
    paths = sorted(p for p in glob.glob(f'{ROOT}/content/parallel/*.json') if not p.endswith('.spread.json'))
    if ids: paths = [p for p in paths if os.path.basename(p).split('.')[0] in ids]
    tot = 0
    for p in paths:
        b, lang, n, out = check(p)
        c = {k: len(v) for k, v in out.items()}; tot += sum(c.values())
        print(f'== {b} {lang} 문장 짝 {n} — 번호 {c["①"]} · 제목 섞임 {c["②"]} · 원서 각주 {c["③"]} · 게송 표시 {c["④"]}')
        for k, v in out.items():
            for x in v[:40]: print(f'  {k} {x}')
            if len(v) > 40: print(f'  {k} … {len(v) - 40}곳 더')
    print('확인할 곳 모두', tot)
