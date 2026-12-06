"""DL-0055『마하시 사야도의 12연기』 미얀마어 원서 『ပဋိစ္စသမုပ္ပါဒ် တရားတော်ကြီး』(마하시 사야도, 두 권) 글 → 원서 문단 목록
(운영자 결정, 2026-12-06 — 800쪽 모두 옮겨 적고 원서 대조까지)

원서 PDF(스캔본, 글자층 없음 — 1권 ပထမတွဲ 396쪽, 2권 ဒုတိယတွဲ 404쪽)는 쪽 그림을 보며 옮겨 적은
tools/parallel/dl0055_my/1/NNN.txt · 2/NNN.txt 가 원서 글이다(NNN = PDF 쪽). 인쇄 줄 그대로 옮겨 적었다(B 방식):
  '@ N'    쪽에 인쇄된 쪽 번호(미얀마 숫자, 앞쪽은 '(ဏ)' 처럼 괄호까지 — 없으면 '@')
  빈 줄    문단 나눔,  첫 줄 '+' 앞 쪽 문단에서 이어짐('+ ' 빈칸으로 이음, '+-' 낱말 가운데 — 붙임, '+| ' 게송 줄 이어짐)
  '## '    제목,  ':: ' 가운데 작은 글,  '>> ' 오른쪽 글,  '| ' 줄을 지키는 줄(게송·빠알리 인용·목록)
  '~~ '    쪽 아래 각주 줄,  '%% 제목<TAB>쪽' 차례 줄,  '❋' 장식,  '[그림]'
산문 줄 잇기는 my_dl0048.py 와 같음(앞 줄이 ။ ၊ 따옴표·괄호로 끝나거나 다음 줄이 따옴표·괄호로 시작하면 빈칸, 아니면 붙임).
원서 문단의 pg 는 '1권 25'(권 + 인쇄 쪽), pdf 는 그 권의 PDF 쪽. 1권 본문 PDF 39~395(책 1~357쪽), 2권 본문 PDF 20~399(책 17~396쪽).
_vol·_body 는 pivot_my.py 가 쓰는 표시(짝 자료에는 들어가지 않음).

  python3 tools/parallel/my_dl0055.py
  → tools/out/parallel/DL-0055.my.paras.json (pivot_my.py --book DL-0055 입력)
  → tools/out/parallel/ပဋိစ္စသမုပ္ပါဒ် တရားတော်ကြီး (ပထမတွဲ)__AI 필사.txt · (ဒုတိယတွဲ)__AI 필사.txt (운영자에게 보내는 글 파일)
"""
import os, re, json, glob, sys
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(REPO, 'tools/parallel/dl0055_my')
OUT = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(OUT, exist_ok=True)
ARAB = str.maketrans('၀၁၂၃၄၅၆၇၈၉', '0123456789')
VOLS = {1: dict(name='ပထမတွဲ', body=(39, 395), pq={5, 6, 7, 8, 9, 10, 11, 13},
                head='ပဋိစ္စသမုပ္ပါဒ် တရားတော်ကြီး (ပထမတွဲ) — မဟာစည်ဆရာတော်ဘုရားကြီး ရေးသားတော်မူသော\n'
                     '미얀마어 원서 1권 (ဗုဒ္ဓသာသနာနုဂ္ဂဟအဖွဲ့ချုပ်, 2011년 6월 판) — 스캔본 쪽 그림을 보며 옮겨 적은 글. 쪽 표시: 책 쪽 (PDF 쪽)\n'),
        2: dict(name='ဒုတိယတွဲ', body=(20, 399), pq={4, 5, 6, 400, 401, 402, 403},
                head='ပဋိစ္စသမုပ္ပါဒ် တရားတော်ကြီး (ဒုတိယတွဲ) — မဟာစည်ဆရာတော်ဘုရားကြီး ဟောကြားတော်မူသော\n'
                     '미얀마어 원서 2권 (여섯째 판 ဆဋ္ဌမအကြိမ်, 미얀마력 1357년 = 서기 1995년 11월 — 판권 면·찍은 판 기록 기준, 속표지에는 ကောဇာ-၁၃၅၆ 으로 인쇄됨) — 스캔본 쪽 그림을 보며 옮겨 적은 글. 쪽 표시: 책 쪽 (PDF 쪽)\n'
                     '※ PDF 401~403쪽은 책에 인쇄된 정오표(အမှားပြင်ဆင်ချက်) — 59줄 모두 본문에 반영함(2026-12-06 운영자 결정).\n')}

def join(a, b, sp=False, nosp=False):
    if not a: return b
    if nosp: return a + b
    if sp: return a + ' ' + b
    if a.endswith(('။', '၊', '”', '’', ')', ']')): return a + ' ' + b
    if b.startswith(('“', '‘', '(', '[')): return a + ' ' + b
    return a + b

