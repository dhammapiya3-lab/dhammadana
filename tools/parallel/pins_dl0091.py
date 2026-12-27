#!/usr/bin/env python3
"""DL-0091 손 짝 → align.py 옵션(줄마다 하나). 앞뒤 부분·장 경계·질문 자리·용어 해설(dl0091_gloss.txt)."""
import json, re, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
P = json.load(open(R + '/tools/out/parallel/DL-0091.en.paras.json'))
B = json.load(open(R + '/content/texts/DL-0091.json'))['body']
pages = [p for p in re.split(r'(?m)^(?==== )', B) if p.strip()]
KO = [[x.strip() for x in re.split(r'\n\s*\n', p.split('\n', 1)[1] if '\n' in p else '') if x.strip()] for p in pages]
def e(t, k=None, n=1): return [i for i, p in enumerate(P) if p['t'].startswith(t) and p['k'] != 'toc' and (k is None or p['k'] == k)][n - 1]
def o(*a): print('\n'.join(a))
CH = {n: e(f'Chapter {n} ', 'h') for n in range(1, 10)}
QA = [e('Question & Answer', 'h', n) for n in (1, 2, 3)]
Q = [i for i, p in enumerate(P) if p['t'].startswith('* ')]           # 원서 차례: 1·2·3장 끝 질문, 7장 질문 1~7
G0 = e('Pāli Glossary', 'h'); Q1 = Q[3]
# 순서 바꾼 곳: 7장(질문과 답)은 한국어판 맨 끝 장으로, 1·2·3장 끝의 질문은 그 장 앞머리로
o('--move', f'{CH[7]}-{CH[8] - 1}>{G0}')
for a, b in zip(QA, (CH[2], CH[3], CH[4])): o('--move', f'{a}-{b - 1}>{Q1}')
# 장 제목·경계
KCH = {14: 1, 44: 2, 67: 3, 90: 4, 114: 5, 150: 6, 167: 8, 193: 9, 215: 7}
for k, n in KCH.items():
    s = next(i for i, x in enumerate(KO[k - 1]) if x.startswith('^^ ')); o('--pin', f'{k}:{s}={CH[n]}', '--seg', f'{k}:{s}={CH[n]}')
    for i, x in enumerate(KO[k - 1]):
        if x.startswith(':: '): o('--pin', f'{k}:{i}=')              # 장 첫 쪽의 뽑은 글(한국어판에만)
    o('--pin', f'={CH[n] + 1}')                                       # 원서 장 첫머리 회색 상자(편집자 소개 글)
# 질문
KQ = [(n + 1, i) for n, ps in enumerate(KO) for i, x in enumerate(ps) if x == '## 질문']
assert len(KQ) == len(Q) == 10, (len(KQ), len(Q))
for (n, i), q in zip(KQ, Q):
    j = next((x for x in range(i + 1, len(KO[n - 1])) if KO[n - 1][x].startswith('**')))
    o('--pin', f'{n}:{i}={QA[Q.index(q)]}' if Q.index(q) < 3 else f'{n}:{i}=', '--pin', f'{n}:{j}={q}')
    o('--seg', f'{n}:{i}={QA[Q.index(q)] if Q.index(q) < 3 else q}')
# 앞 부분
o('--pin', '2:2=0', '--pin', '2:1=', '--pin', f'3:1={e("Namo Tassa")}', '--pin', f'3:2={e("Homage to Him")}')
o('--pin', '1:0+1:1+1:2+1:3+1:4+1:5+1:6+1:7=', '--pin', '=1+2+' + '+'.join(map(str, range(e('This book is intended'), e('Note', 'h')))))
o('--pin', f'4:0={e("Note", "h")}', '--seg', f'4:0={e("Note", "h")}', '--pin', f'={e("by Editors")}', '--pin', f'5:2={e("~ The Editors")}')
o('--pin', f'6:0={e("Acknowledgements", "h")}', '--seg', f'6:0={e("Acknowledgements", "h")}')
o('--pin', f'7:0={e("About the Author", "h")}', '--seg', f'7:0={e("About the Author", "h")}', '--pin', f'12:0={e("Contents", "h")}')
# 용어 해설
gl = {}
for i, p in enumerate(P):
    if p['k'] == 'gl': gl.setdefault(p['t'].split('\n')[0], i)
