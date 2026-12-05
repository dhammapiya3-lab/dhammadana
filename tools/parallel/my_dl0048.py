"""DL-0048『초전법륜경』 미얀마어 원서 『ဓမ္မစကြာ တရားတော်』(마하시 사야도) 글 → 원서 문단 목록
(운영자 요청, 2026-11-30)

원서 PDF(스캔본 512쪽, 글자층 없음)는 쪽 그림을 보며 옮겨 적은 tools/parallel/dl0048_my/NNN.txt 가 원서 글이다
(NNN = PDF 쪽). 이 책은 인쇄 줄 그대로 옮겨 적었다(파일 줄 하나 = 인쇄 줄 하나):
  '@ N'    쪽에 인쇄된 쪽 번호(미얀마 숫자, 앞쪽은 '[၈]' 처럼 괄호까지 — 없으면 '@')
  빈 줄    문단 나눔,   '+' 로 시작하는 첫 줄은 앞 쪽 문단에서 이어짐
  '## '    제목,  ':: ' 가운데 작은 글,  '>> ' 오른쪽 글,  '| ' 줄을 지키는 줄(게송·빠알리 인용·목록)
  '~~ '    쪽 아래 각주 줄,  '%% 제목<TAB>쪽' 차례 줄,  '❋' 장식,  '[그림]'
산문 줄은 이어 붙인다 — 앞 줄이 ။ ၊ 따옴표·괄호로 끝나거나 다음 줄이 따옴표·괄호로 시작하면 빈칸, 아니면 붙임
(미얀마어는 인쇄 줄 끝에서 낱말·말마디 가운데를 끊는 일이 많음).
책 쪽 = PDF 쪽 − 40 (본문 PDF 41~510).

  python3 tools/parallel/my_dl0048.py
  → tools/out/parallel/DL-0048.my.paras.json (align.py 입력)
  → tools/out/parallel/ဓမ္မစကြာ တရားတော်__AI 필사.txt (운영자에게 보내는 글 파일, 사이트에는 올리지 않음)
"""
import os, re, json, glob, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(REPO, 'tools/parallel/dl0048_my')
OUT = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(OUT, exist_ok=True)
ARAB = str.maketrans('၀၁၂၃၄၅၆၇၈၉', '0123456789')
PQ_PDF = {5, 6, 7}          # 속표지·판권·사진 — 짝짓기에서 뺌(손 짝은 run 스크립트에서)

PALI_PDF = 499            # 499~510쪽 빠알리 경문 부록은 낱말마다 띄어 쓴 글이라 줄을 빈칸으로 이음
def join(a, b, sp=False):
    if not a: return b
    if sp: return a + ' ' + b
    if a.endswith(('။', '၊', '”', '’', ')', ']')):
        return a + ' ' + b
    if b.startswith(('“', '‘', '(', '[')): return a + ' ' + b
    return a + b

