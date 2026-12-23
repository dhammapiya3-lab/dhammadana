#!/usr/bin/env python3
"""「법문집으로 배우는 한국어」 — 앞에서 나온 낱말·문법도 문장마다 다시 넣기 (운영자 요청 2026-12-20 '겹치더라도 하나 하나 다시', '사이트에서는 반복해서 공부할 수 있게')

  MY_DUMP=1 npm run build                       # tools/out/my-talklearn/<ID>.units.json (문장 글)
  python3 tools/my_talklearn_repeat.py <ID>     # 미리 보기 → tools/out/my-talklearn/<ID>.repeat.tsv
  python3 tools/my_talklearn_repeat.py <ID> --write
  python3 tools/my_talklearn_check.py <ID> check   # 문제 0

낱말: 책에서 처음 나온 해설(뜻·품사·로마자)을 그대로 쓰고, 이 문장의 꼴('없을 = 없다 + -을')과 짧은 풀이(뜻 + 붙은 어미 뜻)만 새로.
      형태소 분석(kiwipiepy)으로 문장의 낱말을 찾아 책 단어장의 기본형과 품사가 맞을 때만 넣는다(같은 꼴 다른 품사는 넣지 않음).
문법: 책에서 쓴 문법 이름마다 처음 보기 글의 문법 형태소(조사·어미·것·수·하다·있다…)를 '꼴'로 뽑아, 문장에 그 꼴이 있으면 넣는다
      (설명은 처음 설명 그대로, 보기는 그 문장 대역 조각을 이은 말). 같은 꼴의 다른 이름은 많이 쓴 이름 하나만.
이미 있는 낱말·문법(손으로 쓴 것)은 그대로 두고 빠진 것만 더한 뒤, 문장 속 자리 차례로 늘어놓는다. 넣은 문법에는 'a': 1 (두 번 돌려도 같게 — 꼴은 손으로 쓴 것에서만 뽑음).
손으로 고친 자동 문법은 'a' 를 지우면 손 해설로 침.
화면은 모두 보이고, 내려받기 파일(PDF·DOCX·TXT)은 다시 나온 것을 '앞에서 배움'·'앞 해설 참고' 한 줄로 줄인다(my_talklearn_export.py).
"""
import json, re, sys, os, unicodedata, collections
sys.path.insert(0, os.path.dirname(__file__))
from kiwipiepy import Kiwi
K = Kiwi()
ID = sys.argv[1]; WRITE = '--write' in sys.argv
P = f'content/my-talklearn/{ID}.json'
D = json.load(open(P)); U = D['units']
UL = {x['key']: x for x in json.load(open(f'tools/out/my-talklearn/{ID}.units.json'))}

def nj(x): return x.replace('ᆸ', 'ㅂ').replace('ᆫ', 'ㄴ').replace('ᆯ', 'ㄹ').replace('ᆷ', 'ㅁ')

