#!/usr/bin/env python3
"""불교 용어 사전 — 글 속 용어 찾기에서 '용어 + 한글'이 실은 다른 보통 낱말인 곳(바구 → 바구니, 까마 → 까마귀) 후보 찾기.
(운영자 요청 2026-12-20 — 하나씩이 아니라 원리적으로)

쓰는 법: npm run build 뒤  python3 tools/terms_notnext.py   (처음 한 번 pip install kiwipiepy)
  → tools/out/terms_notnext.tsv  [표기, 더 긴 낱말, 책에 나온 횟수, 책 수, 용어, 보기 글]
화면(public/assets/terms.js mark·find)과 같은 규칙으로 책 본문에서 용어를 찾고(긴 표기부터, 앞 글자가 한글이 아닌 곳),
바로 뒤에 한글이 붙은 곳을 형태소 분석기(kiwi)로 나눠, 용어 자리에서 시작하는 낱말이 용어보다 길면 후보로 둠.
그다음 표기를 kiwi 사용자 낱말(-3 점)로 넣고도 더 긴 낱말이 그대로 남는 것(사전에 있는 보통 낱말)만 남기고,
'-자·-력·-하다'처럼 용어 뜻이 그대로 든 꼴은 뺌. 결과는 확인할 곳 — 읽어 보고 실제로 다른 낱말인 것만
content/terms-notnext.json 에 {표기: [뒤에 오는 글]} 으로 넣는다(운영자 확인 뒤). 이미 넣은 것은 결과에서 뺌.
같은 글자가 다른 한자말인 것(수계 受戒/水界, 의문 疑問/意門)은 뒤 글자로 못 가리므로 용어 자료 쪽에서 고친다.
"""
import json, glob, re, collections, os
from kiwipiepy import Kiwi
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
idx = json.load(open(R + 'dist/terms/idx.json'))
NN = json.load(open(R + 'content/terms-notnext.json')) if os.path.exists(R + 'content/terms-notnext.json') else {}
forms = {}
for e in idx:
    for f in set((e.get('forms') or []) + [str(e.get('ko') or '').split(' · ')[0]]):
        if f and len(f) > 1:
            forms.setdefault(f, e['i'])
            if re.search(r'\s', f): forms.setdefault(re.sub(r'\s+', '', f), e['i'])
F = sorted(forms, key=len, reverse=True)
H = re.compile('[가-힣]')
SUF = set('자 력 체 법 처 심 감 물 품 들 적 성 원 계 식 국 장 행 히 로 시 승 상 생 인 부 사 과 문 회 소 대 지 가 화 주 실 학 론 관 경 기 도 전 후 중 간 내 외 쪽 님 씨 께 분 꾼 제 용 류 형 비'.split())
SUF2 = {'하', '되', '시키', '스럽', '답', '롭', '다운', '스러운', '하게', '적인', '대로', '껏', '속', '따라'}
kiwi = Kiwi()
cand = collections.defaultdict(lambda: [0, set(), []])
clean = lambda s: re.sub(r'[*°@=§{}^~|>%:#]+', ' ', re.sub(r'\[\^[^\]]*\]', '', s))
for fp in sorted(glob.glob(R + 'content/texts/*.json')):
    bid = os.path.basename(fp)[:-5]
    for t in re.split(r'\n+', clean(json.load(open(fp)).get('body', ''))):
        if len(t) < 2: continue
        used = bytearray(len(t)); hits = []
        for f in F:
            if len(f) > len(t): continue
            k = 0
            while (k := t.find(f, k)) >= 0:
                if not (k > 0 and H.match(t[k - 1])) and not any(used[k:k + len(f)]):
                    for j in range(k, k + len(f)): used[j] = 1
                    hits.append((k, f))
                k += len(f)
        hits = [h for h in hits if h[0] + len(h[1]) < len(t) and H.match(t[h[0] + len(h[1])])
                and not any(t[h[0] + len(h[1]):].startswith(x) for x in NN.get(h[1], []))]
        if not hits: continue
        toks = kiwi.tokenize(t)
        for k, f in hits:
            e = k + len(f)
            for tk in toks:
                if tk.start == k and tk.end > e and tk.form.startswith(f) and tk.tag[0] in 'NVM':
                    c = cand[(f, tk.form)]; c[0] += 1; c[1].add(bid)
                    if len(c[2]) < 2: c[2].append(t[max(0, k - 12):e + 12])
                    break
k2 = Kiwi()
for f in {f for f, _ in cand}: k2.add_user_word(f, 'NNP', -3)
rows = []
for (f, lw), (n, b, ex) in cand.items():
    rest = lw[len(f):]
    if (len(rest) == 1 and rest in SUF) or rest in SUF2: continue
    tk = k2.tokenize(lw)
    if not (tk and len(tk[0].form) > len(f) and tk[0].form.startswith(f)): continue
    rows.append((f, lw, n, len(b), idx[forms[f]]['hd'], ' / '.join(ex)))
rows.sort(key=lambda r: -r[2])
os.makedirs(R + 'tools/out', exist_ok=True)
with open(R + 'tools/out/terms_notnext.tsv', 'w') as w:
    w.write('표기\t더 긴 낱말\t횟수\t책 수\t용어\t보기\n')
    for r in rows: w.write('\t'.join(map(str, r)) + '\n')
print(f'후보 {len(rows)}개 → tools/out/terms_notnext.tsv')
