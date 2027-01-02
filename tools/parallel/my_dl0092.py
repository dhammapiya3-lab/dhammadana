"""DL-0092『초전법륜경 • 무아경』의 초전법륜경 법문(밍군 삼장법사 사야도) 미얀마어 원서 「ဓမ္မစကြာတရားတော်」 → 원서 문단 목록 (운영자 요청, 2027-01-03)

원서는 법문 모음 10권(『အရှင်ဝိစိတ္တသာရာဘိဝံသ၏ ဟောစဉ်တရားတော်များ (ဒသမတွဲ)』, 스캔본, 글자층 없음) 안의 첫 법문 — 인쇄 1~94쪽 (PDF 15~108쪽, 인쇄 쪽 = PDF 쪽 − 14).
쪽 그림을 보며 인쇄 줄 그대로 옮겨 적은 tools/parallel/dl0092_my/NNN.txt (NNN = PDF 쪽)가 원서 글이다. 활자가 닳은 글자는 판단으로 읽고, 분명한 오식은 인쇄 그대로(_notes.txt).
모양: 줄 앞 탭 = 새 문단(게송에서는 새 줄)  '## ' 제목  '| ' 빠알리 인용·게송(탭 없으면 앞 줄에 이음)  ':: ' 가운데  '>> ' 출전
  python3 tools/parallel/my_dl0092.py
  → tools/out/parallel/DL-0092.my.paras.json · <원서 제목>__AI 필사.txt(운영자에게 보내는 글 파일, 사이트에는 올리지 않음)
"""
import os, re, json, glob
from collections import Counter
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(REPO, 'tools/out/parallel'); os.makedirs(OUT, exist_ok=True)
TITLE = 'ဓမ္မစကြာတရားတော်'
def join(a, b):
    if a[-1] in '။၊”’)]=,' or b[0] in '“‘([' or a.endswith('...'): return a + ' ' + b
    return a + b
orig, txt = [], []; cur = None        # cur = 지금 이어 가는 문단
for f in sorted(glob.glob(os.path.join(REPO, 'tools/parallel/dl0092_my/[0-9][0-9][0-9].txt'))):
    pdf = int(os.path.basename(f)[:3]); pg = str(pdf - 14); first = True
    txt.append(f'=== {pg}쪽 (PDF {pdf}쪽) ===')
    for l in open(f, encoding='utf-8').read().rstrip('\n').split('\n'):
        if not l.strip(): continue
        tab = l.startswith('\t'); s = l.strip(); m = re.match(r'(## |:: |>> |\| )(.*)', s)
        k = m[1].strip() if m else ''; s = (m[2] if m else s).strip()
        def new(kind, t):
            o = {'pg': pg, 'pdf': pdf, 'k': kind, 't': t}; orig.append(o); txt.append(t); return o
        if k == '|':
            if cur and cur['k'] == 'pv':
                cur['t'] = cur['t'] + '\n' + s if tab or pdf == 15 or (pdf == 20 and not s.startswith(('ဿုပါ', 'သမုဒယော'))) else join(cur['t'], s)
                if first: txt.append(s)
                else: txt[-1] = txt[-1] + '\n' + s if tab or pdf in (15, 20) else join(txt[-1], s)
            else: cur = new('pv', s)
        elif k: cur = new({'##': 'h', '>>': 'p', '::': 'p'}[k], s); cur = None
        elif tab or cur is None or cur['k'] == 'pv': cur = new('p', s)
        else:
            cur['t'] = join(cur['t'], s)
            if first: txt.append('(앞 쪽에서 이어짐) ' + s)
            else: txt[-1] = join(txt[-1], s)
        first = False
json.dump(orig, open(os.path.join(OUT, 'DL-0092.my.paras.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
open(os.path.join(OUT, TITLE + '__AI 필사.txt'), 'w', encoding='utf-8').write(
    TITLE + ' — တိပိဋကဓရ မင်းကွန်းဆရာတော် ဘဒ္ဒန္တဝိစိတ္တသာရာဘိဝံသ\n'
    '미얀마어 원서(『အရှင်ဝိစိတ္တသာရာဘိဝံသ၏ ဟောစဉ်တရားတော်များ (ဒသမတွဲ)』 인쇄 1~94쪽, 스캔본 PDF 15~108쪽, 글자층 없음) — 쪽 그림을 보며 옮겨 적은 글. 인쇄된 글자 그대로(오식도 고치지 않음). 쪽 표시: 책 쪽 (PDF 쪽)\n\n' + '\n\n'.join(txt) + '\n')
print('원서 문단', len(orig), dict(Counter(p['k'] for p in orig)))
