#!/usr/bin/env python3
"""영어 원서 PDF 에는 있는데 영어 화면(/en/)에 없는 글 찾기 — 새 책을 영어 화면에 올릴 때 꼭 돌림 (지침 2026-12-28).
  python3 tools/parallel/en_missing_pages.py <ID> 원서.pdf [첫 쪽-끝 쪽]
짝 자료(content/parallel/<ID>.en.json) + content/en-extra/<ID>.txt 의 글자와 PDF 글자층을 줄마다 견줌(부호·숫자·빈칸 무시).
글자가 없고 그림만 있는 쪽도 알림 — 스캔본·그림으로 된 표는 쪽 그림을 눈으로 볼 것."""
import json, re, sys, unicodedata, collections, os, pymupdf
ID, pdf = sys.argv[1:3]
def N(t):
    t = unicodedata.normalize('NFKD', t.replace('\u00ad', '')); return re.sub(r'[^a-z]', '', ''.join(c for c in t if not unicodedata.combining(c)).lower())
O = json.load(open(f'content/parallel/{ID}.en.json'))['orig']; f = f'content/en-extra/{ID}.txt'
X = open(f).read() if os.path.exists(f) else ''; done = {int(x) for x in re.findall(r'^@@ PDF (\d+)', X, re.M)}
J = N(''.join(re.sub(r'\[\^[^\]]*\]', '', o['t']) for o in O) + re.sub(r'^@@.*$', '', X, flags=re.M)); have = {o.get('pdf') for o in O} | done
d = pymupdf.open(pdf); a, b = map(int, sys.argv[3].split('-')) if len(sys.argv) > 3 else (1, len(d))
hd = collections.Counter(N(x) for p in d for x in p.get_text().split('\n')); bad = 0
for p in range(a, b + 1):
    ls = [x.strip() for x in d[p - 1].get_text().split('\n') if x.strip()]; m = []
    for x in ls:
        k = N(x)
        if len(k) < 9 or hd[k] > 4: continue
        g = [k[i:i + 8] for i in range(0, len(k) - 7, 4)]
        if sum(q not in J for q in g) > len(g) * .5: m.append(x)
    if m: bad += len(m); print(f'PDF {p}: 없는 줄 {len(m)}/{len(ls)}', [x[:50] for x in m[:3]])
    elif p not in have and len(N(''.join(ls))) < 60 and d[p - 1].get_images(): print(f'PDF {p}: 그림만 있는 쪽 — 눈으로 확인')
print(ID, '없는 줄', bad)