# ---- 어미·조사 뜻 (my_talklearn_v2.py SPEC 과 같음 — 구어체)
SPEC = {'은': '«…ကတော့»', '는:JX': '«…ကတော့»', '도': '«…လည်း»', '만': '«…သာ၊ …ပဲ»', '에': '«…မှာ၊ …ကို»', '에서': '«…မှာ၊ …က»',
        '으로': '«…နဲ့၊ …အဖြစ်၊ …ဆီ»', '로': '«…နဲ့၊ …အဖြစ်၊ …ဆီ»', '와': '«…နဲ့»', '과': '«…နဲ့»', '의': '«…ရဲ့»', '고': '«…ပြီး»',
        '게': '«…အောင်၊ …စွာ»', '면': '«…ရင်»', '으면': '«…ရင်»', '지만': '«…ပေမဲ့»', '도록': '«…အောင်»', '기': '«…ခြင်း» (နာမ်ဖြစ်စေ)',
        'ㅁ': '«…ခြင်း» (နာမ်ဖြစ်စေ)', '음': '«…ခြင်း» (နာမ်ဖြစ်စေ)', '시': 'ရိုသေမှု', '었': 'အတိတ်', '았': 'အတိတ်', '였': 'အတိတ်', '겠': 'ခန့်မှန်း၊ ဆန္ဒ',
        'ㅂ니다': 'ယဉ်ကျေးတဲ့ အဆုံးသတ်', '습니다': 'ယဉ်ကျေးတဲ့ အဆုံးသတ်', 'ㅂ시오': '«…ပါ» (တိုက်တွန်း)', '십시오': '«…ပါ» (တိုက်တွန်း)',
        '어야': '«…မှ၊ …ရ»', '아야': '«…မှ၊ …ရ»', '여야': '«…မှ၊ …ရ»', '어서': '«…ပြီး၊ …လို့»', '아서': '«…ပြီး၊ …လို့»', '여서': '«…ပြီး၊ …လို့»',
        '다고': '«…လို့» (ကိုးကား)', '라고': '«…လို့» (ကိုးကား)', '는:ETM': '«…တဲ့»', '은:ETM': '«…တဲ့»', 'ㄴ': '«…တဲ့»', 'ㄹ': '«…မယ့်»',
        '을:ETM': '«…မယ့်»', '다': 'အဆုံးသတ်', '들': '«…တွေ»', '까지': '«…အထိ»', '부터': '«…ကစပြီး»', '보다': '«…ထက်»', '처럼': '«…လို»',
        '마다': '«…တိုင်း»', '니까': '«…လို့၊ …တော့»', '으니까': '«…လို့၊ …တော့»', '려고': '«…ဖို့»', '으려고': '«…ဖို့»', '요': 'ယဉ်ကျေးမှု',
        'ㄹ수록': '«…လေ …လေ»', '을수록': '«…လေ …လေ»', '면서': '«…ရင်း»', '으면서': '«…ရင်း»', '거나': '«…ဒါမှမဟုတ်»', '는데': '«…ပေမဲ့၊ …တော့»',
        '은데': '«…ပေမဲ့၊ …တော့»', 'ㄴ데': '«…ပေမဲ့၊ …တော့»', '려면': '«…ချင်ရင်»', '으려면': '«…ချင်ရင်»', '다면': '«…ဆိုရင်»', 'ㄴ다면': '«…ဆိုရင်»',
        '는다면': '«…ဆိုရင်»', '듯이': '«…သလို»', '며': '«…ပြီး၊ …ရင်း»', '으며': '«…ပြီး၊ …ရင်း»', '이나': '«…ဒါမှမဟုတ်»', '나': '«…ဒါမှမဟုတ်»',
        '라도': '«…တောင်»', '이라도': '«…တောင်»', '조차': '«…တောင်»', '밖에': '«…ကလွဲလို့»', '에게': '«…ကို၊ …ဆီ»', '한테': '«…ကို၊ …ဆီ»',
        '께': '«…ကို» (ရိုသေ)', '으로서': '«…အနေနဲ့»', '로서': '«…အနေနဲ့»', '어도': '«…ပေမဲ့»', '아도': '«…ပေမဲ့»', '여도': '«…ပေမဲ့»',
        '이': '«…က»', '가': '«…က»', '을': '«…ကို»', '를': '«…ကို»', '는': '«…ကတော့»', '지': '(-지 않다·못하다 နဲ့ ငြင်း)', '어': '', '아': '', '여': ''}

def gl(t):
    f = nj(t.form); tg = t.tag
    if not (tg.startswith('E') or tg.startswith('J')): return ''
    return SPEC.get(f + ':' + tg[:3]) or SPEC.get(f) or ''

def coll(m):  # 사전형 뜻 → 구어체
    return re.sub(r'သည်(?=$|[၊ ])', 'တယ်', m)

# ---- 품사 ↔ 형태소 꼬리표
POSOK = {'명사': ('NNG', 'NNP', 'XSN', 'NP', 'ETN'), '의존명사': ('NNB',), '대명사': ('NP', 'NNG'), '수사': ('NR',), '부사': ('MAG',), '관형사': ('MM',),
         '동사': ('VV', 'XSV', 'VX'), '형용사': ('VA', 'XSA')}
CONT = ('NN', 'NP', 'NR', 'VV', 'VA', 'VX', 'XR', 'XS', 'MAG', 'MM', 'XPN', 'ETN')

def tag0(t): return t.tag.split('-')[0]

# ---- 책 차례: title 먼저, 그다음 units.json 차례
order = ['title'] + [x['key'] for x in UL.values() if x['key'] != 'title']
order = [k for k in order if k in U and isinstance(U[k], dict) and U[k].get('sents')]

