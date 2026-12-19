"""『위나야 I』(DL-0078) ↔ BMC I 짝짓기 경계·손 짝 만들기 (2026-12-20) — run_dl0078.sh 가 부름, 한 줄에 align.py 인자 하나

- 장마다(담마와 위나야·빠띠목카·닛사야·환계·빠라지까 …·아디까라나사마타·부록 1~11·참고 문헌) 그리고 **계율마다**(빠라지까 1 ~ 세키야, 207개)
  한국어 소제목 ↔ 원서 규칙 제목(h3·h4 id Pr1·Sg1·NP1·Pc1·Pd1·Sk1 …)을 경계(--seg)로 — 그 경계를 넘어 짝짓지 않음.
  한국어 계율 소제목과 원서 규칙 id 는 갈래(빠라지까·상가디세사 …)마다 차례대로 맞춤(수가 다르면 멈춤).
- 원서에 없는 한국어 부분(--ko-skip): 속표지·일러두기·목차, '위나야(계율)에 대한 질문과 대답 허락'·'니다눗데소(서언)', 부록 12 '인도 달력', 판권지.
- 한국어판에 없는 원서 부분(--pin '=원서'): 속표지·판권·머리말(Preface)·줄임말, Addendum.
- 원서 차례: Rule Index(원서는 Glossary 뒤) ↔ 한국어 부록 11 '계율 주제별 찾아보기' — 한국어판 차례대로 Glossary 를 맨 뒤로 옮김(--move).
- 첫 장 머리 인용(“아난다여, …” DN 16) ↔ 원서 Quotation 쪽.
"""
import sys, re, json, os
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, 'tools/parallel'))
T = json.load(open(os.path.join(REPO, 'content/texts/DL-0078.json')))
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
A = json.load(open(os.path.join(REPO, 'tools/out/parallel/DL-0078.en.anchors.json')))
P = json.load(open(os.path.join(REPO, 'tools/out/parallel/DL-0078.en.paras.json')))
F = lambda f: A['file:' + f + '.html']


def ko(rx, n=1):
    L = [k for k, t in KO if re.match(rx, t)]
    if len(L) < n: sys.exit('한국어 문단 못 찾음: ' + rx)
    return L[n - 1]


args = []
seg = lambda k, o: args.append(f'--seg={k}={o}')
# 장
seg(ko(r'## 담마와 위나야'), F('Section0006'))
seg(ko(r'## 빠띠목카'), F('Section0007'))
seg(ko(r'## 닛사야'), F('Section0008'))
seg(ko(r'## 환계'), F('Section0009'))
seg(ko(r'## 빠라지까'), F('Section0010'))
# 계율마다
CLS = [('Pr', r'## 빠라지까', r'## 상가디세사'), ('Sg', r'## 상가디세사', r'## 아니야따'), ('Ay', r'## 아니야따', r'## 닛삭기야 빠찟띠야'),
       ('NP', r'## 닛삭기야 빠찟띠야', r'## 빠찟띠야'), ('Pc', r'## 빠찟띠야', r'## 빠띠데사니야'), ('Pd', r'## 빠띠데사니야', r'## 세키야'),
       ('Sk', r'## 세키야', r'## 아디까라나사마타')]
