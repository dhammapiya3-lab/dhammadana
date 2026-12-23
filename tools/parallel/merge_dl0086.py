"""DL-0086 원서 대조 — 두 원서를 따로 짝지은 결과를 짝 자료 하나로 합침 (운영자 요청, 2026-12-24). run_dl0086.sh 가 부름.

  python3 tools/parallel/merge_dl0086.py
  tools/out/parallel/DL-0086.v1.my.json (첫째 글 ↔ 『ဝိပဿနာအလုပ်ပေးတရားတော်』) + DL-0086.v2.my.json (둘째 글 ↔ 『လမ်းခင်းစကားစု』)
  → content/parallel/DL-0086.my.json — 원서 문단은 첫째 글 것이 앞, 둘째 글 원서 번호는 첫째 글 문단 수만큼 밀림. 글자·짝은 그대로."""
import os, json, copy
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A, B = (json.load(open(f'{REPO}/tools/out/parallel/DL-0086.v{v}.my.json', encoding='utf-8')) for v in (1, 2))
n = len(A['orig']); D = {**B, 'title': f"{A['title']} · {B['title']}", 'by': f"{A['by']} · {B['by']}"}
for v, x in ((1, A), (2, B)):
    for o in x['orig']: o['vol'] = v
assert not A.get('fn') and not B.get('fn') and not A.get('toc') and not B.get('toc')
G = copy.deepcopy(B['groups'])
for g in G:
    g['or'] = [i + n for i in g['or']]
    for s in g.get('s', []): s['or'] = [[i + n, a, b] for i, a, b in s['or']]
known = {'ko', 'or', 'ka', 'pin', 'note', 's', 'rg', 'toc', 'gl', 'after'}
assert all(set(g) <= known for g in A['groups'] + B['groups']), [set(g) - known for g in A['groups'] + B['groups'] if set(g) - known][:3]
ka = {k for g in A['groups'] for k in g['ko']}; kb = {k for g in B['groups'] for k in g['ko']}
assert not ka & kb, ka & kb
D['orig'] = A['orig'] + B['orig']; D['groups'] = A['groups'] + G
json.dump(D, open(f'{REPO}/content/parallel/DL-0086.my.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('합침 — 원서 문단', n, '+', len(B['orig']), '· 문장 짝', *(sum(1 for g in x['groups'] for s in g['s'] if s['ko'] and s['or']) for x in (A, B)))