def sent_text(k, i):
    r = UL.get(k, {}).get('rows') if k != 'title' else None
    s = U[k]['sents'][i]
    if r and i < len(r) and re.sub(r'\s', '', r[i][1]) == re.sub(r'\s', '', ''.join(x[0] for x in s['nis'])):
        return r[i][1].replace('\n', ' ')
    return ' '.join(x[0] for x in s['nis'])

# 첫 해설
V = {}; G = {}; GN = collections.Counter(); GEX = collections.defaultdict(list)
for k in order:
    for s in U[k]['sents']:
        for v in s.get('vocab', []): V.setdefault(v[0], v)
        for g in s.get('grammar', []):
            if g.get('a'): continue   # 이 도구가 넣은 것은 꼴을 정하는 데 쓰지 않음 (두 번 돌려도 같게)
            G.setdefault(g['pt'], g['my']); GN[g['pt']] += 1; GEX[g['pt']].append(g.get('ex', ''))

# ---- 낱말 찾기
def words(toks, prefer=()):
    """(기본형, 시작 글자, 끝 글자, 토큰 차례들) — 책 단어장에 있고 품사가 맞는 것. 이 문장에 이미 있는 낱말 먼저, 그다음 긴 것 먼저"""
    out = []; used = set()
    n = len(toks)
    for pas, L in [(p, l) for p in (1, 0) for l in range(4, 0, -1)]:
        for i in range(n - L + 1):
            run = toks[i:i + L]
            if any(j in used for j in range(i, i + L)): continue
            if not all(tag0(t).startswith(CONT) for t in run): continue
            if any(run[x + 1].start > run[x].start + run[x].len for x in range(L - 1)): continue  # 띄어 쓴 곳을 넘지 않음
            last = run[-1]; lt = tag0(last)
            if lt == 'ETN' and L == 1: continue
            if lt in ('VV', 'VA', 'VX', 'XSV', 'XSA'):
                cand = ''.join(nj(t.form) for t in run) + '다'
            else:
                cand = unicodedata.normalize('NFC', ''.join(t.form for t in run))
            v = V.get(cand)
            if not v or (pas and cand not in prefer): continue
            if not lt.startswith(POSOK.get(v[2], ('?',))): continue
            if L == 1 and lt.startswith('XS'): continue   # '하'·'감' 하나만은 낱말이 아님
            if lt == 'VX' and cand == '지다': continue      # -아지다/어지다 의 지 (문법으로)
            out.append((cand, run[0].start, last.start + last.len, list(range(i, i + L))))
            used.update(range(i, i + L))
    return sorted(out, key=lambda x: x[1])

def eoj(text, a):
    for m in re.finditer(r'\S+', text):
        if m.start() <= a < m.end(): return m
    return None

def form_of(text, toks, w):
    base, a, b, ix = w
    m = eoj(text, a); e = m.group().strip('.,!?“”"‘’()…·「」『』―') if m else base
    rest = []; gls = []
    for ti, t in enumerate(toks):
        if m and m.start() <= t.start < m.end() and ti > ix[-1]:
            if tag0(t) == 'VCP': rest.append('이다'); gls.append('이다 : «…ဖြစ်တယ်»'); continue
            if t.tag.startswith(('E', 'J')):
                r = ('-' if t.tag.startswith('E') else '') + nj(t.form); rest.append(r)
                g = gl(t)
                if g: gls.append(f'{r} : {g}')
            elif tag0(t) in ('XSV', 'XSA', 'VX', 'VV', 'VA'): break
    if not rest or e == base: return e, base if e == base else e, []
    return e, f'{e} = {base} + ' + ' + '.join(rest), gls

# ---- 문법 꼴
def jamo(s):
    s = s.replace('ㄴ', 'ᆫ').replace('ㄹ', 'ᆯ').replace('ㅂ', 'ᆸ').replace('ㅁ', 'ᆷ')
    return unicodedata.normalize('NFD', s)

