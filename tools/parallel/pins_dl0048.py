"""DL-0048『초전법륜경』 원서 대조 손 짝 — run_dl0048.sh 가 부름 (한 줄에 인자 하나).

tools/parallel/dl0048_heads.txt ('한국어 소제목<TAB>원서 제목', 차례대로)로 본문의 한국어 소제목 문단('## 제목') ↔ 원서 제목 문단
(k 'h')을 --pin·--seg 로 정함. 한국어 '제N장' ↔ 원서 'Part N' 은 장 제목 문단과 그 아래 날짜 줄('＿미얀마력 …' ↔
'Delivered on …')까지. 원서 쪽을 비운 줄('한국어 소제목<TAB>')은 그 한국어 소제목을 짝 없음으로.
한국어 소제목은 차례 글과 본문 글이 조금 다른 곳이 있어(차례 '극단적인 고행' ↔ 본문 '극심한 고행') 같은 글이 없으면
가장 비슷한 다음 소제목(앞 3개 안)으로 찾음."""
import os, re, json, difflib, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = json.load(open(os.path.join(REPO, 'content/texts/DL-0048.json')))
O = json.load(open(os.path.join(REPO, 'tools/out/parallel/DL-0048.en.paras.json')))
body = T['body'].replace('\r\n', '\n')
ms = list(re.finditer(r'^===\s*(.*?)\s*===\s*$', body, flags=re.M))
KO = []
for n, m in enumerate(ms, 1):
    end = ms[n].start() if n < len(ms) else len(body)
    for s, para in enumerate([x.strip() for x in re.split(r'\n\s*\n', body[m.end():end]) if x.strip()]):
        KO.append((f'{n}:{s}', para))
def kplain(t): return re.sub(r'\[\^[^\]]+\]|\*\*', '', t).strip()
HEADS = [(i, k, kplain(p[3:].split('\n')[0])) for i, (k, p) in enumerate(KO) if p.startswith('## ')]
EH = [(i, p['t'].strip()) for i, p in enumerate(O) if p['k'] == 'h']
out = []; hi = 0; ej = 0; bad = []
for ln in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dl0048_heads.txt')):
    if ln.startswith('#') or not ln.strip(): continue
    kt, _, et = ln.rstrip('\n').partition('\t'); kt = kt.strip(); et = et.strip()
    cand = [x for x in range(hi, min(hi + 4, len(HEADS)))]
    ki = next((x for x in cand if HEADS[x][2] == kt), None)
    if ki is None:
        sc = [(difflib.SequenceMatcher(None, HEADS[x][2], kt).ratio(), x) for x in cand]
        if sc and max(sc)[0] >= 0.5: ki = max(sc)[1]
    if ki is None: bad.append('한국어 소제목을 찾지 못함: ' + kt); continue
    hi = ki + 1
    kk = HEADS[ki][1]
    if not et: out += ['--pin', kk + '=']; continue
    if re.fullmatch(r'Part \w+', et): et_rx = r'(A Discourse on the Wheel of Dhamma )?' + et + '$'
    else: et_rx = re.escape(et) + '$'
    ei = next((x for x in range(ej, len(EH)) if re.match(et_rx, EH[x][1])), None)
    if ei is None: bad.append('원서 제목을 찾지 못함: ' + et); continue
    ej = ei + 1
    e = EH[ei][0]
    out += ['--pin', f'{kk}={e}', '--seg', f'{kk}={e}']
    if re.match(r'제\d장', kt):
        kd = KO[HEADS[ki][0] + 1][0]
        out += ['--pin', f'{kd}={e + 1}']
# 한국어판이 소제목 앞에 실은 원서 문단(원서는 소제목 바로 뒤) — 원서 문단을 그 소제목 앞으로 옮겨 짝지음(--move, '원서와 순서가 다릅니다' 메모)
for first, head in (('“Being oneself subject to aging, disease, and death, to go in search', 'The Noble Search'),
                    ('When the Venerable Koṇḍañña made his request in the above way', 'Ordination by the “Come Bhikkhu” Formula')):
    a = next((i for i, p in enumerate(O) if p['k'] == 'p' and p['t'].startswith(first)), None)
    h = next((i for i, p in enumerate(O) if p['k'] == 'h' and p['t'] == head), None)
    if a is None or h is None: bad.append('옮길 원서 문단을 찾지 못함: ' + first); continue
    out += ['--move', f'{a}-{a}>{h}']
if bad: sys.exit('\n'.join(bad))
print('\n'.join(out))
