"""DL-0055『마하시 사야도의 12연기』 원서 대조 손 짝 — run_dl0055.sh 가 부름 (한 줄에 인자 하나).

tools/parallel/dl0055_heads.txt ('한국어 소제목<TAB>원서 제목', 차례대로)로 본문의 한국어 소제목 문단('## 제목') ↔ 원서 제목 문단
(k 'h')을 --pin·--seg 로 정함. 한국어 '제N장' ↔ 원서 'Part N' 은 장 제목 문단과 그 아래 날짜 줄('＿미얀마력 …' ↔
'Delivered on …')까지. 원서 쪽을 비운 줄('한국어 소제목<TAB>')은 그 한국어 소제목을 짝 없음으로.
한국어 소제목은 차례 글과 본문 글이 조금 다른 곳이 있어(차례 '극단적인 고행' ↔ 본문 '극심한 고행') 같은 글이 없으면
가장 비슷한 다음 소제목(앞 3개 안)으로 찾음."""
import os, re, json, difflib, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = json.load(open(os.path.join(REPO, 'content/texts/DL-0055.json')))
O = json.load(open(os.path.join(REPO, 'tools/out/parallel/DL-0055.en.paras.json')))
body = T['body'].replace('\r\n', '\n')
ms = list(re.finditer(r'^===\s*(.*?)\s*===\s*$', body, flags=re.M))
KO = []
for n, m in enumerate(ms, 1):
    end = ms[n].start() if n < len(ms) else len(body)
    for s, para in enumerate([x.strip() for x in re.split(r'\n\s*\n', body[m.end():end]) if x.strip()]):
        KO.append((f'{n}:{s}', para))
def kplain(t): return re.sub(r'\[\^[^\]]+\]|\*\*', '', t).strip()
HEADS = [(i, k, kplain(p[3:].split('\n')[0])) for i, (k, p) in enumerate(KO) if p.startswith('## ')]
def _hi(t, pre=False): return next(i for i, p in enumerate(O) if p['k'] == 'h' and (p['t'].startswith(t) if pre else p['t'] == t))
# 한국어판이 순서를 바꿔 실은 곳 — 원서 문단 a~b 를 c 앞으로 (--move, '원서와 순서가 다릅니다' 메모)
#  ① 8장: 원서 Auditory~Tactile 을 'From Contact, Feeling Arises' 앞으로 (한국어판은 8장 안에 이식·덤덤한 느낌·신식, 그 뒤 9·10장)
#  ② 7장: 원서 'The Buddha’s High Regard for Practice'(뿐나 이야기)를 아난다 존자 이야기 끝(The Abstruseness 앞)으로
#  ① 한국어판 8장 안 차례: 안식 → 느낌 문단(406) → 이식(427~) — 그래서 Auditory~Tactile 을 'Freedom from Doubt' 앞으로
#  ①-2 '덤덤한 느낌'(Neutral Feeling 432~434)은 한국어판에서 설식 뒤(신식 앞) — Tactile Consciousness 앞으로 (2026-12-06)
MOVES = [(_hi('Auditory Consciousness'), _hi('The Four Primary Elements') - 1, _hi('Freedom from Doubt')),
         (_hi('Neutral Feeling'), _hi('Neutral Feeling') + 2, _hi('Tactile Consciousness')),
         (_hi('The Buddha’s High Regard for Practice'), next(i for i, p in enumerate(O) if p['t'].startswith('So (to return to the story')) - 1, _hi('The Abstruseness of the Doctrine'))]
ORD = list(range(len(O)))
for a, b, c in MOVES:
    blk = ORD[ORD.index(a):ORD.index(b) + 1]; ORD = [x for x in ORD if x not in blk]; k = ORD.index(c); ORD = ORD[:k] + blk + ORD[k:]
EH = [(i, O[i]['t'].strip()) for i in ORD if O[i]['k'] == 'h']
out = []; hi = 0; ej = 0; bad = []
for ln in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dl0055_heads.txt')):
    if ln.startswith('#') or not ln.strip(): continue
    kt, _, et = ln.rstrip('\n').partition('\t'); kt = kt.strip(); et = et.strip()
    cand = [x for x in range(hi, min(hi + 8, len(HEADS)))]
    ki = next((x for x in cand if HEADS[x][2] == kt), None)
    if ki is None:
        sc = [(difflib.SequenceMatcher(None, HEADS[x][2], kt).ratio(), x) for x in cand]
        if sc and max(sc)[0] >= 0.5: ki = max(sc)[1]
    if ki is None: bad.append('한국어 소제목을 찾지 못함: ' + kt); continue
    hi = ki + 1
    kk = HEADS[ki][1]
    if not et: out += ['--pin', kk + '=']; continue
    et_rx = re.escape(et)
    ei = next((x for x in range(ej, len(EH)) if re.match(et_rx, EH[x][1])), None)
    if ei is None: bad.append('원서 제목을 찾지 못함: ' + et); continue
    ej = ei + 1
    e = EH[ei][0]
    out += ['--pin', f'{kk}={e}', '--seg', f'{kk}={e}']
for a, b, c in MOVES: out += ['--move', f'{a}-{b}>{c}']
if bad: sys.exit('\n'.join(bad))
print('\n'.join(out))