def key(t):
    f = nj(t.form); tg = tag0(t)
    if tg == 'ETM':
        return 'E:' + {'ㄴ': '은', '은': '은', '는': '는', 'ㄹ': '을', '을': '을'}.get(f, f)
    if tg.startswith('J'):
        f = {'가': '이', '를': '을', '는': '은', '와': '과', '으로': '로', '으로서': '로서', '으로써': '로써'}.get(f, f)
        if tg == 'JKS': f = '이'
        return 'J:' + f
    if tg.startswith('E'):
        f = re.sub(r'^[아여]', '어', f)
        if f.startswith('았') or f.startswith('였'): f = '었' + f[1:]
        if f in ('습니다', 'ㅂ니다'): f = '습니다'
        if f.startswith('으') and len(f) > 1: f = f[1:]
        return 'E:' + f
    if tg == 'VCP': return 'C:이'
    return 'W' + tg[0] + ':' + (t.lemma if tg in ('VV', 'VA', 'VX') and getattr(t, 'lemma', None) else f)   # 안(부사)·안(명사)을 가름

FUNC = ('J', 'E', 'VCP', 'VCN', 'NNB', 'VX', 'XSV', 'XSA')
CAT = r'명사|동사|형용사|부사|대명사|의존명사|관형사|수사|간접 인용|현재 관형형|형용사 관형형|관형형|명사형|평서형|주제|피동|반문|불규칙|탈락|부정'

def sig_of(pt, ex):
    name = re.sub(r'\(.*?\)', lambda m: m.group() if re.search('[가-힣ㄱ-ㅎ]', m.group()[1:-1]) and len(m.group()) <= 5 else '', pt)
    name = re.sub(CAT, '', name); name = re.sub(r'[A-Z]', '', name)
    nm = jamo(name.replace('(', '').replace(')', ''))
    ko = re.split(r'\s*\(', ex.split('→')[-1])[0].strip()
    if not re.search('[가-힣]', ko): return None
    sig = []
    for t in K.tokenize(ko):
        tg = tag0(t)
        if tg in ('SF', 'SP', 'SS', 'SE', 'SO', 'SW', 'SL', 'SH', 'SN'): continue
        f = jamo(nj(t.form)); sf = jamo(ko[t.start:t.start + t.len])
        inname = (len(f) and f in nm) or (len(sf) and sf in nm and tg[0] in 'VNE')
        if (tg.startswith(FUNC) and inname) or (inname and len(t.form) >= 1 and tg.startswith(('V', 'N', 'MAG', 'MM'))):
            sig.append(key(t))
    # 보기가 사전형('…하지 않다')이면 끝의 -다 는 꼴에서 뺌 — 문장에서는 '않습니다' 처럼 다른 끝
    while len(sig) > 1 and sig[-1] == 'E:다': sig.pop()
    return tuple(sig) if sig else None

GAP = re.compile(r'명사 \+ .*\+|…|[A-Z]')
def chunks(pt):
    """이름의 한글 덩어리 — 문장 글에 그대로 있어야 함(ㄹ·ㄴ 같은 받침 어미, '-다' 끝 기본형은 줄기만)"""
    nm = re.sub(r'\(=.*?\)|\((?![으스이]\))[^)]*\)', '', pt)
    nm = re.sub(CAT, ' ', nm)
    out = []
    for c in re.split(r'[\s+\-…→]+', nm):
        c = c.strip('?.,~')
        if not c or not re.search('[가-힣]', c): continue
        alts = []
        for a in c.split('/'):
            a = re.sub(r'\([으스이]\)', '', a)
            a = re.sub(r'^[ㄱ-ㅎ]+', '', a)
            if a.endswith('다') and len(a) > 1: a = a[:-1]
            a = re.sub(r'[^가-힣]', '', a)
            if a: alts.append(a)
        if alts: out.append(alts)
    return out

def find_sig(keys, toks, sig, gap):
    """꼴의 형태소가 차례대로 있는 첫 자리 — (첫 토큰, 끝 토큰). 사이는 이름에 '명사 +'·A·B·… 가 있을 때만 3개까지(문장부호는 넘지 않음)"""
    n = len(keys)
    for i in range(n):
        if keys[i] != sig[0]: continue
        j = i; ok = True
        for s in sig[1:]:
            for g in range(1, 4 if gap else 2):
                if j + g < n and keys[j + g] == s and not any(tag0(toks[x]).startswith('S') for x in range(j + 1, j + g)): j += g; break
            else: ok = False; break
        if ok: return i, j
    return None

