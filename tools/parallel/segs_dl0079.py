"""『위나야 II』(DL-0079) ↔ BMC II 짝짓기 경계·손 짝 만들기 (2026-12-20) — run_dl0079.sh 가 부름, 한 줄에 align.py 인자 하나

- 장마다(칸다까 ↔ INTRODUCTION, '1. 개인 몸차림' ~ '24. 사마네라' ↔ CHAPTER ONE ~ TWENTY-FOUR), 장 안 '계율' ↔ 'Rules'(24곳, 차례대로),
  부록 소제목 ↔ 원서 부록 A·B·C …(부록 1: A~I, 부록 2: A·B·C·E, 부록 3: A~F, 부록 4: A~J), '전문 용어' ↔ APPENDIX FIVE, '용어 설명' ↔ Glossary 를 경계(--seg)로.
- 원서에 없는 한국어 부분(--ko-skip): 속표지·알림·목차, 판권지.
- 한국어판에 없는 원서 부분(--pin '=원서'): 표지·속표지·판권·줄임말·머리말, Select Bibliography.
"""
import sys, re, json, os
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
T = json.load(open(os.path.join(REPO, 'content/texts/DL-0079.json')))
body = T['body'].replace('\r\n', '\n')
pages = []
for m in re.finditer(r'^===\s*(.*?)\s*===\s*$', body, flags=re.M): pages.append([m.group(1), m.end()])
for i, p in enumerate(pages):
    end = pages[i + 1][1] - len(re.search(r'===[^\n]*===\s*$', body[:pages[i + 1][1]]).group(0)) if i + 1 < len(pages) else len(body)
    p.append(body[p[1]:end].strip())
KO = []
for n, (lab, _, txt) in enumerate(pages, 1):
    for s, para in enumerate(['\n'.join(l.strip() for l in x.strip().split('\n')) for x in re.split(r'\n\s*\n', txt or '') if x.strip()]):
        KO.append((f'{n}:{s}', para))
keys = [k for k, _ in KO]
A = json.load(open(os.path.join(REPO, 'tools/out/parallel/DL-0079.en.anchors.json')))
P = json.load(open(os.path.join(REPO, 'tools/out/parallel/DL-0079.en.paras.json')))
F = lambda f: A['file:' + f + '.html']


def ko(rx, n=1, after=None):
    L = [k for k, t in KO if re.match(rx, t) and (after is None or keys.index(k) > keys.index(after))]
    if len(L) < n: sys.exit('한국어 문단 못 찾음: ' + rx)
    return L[n - 1]


def en(t, after=0):
    L = [i for i, p in enumerate(P) if i >= after and p['k'] == 'h' and p['t'].startswith(t)]
    if not L: sys.exit('원서 제목 못 찾음: ' + t)
    return L[0]


args = []
seg = lambda k, o: args.append(f'--seg={k}={o}')
seg(ko(r'## 칸다까'), F('Section0038'))
CH = ['Section00%02d' % n for n in list(range(40, 51)) + list(range(52, 62)) + [63, 65, 66]]   # 1~24장 (Section0062 없음)
for n, f in enumerate(CH, 1): seg(ko(rf'## {n}\. '), F(f))
kr = [k for k, t in KO if t == '## 계율']; er = [i for i, p in enumerate(P) if p['k'] == 'h' and p['t'] == 'Rules']
if len(kr) != len(er): sys.exit(f'계율 {len(kr)} ≠ Rules {len(er)}')
for k, e in zip(kr, er): seg(k, e)
# 부록
seg(ko(r'## 25\. 부록'), F('Section0067'))
a1 = ko(r'## 25\. 부록')
AP = [('Section0068', 'ABCDEFGHI'), ('Section0069', 'ABCE'), ('Section0070', 'ABCDEF'), ('Section0071', 'ABCDEFGHIJ')]
cur = a1
for f, letters in AP:
    e0 = F(f)
    for n, L in enumerate(letters, 1):
        k = ko(rf'## {n}\. ', after=cur); cur = k
        seg(k, en(f'{L}. ', e0))
seg(ko(r'## 전문 용어'), F('Section0072'))
seg(ko(r'## 용어 설명'), F('Section0073'))
args.append('--ko-skip=^\\^\\^ 위나야 II|^## 칸다까')
args.append('--ko-skip=^:: .*위나야 II|')    # 판권지(끝까지)
args.append(f"--pin==0-{F('Section0038') - 1}")
args.append(f"--pin=={F('Section0074')}-{len(P) - 1}")
args.append('--seg-blocks')
# 뜻이 먼 문장끼리 억지로 짝짓지 않게 — 1:1 짝은 뜻 비슷함 0.4 넘을 때만 (DL-0078 과 같음)
args.append('--base=0.7')
# 내용 검수에서 틀린 짝으로 본 한국어 문장 — 짝 없음으로 (dl0079_spins.txt: '한국어 첫머리=' 한 줄에 하나)
for l in open(os.path.join(REPO, 'tools/parallel/dl0079_spins.txt'), encoding='utf-8'):
    if l.strip() and not l.startswith('#'): args.append('--spin=' + l.rstrip('\n'))
print('\n'.join(args))
