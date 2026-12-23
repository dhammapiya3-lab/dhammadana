"""짝짓기에서 빠진 소제목 짝을 손으로 더함 (2026-12-23) — 목록 tools/parallel/addpair_<ID>.<말>.tsv: 한국어 문단 열쇠 ⇥ 한국어 소제목 ⇥ 원서 문단 번호 ⇥ 원서 소제목
쓰는 법: npm run build 뒤 python3 tools/parallel/addpairs.py <ID> <말> [--write]  (짝짓기를 다시 돌리면 이것도 다시, 이미 있는 짝은 건너뜀)"""
import json, re, sys
bid, lang = sys.argv[1:3]; f = f'content/parallel/{bid}.{lang}.json'
raw = open(f, encoding='utf-8').read(); D = json.loads(raw)
P = [[ '\n'.join(l.strip() for l in x.strip().split('\n')) for x in re.split(r'\n\s*\n', p['text'] or '') if x.strip()] for p in json.load(open(f'dist/texts/{bid}.json', encoding='utf-8'))['pages']]
key = lambda k: tuple(map(int, k.split(':')))
usedo = {i for g in D['groups'] for i in g['or']}; usedk = {k for g in D['groups'] if g['or'] for k in g['ko']}; n = 0
for l in open(f'tools/parallel/addpair_{bid}.{lang}.tsv', encoding='utf-8'):
    if not l.strip() or l[0] == '#': continue
    k, kt, i, ot = l.rstrip('\n').split('\t'); i = int(i); a, b = key(k); t = P[a - 1][b]; o = D['orig'][i]['t']
    if i in usedo and k in usedk: print('이미 있음', k); continue
    if t != '## ' + kt or o != ot or i in usedo or k in usedk: sys.exit(f'다름: {k} {t!r} / {i} {o!r}')
    G = D['groups']; at = next((x for x, g in enumerate(G) if g['ko'] and key(g['ko'][0]) > (a, b)), len(G))
    G[:] = [g for g in G if not (g['ko'] == [k] and not g['or'])]; at = next((x for x, g in enumerate(G) if g['ko'] and key(g['ko'][0]) > (a, b)), len(G))
    G.insert(at, {'ko': [k], 'or': [i], 'hd': 1, 's': [{'ko': [[k, 3, len(t)]], 'or': [[i, 0, len(o)]], 'sc': 1.0}]}); n += 1; print('더함', k, kt, '↔', ot)
if '--write' in sys.argv and n: open(f, 'w', encoding='utf-8').write(json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ('\n' if raw.endswith('\n') else ''))
print(n, '곳')