LEAD = {'명사': ('NN', 'NP', 'NR', 'XSN', 'ETN'), '형용사': ('VA', 'XSA'), '동사': ('VV', 'XSV')}
def cov(pt, text, toks, keys, sig):
    """그 꼴이 글에 있고, 찾은 자리(띄어쓰기 단위)의 글이나 형태소에 이름의 한글 덩어리가 모두 있으면 (시작, 끝)"""
    r = find_sig(keys, toks, sig, bool(GAP.search(pt)))
    if not r: return None
    m0 = re.match(r'(명사|형용사|동사) \+', pt)
    if m0:  # '명사 + 있는' 은 바로 앞이 명사일 때만
        if r[0] == 0 or not tag0(toks[r[0] - 1]).startswith(LEAD[m0.group(1)]): return None
    if sig == ('E:다',):  # 평서형 -다 는 문장 끝에서만 (빠알리 '삿다' 의 다 가 아님)
        t = toks[r[0]]; rest = text[t.start + t.len:].lstrip()
        if rest and rest[0] not in '.!?"”’)': return None
    if sig == ('E:어',):  # 이어 주는 -아/어 는 띄어쓰기 앞 끝에서만
        t = toks[r[0]]; e = t.start + t.len
        if r[0] and tag0(toks[r[0] - 1]) == 'VX': return None   # -(으)ㄹ까 봐 의 봐
        if e < len(text) and not (text[e].isspace() or text[e] in ',.'): return None
    a, b = toks[r[0]].start, toks[r[1]].start + toks[r[1]].len
    m1 = eoj(text, a); m2 = eoj(text, max(a, b - 1))
    x, y = (m1.start() if m1 else a), (m2.end() if m2 else b)
    seg = re.sub(r'\s', '', text[x:y])
    mor = ''.join(nj(t.form) for t in toks if x <= t.start < y)
    if all(any(c in seg or (c in mor and '것' not in c) for c in alts) for alts in CH[pt]): return a, b   # '것' 은 글에 그대로 있어야 (알게든 의 게 ✗)
    return None

def covers(pt, text, sig):
    toks = K.tokenize(text); return cov(pt, text, toks, [key(t) for t in toks], sig)

# 꼴만으로는 뜻을 가릴 수 없어 저절로 넣지 않는 이름 (손으로 넣은 자리에만)
SKIP = {'-(으)라는 + 명사', '명사 + (이)라고 (이유)', '‘…’ 하고', '-(으)라 (명령)', '-게 하다', '-(으)ㄹ 것 (지시)'}
# 자리마다 넣지 않을 것 (미리 보기를 읽고 잘못 잡힌 것 — 2026-12-20): tools/my_talklearn_repeat_skip.tsv  책 ID<TAB>열쇠<TAB>문장<TAB>v|g<TAB>이름
NOPE = set()
if os.path.exists('tools/my_talklearn_repeat_skip.tsv'):
    for ln in open('tools/my_talklearn_repeat_skip.tsv'):
        c = ln.rstrip('\n').split('\t')
        if len(c) >= 5 and c[0] == ID: NOPE.add((c[1], int(c[2]), c[3], c[4]))
SIG = {}  # 꼴 → 이름 (그 꼴로 이름을 다 설명하는 것 가운데 이름이 짧은 것)
SIGOF = {}; CH = {}
def plain(pt): return len(re.sub(r'\(.*?\)|[^가-힣]', '', pt))
for pt in G:
    CH[pt] = chunks(pt)
    if pt in SKIP: continue
    for ex in GEX[pt][:4]:
        sg = sig_of(pt, ex)
        if not sg: continue
        ko = re.split(r'\s*\(', ex.split('→')[-1])[0].strip()
        if not covers(pt, ko, sg): continue
        SIGOF[pt] = sg
        if sg not in SIG or (plain(pt), -GN[pt]) < (plain(SIG[sg]), -GN[SIG[sg]]): SIG[sg] = pt
        break

def nis_spans(text, nis):
    """대역 조각마다 문장 글 속 (시작, 끝)"""
    out = []; p = 0
    for ko, my in nis:
        c = [ch for ch in ko if not ch.isspace()]
        while p < len(text) and text[p].isspace(): p += 1
        a = p; q = 0
        while q < len(c) and p < len(text):
            if text[p].isspace(): p += 1; continue
            q += 1; p += 1
        out.append((a, p))
    return out

