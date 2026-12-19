#!/usr/bin/env python3
"""「법문집으로 배우는 한국어」 해설 자료 합치기·검사 (2026-12-19)
먼저: MY_DUMP=1 npm run build  → tools/out/my-talklearn/<ID>.units.json (해설을 만들 목록, 맨 앞 'title')
  python3 tools/my_talklearn_check.py <ID> show 81 105      # 잠언 81~105 원문·번역 보기
  python3 tools/my_talklearn_check.py <ID> merge 묶음.json…  # {열쇠: {sents, vocab, grammar}} 를 넣음(ko_check 는 저절로)
      낱말은 [낱말] 만 적으면 앞 해설(이 책 → 다른 책)의 [낱말, 뜻, 품사] 를, 문법은 my 를 비우면 앞 해설의 설명을 채움.
      이미 있는 문법 이름에 다른 설명을 적어도 처음 설명으로 바꿈(운영자 규칙: 같은 문법 이름 = 같은 설명).
  python3 tools/my_talklearn_check.py <ID> check             # 검사
검사: 대역(nis) 한국어 조각을 이으면(빈칸·문장부호 빼고) 그 문장 한국어와 같은지, 미얀마어 칸에 한글이 없는지,
ko_check·문장 수, 단어장 품사 이름, 같은 낱말의 품사가 하나인지, 같은 문법 이름의 설명이 하나인지(2026-12-19)."""
import json, re, sys, os
# 낱말·문법은 잠언 끝(vocab·grammar) 또는 문장마다(sents[].vocab·grammar — 2026-12-19 운영자 요청) — 둘 다 읽음
# 문장마다 낱말은 [기본형, 뜻, 품사, 문장 속 꼴, 풀이, 로마자] 도 됨
# 해설 말투는 원서를 따름(운영자 결정 2026-12-19) — 책 파일의 _register('spoken' 구어체 | 'written' 문어체).
# 같은 문법 이름 = 같은 설명은 한 책 안에서만, 다른 책 설명은 말투가 같은 책에서만 가져옴.
# 바꾸는 동안에는 문장마다 해설(새 꼴)과 잠언 끝 해설(옛 꼴)을 따로 견줌.
NEW = lambda u: any(s.get('vocab') or s.get('grammar') for s in u.get('sents', []))
VOC = lambda u: list(u.get('vocab', [])) + [w for s in u.get('sents', []) for w in s.get('vocab', [])]
GRA = lambda u: list(u.get('grammar', [])) + [g for s in u.get('sents', []) for g in s.get('grammar', [])]
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
ID, cmd = sys.argv[1], sys.argv[2]
F = f'{R}/content/my-talklearn/{ID}.json'
UL = json.load(open(f'{R}/tools/out/my-talklearn/{ID}.units.json'))
U = {x['key']: x for x in UL}
POS = {'명사','동사','형용사','부사','대명사','의존명사','조사','관형사','수사','감탄사'}
ns = lambda s: re.sub(r'[\s.,!?…·“”‘’"\'()\-–—:;「」『』]', '', s or '')
load = lambda: json.load(open(F)) if os.path.exists(F) else {'_note': '', '_register': None, 'units': {}}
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
    D = load(); V, G = {}, {}
    def learn(u):
        for w in VOC(u):
            if len(w) >= 3: V.setdefault(w[0], w[:3])
        for g in GRA(u):
            if g.get('my'): G.setdefault(g['pt'], g['my'])
    import glob
    for u in D['units'].values(): learn(u)
    for f in sorted(glob.glob(f'{R}/content/my-talklearn/*.json')):
        if f != F:
            O = json.load(open(f))
            if O.get('_register') != D.get('_register'): continue
            for u in O.get('units', {}).values(): learn(u)
    miss = 0
    for b in sys.argv[3:]:
        B = json.load(open(b))
        for v in B.values(): learn(v)
        for k, v in B.items():
            vv = []
            for w in v.get('vocab', []):
                if len(w) == 1 and w[0] not in V: print(k, '낱말 뜻 없음', w[0]); miss += 1; continue
                vv.append(list(V[w[0]]) if len(w) == 1 else w)
            v['vocab'] = vv
            gg = []
            for g in v.get('grammar', []):
                if g['pt'] not in G: print(k, '문법 설명 없음', g['pt']); miss += 1; continue
                gg.append({'pt': g['pt'], 'my': G[g['pt']], 'ex': g.get('ex', '')})
            v['grammar'] = gg
            D['units'][k] = {'ko_check': U[k]['rows'][0][1], **v}
    if miss: print('빠진 것', miss, '— 넣지 않음'); sys.exit(1)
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
        if NEW(v):  # 문장마다 꼴: 문장마다 로마자, 낱말 6칸
            for i, s in enumerate(v.get('sents', [])):
                if not s.get('rom') or re.search('[가-힣]', s['rom']): print(k, i, '로마자 없음·한글 섞임'); bad += 1
                for w in s.get('vocab', []):
                    if len(w) != 6 or not w[5] or re.search('[가-힣]', w[5]): print(k, i, '낱말 6칸 아님', w[0]); bad += 1
        for w in VOC(v):
            if len(w) not in (3, 5, 6) or w[2] not in POS or re.search('[가-힣]', w[1]): print(k, '단어', w); bad += 1
        for g in GRA(v):
            if not g.get('pt') or not g.get('my'): print(k, '문법', g.get('pt')); bad += 1
    P, GMS = {}, {True: {}, False: {}}
    for k, v in d.items():
        GM = GMS[NEW(v)]
        for w in VOC(v):
            if w[0] in P and P[w[0]] != w[2]: print(k, '품사가 앞과 다름', w[0], P[w[0]], w[2]); bad += 1
            P.setdefault(w[0], w[2])
        for g in GRA(v):
            if g.get('pt') in GM and GM[g['pt']] != g.get('my'): print(k, '문법 설명이 앞과 다름', g['pt']); bad += 1
            GM.setdefault(g.get('pt'), g.get('my'))
    print('해설', len(d), '/', len(U), '· 문제', bad); sys.exit(1 if bad else 0)
