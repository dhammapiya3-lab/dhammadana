#!/usr/bin/env python3
"""원서 각주 바로잡기 — 이름 붙이기·본문 각주 표시 잇기·합쳐진 각주 나누기 (운영자 요청, 2026-12-05 — 지침 '원서 대조 짝 검사' ③)

    python3 tools/parallel/ofn_fix.py <책 ID> <말> [--write]

짝짓기(align.py·run_<id>.sh)를 다시 돌린 뒤에도 늘 이 도구를 다시 돌린다 (fix_heads.py 다음).
할 일은 tools/parallel/ofn_<ID>.<말>.tsv (탭으로 나눈 줄, # 는 설명):

  name   <원서 문단>  <이름>  <글 첫머리>          각주 문단 앞에 '[^이름]: ' (글 첫머리로 같은 문단인지 확인)
  mark   <원서 문단>  <이름>  <바로 앞 글>  [del]   본문 문단에서 '바로 앞 글' 뒤에 [^이름] 을 넣음 — del 이면 그 자리의 '*' 한 글자를 표시로 바꿈
  split  <원서 문단>  <이름>  <나눌 글 첫머리>      한 문단에 합쳐진 두 각주를 나눔 — 뒤 각주가 새 문단 '[^이름]: …' (같은 쪽)
  append <원서 문단>  <글>                          잘린 각주 끝에 글을 이어 붙임 (인쇄본에 있는데 글 뽑기에서 빠진 줄)
  kind   <원서 문단>  <종류>  <글 첫머리>           문단 종류를 바꿈 (예: 각주로 잘못 든 서명 줄 → pq)
  attach <원서 문단>  [next]                         짝 묶음에 들지 않은 원서 문단(각주로 잘못 본 본문 등)을 앞(없으면 뒤, next 면 뒤) 원서 문단의 묶음에 넣어 보이게 (문장 짝은 만들지 않음)
  sub    <원서 문단>  <글>  <바꿀 글>                짝짓기에 들지 않은 문단의 글자 인식 잘못을 인쇄본대로 (예: 여는 따옴표를 * 로 읽은 것)
  orphan-sup                                       풀이가 없는 [^n] 표시(쪽·줄 번호 위첨자를 각주 표시로 잘못 본 것 — '279[^23]')를 위첨자 숫자 ²³ 로

원서 글자는 그대로 — 각주 표시([^…])만 더하거나 '*' 를 표시로 바꾸고, 짝 자료의 글자 자리(s.or)를 함께 옮김.
이름 규칙(app.js ofnLab·ofnSup): 'p26-1' → 위첨자 '1'(쪽마다 번호가 1부터인 책), '*3' → 위첨자 '*', 'e12' → 미주 12.
"""
import json, re, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
b, lang = sys.argv[1], sys.argv[2]
W = '--write' in sys.argv
path = f'{ROOT}/content/parallel/{b}.{lang}.json'
spec = f'{ROOT}/tools/parallel/ofn_{b}.{lang}.tsv'
d = json.load(open(path)); O = d['orig']
SUP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')


def shift(i, pos, delta, old=0):
    """원서 문단 i 의 [pos, pos+old) 글이 길이 old+delta 의 글로 바뀜 — 짝 자료의 모든 s.or 범위를 옮김.
    넣기(old=0): pos 와 그 뒤 자리는 모두 delta 만큼 (끝이 pos 인 범위는 표시를 품음).
    바꾸기('*' → 표시): 바뀐 글 안에서 시작하는 범위는 표시 앞에서, 끝나는 범위는 표시 뒤에서."""
    new = old + delta
    def mv(p, end):
        if old == 0: return p + delta if p >= pos else p
        if p <= pos: return p
        if p >= pos + old: return p + delta
        return pos + new if end else pos
    for g in d['groups']:
        for s in g.get('s', []):
            for x in s.get('or', []):
                if x[0] != i: continue
                x[1], x[2] = mv(x[1], False), mv(x[2], True)


def insert_para(at, p):
    """원서 문단 at 자리에 새 문단 — 뒤 번호를 모두 하나씩 밀기"""
    O.insert(at, p)
    for g in d['groups']:
        g['or'] = [i + (i >= at) for i in g.get('or', [])]
        for s in g.get('s', []):
            for x in s.get('or', []): x[0] += x[0] >= at
    if d.get('fn'): d['fn'] = {k: v + (v >= at) for k, v in d['fn'].items()}


def need(i, head):
    t = re.sub(r'^\[\^[^\]]+\]:\s*', '', O[i]['t'])
    if not t.startswith(head): sys.exit(f'멈춤: 원서 {i} 가 "{head}" 로 시작하지 않음 — {O[i]["t"][:60]!r}')


n = 0
ops = [l.rstrip('\n').split('\t') for l in open(spec, encoding='utf-8') if l.strip() and not l.startswith('#')] if os.path.exists(spec) else []
# split 은 번호를 밀므로 큰 번호부터, 다른 일은 split 뒤에 (번호는 split 하기 전 번호로 적음)
splits = sorted([o for o in ops if o[0] == 'split'], key=lambda o: -int(o[1]))
added = []
for _, i, lab, head in splits:
    i = int(i); t = O[i]['t']
    done = next((j for j, o in enumerate(O) if o['t'].startswith(f'[^{lab}]:')), None)
    if done is not None: added.append(done - 1); continue   # 이미 나눔 — 번호 밀림만 셈
    k = t.find(head)
    if k <= 0: sys.exit(f'멈춤: 원서 {i} 에서 "{head}" 를 찾지 못함')
    O[i]['t'] = t[:k].rstrip()
    insert_para(i + 1, {**{x: y for x, y in O[i].items() if x != 't'}, 't': f'[^{lab}]: ' + t[k:]}); n += 1
    added.append(i)
    print(f'나눔 원서 {i}: …{t[:k].rstrip()[-30:]!r} | [^{lab}]: {t[k:][:40]!r}')