orig = []; TXT = {1: [], 2: []}
for vol, V in VOLS.items():
    txt = TXT[vol]; last_p = None; last_v = None
    for f in sorted(glob.glob(os.path.join(SRC, str(vol), '[0-9][0-9][0-9].txt'))):
        pdf = int(os.path.basename(f)[:3])
        L = open(f, encoding='utf-8').read().rstrip('\n').split('\n')
        pg = ''
        if L and L[0].startswith('@'): pg = L[0][1:].strip().translate(ARAB); L = L[1:]
        b0, b1 = V['body']
        body = b0 <= pdf <= b1
        if not pg and body: pg = str(pdf - (38 if vol == 1 else 3))   # 장 첫 쪽처럼 쪽 번호가 안 찍힌 본문 쪽
        tocpg = any(l.strip() == '## မာတိကာ' for l in L)
        txt.append(f"=== {pg + '쪽' if pg else '번호 없는 쪽'} (PDF {pdf}쪽) ===")
        PG = f'{vol}권 {pg}' if pg else f'{vol}권'
        fid = lambda m_: f"{vol}-{pg or 'pdf' + str(pdf)}.{m_}"
        def add(k, t):
            if pdf in V['pq'] and k != 'h': k = 'pq'
            if k == 'fn':
                mm = re.match(r'([◆*+]|[၀-၉]+)(?:။)?\s+', t)
                if mm: t = f"[^{fid(mm.group(1))}]: " + t[mm.end():]
            else:
                t = re.sub(r'\[\^([^\].]+)\]', lambda m_: f'[^{fid(m_.group(1))}]', t)
            o = {'pg': PG, 'pdf': str(pdf), 'k': k, 't': t, '_vol': vol, '_body': body}
            orig.append(o); txt.append(t); return o
        verse = None; fn = None; buf = []; cont = [None]; last_fig = None   # cont: None | 'j'(잇기 규칙) | 's'(빈칸) | 'n'(붙임)
        def end_buf():
            global last_p
            if not buf: return
            t = ''
            for x in buf: t = join(t, x)
            if cont[0] and last_p is not None:
                last_p['t'] = join(last_p['t'], t, cont[0] == 's', cont[0] == 'n')
                txt.append('(앞 쪽에서 이어짐) ' + t)
            else:
                last_p = add('p', t)
            buf.clear(); cont[0] = None
        first = True
        for l in L:
            s = l.rstrip()
            if not s.strip():
                end_buf(); verse = None; fn = None; first = False; continue
            vcont = False
            if first and s.startswith('+'):
                if s.startswith('+| '): vcont = True; s = s[1:]
                elif s.startswith('+-'): cont[0] = 'n'; s = s[2:].lstrip()
                elif s.startswith('+ '): cont[0] = 's'; s = s[2:]
                else: cont[0] = 'j'; s = s[1:]
            first = False
            if s.startswith('[그림] ') and last_fig is not None:   # 그림 속 글 (2/392·394 — 운영자 결정 2026-12-06)
                end_buf(); last_fig['t'] += '\n' + s[5:].strip(); txt[-1] = last_fig['t']; verse = fn = None; continue
            m = re.match(r'(## |:: |>> |\| |~~ |%% )(.*)', s)
            if m or s.strip() in ('❋', '[그림]'):
                end_buf()
                if not m:
                    o_ = add('sep' if s.strip() == '❋' else 'pq', s.strip()); verse = fn = None
                    if s.strip() == '[그림]': last_fig = o_
                    continue
                mk, t = m.group(1), m.group(2).strip()
                if mk == '| ':
                    if vcont and last_v is not None:   # 앞 쪽 게송 묶음에 이어지는 줄
                        verse = last_v; verse['t'] += '\n' + t; txt.append('(앞 쪽에서 이어짐) ' + t)
                    elif verse is None: verse = add('pv', t)
                    else: verse['t'] += '\n' + t; txt[-1] = verse['t']
                    last_v = verse; fn = None; continue
                verse = None
                if mk == '~~ ':
                    if fn is not None and not re.match(r'(?:[◆*+×]|\([၀-၉]+\)|[၀-၉]+။)', t): fn['t'] = join(fn['t'], t); txt[-1] = fn['t']
                    else: fn = add('fn', t)
                    continue
                fn = None
                if tocpg and mk == '## ' and t != 'မာတိကာ':
                    ti, _, p = t.partition('\t'); add('toc', ti.strip() + (' ' + p.strip() if p.strip() else ''))
                elif tocpg and mk == ':: ': add('pq', t)   # 차례 머리 줄 'စဉ် အကြောင်းအရာ စာမျက်နှာ'
                elif mk == '## ': add('h', t)
                elif mk == '%% ':
                    ti, _, p = t.partition('\t'); add('toc', ti.strip() + (' ' + p.strip() if p.strip() else ''))
                else: add('p', t)
                continue
            verse = fn = None
            buf.append(re.sub(r'\[\^([^\]]+)\]', lambda m_: f"[^{fid(m_.group(1))}]", s.strip()))
        end_buf()

json.dump(orig, open(os.path.join(OUT, 'DL-0055.my.paras.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
for vol, V in VOLS.items():
    open(os.path.join(OUT, f"ပဋိစ္စသမုပ္ပါဒ် တရားတော်ကြီး ({V['name']})__AI 필사.txt"), 'w', encoding='utf-8').write(
        V['head'] + '\n' + '\n\n'.join(TXT[vol]) + '\n')
from collections import Counter
print('원서 문단', len(orig), dict(Counter(p['k'] for p in orig)), '본문', sum(p['_body'] for p in orig))
fns = [p['t'][:40] for p in orig if p['k'] == 'fn']; print('각주', fns)
