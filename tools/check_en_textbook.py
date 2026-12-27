#!/usr/bin/env python3
"""영어 교재(/en/textbook/)가 미얀마어 교재(/my/textbook/)와 같은 문제·빈칸·정답·영상 자리를 갖는지 — npm run build 뒤에 돌림. 0 이어야 올림."""
import re, glob, os
bad = 0
for p in sorted(glob.glob('dist/my/textbook/*/*/index.html')):
    q = p.replace('/my/', '/en/', 1)
    if not os.path.exists(q): print('없음', q); bad += 1; continue
    a, b = open(p, encoding='utf-8').read(), open(q, encoding='utf-8').read()
    for nm, pat in (('입력 칸', 'class="tb-blank'), ('손글씨 칸', 'class="tb-tr"'), ('고르기', 'role="radiogroup"'), ('영상·소리', r'class="tb-media \w+" data-src="[^"]*'), ('그림', '<figure class="tb-fig"'), ('절', '<h2 '), ('정답', r'data-ans="[^"]*"[^>]*data-grp="[^"]*"')):
        x, y = re.findall(pat, a), re.findall(pat, b)
        if nm == '정답': f = lambda L: [re.sub(r'[\u1000-\u109f][\u1000-\u109f\s]*\(([^()]*)\)', r'\1', t) for t in L]; x, y = f(x), f(y)
        if x != y: print(p[17:-11], nm, len(x), len(y), [(i, j) for i, j in zip(x, y) if i != j][:2]); bad += 1
    # 고르기 정답은 보기 가운데 하나여야 함
    for g in re.findall(r'<div class="tb-ch.*?</div>', b, re.S):
        m = re.search(r'data-ans="([^"]*)"', g)
        if m and not any(o in re.sub('<[^>]+>', '', g) for o in m[1].split('|')): print(q, '정답이 보기에 없음', m[1]); bad += 1
print('확인할 곳', bad)