keys = [k for k, _ in KO]
# 계율 경계로 쓰지 않는 한국어 소제목: 766:11 '## Ratanasikkhāpadaṃ' — 빠찟띠야 83 계목 빠알리 바로 뒤에 빈 줄 둘과 함께 놓인 제목(84번 '귀중품' 소제목은 770:12)
SKIPH = {'766:11'}
assert dict(KO)['766:11'] == '## Ratanasikkhāpadaṃ'
for c, a, b in CLS:
    i0, i1 = keys.index(ko(a)), keys.index(ko(b))
    kr = [k for k, t in KO[i0:i1] if t.startswith('## ') and ('학습 계' in t or 'sikkhāpada' in t) and k not in SKIPH]
    er = {int(k[len(c):]): v for k, v in A.items() if re.fullmatch(c + r'\d+', k)}
    if c != 'Pr': seg(ko(a), F({'Sg': 'Section0011', 'Ay': 'Section0012', 'NP': 'Section0013', 'Pc': 'Section0016', 'Pd': 'Section0025', 'Sk': 'Section0026'}[c]))
    # 한국어 소제목 뒤 계목 빠알리 '**N. Yo pana …' 의 번호 N 으로 원서 규칙 id 를 찾음 — 세키야는 원서가 '1 [2]' 처럼 두 계율을 묶고
    # 한국어판도 1·3·5 … 로 묶어 둠, 원서에 그 번호의 제목이 없으면(한국어 62 ↔ 원서 '61 [62]') 경계를 두지 않음
    used = 0
    for k in kr:
        i = keys.index(k)
        num = next((int(re.match(r'\**\s*(\d+)\.', KO[j][1]).group(1)) for j in range(i + 1, min(i + 8, len(KO))) if re.match(r'\**\s*\d+\.', KO[j][1])), None)
        if num is None: sys.exit(f'{c}: 계목 번호 못 찾음 {k}')
        if num in er: seg(k, er[num]); args.append(f'--pin={k}={er[num]}'); used += 1   # 계율 소제목 ↔ 원서 규칙 번호 제목('4'·'5 [6]')
        else: print(f'# {c} {num}: 원서에 따로 제목 없음 — 경계 없음 ({k})', file=sys.stderr)
    print(f'# {c}: 한국어 계율 소제목 {len(kr)} / 원서 {len(er)} / 경계 {used}', file=sys.stderr)
seg(ko(r'## 아디까라나사마타'), F('Section0027'))
seg(ko(r'## 부록'), F('Section0028'))
for n, rom in enumerate(['I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X'], 1):
    seg(ko(rf'## {n}\. '), A['appendix' + rom])
seg(ko(r'## 11\. 계율 주제별'), F('Section0030'))
seg(ko(r'## 참고 문헌'), F('Section0031'))
# 원서에 없는 한국어 부분
args.append('--ko-skip=^\\^\\^ 위나야 I|^## 담마와 위나야')
args.append('--ko-skip=^## 위나야\\(계율\\)에 대한 질문|^## 빠라지까')
args.append('--ko-skip=^## 12\\. 인도 달력|^## 참고 문헌')
# 원서 차례 바꾸기: Glossary(Section0029)를 맨 뒤로 — 한국어판은 부록 11(Rule Index) → 참고 문헌 → 용어 해설
args.append(f"--move={F('Section0029')}-{F('Section0030') - 1}>end")
# 한국어판에 없는 원서: 속표지~머리말 (인용 쪽 빼고), Addendum
q0 = F('Section0003')
args.append(f'--pin==0-{q0}+{q0 + 2}-{F("Section0006") - 1}')
args.append(f"--pin=={F('Section0029')}+{F('Section0029') + 1}")
args.append(f"--pin=={F('Section0032')}-{len(P) - 1}")
# 첫 머리 인용 ↔ Quotation 쪽
args.append(f'--pin={ko(r"“아난다여, ‘이제 가르침은")}={q0 + 1}')
# 용어 해설 — '**가루 담마 Garu-dhamma** : 풀이' 를 원서 Glossary 낱말로
args.append('--gl-start=^## 용어 해설'); args.append('--gl-sp'); args.append('--gl-end=^:: \\*\\*위나야 I')
args.append('--seg-blocks')
# 계율 소제목은 짝짓기에서 빼고(위 --pin 으로 원서 규칙 번호 제목과 따로 짝) — 넣어 두면 번호만 있는 원서 제목이 한국어 계목 빠알리('**4. Yo pana …**')와 짝지어졌음
args.append("--ko-none=^## (‘.*’ 학습 계|[A-ZĀ][^ ]*sikkhāpadaṃ$)")
args.append('--en-drop=^\\d{1,2}( \\[\\d{1,2}\\])?$')
# 한국어판에 원서에 없는 글(율장 숫따 위방가 이야기·계목 빠알리 등)이 많아, 뜻이 먼 문장끼리 억지로 짝짓지 않게: 1:1 짝은 뜻 비슷함 0.4 넘을 때만(0.7 − 건너뛰기 둘 0.3)
args.append('--base=0.7')
# 내용 검수에서 틀린 짝으로 본 한국어 문장 — 짝 없음으로 (dl0078_spins.txt: '한국어 첫머리=' 한 줄에 하나)
for l in open(os.path.join(REPO, 'tools/parallel/dl0078_spins.txt'), encoding='utf-8'):
    if l.strip() and not l.startswith('#'): args.append('--spin=' + l.rstrip('\n'))
print('\n'.join(args))