orig = []; txt = []
last_p = None            # 마지막 보통 문단(쪽을 넘어 이을 곳)
for f in sorted(glob.glob(os.path.join(SRC, '[0-9][0-9][0-9].txt'))):
    pdf = int(os.path.basename(f)[:3])
    L = open(f, encoding='utf-8').read().rstrip('\n').split('\n')
    pg = ''
    PAGE_MARKS = set(re.findall(r'\[\^[^\]]+\]', '\n'.join(L)))
    if L and L[0].startswith('@'):
        pg = L[0][1:].strip().translate(ARAB); L = L[1:]
    if not pg and pdf >= 41: pg = str(pdf - 40)   # 장 첫 쪽처럼 쪽 번호가 인쇄되지 않은 본문 쪽 (책 쪽 = PDF 쪽 − 40)
    txt.append(f"=== {pg + '쪽' if pg else '번호 없는 쪽'} (PDF {pdf}쪽) ===")
    def add(k, t):
        if pdf in PQ_PDF and k != 'h': k = 'pq'
        # 각주 표시 [^◆] → [^쪽.◆] (쪽마다 ◆·*·+·၁ 로 다시 쓰므로 책에서 하나뿐인 이름으로), 각주 글 '◆ …'·'၁။ …' → '[^쪽.◆]: …'
        fid = lambda m_: f"{pg or 'pdf' + str(pdf)}.{m_}"
        if k == 'fn':
            mm = re.match(r'([◆*+]|[၀-၉]+)(?:။)?\s+', t)
            if mm and f'[^{mm.group(1)}]' in PAGE_MARKS: t = f"[^{fid(mm.group(1))}]: " + t[mm.end():]
        else:
            t = re.sub(r'\[\^([^\].]+)\]', lambda m_: f'[^{fid(m_.group(1))}]', t)
        o = {'pg': pg, 'pdf': str(pdf), 'k': k, 't': t}; orig.append(o); txt.append(t); return o
    verse = None; fn = None
    buf = []          # 보통 줄 모음
    def end_buf():
        global last_p
        if not buf: return
        t = ''
        for x in buf: t = join(t, x, pdf >= PALI_PDF)
        if buf_cont[0] and last_p is not None:
            last_p['t'] = join(last_p['t'], t, pdf >= PALI_PDF)
            txt.append('(앞 쪽에서 이어짐) ' + t)
        else:
            last_p = add('p', t)
        buf.clear(); buf_cont[0] = False
    buf_cont = [False]
    first = True
    for l in L:
        s = l.rstrip()
        if not s.strip():
            end_buf(); verse = None; fn = None; first = False; continue
        if first and s.startswith('+'):
            buf_cont[0] = True; s = s[1:].lstrip()
        first = False
        m = re.match(r'(## |:: |>> |\| |~~ |%% )(.*)', s)
        if m or s.strip() in ('❋', '[그림]'):
            end_buf()
            if not m:
                add('sep' if s.strip() == '❋' else 'pq', s.strip()); verse = fn = None; continue
            mk, t = m.group(1), m.group(2).strip()
            if mk == '| ':
                if verse is None: verse = add('pv', t)   # 게송·인용 줄 — 원서 대조에서 따로 구분되어 보이게 (운영자 요청, 2026-12-05)
                else: verse['t'] += '\n' + t; txt[-1] = verse['t']
                fn = None; continue
            verse = None
            if mk == '~~ ':
                if fn is not None and not re.match(r'(?:[◆*+×]|\([၀-၉]+\)|[၀-၉]+။)', t) and not fn['t'].startswith('မှတ်ချက်'):
                    fn['t'] = join(fn['t'], t); txt[-1] = fn['t']
                else:
                    fn = add('fn', t)
                continue
            fn = None
            if mk == '## ' and 27 <= pdf <= 40 and t.endswith('ပိုင်း'): add('toc', t)   # 차례 쪽의 '…ပိုင်း'(제N부) 줄도 차례 항목으로 — 한국어 차례 '제N장'과 짝
            elif mk == '## ': add('h', t)
            elif mk == '%% ':
                ti, _, p = t.partition('\t')
                add('toc', (ti.strip() + (' ' + p.strip() if p.strip() else '')))
            else: add('p', t)
            continue
        verse = fn = None
        buf.append(re.sub(r'\[\^([^\]]+)\]', lambda m_: f"[^{pg or 'pdf' + str(pdf)}.{m_.group(1)}]", s.strip()))
    end_buf()

# 두 줄로 인쇄된 차례 항목(앞 줄에 쪽 번호가 없음)은 하나로
_o = []
for o in orig:
    if o['k'] == 'toc' and _o and _o[-1]['k'] == 'toc' and not re.search(r'\d$', _o[-1]['t']) and not _o[-1]['t'].endswith('ပိုင်း'): _o[-1]['t'] += ' ' + o['t']
    else: _o.append(o)