def ex_of(text, nis, a, b):
    sp = nis_spans(text, nis)
    sel = [i for i, (x, y) in enumerate(sp) if x < b and y > a]
    if not sel: return ''
    ko = ' '.join(nis[i][0] for i in sel).strip()
    my = ' '.join(nis[i][1] for i in sel).strip().rstrip('။၊ ')
    ko = ko.rstrip('.,')
    return f'{ko} ({my})'

# ---- 돌리기
rows = []; addv = addg = 0
for k in order:
    for i, s in enumerate(U[k]['sents']):
        text = sent_text(k, i); toks = K.tokenize(text)
        keys = [key(t) for t in toks]
        # 낱말
        have = {v[0] for v in s.get('vocab', [])}
        pos = {}
        ws = words(toks, have)
        for w in ws: pos.setdefault(w[0], w[1])
        newv = []
        for w in ws:
            if w[0] in have or (k, i, 'v', w[0]) in NOPE: continue
            have.add(w[0])
            v = V[w[0]]
            e, f, gls = form_of(text, toks, w)
            note = f"«{coll(v[1])}»။" + (' ' + ' · '.join(gls) if gls else '')
            newv.append([w[0], v[1], v[2], f, note, v[5] if len(v) > 5 else ''])
            rows.append((k, i, 'v', w[0], f, note))
        if newv:
            allv = s.get('vocab', []) + newv
            allv.sort(key=lambda v: pos.get(v[0], 10 ** 6))
            s['vocab'] = allv; addv += len(newv)
        # 문법
        haveg = {g['pt'] for g in s.get('grammar', [])}
        found = []
        for sig, pt in SIG.items():
            r = cov(pt, text, toks, keys, sig)
            if r: found.append((r[0], r[1], pt, len(sig)))
        # 이미 있는 문법의 자리
        span = {}
        SL = {}
        for a, b, pt, L in found: span.setdefault(pt, (a, b)); SL[pt] = L
        for g in s.get('grammar', []):
            if g['pt'] not in span and g['pt'] in SIGOF:
                r = cov(g['pt'], text, toks, keys, SIGOF[g['pt']])
                if r: span[g['pt']] = r; SL[g['pt']] = len(SIGOF[g['pt']])
        # 다른 꼴 안에 들어가는 짧은 꼴은 뺌 (-는 것 안의 -는, -(으)ㄹ 것입니다 안의 -(스)ㅂ니다)
        keep = []
        for a, b, pt, L in found:
            inside = any((x <= a and b <= y and ((y - x) > (b - a) or (y - x == b - a and SL.get(q, 0) > L))) for q, (x, y) in span.items() if q != pt)
            if not inside: keep.append((a, b, pt, L))
        found = keep
        gpos = {}
        for a, b, pt, L in found: gpos.setdefault(pt, a)
        for g in s.get('grammar', []):
            if g['pt'] not in gpos:
                exk = re.split(r'\s*\(', g.get('ex', ''))[0].split(' · ')[0].strip()
                j = text.replace(' ', '').find(exk.replace(' ', '')) if exk else -1
                gpos[g['pt']] = j * 1.0 if j >= 0 else 10 ** 6
        newg = []
        for a, b, pt, L in sorted(found):
            if pt in haveg or (k, i, 'g', pt) in NOPE: continue
            haveg.add(pt)
            g = {'pt': pt, 'my': G[pt], 'ex': ex_of(text, s['nis'], a, b), 'a': 1}
            newg.append(g); rows.append((k, i, 'g', pt, g['ex'], ''))
        if newg:
            allg = s.get('grammar', []) + newg
            allg.sort(key=lambda g: gpos.get(g['pt'], 10 ** 6))
            s['grammar'] = allg; addg += len(newg)

os.makedirs('tools/out/my-talklearn', exist_ok=True)
with open(f'tools/out/my-talklearn/{ID}.repeat.tsv', 'w') as f:
    for r in rows: f.write('\t'.join(map(str, r)) + '\n')
print(f'{ID}: 낱말 +{addv} · 문법 +{addg} (꼴 {len(SIG)} / 이름 {len(G)}) → tools/out/my-talklearn/{ID}.repeat.tsv')
if WRITE:
    json.dump(D, open(P, 'w'), ensure_ascii=False, indent=1); print('저장', P)
