#!/usr/bin/env python3
"""「법문집으로 배우는 한국어」 해설 자료 합치기·검사 (2026-12-19)
먼저: MY_DUMP=1 npm run build  → tools/out/my-talklearn/<ID>.units.json (해설을 만들 목록, 맨 앞 'title')
  python3 tools/my_talklearn_check.py <ID> show 81 105      # 잠언 81~105 원문·번역 보기
  python3 tools/my_talklearn_check.py <ID> merge 묶음.json…  # {열쇠: {sents, vocab, grammar}} 를 넣음(ko_check 는 저절로)
  python3 tools/my_talklearn_check.py <ID> check             # 검사
검사: 대역(nis) 한국어 조각을 이으면(빈칸·문장부호 빼고) 그 문장 한국어와 같은지, 미얀마어 칸에 한글이 없는지,
ko_check·문장 수, 단어장 품사 이름."""
import json, re, sys, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ID, cmd = sys.argv[1], sys.argv[2]
F = f'{R}/content/my-talklearn/{ID}.json'
UL = json.load(open(f'{R}/tools/out/my-talklearn/{ID}.units.json'))
U = {x['key']: x for x in UL}
POS = {'명사','동사','형용사','부사','대명사','의존명사','조사','관형사','수사','감탄사'}
ns = lambda s: re.sub(r'[\s.,!?…·“”‘’"\'()\-–—:;「」『』]', '', s or '')
load = lambda: json.load(open(F)) if os.path.exists(F) else {'_note': '', 'units': {}}
def save(D):
    D['units'] = {k: D['units'][k] for k in U if k in D['units']}
    json.dump(D, open(F, 'w'), ensure_ascii=False, indent=1); open(F, 'a').write('\n')
if cmd == 'show':
    a, b = int(sys.argv[3]), int(sys.argv[4])
    for x in UL:
        if x['n'] == 'title' and a == 0 or isinstance(x['n'], int) and a <= x['n'] <= b:
            print('##', x['n'], x['key'])
            for my, ko in x['rows']: print(' MY', my.replace('\n', ' / ')); print(' KO', ko.replace('\n', ' / '))
elif cmd == 'merge':
    D = load()
    for b in sys.argv[3:]:
        for k, v in json.load(open(b)).items(): D['units'][k] = {'ko_check': U[k]['rows'][0][1], **v}
    save(D); print('해설', len(D['units']), '/', len(U))
elif cmd == 'check':
    d = load()['units']; bad = 0
    for k, v in d.items():
        u = U.get(k)
        if not u: print(k, '목록에 없음'); bad += 1; continue
        if ns(v['ko_check']) != ns(u['rows'][0][1]): print(k, 'ko_check 다름'); bad += 1
        if len(v.get('sents', [])) != len(u['rows']): print(k, '문장 수', len(v.get('sents', [])), len(u['rows'])); bad += 1
        for i, (s, r) in enumerate(zip(v.get('sents', []), u['rows'])):
            j = ns(''.join(a for a, b in s['nis']))
            if j != ns(r[1]): print(k, i, '대역 이음 다름:\n  ', j, '\n  ', ns(r[1])); bad += 1
            for a, b in s['nis']:
                if not b.strip() or re.search('[가-힣]', b): print(k, i, '미얀마어 칸', a, b); bad += 1
        for w in v.get('vocab', []):
            if len(w) != 3 or w[2] not in POS or re.search('[가-힣]', w[1]): print(k, '단어', w); bad += 1
        for g in v.get('grammar', []):
            if not g.get('pt') or not g.get('my'): print(k, '문법', g.get('pt')); bad += 1
    print('해설', len(d), '/', len(U), '· 문제', bad); sys.exit(1 if bad else 0)