M = dict(l.rstrip('\n').split('=', 1) for l in open(R + '/tools/parallel/dl0091_gloss.txt') if l.strip() and not l.startswith('#'))
used = set(); gp = next(n for n, ps in enumerate(KO, 1) if ps and ps[0] == '## 용어 해설')
for n in range(gp, gp + 9):
    for i, x in enumerate(KO[n - 1]):
        m = re.match(r'\*\*(.+?)\*\*', x)
        if not m: continue
        w = m.group(1).strip(); used.add(w); t = M[w]
        o('--pin', f'{n}:{i}=' + '+'.join(str(gl[z]) for z in t.split('|') if z))
assert used == set(M), set(M) ^ used
o('--pin', f'{gp}:0={G0}')
o('--pin', '=' + '+'.join(str(i) for i, p in enumerate(P) if G0 < i and p['k'] == 'h' and len(p['t']) == 1))
r = e('References', 'h'); o('--pin', '=' + '+'.join(map(str, range(r, e('The Paper printing')))))
# 뒤 부분
b = e('The Paper printing'); pj = e('Puññānumodanā', 'h'); rj = e('Rejoice in the merits', 'h')
o('--pin', f'277:0={b}', '--pin', f'277:1={b + 1}', '--pin', f'277:2={b + 2}', '--pin', f'277:3={b + 3}', '--pin', f'277:4={b + 4}')
o('--pin', f'278:0={pj}', '--pin', f'278:1={pj + 1}-{pj + 3}', '--pin', f'278:2={pj + 4}-{pj + 6}', '--pin', f'278:3={pj + 7}', '--pin', f'278:4={pj + 8}')
o('--pin', f'279:0={rj}+{rj + 1}', '--pin', f'279:1={rj + 2}-{rj + 4}', '--pin', f'279:2={rj + 5}-{rj + 7}', '--pin', f'279:3={rj + 8}', '--pin', f'279:4={rj + 9}')
o('--pin', '=' + '+'.join(str(i) for i in range(e('Mahārāhulovāda sutta', 'h'), len(P))))
# 원서 9장 '네 가지 위험': 한국어판은 원서 207~208쪽(PDF 221~222쪽)의 위험 설명을 위험마다의 소제목 아래로 나눠 옮기고, 소제목·마음챙김 말씀을 앞으로 옮김
fd = e('Four Dangers', 'h'); w = e('For anyone who wants to go into the water'); a14 = e('After that, The Buddha continued to explain to the whole group')
o('--move', f'{fd}-{fd}>{a14}', '--move', f'{w + 8}-{w + 9}>{a14 + 1}')
o('--move', f'{w}-{w + 1}>{e("First Danger", "h") + 1}', '--move', f'{w + 2}-{w + 2}>{e("Second Danger", "h") + 1}')
o('--move', f'{w + 3}-{w + 5}>{e("Third Danger", "h") + 1}', '--move', f'{w + 6}-{w + 6}>{e("Fourth Danger", "h") + 1}')
# 3장 끝 '오늘 언쟁했다면…' 문단
q = e('Today you quarrel'); o('--move', f'{q}-{q}>{q - 2}')
# 한 문단쯤 어긋나 놓인 같은 내용의 소제목
KEY = {x: f'{n}:{i}' for n, ps in enumerate(KO, 1) for i, x in enumerate(ps) if x.startswith('## ') and x != '## 질문'}
for k, t in (('밝고 깨끗한 마음을 드러내 주는 집중', 'Purification of the Mind'), ('방황하는 생각은 내면의 갈망 때문에', 'Wandering Thoughts'), ('호흡 놓지 않기', 'Concentrate on the Breath'),
             ('니밋따가 분명해졌을 때 주시하기', 'Look at the nimitta When It Is Clear'), ('선정', 'Absorption'), ('자애의 힘', 'mettā'), ('인내를 기초로 하는 자애', 'Patience'),
             ('위빳사나 지혜와 함께하는 자애', 'mettā with vipassanā'), ('기대함 없는 보시는 더 수승한 보시행', 'Ripening of kamma Without Expectation'),
             ('더불어 살아가며 하는 담마 수행', 'Learning from Others'), ('받아들이고 실천하기', 'Respect Teachings'), ('불교 전통은 마음을 따르는 말과 행동에 의해 신분을 구별', 'High or Low Class'),
             ('짜뚜마 경', 'Cātumā Sutta'), ('마음챙김하며 공양하기', 'Retreat Meal Etiquette'), ('사성제를 이해해야 닙바나를 성취', 'Four Noble Truths'),
             ('죽음의 과정', 'Sequence of Natural Death'), ('낮은 존재들도 사랑하는 마음 훈련하기', 'Compassion to Lower Beings')):
    o('--pin', f'{KEY["## " + k]}={next(i for i, p in enumerate(P) if p["k"] == "h" and p["t"] == t)}')