orig = _o
# 한 각주 줄에 둘이 이어 적힌 곳('(၁၃) … ◆ …')은 나눔
_o = []
for o in orig:
    if o['k'] == 'fn' and ' ◆ ' in o['t'] and not o['t'].startswith('[^'):
        a, b = o['t'].split(' ◆ ', 1); _o.append(dict(o, t=a)); _o.append(dict(o, t='◆ ' + b))
    else: _o.append(o)
orig = _o
for o in orig:   # 나눈 '◆ …' 각주에 이름 붙이기
    if o['k'] == 'fn' and o['t'].startswith('◆ ') and f"[^{o['pg']}.◆]" in ''.join(x['t'] for x in orig if x['pdf'] == o['pdf'] and x['k'] != 'fn'):
        o['t'] = f"[^{o['pg']}.◆]: " + o['t'][2:]
# 풀이가 그 쪽에 없는 표시(쪽 아래 각주를 앞 쪽에 한 번만 찍은 곳)는 같은 표시의 가장 가까운 앞 쪽 풀이로
ids = [(int(re.match(r'(\d+)', m).group(1)), m) for o in orig if o['k'] == 'fn' for m in re.findall(r'^\[\^([^\]]+)\]:', o['t']) if re.match(r'\d', m)]
idset = {m for _, m in ids}
def _fix(m_):
    r = m_.group(1)
    if r in idset or not re.match(r'\d+\.', r): return m_.group(0)
    pg_, mk = r.split('.', 1)
    c = [m for p_, m in ids if m.split('.', 1)[1] == mk and p_ <= int(pg_)]
    if c: print('각주 표시', r, '→', c[-1], '(앞 쪽 풀이)'); return f'[^{c[-1]}]'
    return m_.group(0)
for o in orig:
    if o['k'] != 'fn': o['t'] = re.sub(r'\[\^([^\]]+)\](?!:)', _fix, o['t'])
# 쪽을 넘어 이어지는 각주(번호 없는 각주 글)와 빈 줄 뒤 각주 문단은 앞 각주 끝에 이어 붙임 — 원서 각주 창에 앞부분만 보이던 것 (운영자 질문, 2026-12-05).
# 본문(PDF 41~498)만, 'မှတ်ချက်'(각주 구역 제목)은 넣지 않음. 문단 번호가 바뀌지 않게 이어진 문단은 그대로 두고(이름이 없어 원서 대조에는 들어가지 않음) 글만 앞 각주에 더함.
_lastfn = None
for o in orig:
    if o['k'] != 'fn' or not 41 <= int(o['pdf']) <= 498: continue
    if re.match(r'\[\^[^\]]+\]:', o['t']): _lastfn = o; continue
    if o['t'].strip() == 'မှတ်ချက်': _lastfn = None; continue
    if _lastfn is not None: _lastfn['t'] += (' ' if not re.search(r'[။”)]$', _lastfn['t']) else '\n') + o['t']; _lastfn['_pe'] = o['pdf']; print('각주 이어 붙임', _lastfn['t'][:12], '←', o['pdf'], o['t'][:20])
for o in orig: o.pop('_pe', None)
json.dump(orig, open(os.path.join(OUT, 'DL-0048.my.paras.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
open(os.path.join(OUT, 'ဓမ္မစကြာ တရားတော်__AI 필사.txt'), 'w', encoding='utf-8').write(
    'ဓမ္မစကြာ တရားတော် — မဟာစည်ဆရာတော်ဘုရားကြီး ဟောကြားတော်မူသော\n'
    '미얀마어 원서 (ဗုဒ္ဓသာသနာ့နုဂ္ဂဟအဖွဲ့ချုပ်, 초판 2008년 10월) — 스캔본 쪽 그림을 보며 옮겨 적은 글. 쪽 표시: 책 쪽 (PDF 쪽)\n\n'
    + '\n\n'.join(txt) + '\n')
from collections import Counter
print('원서 문단', len(orig), dict(Counter(p['k'] for p in orig)))