newi = lambda i: i + sum(1 for a in added if a < i)
for o in ops:
    if o[0] == 'split': continue
    if o[0] == 'orphan-sup':
        labs = {m.group(1) for p in O if p['k'] == 'fn' for m in [re.match(r'\[\^([^\]]+)\]:', p['t'])] if m}
        for i, p in enumerate(O):
            if p['k'] == 'fn': continue
            while True:
                m = next((m for m in re.finditer(r'\[\^(\d+)\](?!:)', p['t']) if m.group(1) not in labs), None)
                if not m: break
                r = m.group(1).translate(SUP)
                p['t'] = p['t'][:m.start()] + r + p['t'][m.end():]; shift(i, m.start(), len(r) - (m.end() - m.start()), m.end() - m.start()); n += 1
                print(f'위첨자 원서 {i}: …{p["t"][max(0, m.start() - 20):m.start() + len(r) + 5]!r}')
        continue
    i = newi(int(o[1])); p = O[i]
    if o[0] == 'name':
        lab, head = o[2], o[3]
        if p['t'].startswith(f'[^{lab}]:'): continue
        need(i, head)
        if re.match(r'\[\^[^\]]+\]:', p['t']): sys.exit(f'멈춤: 원서 {i} 에 이미 다른 이름 — {p["t"][:30]!r}')
        p['t'] = f'[^{lab}]: ' + p['t']; p['k'] = 'fn'; n += 1   # 각주 문단은 짝짓기에 들지 않으므로 글자 자리를 옮길 것이 없음
    elif o[0] == 'mark':
        lab, ctx = o[2], o[3]; dl = len(o) > 4 and o[4] == 'del'
        if f'[^{lab}]' in p['t']: continue
        k = 0 if ctx == '^' else p['t'].find(ctx)
        if ctx == '^': ctx = ''
        elif k < 0 or p['t'].find(ctx, k + 1) >= 0: sys.exit(f'멈춤: 원서 {i} 에서 "{ctx}" 가 한 곳이 아님')
        at = k + len(ctx); mk = f'[^{lab}]'
        if dl:
            j = at
            while j < len(p['t']) and p['t'][j] == ' ': j += 1
            if j >= len(p['t']) or p['t'][j] not in '*∗': sys.exit(f'멈춤: 원서 {i} "{ctx}" 뒤에 * 가 없음')
            # '… Dhatu * When' → '… Dhatu[^*3] When' : 표시 앞 빈칸과 * 를 표시로
            old = p['t'][at:j + 1]
            p['t'] = p['t'][:at] + mk + p['t'][j + 1:]
            shift(i, at, len(mk) - len(old), len(old))
        else:
            p['t'] = p['t'][:at] + mk + p['t'][at:]; shift(i, at, len(mk))
        n += 1; print(f'표시 원서 {i}: …{p["t"][max(0, at - 30):at + len(mk) + 15]!r}')
    elif o[0] == 'append':
        if p['t'].rstrip().endswith(o[2].strip()): continue
        p['t'] = p['t'].rstrip() + ' ' + o[2].strip(); n += 1
    elif o[0] == 'attach':
        if any(i in g.get('or', []) for g in d['groups']): continue
        prv = lambda: next((g for g in d['groups'] if i - 1 in g.get('or', []) and not g.get('toc')), None)
        g = (None if len(o) > 2 and o[2] == 'next' else prv()) or next((g for g in d['groups'] if i + 1 in g.get('or', []) and not g.get('toc')), None)
        if not g: sys.exit(f'멈춤: 원서 {i} 앞뒤 문단의 묶음이 없음')
        g['or'] = sorted(g['or'] + [i]); n += 1
    elif o[0] == 'sub':
        if o[3] in p['t'] and o[2] not in p['t']: continue
        if any(x[0] == i for g in d['groups'] for s in g.get('s', []) for x in s.get('or', [])): sys.exit(f'멈춤: 원서 {i} 는 문장 짝에 들어 있어 sub 로 바꿀 수 없음')
        if p['t'].count(o[2]) != 1: sys.exit(f'멈춤: 원서 {i} 에서 "{o[2]}" 가 한 곳이 아님')
        p['t'] = p['t'].replace(o[2], o[3]); n += 1
    elif o[0] == 'kind':
        if p['k'] != o[2]: need(i, o[3]); p['k'] = o[2]; n += 1
# 확인: 짝 범위가 문단 안에 있는지
for g in d['groups']:
    for s in g.get('s', []):
        for x in s.get('or', []):
            assert 0 <= x[1] <= x[2] <= len(O[x[0]]['t']), (x, O[x[0]]['t'][:40])
print(f'{b} {lang}: 바꾼 곳 {n}' + ('' if W else ' (미리 보기 — --write 로 저장)'))
if W and n: json.dump(d, open(path, 'w'), ensure_ascii=False, separators=(',', ':'))
